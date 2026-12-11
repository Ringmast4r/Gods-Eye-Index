#!/usr/bin/env python3
"""Seed data/projects.db from the curated lists below.

This file is the editing surface. Add or fix a project here, then run:

    python scripts/seed.py        # rebuild the tables from this file
    python scripts/refresh.py     # pull live stars / forks / pushed_at from GitHub
    python scripts/build_readme.py

Never hand-edit the .db; it is regenerated from this script. Live stats
(stars, forks, pushed_at, license, ...) are filled by refresh.py and kept
across re-seeds.

Only projects that are ACTIVE (pushing commits) and MASSIVE (thousands of
stars) belong here. Forks, rebrands, dead clones and same-name projects were
dropped on purpose; do not add them back.

`key` names a project's pictures: docs/media/screen-<key>.webp, live-<key>.webp
and tile-<key>.webp, made by the scripts in tools/readme. `tile` and `chip` are
the sentence and the engine shown on that tile.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "projects.db"

# When the descriptions below were last compared with each project's own README, docs and site.
# The `weak` lists come from the projects' issue trackers as read in September 2026 and were not
# re-read then, apart from the lines dropped because the project has since fixed them.
CHECKED = "2026-12-11"

PROJECTS = [
    dict(
        slug="koala73/worldmonitor",
        key="world-monitor",
        name="World Monitor",
        tier="core",
        summary="The reference project: about 980 news and OSINT feeds, 62 map layer types, AI "
        "briefs, a globe and a flat map from one layer catalog, a Tauri desktop app, an MCP "
        "server, a REST API and SDKs.",
        overview=(
            "Started January 2026 as one developer's personal dashboard and became the "
            "biggest project in the category. Vanilla TypeScript + Vite; globe.gl/Three.js "
            "for the 3D globe and deck.gl/MapLibre for the flat map, sharing one layer "
            "catalog. Its site counts 976 news and OSINT feeds from 1,367 attributed "
            "providers and 62 map layer types, and it turns them into AI briefs (Ollama "
            "locally or OpenRouter; Transformers.js in the browser for classification). Adds "
            "a Country Instability Index for 31 Tier-1 countries, a 7-signal macro market "
            "radar, cross-stream correlation (military + market + disaster signals "
            "converging), six site variants (world, tech, finance, commodity, happy, energy) "
            "from one codebase, a Tauri 2 desktop app, and a programmatic surface: MCP "
            "server, REST API, npm CLI and terminal dashboard, SDKs for Python, Ruby, Go, "
            "JavaScript and Rust. Flights come from Wingbits, military flights from adsb.lol. "
            "The hosted site runs on Vercel Edge with Upstash Redis and a 3-tier cache; the "
            "whole stack can also be self-hosted with Docker (dashboard, Redis, AIS relay). "
            "The dashboard is free with every layer except Resilience. Pro, from $39.99 a "
            "month, adds the Resilience layer, a searchable intel memory and more MCP calls; "
            "REST API keys are a separate plan from $99.99 a month."
        ),
        engine="globe.gl + Three.js (3D), deck.gl + MapLibre GL (flat)",
        basemap="vector tiles",
        backend="Vercel Edge Functions, Railway relay, Upstash Redis; or self-hosted with Docker",
        stores_history="partly: 7-day dashboard snapshots with playback and a 180-day event history, on its own service",
        keyless_start="yes, runs with no env vars",
        layers=(
            "news (about 980 feeds), conflicts, military + civil aviation, maritime AIS, "
            "undersea cables, infrastructure, markets / crypto / commodities, climate "
            "hazards, cyber signals, CII risk scores"
        ),
        keys=(
            "none required; ACLED (self-hosted only), OpenRouter and other feature keys optional; a "
            "free account gets 5 cached-data MCP calls a day, more needs a paid plan"
        ),
        weak=(
            "keys reset on exit (desktop); Node sidecar missing on some machines breaks "
            "panels; Linux black screen; layout shift on load; browser T5 summaries "
            "unreliable; ACLED token rejections; Pro paywall creep"
        ),
        signature="AI briefs + Country Instability Index + SDKs in five languages",
        tile="The reference project. A news and risk dashboard over a globe and a flat map: about "
        "980 feeds turned into AI briefs, a risk score for 31 countries, and an API for it all.",
        chip="globe.gl + deck.gl",
        homepage="https://www.worldmonitor.app",
    ),
    dict(
        slug="bilawalsidhu/gods-eye-view",
        key="gods-eye-view",
        name="God's Eye View",
        tier="core",
        summary="The cinematic one: CesiumJS + Google Photorealistic 3D Tiles, cockpit "
        "ride-alongs, FLIR/NVG sensor modes, a world timeline, voice and an MCP server. "
        "Keyless start on Esri imagery.",
        overview=(
            "Bilawal Sidhu's \"spy satellite simulator in your browser, except the data is "
            "real.\" A Vue 3 + Pinia interface on CesiumJS, built with Vite: Google "
            "Photorealistic 3D Tiles with a free Cesium ion token or a Google key, Esri "
            "World Imagery + Re:Earth terrain with neither. Hit #1 on GitHub Trending after "
            "the MIT release. Live layers include flights (OpenSky + adsb.lol), military "
            "flights (adsb.lol), GNSS integrity, vessels (AISStream key), satellites "
            "(CelesTrak + SGP4), earthquakes (USGS), news and conflicts (GDELT), air "
            "quality, traffic simulated along real OSM roads (TomTom optional), public CCTV "
            "from about two dozen city and state systems (up to 7,350 locations), mapped "
            "ALPR cameras, street-level photos, internet radio, transit, rail, bikeshare "
            "(GBFS), active fires and fire perimeters, launches (Launch Library 2), "
            "restricted airspace, wildlife sightings, wind, observed weather and cyclones. "
            "Bundled static data: 4,352 datacenters, 706 dams and 712 TeleGeography "
            "submarine cables (CC BY-NC-SA, carved out of the MIT license). Signature "
            "features: ride inside any tracked flight with the terrain held under you, a "
            "Nearby roster with a 25 to 1,000 km radius, CRT / night-vision / FLIR sensor "
            "styles, voice and typed chat through OpenAI or Gemini, and an MCP server so "
            "Claude, Codex or ChatGPT desktop can open the live globe. A world timeline "
            "drags rain radar, satellite clouds and lightning back in time; flights and "
            "ships follow it only when their source keeps history. The README still says "
            "it plainly: \"the present is the cheap part.\" Private keys route through a "
            "server-side proxy with SSRF protection. Installs with one click through "
            "Pinokio, with Docker, or with Node 24.14+ / 26. The official hosted version, "
            "app.godseyeview.ai, is in early access and asks for an account."
        ),
        engine="CesiumJS",
        basemap="Google Photorealistic 3D Tiles (free Cesium ion token or metered Google key) or Esri World Imagery (keyless)",
        backend="Vite dev server + Node proxy for keyed providers; Pinokio, Docker or Node install",
        stores_history="partly: a world timeline replays rain radar, clouds and lightning; flights and ships only when their source keeps history; no archive of its own",
        keyless_start="yes (Esri imagery; flights, mil, sats, quakes, cams, radio, launches all keyless)",
        layers=(
            "flights, military flights, GNSS integrity, vessels, satellites, earthquakes, news "
            "and conflicts, air quality, traffic, CCTV, ALPR camera locations, street-level "
            "photos, radio, transit, rail, bikeshare, fires and fire perimeters, launches, "
            "restricted airspace, wildlife, wind, radar / clouds / lightning, cyclones, "
            "datacenters, dams, submarine cables"
        ),
        keys=(
            "none to start; optional Cesium ion, Google Maps, OpenAI or Gemini, AISStream, FIRMS, "
            "TomTom, Mapillary, World News API, Liveuamap, OpenSky, LL2 token"
        ),
        weak=(
            "Google 3D unavailable in some regions (EEA); key setup confusion; npm install "
            "failures from the Node 24 floor; \"AI slop\" complaints about the volume of "
            "generated docs and QA scripts; the hosted globe is invite-only"
        ),
        signature="cockpit view + 3D tiles + world timeline + voice",
        tile="The cinematic one. Photorealistic 3D terrain with live flights, ships, satellites and "
        "cameras on it. Ride in a cockpit, switch to night vision, drag the weather back in time.",
        chip="CesiumJS",
        homepage="https://godseyeview.ai/",
    ),
    dict(
        slug="simplifaisoul/osiris",
        key="osiris",
        name="OSIRIS",
        tier="core",
        summary="Next.js 16 + MapLibre \"Palantir alternative\": a 3D globe and a 2D map of live "
        "layers, plus a RECON toolkit (port scan, WHOIS, CVE, crypto wallet + OFAC checks) "
        "and Telegram geoparsing.",
        overview=(
            "Open Source Intelligence & Reconnaissance Integrated System, at V5.0 since "
            "September 2026. Next.js 16 + TypeScript with MapLibre GL rendering every entity "
            "through WebGL, now on a 3D globe with a 2D map switch; three.js draws the "
            "aircraft and satellite models. Its README counts 16 toggleable layers and the "
            "layer panel in the code lists 36. Among them: OpenSky aviation split into "
            "commercial / private / military, 17,000+ CCTV cameras (TfL, WSDOT, Caltrans, "
            "ODOT, MDOT, Hong Kong, Taiwan, NZTA, Rijkswaterstaat, TxDOT), USGS quakes, "
            "FIRMS fires, NASA EONET severe events, NOAA SWPC space weather, satellites, NVD "
            "CVEs, 23 live 24/7 news streams pinned to the map, 39 ports and 10 chokepoints "
            "as static maritime intel, 15 hand-kept conflict and tension zones, and a "
            "Telegram layer that reads public t.me/s/ previews and geoparses posts in "
            "English, Cyrillic and Arabic. The RECON toolkit is the differentiator: TCP port "
            "scanner, DNS, WHOIS, SSL inspector, IP intel, CVE lookup, OFAC sanctions "
            "search, BTC/ETH wallet tracing with OFAC SDN cross-checks via OpenSanctions, "
            "and a username search across 462 platforms. RECON needs a scanner backend of "
            "your own and answers 503 without one. Also OI, a bring-your-own-key prediction "
            "engine, an MCP server at /api/mcp and a Docker image. Polling runs at 15-30 "
            "minute intervals, which cut Vercel edge requests by 75%. The repo description "
            "ends in a pump.fun token address and the site carries a $OSIRIS chart, so "
            "there is a memecoin attached."
        ),
        engine="MapLibre GL (WebGL) with a 3D globe / 2D map switch; three.js for 3D models",
        basemap="vector tiles or satellite imagery (MAP / SAT switch)",
        backend="Next.js API routes as proxies, in-memory caches; Docker image",
        stores_history="no (no database)",
        keyless_start="yes for the map layers, per its Docker guide; RECON answers 503 without a scanner backend",
        layers=(
            "aviation, CCTV, earthquakes, fires, news streams, weather events, space "
            "weather + satellites, CVEs, conflict zones (hand-kept), ports + chokepoints "
            "(static), crypto/sanctions, Telegram posts, transit, malware, internet outages"
        ),
        keys="none for the map layers; RECON needs your own scanner backend; OpenSky and aisstream keys optional",
        weak=(
            "conflict zones and maritime are hand-kept lists, not feeds; memecoin "
            "attached to the project; edge-request costs drove slow polling; its README "
            "and its Docker guide disagree on which keys are needed"
        ),
        signature="RECON toolkit + Telegram + OFAC checks",
        tile="The investigator's one. A globe of live layers with a RECON toolkit beside it: port "
        "scan, WHOIS, CVE lookup, wallet tracing with sanctions checks, Telegram posts on the map.",
        chip="MapLibre GL",
        homepage="https://osirisai.live",
    ),
]

# The feeds the three are built on. key: none | free | metered | partner | bundled
FEEDS = [
    ("OpenSky Network", "flights", "none (anon, rate-limited; non-commercial license)", "https://opensky-network.org/api/states/all", "WM, GEV, OSR"),
    ("adsb.lol", "flights + military", "none (ODbL)", "https://api.adsb.lol/v2/mil", "WM, GEV"),
    ("Wingbits", "flights", "partner", "https://wingbits.com", "WM"),
    ("AISStream.io", "vessels (AIS)", "free key", "https://aisstream.io", "WM, GEV, OSR (optional)"),
    ("CelesTrak", "satellites (TLE)", "none", "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=json", "GEV, OSR"),
    ("N2YO", "satellites", "free key", "https://www.n2yo.com/api/", "OSR (named in its README; its code reads CelesTrak)"),
    ("USGS", "earthquakes", "none", "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson", "WM, GEV, OSR"),
    ("NASA FIRMS", "active fires", "free MAP_KEY, or its keyless open-data CSV", "https://firms.modaps.eosdis.nasa.gov/api/", "WM, GEV, OSR"),
    ("NASA EONET", "natural events", "none", "https://eonet.gsfc.nasa.gov/api/v3/events?status=open", "WM, OSR"),
    ("GDACS", "disaster alerts", "none", "https://www.gdacs.org/gdacsapi/api/events/geteventlist/MAP", "WM, OSR"),
    ("NOAA SWPC", "space weather", "none", "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json", "OSR"),
    ("Launch Library 2", "launches", "none (15/hr anon) or token", "https://ll.thespacedevs.com/2.3.0/launches/upcoming/", "GEV"),
    ("GDELT", "geo-tagged news", "none", "https://api.gdeltproject.org/api/v2/geo/geo", "WM, GEV, OSR"),
    ("Open-Meteo", "weather, air quality", "none", "https://open-meteo.com", "WM, GEV"),
    ("Radio Browser", "internet radio", "none", "https://api.radio-browser.info", "GEV"),
    ("GBFS", "bikeshare", "none", "https://gbfs.org", "GEV"),
    ("TomTom Traffic", "traffic flow", "free key (200k tiles/mo)", "https://developer.tomtom.com", "GEV"),
    ("OpenStreetMap Overpass", "roads, military sites", "none (ODbL)", "https://overpass-api.de", "GEV (off unless you configure it)"),
    ("Google Photorealistic 3D Tiles", "3D basemap", "metered key", "https://developers.google.com/maps/documentation/tile", "GEV"),
    ("Cesium ion", "terrain / 3D", "free token", "https://ion.cesium.com", "GEV"),
    ("Esri World Imagery", "satellite basemap", "none", "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer", "GEV"),
    ("TeleGeography", "submarine cables", "bundled (CC BY-NC-SA)", "https://www.submarinecablemap.com", "GEV, WM"),
    ("OpenSanctions", "sanctions (OFAC SDN)", "none (CC-BY)", "https://www.opensanctions.org", "OSR"),
    ("NVD", "CVEs", "none (rate-limited)", "https://nvd.nist.gov/developers", "OSR"),
    ("ACLED", "conflict events", "registration key", "https://acleddata.com", "WM (self-hosted only)"),
    ("City CCTV (Austin, Caltrans, TfL, WSDOT...)", "public cameras", "none", "https://api.tfl.gov.uk", "GEV, OSR"),
]
FEED_ABBR = "WM = World Monitor, GEV = God's Eye View, OSR = OSIRIS"

# What the three still leave open, under the side-by-side table.
GAPS = (
    "**What is still thin:** history you own. World Monitor keeps 7-day snapshots and a 180-day "
    "event history, on its own service. God's Eye View's timeline drags weather back in time, "
    "but flights and ships only when their source keeps history. OSIRIS keeps nothing. The "
    "September edition of this index said none of the three could be self-hosted without a "
    "cloud edge or a chain of keys; all three now document a self-hosted start without API "
    "keys, and all three have an MCP server."
)

# Hosted products in the same space with NO public repo. Tracked because they
# are direct competitors, not because you can clone them.
PRODUCTS = [
    dict(
        slug="war-watch.com",
        key="warwatch",
        name="WarWatch",
        url="https://www.war-watch.com/",
        summary="Closed-source Next.js SaaS: 3D conflict globe scored from 45 news/OSINT "
        "sources, vessel + aircraft tracking, strait transit monitors, AI daily reports. "
        "Login, free tier and paid pricing; no GitHub.",
        overview=(
            "\"Live global conflict map.\" Tracks armed conflict from 45 news and OSINT "
            "feeds (wire services, regional press, Telegram channels and geolocated "
            "incident feeds) and scores every country on how much conflict reporting it is "
            "generating (their own caveat: severity measures reporting volume per country, "
            "not casualties or territory). Click a country for its dossier, a marker for an "
            "alert, a strait for its transit monitor. Also: OSINT news feed, live streams, "
            "a market tape, top-conflicts ranking with live report counts, live vessel and "
            "aircraft tracking, military site monitoring, a predictions page, AI-generated "
            "War Daily Reports. Three tiers: Free (map, intel feed, country scores, a basic "
            "dossier on every country), Premium at EUR 4.99 a month or EUR 29.99 a year "
            "(CRITICAL alerts, live ADS-B + naval + 100+ military sites, 1,419 supply-chain "
            "assets, 18 strait monitors, 70 commodities, detailed country dossiers, daily "
            "reports by email) and an API tier at EUR 29.99 a month with 10,000 requests a "
            "month. Built on Next.js (App Router build chunks visible in the page source). "
            "Has LOGIN, JOIN FREE and PRICING, and no source link anywhere on the site. Not "
            "to be confused with warwatchlive.com (a different one-page conflict site), "
            "warmonit.com (a rebranded World Monitor deployment) or "
            "nitinchhabria89/WarWatch.World (an unrelated 3-star MIT repo)."
        ),
        stack="Next.js, 3D globe, market tape",
        pricing="Free / Premium EUR 4.99 a month or EUR 29.99 a year / API EUR 29.99 a month (10k requests)",
        signature="conflict scores per country + strait monitors + daily reports",
        tile="The closed one. A conflict globe that scores every country by how much war reporting "
        "it is generating, with strait monitors, a market tape and daily reports. No repository.",
        chip="Next.js",
        status="live",
    ),
]

SCHEMA = """
CREATE TABLE projects (
  slug TEXT PRIMARY KEY,
  key TEXT NOT NULL,
  name TEXT NOT NULL,
  tier TEXT NOT NULL CHECK (tier IN ('core')),
  summary TEXT NOT NULL,
  overview TEXT NOT NULL,
  engine TEXT, basemap TEXT, backend TEXT, stores_history TEXT, keyless_start TEXT,
  layers TEXT, keys TEXT, weak TEXT, signature TEXT, tile TEXT, chip TEXT, homepage TEXT,
  -- live fields, filled by refresh.py
  stars INTEGER, forks INTEGER, open_issues INTEGER, license TEXT, language TEXT,
  created_at TEXT, pushed_at TEXT, archived INTEGER, description TEXT,
  refreshed_at TEXT
);
CREATE TABLE feeds (
  name TEXT PRIMARY KEY,
  domain TEXT NOT NULL,
  key_required TEXT NOT NULL,
  url TEXT NOT NULL,
  used_by TEXT NOT NULL
);
CREATE TABLE products (
  slug TEXT PRIMARY KEY,
  key TEXT NOT NULL,
  name TEXT NOT NULL,
  url TEXT NOT NULL,
  summary TEXT NOT NULL,
  overview TEXT NOT NULL,
  stack TEXT, pricing TEXT, signature TEXT, tile TEXT, chip TEXT, status TEXT
);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
"""

LIVE_COLS = ("stars", "forks", "open_issues", "license", "language", "created_at",
             "pushed_at", "archived", "description", "refreshed_at")


def main() -> None:
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)

    # keep live stats across re-seeds; the three curated tables are rebuilt from scratch,
    # so a column added above needs no migration
    had = con.execute("SELECT 1 FROM sqlite_master WHERE name='projects'").fetchone()
    live = {r[0]: r[1:] for r in con.execute(
        f"SELECT slug, {', '.join(LIVE_COLS)} FROM projects")} if had else {}
    con.executescript("DROP TABLE IF EXISTS projects; DROP TABLE IF EXISTS feeds; DROP TABLE IF EXISTS products;")
    con.executescript(SCHEMA)

    for p in PROJECTS:
        cols = list(p.keys())
        con.execute(
            f"INSERT INTO projects ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
            [p[c] for c in cols])
        if p["slug"] in live:
            con.execute(
                f"UPDATE projects SET {', '.join(c + '=?' for c in LIVE_COLS)} WHERE slug=?",
                [*live[p["slug"]], p["slug"]])

    con.executemany("INSERT INTO feeds VALUES (?,?,?,?,?)", FEEDS)
    con.execute("INSERT OR REPLACE INTO meta VALUES ('feed_abbr', ?)", (FEED_ABBR,))
    con.execute("INSERT OR REPLACE INTO meta VALUES ('gaps', ?)", (GAPS,))
    con.execute("INSERT OR REPLACE INTO meta VALUES ('checked', ?)", (CHECKED,))

    for p in PRODUCTS:
        cols = list(p.keys())
        con.execute(
            f"INSERT INTO products ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
            [p[c] for c in cols])
    con.commit()
    con.execute("VACUUM")

    n = con.execute("SELECT count(*) FROM projects").fetchone()[0]
    f = con.execute("SELECT count(*) FROM feeds").fetchone()[0]
    pr = con.execute("SELECT count(*) FROM products").fetchone()[0]
    print(f"seeded {n} projects, {f} feeds, {pr} closed-source products -> {DB}")


if __name__ == "__main__":
    main()
