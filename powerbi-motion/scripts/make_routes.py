"""Geo Studio: join a places file and a routes file into the table that Motion Routes expects.

Usage: python3 make_routes.py places.csv routes.csv new-output.csv
places.csv: Place,Lat,Lon    routes.csv: From,To,Value
"""
import csv
import math
import sys


def distance(a, b):
    (p, l), (q, m) = [[math.radians(v) for v in c] for c in (a, b)]
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin((m - l) / 2) ** 2
    return 2 * 6371 * math.asin(min(1, math.sqrt(h)))


def build(places, routes):
    at = {}
    for r in places:
        lat, lon = float(r["Lat"]), float(r["Lon"])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError(f"{r['Place']}: latitude or longitude out of range. Are the columns swapped?")
        if r["Place"] in at:
            raise ValueError(f"Duplicate place: {r['Place']}")
        at[r["Place"]] = (lat, lon)
    missing = sorted({r[k] for r in routes for k in ("From", "To")} - set(at))
    if missing:
        raise ValueError(f"No coordinates for {', '.join(missing[:8])}")
    for r in routes:
        a, b = at[r["From"]], at[r["To"]]
        yield [r["From"], r["To"], *a, *b, float(r["Value"]), round(distance(a, b))]


def main(places, routes, target):
    def load(path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    rows = list(build(load(places), load(routes)))
    with open(target, "x", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["From", "To", "FromLat", "FromLon", "ToLat", "ToLon", "Value", "Great circle km"], *rows])
    print(f"Wrote {len(rows)} routes")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"FAIL | {e}")
