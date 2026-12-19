"""Turn a shapefile into short SVG paths for a map panel. Usage: python3 -I make_map.py map-config.json shapes.shp out.json

The .dbf and .shx files stand beside the .shp. Natural Earth (naturalearthdata.com, public domain) has countries and provinces.
Config: {"source": "credit", "select": {"adm0_a3": ["TUN"]}, "latitude": 35.2, "layers": {"land": {"at": [x, y], "of": [lon, lat], "scale": px per degree, ...}}}
Layer options: merge (one outline, shared borders removed), simplify (px), window ([half width, half height] cut around `at`), largest (main land only), decimals,
snap (decimals kept before simplifying).
Read references/company.md about disputed borders before choosing what to merge.
"""
import itertools
import json
import math
import struct
import sys
from pathlib import Path


def read(shp, select):
    """Rings of the selected shapes."""
    dbf, shx, data = (Path(shp).with_suffix(s).read_bytes() for s in (".dbf", ".shx", ".shp"))
    count, head, size = struct.unpack("<IHH", dbf[4:12])
    columns, at, p = {}, 1, 32
    while dbf[p] != 13:
        columns[dbf[p:p + 11].split(b"\0")[0].decode()] = (at, dbf[p + 16])
        at += dbf[p + 16]
        p += 32
    missing = set(select) - set(columns)
    if missing:
        raise SystemExit(f"FAIL | no column {sorted(missing)}. Columns: {', '.join(columns)}")
    cell = lambda i, k: dbf[head + i * size + columns[k][0]:head + i * size + sum(columns[k])].decode("utf8", "replace").strip(" \0")
    out, found = [], {k: set() for k in select}
    for i in range(count):
        if all(cell(i, k) in v for k, v in select.items()):
            for k in select:
                found[k].add(cell(i, k))
            o = struct.unpack(">I", shx[100 + 8 * i:104 + 8 * i])[0] * 2 + 8
            if struct.unpack("<I", data[o:o + 4])[0] not in (5, 15, 25):
                continue
            parts, points = struct.unpack("<II", data[o + 36:o + 44])
            ends = [*struct.unpack(f"<{parts}I", data[o + 44:o + 44 + 4 * parts]), points]
            q = o + 44 + 4 * parts
            xy = [struct.unpack("<dd", data[q + 16 * k:q + 16 * k + 16]) for k in range(points)]
            out += [xy[ends[k]:ends[k + 1]] for k in range(parts)]
    for k, v in select.items():
        if set(v) - found[k]:
            raise SystemExit(f"FAIL | nothing has {k} = {sorted(set(v) - found[k])}")
    return out


def merge(rings):
    """One outline: an edge shared by two shapes is inside and disappears."""
    key = lambda p: (round(p[0], 5), round(p[1], 5))
    edges = {}
    for ring in rings:
        for a, c in itertools.pairwise(ring):
            a, c = key(a), key(c)
            if a != c:
                if (c, a) in edges:
                    del edges[(c, a)]
                else:
                    edges[(a, c)] = 1
    after, loops = {}, []
    for a, c in edges:
        after.setdefault(a, []).append(c)
    while after:
        loop = [next(iter(after))]
        while True:
            c = after[loop[-1]].pop()
            if not after[loop[-1]]:
                del after[loop[-1]]
            loop.append(c)
            if c == loop[0] or c not in after:
                break
        loops.append(loop)
    return sorted(loops, key=len, reverse=True)


def thin(p, e):
    """Ramer, Douglas and Peucker: drop points closer than e to the line between their neighbours."""
    keep, stack = {0, len(p) - 1}, [(0, len(p) - 1)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        (a, b), (c, d) = p[i], p[j]
        length = math.hypot(c - a, d - b)
        gaps = [abs((c - a) * (b - y) - (a - x) * (d - b)) / length if length else math.hypot(x - a, y - b) for x, y in p[i + 1:j]]
        m = max(gaps)
        if m > e:
            k = gaps.index(m) + i + 1
            keep.add(k)
            stack += [(i, k), (k, j)]
    return [p[i] for i in sorted(keep)]


def path(points, e, unit, smallest=3):
    half = len(points) // 2
    q = thin(points[:half + 1], e)[:-1] + thin(points[half:], e)
    q = [(round(a * unit), round(c * unit)) for a, c in q]
    if len(q) < 4 or max(a for a, _ in q) - min(a for a, _ in q) < smallest * unit:
        return ""
    return f"M{q[0][0]} {q[0][1]}l" + " ".join(f"{c - a} {d - b}" for (a, b), (c, d) in itertools.pairwise(q) if (a, b) != (c, d)) + "z"


def layer(rings, o, latitude):
    (x0, y0), (lon, lat), k = o["at"], o["of"], o["scale"]
    cos, unit = math.cos(math.radians(o.get("latitude", latitude))), 10 ** o.get("decimals", 0)
    place = lambda p: (x0 + (p[0] - lon) * cos * k, y0 + (lat - p[1]) * k)
    rings = merge(rings) if o.get("merge") else rings
    rings = [max(rings, key=len)] if o.get("largest") else rings
    out = []
    for ring in rings:
        q = [place(p) for p in ring]
        if "window" in o:
            w, h = o["window"]
            q = [(max(x0 - w, min(x0 + w, x)), max(y0 - h, min(y0 + h, y))) for x, y in q]
            q = [v for i, v in enumerate(q) if not i or v != q[i - 1]]
        if "snap" in o:
            q = [(round(x, o["snap"]), round(y, o["snap"])) for x, y in q]
        out.append(path(q, o.get("simplify", .6), unit))
    return "".join(out)


def build(config, shp):
    rings = read(shp, config["select"])
    out = {"source": config["source"], "latitude": config["latitude"], "layers": {k: {f: v for f, v in o.items() if f in ("at", "of", "scale", "latitude", "decimals")} for k, o in config["layers"].items()}}
    return out | {k: layer(rings, o, config["latitude"]) for k, o in config["layers"].items()}


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    target = Path(sys.argv[3])
    if target.exists():
        sys.exit(f"FAIL | {target} exists")
    result = build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2])
    target.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print(" | ".join(f"{k}: {len(result[k])} characters, {result[k].count('M')} outlines" for k in result["layers"]))
