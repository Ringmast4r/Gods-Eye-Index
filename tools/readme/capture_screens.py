"""Photographs and films every dashboard in the index, as a visitor who is not signed in sees it.

  py -3.13 -B capture_screens.py                 all of them: docs/media/screen-<key>.webp and docs/media/live-<key>.webp
  py -3.13 -B capture_screens.py osiris          only the named ones
  py -3.13 -B capture_screens.py --stills        no films

Each page is opened in headless Chromium (Playwright) at 1600 x 1000, in dark mode, with no account, no cookies from an earlier
visit and no location permission. Nothing is typed and nobody signs in. Where a product is behind a sign-in, the picture is of
its public page and screens.json says so.

A film is a real recording of the page (Playwright's own video, 1200 x 750) while the mouse turns the globe or the page scrolls.
ffmpeg cuts the seconds that matter and this script packs them as an animated WebP, 10 pictures a second.

screens.json (next to this file) says when each picture was taken and what it shows; the README is written from it.
"""
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from render_hero import HERE, MEDIA, WORK

GL = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]     # these pages are WebGL globes: they need the graphics card
STILL, FILM = (1600, 1000), (1200, 750)
FPS, FILM_WIDTH, LARGEST, LONGEST = 10, 900, 2_400_000, 10.0             # pictures a second, pixels, bytes, seconds


def settle(page, seconds):
    page.wait_for_timeout(int(seconds * 1000))


def click_if_there(page, selector, timeout=2500):
    try:
        page.locator(selector).first.click(timeout=timeout)
        return True
    except Exception:
        return False


def turn(page, size, seconds, dx=0.22, dy=0.03, at=(0.50, 0.52)):
    """Holds the mouse down in the middle of the page and moves it slowly: the globe turns as it would under a hand.
    The clock decides where the mouse is, so a page that answers slowly gets fewer steps, not a longer film."""
    w, h = size
    x, y = w * at[0], h * at[1]
    page.mouse.move(x, y)
    page.mouse.down()
    began = time.time()
    while (t := (time.time() - began) / seconds) < 1:
        page.mouse.move(x + w * dx * t, y + h * dy * t)
        page.wait_for_timeout(16)
    page.mouse.move(x + w * dx, y + h * dy)
    page.mouse.up()


# ---- one function per product: bring the page to the state worth showing, and (for a film) use it ----
def world_monitor(page, size, film):
    page.goto("https://www.worldmonitor.app/dashboard", wait_until="domcontentloaded", timeout=90_000)
    settle(page, 6)
    click_if_there(page, "button:has-text('Keep default view')", 22_000)      # its first-visit question, when it asks one
    click_if_there(page, "button.pro-banner-close", 1500)                     # the advertisement for its paid plan
    page.mouse.move(size[0] * 0.44, size[1] * 0.70)                           # off the buttons, so no tooltip is in the picture
    settle(page, 8)
    if not film:
        return None
    start = time.time()
    click_if_there(page, "button:text-is('3D')")                              # the same layers on the globe
    settle(page, 2.2)
    page.mouse.move(size[0] * 0.50, size[1] * 0.38)                           # the map is the upper half of its page
    for _ in range(3):
        page.mouse.wheel(0, -260)                                             # closer
        settle(page, 0.35)
    turn(page, size, 4.2, dx=-0.14, dy=0.0, at=(0.50, 0.38))
    settle(page, 0.8)
    return start


def gods_eye_view(page, size, film):
    page.goto("https://godseyeview.ai/", wait_until="domcontentloaded", timeout=90_000)
    settle(page, 9)
    if not film:
        return None
    start = time.time()
    settle(page, 1.5)
    top = page.evaluate("document.getElementById('product-h').getBoundingClientRect().top + scrollY - 90")
    page.evaluate("y => scrollTo({ top: y, behavior: 'smooth' })", top + 240)
    settle(page, 4.0)                                                         # its own clips of the product play here
    page.evaluate("y => scrollTo({ top: y, behavior: 'smooth' })", top + 608)
    settle(page, 3.0)
    return start


def gods_eye_view_features(page, size, film):
    page.goto("https://godseyeview.ai/", wait_until="domcontentloaded", timeout=90_000)
    settle(page, 5)
    top = page.evaluate("document.getElementById('product-h').getBoundingClientRect().top + scrollY - 90")
    page.evaluate("y => scrollTo(0, y)", top + 330)
    settle(page, 6)


def osiris(page, size, film):
    page.goto("https://osirisai.live", wait_until="domcontentloaded", timeout=90_000)
    settle(page, 14)                                                          # its loading screen, then it flies to a place by itself
    page.keyboard.press("r")                                                  # its own key for "reset view": the whole globe
    settle(page, 8)
    if not film:
        return None
    start = time.time()
    turn(page, size, 5.0, dx=0.20, dy=0.02)
    settle(page, 1.0)
    return start


def warwatch(page, size, film):
    page.goto("https://www.war-watch.com/", wait_until="domcontentloaded", timeout=90_000)
    settle(page, 15)
    if not film:
        return None
    start = time.time()
    turn(page, size, 5.0, dx=-0.18, dy=0.02)
    settle(page, 1.0)
    return start


SHOTS = [
    dict(key="world-monitor", name="World Monitor", go=world_monitor, film=True, url="https://www.worldmonitor.app/dashboard",
         shows="the live dashboard, default view, not signed in"),
    dict(key="gods-eye-view", name="God's Eye View", go=gods_eye_view, film=True, url="https://godseyeview.ai/",
         shows="the project's public page; the hosted globe at app.godseyeview.ai asks for an account, so it is not pictured"),
    dict(key="gods-eye-view-features", name="God's Eye View", go=gods_eye_view_features, film=False, url="https://godseyeview.ai/#product",
         shows="the project's own clips of the product, on its public page"),
    dict(key="osiris", name="OSIRIS", go=osiris, film=True, url="https://osirisai.live",
         shows="the live globe, default layers, not signed in"),
    dict(key="warwatch", name="WarWatch", go=warwatch, film=True, url="https://www.war-watch.com/",
         shows="the live war map, free tier, not signed in"),
]


def context(browser, size, video=None):
    more = dict(record_video_dir=str(video), record_video_size={"width": size[0], "height": size[1]}) if video else {}
    return browser.new_context(viewport={"width": size[0], "height": size[1]}, locale="en-US", color_scheme="dark", **more)


def still(browser, shot):
    ctx = context(browser, STILL)
    page = ctx.new_page()
    shot["go"](page, STILL, False)
    png = WORK / f"screen-{shot['key']}.png"
    page.screenshot(path=str(png))
    ctx.close()
    file = MEDIA / f"screen-{shot['key']}.webp"
    Image.open(png).convert("RGB").save(file, quality=88, method=6)
    print(f"{file.name}: {file.stat().st_size // 1024} KB", flush=True)


def film(browser, shot):
    folder = WORK / f"film-{shot['key']}"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    ctx = context(browser, FILM, folder)
    born = time.time()
    page = ctx.new_page()
    start = shot["go"](page, FILM, True)
    begin, length = start - born, min(time.time() - start, LONGEST)
    ctx.close()                                                               # the video is written when the context closes
    video = next(folder.glob("*.webm"))
    frames = folder / "frames"
    frames.mkdir()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{begin:.2f}", "-t", f"{length:.2f}", "-i", str(video),
                    "-vf", f"fps={FPS},scale={FILM_WIDTH}:-2:flags=lanczos", str(frames / "%04d.png")], check=True)
    pictures = [Image.open(f).convert("RGB") for f in sorted(frames.glob("*.png"))]
    file, quality = MEDIA / f"live-{shot['key']}.webp", 72
    while True:
        pictures[0].save(file, save_all=True, append_images=pictures[1:], duration=1000 // FPS, loop=0, quality=quality, method=4)
        if file.stat().st_size <= LARGEST or quality <= 40:
            break
        quality -= 8
    print(f"{file.name}: {len(pictures)} pictures, {len(pictures) / FPS:.1f} s, {file.stat().st_size // 1024} KB at quality {quality}", flush=True)
    return len(pictures)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    unknown = set(args) - {s["key"] for s in SHOTS}
    if unknown:
        sys.exit("no such picture: " + ", ".join(sorted(unknown)))
    WORK.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    record = HERE / "screens.json"
    seen = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    seen = {key: seen[key] for key in (s["key"] for s in SHOTS) if key in seen}       # in the order of SHOTS, and nothing that is gone
    with sync_playwright() as p:
        browser = p.chromium.launch(args=GL)
        for shot in SHOTS:
            if args and shot["key"] not in args:
                continue
            still(browser, shot)
            entry = dict(name=shot["name"], url=shot["url"], shows=shot["shows"], taken=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
            if shot["film"] and "--stills" not in sys.argv:
                entry["film_pictures"] = film(browser, shot)
            elif shot["key"] in seen and "film_pictures" in seen[shot["key"]]:
                entry["film_pictures"] = seen[shot["key"]]["film_pictures"]
            seen[shot["key"]] = entry
            record.write_text(json.dumps(seen, indent=2) + "\n", encoding="utf-8", newline="\n")   # after every picture: a stopped run still tells the truth
        browser.close()
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
