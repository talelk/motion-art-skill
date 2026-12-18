"""Digital Twin Builder: turn a plan description into a Shape Map file and a matching key table.

Usage: python3 make_plan.py plan.json new-output-directory
A plan lists blocks of equal cells or single rooms, in any unit, with x to the right and y down.
"""
import csv
import json
import sys
from pathlib import Path


def cells(plan):
    for b in plan["blocks"]:
        rows, cols = b.get("rows", 1), b.get("cols", 1)
        w, h, gap = b["w"], b["h"], b.get("gap", 0)
        for r in range(rows):
            for c in range(cols):
                key = b["key"].format(row=r + 1, col=c + 1, letter=chr(65 + c), rowletter=chr(65 + r))
                yield key, b["zone"], b["x"] + c * (w + gap), b["y"] + r * (h + gap), w, h


def build(plan):
    items = list(cells(plan))
    keys = [i[0] for i in items]
    if len(set(keys)) != len(keys):
        raise ValueError(f"Duplicate keys: {sorted({k for k in keys if keys.count(k) > 1})[:5]}")
    if not 0 < len(items) <= 1500:
        raise ValueError(f"Shape Map draws 1 to 1,500 shapes, this plan has {len(items)}")
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            if min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2]) > 1e-9 and min(a[3] + a[5], b[3] + b[5]) - max(a[3], b[3]) > 1e-9:
                raise ValueError(f"{a[0]} overlaps {b[0]}")
    left, top = min(i[2] for i in items), min(i[3] for i in items)
    width, height = max(i[2] + i[4] for i in items) - left, max(i[3] + i[5] for i in items) - top
    k = 4 / max(width, height)  # a few degrees around 0,0 keeps Mercator distortion negligible
    arcs, shapes = [], []
    for key, zone, x, y, w, h in items:
        x0, x1 = ((v - left - width / 2) * k for v in (x, x + w))
        y1, y0 = ((height / 2 - (v - top)) * k for v in (y, y + h))
        ring = [[x0, y0], [x0, y1], [x1, y1], [x1, y0], [x0, y0]]  # clockwise, as d3 expects
        arcs.append([[round(v, 5) for v in p] for p in ring])
        shapes.append({"type": "Polygon", "arcs": [[len(arcs) - 1]], "properties": {"key": key, "zone": zone}})
    return items, {"type": "Topology", "objects": {"plan": {"type": "GeometryCollection", "geometries": shapes}}, "arcs": arcs}


def main(source, target):
    plan = json.loads(Path(source).read_text(encoding="utf-8"))
    items, topology = build(plan)
    target = Path(target)
    target.mkdir(parents=True)
    (target / "plan.topojson").write_text(json.dumps(topology, separators=(",", ":")), encoding="utf-8")
    with open(target / "keys.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("Key", "Zone"), *[i[:2] for i in items]])
    print(f"Wrote {len(items)} shapes. Join your facts to keys.csv on Key, then bind Key as the map location.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"FAIL | {e!r}")
