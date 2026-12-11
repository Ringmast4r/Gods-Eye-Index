"""Makes land.json: the dots that draw the continents on the globe of the README's moving picture.

  py -3.13 -B bake_land.py ne_110m_land.geojson

The outline is Natural Earth's 1:110m land (public domain, naturalearthdata.com). Download it once:
  https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson
It is not kept in this repository; only the dots are.

Points are spread evenly over a sphere (a Fibonacci lattice) and the ones that fall on land are kept.
land.json is one flat list: latitude, longitude, latitude, longitude ... in tenths of a degree.
"""
import json
import math
import sys
from pathlib import Path

from shapely.geometry import Point, shape
from shapely.ops import unary_union
from shapely.prepared import prep

HERE = Path(__file__).resolve().parent
POINTS = 11000                                             # on the whole sphere; about three in ten fall on land


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    features = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["features"]
    land = prep(unary_union([shape(f["geometry"]).buffer(0) for f in features]))
    golden, out = math.pi * (3 - math.sqrt(5)), []
    for i in range(POINTS):
        z = 1 - 2 * (i + 0.5) / POINTS
        lat = math.degrees(math.asin(z))
        lon = (math.degrees(i * golden) + 180) % 360 - 180
        if lat > -60 and land.contains(Point(lon, lat)):   # Antarctica is left out: it would be a white cap under the hat
            out += [round(lat * 10), round(lon * 10)]
    (HERE / "land.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(f"land.json: {len(out) // 2} dots of {POINTS}")


if __name__ == "__main__":
    main()
