#!/usr/bin/env python3
"""Render README.md from data/projects.db and tools/readme/screens.json.

    python scripts/build_readme.py

The page opens on its own moving picture (docs/media/hero.webp), then a status line, a short badge
row, what this is, a real picture of every dashboard in the index, one tile each, and only then the
tables. Colours: 176B3A (the repository's registered colour) and 22C55E beside it.

It refuses to write a README that points at a picture that is not there: run the scripts in
tools/readme first (capture_screens.py, render_hero.py, capture_tiles.py).
"""
from __future__ import annotations

import json
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "projects.db"
OUT = ROOT / "README.md"
MEDIA = ROOT / "docs" / "media"
SCREENS = ROOT / "tools" / "readme" / "screens.json"

USER, REPO = "Ringmast4r", "Gods-Eye-Index"
PRIMARY, ACCENT = "176B3A", "22C55E"

CORE_BLURB = ("Active and massive. Forks, rebrands, dead clones and same-name projects are "
              "deliberately not listed; if it is not pushing commits and pulling thousands of "
              "stars it does not belong here.")

# What is in each picture, for people who cannot see it. The films are described by what the mouse does in capture_screens.py.
ALT = {
    "world-monitor": "World Monitor's dashboard: a dark world map with conflict zones in red, a layer list, and panels of world news, AI insights, country instability scores and markets",
    "gods-eye-view": "God's Eye View's public page: its name over a 3D Earth, with the line \"a spy-satellite simulator in your browser, except the data is real\"",
    "gods-eye-view-features": "God's Eye View's own clips of the product: asking by voice, tracking a flight over an airport, satellites in orbit, a wall of live cameras, a cockpit view and weather on the globe",
    "osiris": "OSIRIS: a dark 3D globe covered in green and blue dots for tracked aircraft and other live entities, with its layer buttons down the left side",
    "warwatch": "WarWatch: a 3D globe with countries at war outlined in red, strait monitors marked on it, and panels of latest news, a live stream, markets, conflict trends and open fronts",
}
FILM = {
    "world-monitor": "World Monitor switched from the flat map to its 3D globe, and the globe turned by hand",
    "gods-eye-view": "God's Eye View's public page scrolled from its title down to its own clips of the product, which play",
    "osiris": "The OSIRIS globe turned by hand, its dots for live aircraft and other entities moving with it",
    "warwatch": "The WarWatch globe turned by hand, from the Middle East toward Asia",
}


def status(pushed: str | None, archived: int | None) -> str:
    if archived:
        return "archived"
    if not pushed:
        return "?"
    days = (date.today() - datetime.strptime(pushed, "%Y-%m-%d").date()).days
    if days <= 30:
        return "active"
    if days <= 120:
        return "quiet"
    return "stale"


def fmt(n: int | None) -> str:
    return f"{n:,}" if isinstance(n, int) else "-"


def cell(s: str | None) -> str:
    return (s or "-").replace("|", "\\|").replace("\n", " ")


def day(iso: str) -> str:
    """2026-12-11 -> December 11, 2026"""
    d = datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d:%B} {d.day}, {d.year}"


def count(n: int) -> str:
    return {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}.get(n, str(n))


def host(url: str) -> str:
    return url.split("//", 1)[1].rstrip("/")


def img(file: str, alt: str, link: str | None = None) -> str:
    if not (MEDIA / file).exists():
        sys.exit(f"docs/media/{file} is missing: run the scripts in tools/readme first")
    tag = f'<img src="docs/media/{file}" width="100%" alt="{alt.replace(chr(34), "&quot;")}">'
    return f'<p align="center"><a href="{link}">{tag}</a></p>' if link else f'<p align="center">{tag}</p>'


def badge(label: str, text: str, colour: str, alt: str, link: str) -> str:
    enc = lambda s: quote(s.replace("-", "--").replace("_", "__").replace(" ", "_"), safe="_")
    return (f'<a href="{link}"><img src="https://img.shields.io/badge/{enc(label)}-{enc(text)}-{colour}'
            f'?style=for-the-badge&labelColor=000000" alt="{alt}"></a>')


def main() -> None:
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    core = con.execute("SELECT * FROM projects ORDER BY stars DESC, slug").fetchall()
    feeds = con.execute("SELECT * FROM feeds ORDER BY domain, name").fetchall()
    products = con.execute("SELECT * FROM products ORDER BY name").fetchall()
    meta = dict(con.execute("SELECT k, v FROM meta"))
    refreshed = meta.get("refreshed_at", "never")
    checked = day(meta["checked"])
    if not SCREENS.exists():
        sys.exit("tools/readme/screens.json is missing: run tools/readme/capture_screens.py first")
    shots = json.loads(SCREENS.read_text(encoding="utf-8"))

    total = len(core) + len(products)
    total_stars = sum(r["stars"] or 0 for r in core)
    active = sum(1 for r in core if status(r["pushed_at"], r["archived"]) == "active")
    keyless_feeds = sum(1 for f in feeds if f["key_required"].startswith("none"))
    everything = [(r, "open") for r in core] + [(p, "closed") for p in products]
    names = [r["name"] for r, _ in everything]
    taken = sorted({day(shots[r["key"]]["taken"]) for r, _ in everything})

    o: list[str] = []
    w = o.append

    # ------------------------------------------------------------ hero, status line, badges
    w('<p align="center">')
    w('  <img src="docs/media/hero.webp" width="100%" alt="God\'s Eye // Index: an eye whose iris is a turning Earth wears the Ringmast4r top hat, '
      f'and beside it four screens show {", ".join(names[:-1])} and {names[-1]} as they really look">')
    w("</p>\n")
    if not (MEDIA / "hero.webp").exists():
        sys.exit("docs/media/hero.webp is missing: run tools/readme/render_hero.py first")
    dot = "&nbsp;&nbsp;·&nbsp;&nbsp;"
    w(f'<p align="center"><b>RINGMAST4R</b>{dot}{total} DASHBOARDS, EVERY ONE PICTURED{dot}{total_stars:,} STARS ON THE {len(core)} OPEN ONES{dot}'
      f'{len(feeds)} SHARED FEEDS{dot}CHECKED {checked.upper()}</p>\n')
    w('<p align="center">')
    w(badge("Tracked", f"{total} dashboards", PRIMARY, f"{total} dashboards tracked", "#-screens"))
    w(badge("Open source", f"{len(core)} of {total}", ACCENT, f"{len(core)} of {total} are open source", "#-ls---core"))
    w(badge("Combined stars", f"{total_stars:,}", PRIMARY, f"{total_stars:,} combined stars", "#-stats---live"))
    w(badge("Feeds", f"{keyless_feeds} of {len(feeds)} need no key", "000000", f"{keyless_feeds} of {len(feeds)} shared feeds need no key", "#-cat-feedstxt"))
    w(badge("Refreshed", refreshed[:10], "000000", f"Stars refreshed {refreshed[:10]}", "#-refresh"))
    w("</p>\n")
    w('<p align="center">')
    w(f'<a href="https://github.com/{USER}/{REPO}/stargazers"><img src="https://img.shields.io/github/stars/{USER}/{REPO}?style=flat-square&color={PRIMARY}&labelColor=000000&label=stars" alt="Stars of this repository"></a>')
    w(f'<a href="https://github.com/{USER}/{REPO}/network/members"><img src="https://img.shields.io/github/forks/{USER}/{REPO}?style=flat-square&color={ACCENT}&labelColor=000000&label=forks" alt="Forks of this repository"></a>')
    w(f'<a href="https://github.com/{USER}/{REPO}/commits/main"><img src="https://img.shields.io/github/last-commit/{USER}/{REPO}?style=flat-square&color={PRIMARY}&labelColor=000000" alt="Last commit to this repository"></a>')
    w("</p>\n")
    w("<br>\n")

    # ------------------------------------------------------------ intro
    w("## `> what_is_this`\n")
    w("```text")
    w("you@github:~$ cat gods-eye-index.txt\n")
    w("  NAME:       God's Eye // Index")
    w("  LISTS:      every \"God's Eye\" style live world-map intel dashboard that is active and massive")
    w(f"  TRACKED:    {len(core)} open-source projects and {len(products)} closed-source product, each with a real picture")
    w(f"  COMBINED:   {total_stars:,} stars across the open ones")
    w(f"  FEEDS:      {len(feeds)} shared upstream data sources, {keyless_feeds} of them keyless")
    w("  SOURCE:     data/projects.db is the truth; this README is generated from it")
    w(f"  STATUS:     [ ACTIVE ] stars refreshed {refreshed}, text checked {checked}")
    w("```\n")
    w("In August 2026 \"spy satellite simulator in your browser\" repos took over GitHub Trending. "
      "This index tracks the ones that matter: what each one looks like, what it actually does, "
      "what it is built on, its live stars, and which upstream feeds they share. Small clones, "
      "forks and rebrands are left out on purpose.\n")
    w("`Web` [`Python`](https://www.python.org/) `OSINT` `Reference` - Index of every God's Eye / World Monitor style "
      "live world-map intel dashboard on GitHub, with live stars and the feeds they share\n")
    w("<br>\n")

    # ------------------------------------------------------------ screens
    w("## `> screens`\n")
    w(f"All {count(total)}, as a visitor who is not signed in saw them on {' and '.join(taken)}. Each page was opened in a fresh "
      "browser with no account and no location permission, and nothing was typed into it. "
      "Click a picture to open the page it shows.\n")
    for i, (r, kind) in enumerate(everything, 1):
        s = shots[r["key"]]
        name = f"[{r['name']}](https://github.com/{r['slug']})" if kind == "open" else r["name"]
        w(f"**{i:02d} · {name}** · [{host(s['url'])}]({s['url']}) · {s['shows']}\n")
        w(img(f"screen-{r['key']}.webp", ALT[r["key"]], s["url"]) + "\n")
        more = f"{r['key']}-features"
        if more in shots:
            w(f"{shots[more]['shows'][0].upper()}{shots[more]['shows'][1:]}:\n")
            w(img(f"screen-{more}.webp", ALT[more], shots[more]["url"]) + "\n")
    w(f"The pictures show other people's products and belong to their makers. They are here so the {count(total)} can be told apart at a glance.\n")
    w("<br>\n")

    # ------------------------------------------------------------ tiles
    w("## `> the_index`\n")
    for r, _ in everything:
        w(img(f"tile-{r['key']}.webp", f"{r['name']}: {r['tile']}"))
    w(img("tile-feeds.webp", f"Same feeds, different chrome: {len(feeds)} shared upstream sources, {keyless_feeds} of them keyless") + "\n")
    w("<br>\n")

    # ------------------------------------------------------------ stats
    w("## `> stats --live`\n")
    w('<div align="center">\n')
    w("| # | PROJECT | STARS | FORKS | ISSUES | LICENSE | LANG | PUSHED | STATUS |")
    w("|:-:|:--------|------:|------:|-------:|:-------:|:----:|:------:|:------:|")
    for i, r in enumerate(core, 1):
        w(f"| {i} | [{r['name']}](https://github.com/{r['slug']}) | `{fmt(r['stars'])}` | `{fmt(r['forks'])}` | "
          f"`{fmt(r['open_issues'])}` | {cell(r['license'])} | {cell(r['language'])} | {cell(r['pushed_at'])} | "
          f"`{status(r['pushed_at'], r['archived'])}` |")
    w("\n</div>\n")
    w(f"`active` = pushed in the last 30 days, `quiet` = 120, `stale` = older. {active} of {len(core)} are active as of {refreshed[:10]}. "
      "Numbers come from `gh api` when `scripts/refresh.py` runs; they are not live badges.\n")
    w("<br>\n")

    # ------------------------------------------------------------ core
    w("## `> ls --core`\n")
    w(f"{CORE_BLURB}\n")
    w(f"The descriptions were compared with each project's own README, docs and site on {checked}. "
      "The weak spots are from the issue trackers as read in September 2026.\n")
    for r in core:
        st = status(r["pushed_at"], r["archived"])
        home = f" · [{host(r['homepage'])}]({r['homepage']})" if r["homepage"] else ""
        w(f"### [{r['name']}](https://github.com/{r['slug']})\n")
        w(f"`{fmt(r['stars'])} stars` · `{cell(r['license'])}` · `{cell(r['language'])}` · `pushed {cell(r['pushed_at'])}` · `{st}`{home}\n")
        w(f"**{r['summary']}**\n")
        if "film_pictures" in shots[r["key"]]:
            w(img(f"live-{r['key']}.webp", f"A recording: {FILM[r['key']]}") + "\n")
            w(f"<sub>A real recording of {host(shots[r['key']]['url'])}, {shots[r['key']]['film_pictures'] / 10:.0f} seconds. {FILM[r['key']]}.</sub>\n")
        w(f"{r['overview']}\n")
        w("| | |")
        w("|:--|:--|")
        w(f"| **Engine** | {cell(r['engine'])} |")
        w(f"| **Basemap** | {cell(r['basemap'])} |")
        w(f"| **Backend** | {cell(r['backend'])} |")
        w(f"| **Stores history** | {cell(r['stores_history'])} |")
        w(f"| **Keyless start** | {cell(r['keyless_start'])} |")
        w(f"| **Layers** | {cell(r['layers'])} |")
        w(f"| **Keys** | {cell(r['keys'])} |")
        w(f"| **Weak spots** | {cell(r['weak'])} |")
        w("")
    w("<br>\n")

    # ------------------------------------------------------------ closed source
    if products:
        w("## `> ls --closed-source`\n")
        w("Hosted competitors with no public repo. Listed so the picture is complete, not because you can clone them.\n")
        for p in products:
            w(f"### [{p['name']}]({p['url']})\n")
            bits = [f"`{p['status']}`", f"`{cell(p['stack'])}`"]
            if p["pricing"]:
                bits.append(f"`{cell(p['pricing'])}`")
            w(" · ".join(bits) + f" · [{p['slug']}]({p['url']})\n")
            w(f"**{p['summary']}**\n")
            if "film_pictures" in shots[p["key"]]:
                w(img(f"live-{p['key']}.webp", f"A recording: {FILM[p['key']]}") + "\n")
                w(f"<sub>A real recording of {host(shots[p['key']]['url'])}, {shots[p['key']]['film_pictures'] / 10:.0f} seconds. {FILM[p['key']]}.</sub>\n")
            w(f"{p['overview']}\n")
        w("<br>\n")

    # ------------------------------------------------------------ diff
    w("## `> diff --core`\n")
    w("| | " + " | ".join(f"**{r['name']}**" for r in core) + " |")
    w("|:--|" + "|".join(":--" for _ in core) + "|")
    for label, col in (("Engine", "engine"), ("Basemap", "basemap"), ("Backend", "backend"),
                       ("Stores history", "stores_history"), ("Keyless start", "keyless_start"),
                       ("License", "license")):
        w(f"| {label} | " + " | ".join(cell(r[col]) for r in core) + " |")
    w("| Stars | " + " | ".join(f"`{fmt(r['stars'])}`" for r in core) + " |")
    w("| Signature | " + " | ".join(cell(r["signature"]) for r in core) + " |")
    w("")
    w(f"{meta['gaps']}\n")
    w("<br>\n")

    # ------------------------------------------------------------ feeds
    w("## `> cat feeds.txt`\n")
    w("The upstream sources the whole category is built on. Same feeds, different chrome.\n")
    w("| FEED | DOMAIN | KEY | USED BY |")
    w("|:-----|:-------|:----|:--------|")
    for f in feeds:
        w(f"| [{f['name']}]({f['url']}) | {cell(f['domain'])} | {cell(f['key_required'])} | {cell(f['used_by'])} |")
    w("")
    w(f"{meta.get('feed_abbr', '')}\n")
    w("<br>\n")

    # ------------------------------------------------------------ architecture
    w("## `> architecture`\n")
    w("```mermaid")
    w("%%{init: {'theme': 'dark', 'themeVariables': {'primaryColor': '#0b1710', 'primaryBorderColor': '#22C55E', 'primaryTextColor': '#eefaf2', 'lineColor': '#22C55E'}}}%%")
    w("flowchart LR")
    w("  seed[\"scripts/seed.py<br>the curated text\"] --> db[(\"data/projects.db\")]")
    w("  gh[\"gh api<br>stars, forks, licence, last push\"] --> refresh[\"scripts/refresh.py\"] --> db")
    w("  pages[\"the four live pages\"] --> shots[\"tools/readme/capture_screens.py\"] --> media[\"docs/media<br>screens and films\"]")
    w("  media --> hero[\"render_hero.py<br>the moving picture\"]")
    w("  media --> tiles[\"capture_tiles.py<br>tiles and foot strip\"]")
    w("  db --> tiles")
    w("  db --> build[\"scripts/build_readme.py\"]")
    w("  shots -- \"screens.json\" --> build")
    w("  build --> readme[\"README.md\"]")
    w("```\n")
    w("One SQLite file holds everything the page says. `seed.py` writes the words, `refresh.py` adds the numbers GitHub knows, "
      "and `build_readme.py` turns the file into this page. The pictures are made by four scripts in `tools/readme`: one "
      "photographs and films the live pages, one renders the moving picture at the top, one photographs the tiles, and "
      "`screens.json` records when each picture was taken and what it shows.\n")
    w("<br>\n")

    # ------------------------------------------------------------ refresh
    w("## `> refresh`\n")
    w("```bash")
    w("python scripts/seed.py           # rebuild tables from the curated lists in seed.py")
    w("python scripts/refresh.py        # live stars / forks / license / pushed_at via gh api")
    w("python scripts/build_readme.py   # regenerate this README from data/projects.db")
    w("```\n")
    w("New pictures, when a dashboard has changed its face:\n")
    w("```bash")
    w("cd tools/readme")
    w("python capture_screens.py                  # a still and a film of every dashboard -> docs/media, screens.json")
    w("python render_hero.py --stills 0 0.5       # look at two moments of the moving picture first")
    w("python render_hero.py --frames 120 --fresh # the whole loop -> docs/media/hero.webp")
    w("python capture_tiles.py                    # the tiles and the foot strip")
    w("```\n")
    w("Add a project: append a dict to `PROJECTS` in `scripts/seed.py` and a function for its page to `tools/readme/capture_screens.py`, "
      "run the commands above, commit. Never hand-edit the `.db` or this README.\n")
    w("<br>\n")

    # ------------------------------------------------------------ tech stack
    w("## `> tech_stack --full`\n")
    w("| Layer | What | Version checked |")
    w("|:--|:--|:--|")
    w("| Language | Python | 3.13.17 |")
    w("| Data | SQLite through Python's own `sqlite3`: `data/projects.db` (projects, feeds, products, meta) | SQLite 3.50.4 |")
    w("| Live numbers | GitHub CLI, `gh api repos/<owner>/<repo>` | gh 2.103.3 |")
    w("| Pictures of the pages | Playwright driving headless Chromium, its own video for the films | Playwright 1.60.0, Chromium 148 |")
    w("| Film cutting | ffmpeg cuts the seconds that matter, Pillow packs them as animated WebP | ffmpeg 9.0.2, Pillow 13.0.0 |")
    w("| README media | `tools/readme`: `hero.html` + `hero.js` (the 3D scene), `render_hero.py`, `tiles.html`, `capture_tiles.py`, `capture_screens.py`, `bake_land.py` | three.js r180, NumPy 2.4.4, Shapely 2.1.2 |")
    w("| Type in the pictures | Cinzel Decorative and DM Mono, in `tools/readme/vendor/fonts` | SIL Open Font License |")
    w("")
    w("**Important files**\n")
    w("| File | What it is |")
    w("|:--|:--|")
    w("| `scripts/seed.py` | The editing surface: every sentence on this page about a project, a feed or a product |")
    w("| `scripts/refresh.py` | Asks GitHub for stars, forks, open issues, licence, language and last push |")
    w("| `scripts/build_readme.py` | Writes this README; stops if a picture it names is missing |")
    w("| `data/projects.db` | What the two scripts above write and the third reads |")
    w("| `tools/readme/capture_screens.py` | Opens each dashboard as a stranger would, photographs it and films it in use |")
    w("| `tools/readme/screens.json` | When each picture was taken, of which address, and what it shows |")
    w("| `tools/readme/hero.js` | The scene of the moving picture: the eye, the Earth, the hat and the four screens |")
    w("| `tools/readme/land.json` | The dots of the continents, baked by `bake_land.py` from Natural Earth |")
    w("")
    w("**How it is built and delivered.** There is nothing to install and nothing to run: the product is this page. "
      "The scripts need Python 3.13 with Playwright (and its Chromium), Pillow, NumPy and Shapely, the GitHub CLI signed in, and ffmpeg on the path.\n")
    w("<br>\n")

    # ------------------------------------------------------------ tree
    w("## `> tree`\n")
    w("```")
    w("Gods-Eye-Index/")
    w("├── README.md                  generated, do not edit")
    w("├── data/projects.db           source of truth (projects, feeds, products, meta)")
    w("├── docs/media/                hero, screens, films, tiles, foot strip")
    w("├── scripts/")
    w("│   ├── seed.py                curated lists -> db")
    w("│   ├── refresh.py             gh api -> live stats")
    w("│   └── build_readme.py        db + screens.json -> README.md")
    w("└── tools/readme/")
    w("    ├── capture_screens.py     the live pages -> stills and films")
    w("    ├── render_hero.py         hero.html + hero.js -> hero.webp")
    w("    ├── capture_tiles.py       tiles.html + db -> tiles, foot strip")
    w("    ├── bake_land.py           Natural Earth -> land.json")
    w("    └── vendor/                three.js and the two typefaces")
    w("```\n")
    w("<br>\n")

    # ------------------------------------------------------------ good to know
    w("## `> good_to_know`\n")
    w("- **Whose pictures.** `screen-*.webp` and `live-*.webp` show other people's products and belong to their makers. "
      "The moving picture at the top, the tiles and the foot strip are ours. See [docs/media/LICENSE.txt](docs/media/LICENSE.txt).")
    w("- **What is not pictured.** God's Eye View's hosted globe (app.godseyeview.ai) asks for an account, so its pictures are of its public page and of the clips its makers show there. Nobody signed in anywhere.")
    w("- **The Earth in the moving picture is decoration.** Its lit cities and lines are not data from any of the four dashboards. The continents are dots from [Natural Earth](https://www.naturalearthdata.com/), which is in the public domain.")
    w("- **Third-party parts.** [three.js](https://threejs.org/) (MIT) draws the scene. Cinzel Decorative and DM Mono are under the SIL Open Font License. Their licence texts are in `tools/readme/vendor`.")
    w("- **Wrong or out of date?** The projects move fast. Open an issue with a link to the project's own page and the line gets fixed in `seed.py`.\n")
    w("<br>\n")

    # ------------------------------------------------------------ footer
    w(f'<p align="center"><b>Maintained by</b> <a href="https://github.com/{USER}">@{USER}</a> · stats via <code>gh api</code>, refreshed {refreshed}</p>\n')
    w(img("foot.webp", f"God's Eye // Index · Ringmast4r · {total} dashboards · {len(feeds)} shared feeds · tracked, not starred"))

    OUT.write_text("\n".join(o) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({total} tracked, {total_stars:,} stars, {len(o)} blocks)")


if __name__ == "__main__":
    main()
