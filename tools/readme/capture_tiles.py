"""Makes the README's tiles and the strip at its foot: docs/media/tile-*.webp, docs/media/foot.webp.

  py -3.13 -B capture_tiles.py        run scripts/seed.py, scripts/refresh.py and capture_screens.py first
  py -3.13 -B capture_tiles.py --cpu  draw in software on two processor cores (slow), for a PC without a graphics card to spare

One tile for each dashboard in data/projects.db, one for the feeds they share. The names, sentences, star counts, licences and
feeds on them are read from that database; the picture in each window is docs/media/screen-<key>.webp.
Every tile in tiles.html is photographed at 2x on a transparent page, so the rounded corners stay rounded on GitHub's light theme.
The little scene at the foot is one moment of the moving picture (hero.js) without its four screens.
"""
import base64
import io
import sqlite3
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

from render_hero import HERE, MEDIA, ORIGIN, quiet, serve_from

DB = HERE.parents[1] / "data" / "projects.db"
FONTS = ['700 37px "Cinzel Decorative"', '400 13px "DM Mono"', '500 13px "DM Mono"']
ALL_THREE = ("WM", "GEV", "OSR")


def scene(browser, phase):
    """Eye, Earth and hat at one moment, cut out and cropped to what is there."""
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    page.set_default_timeout(300_000)
    serve_from(page)
    page.goto(f"{ORIGIN}/hero.html?w=1200&h=630&screens=0")
    page.wait_for_function("document.body.dataset.ready === '1' || !!document.body.dataset.error")
    if err := page.evaluate("document.body.dataset.error || ''"):
        sys.exit("the page says: " + err)
    url = page.evaluate(f"renderFrame({phase}, 'solid')")
    page.close()
    cut = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGBA")
    cut = cut.crop(cut.getchannel("A").getbbox())
    out = io.BytesIO()
    cut.save(out, "PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode()


def what_is_on_them():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    projects = con.execute("SELECT * FROM projects ORDER BY stars DESC, slug").fetchall()
    products = con.execute("SELECT * FROM products ORDER BY name").fetchall()
    feeds = con.execute("SELECT * FROM feeds ORDER BY name").fetchall()
    total, tiles = len(projects) + len(products), []
    for r in projects:
        if not (MEDIA / f"screen-{r['key']}.webp").exists():
            sys.exit(f"no picture of {r['name']}: run capture_screens.py first")
        tiles.append(dict(id=f"tile-{r['key']}", no=f"{len(tiles) + 1:02d}", of=f"{total:02d}", kind="open source", closed=False, name=r["name"], text=r["tile"],
                          chips=[f"{r['stars']:,} stars", r["license"], r["chip"]], bar=r["homepage"].split("//")[1].strip("/"), picture=f"media/screen-{r['key']}.webp"))
    for r in products:
        if not (MEDIA / f"screen-{r['key']}.webp").exists():
            sys.exit(f"no picture of {r['name']}: run capture_screens.py first")
        tiles.append(dict(id=f"tile-{r['key']}", no=f"{len(tiles) + 1:02d}", of=f"{total:02d}", kind="closed source", closed=True, name=r["name"], text=r["tile"],
                          chips=["no repository", r["pricing"].split(" / ")[1].replace("Premium ", "from ").split(" or ")[0], r["chip"]], bar=r["url"].split("//")[1].strip("/"),
                          picture=f"media/screen-{r['key']}.webp"))
    users = lambda f: [u for u in ALL_THREE if u in f["used_by"].replace(",", " ").split()]
    shared = sorted(feeds, key=lambda f: (-len(users(f)), f["name"]))[:9]
    keyless = sum(1 for f in feeds if f["key_required"].startswith("none"))
    by_all = sum(1 for f in feeds if len(users(f)) == 3)
    feed_tile = dict(id="tile-feeds", no=f"{total + 1:02d}", name="Same feeds, different chrome",
                     text=f"The whole category is built on the same public sources. {len(feeds)} of them are listed here with what each needs and which of the three open projects reads it.",
                     chips=[f"{len(feeds)} feeds", f"{keyless} need no key", f"{by_all} read by all three"], bar="README.md > cat feeds.txt",
                     rows=[[f["name"].split(" (")[0], f["domain"], " ".join(users(f))] for f in shared])
    return dict(tiles=tiles, feeds=feed_tile, foot=dict(line=["Ringmast4r", f"{total} dashboards", f"{len(feeds)} shared feeds", "tracked, not starred"]))


def main():
    cpu = "--cpu" in sys.argv
    quiet(pin=cpu)
    data = what_is_on_them()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if cpu else ["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        data["foot"]["cut"] = scene(browser, 0.06)
        page = browser.new_page(viewport={"width": 1240, "height": 900}, device_scale_factor=2)
        page.set_default_timeout(120_000)
        serve_from(page)
        page.goto(f"{ORIGIN}/tiles.html")
        page.add_style_tag(content="body { background: transparent !important }")
        page.evaluate("data => build(data)", data)
        page.wait_for_function("document.body.dataset.ready === '1'")
        page.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth)")
        page.evaluate("document.fonts.ready")
        if not page.evaluate("fonts => fonts.every(f => document.fonts.check(f))", FONTS):
            sys.exit("a font is missing")
        if cut := page.evaluate("tooBig()"):
            sys.exit("cut off: " + "; ".join(cut))
        MEDIA.mkdir(parents=True, exist_ok=True)
        for name in page.evaluate("[...document.querySelectorAll('.tile, .foot')].map(t => t.id)"):
            png = page.locator("#" + name).screenshot(omit_background=True)
            file = MEDIA / f"{name}.webp"
            Image.open(io.BytesIO(png)).save(file, quality=84, method=6)
            print(f"{file.name}: {file.stat().st_size // 1024} KB")
        browser.close()


if __name__ == "__main__":
    main()
