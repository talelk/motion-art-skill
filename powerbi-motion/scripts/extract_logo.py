"""Keep the vector shapes of a logo as JSON, without scripts, styles or links. Usage: python3 -I extract_logo.py logo.svg logo.json --source "address, owner"

The pages draw the shapes in one role colour. The mark still belongs to the company: ask who owns it before anyone publishes the report.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

tidy = lambda d: re.sub(r"\s+", " ", d).strip()


def extract(text, source):
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        raise ValueError("The file declares entities. Remove the DOCTYPE first")
    root, out = ET.fromstring(text), {"source": source, "box": [], "paths": [], "polygons": [], "rects": []}
    box = root.get("viewBox")
    out["box"] = [float(v) for v in re.split(r"[\s,]+", box.strip())] if box else [0, 0, *(float(re.sub(r"[^\d.]", "", root.get(k, "0")) or 0) for k in ("width", "height"))]
    skipped = set()
    for e in root.iter():
        kind = e.tag.split("}")[-1]
        if e.get("transform"):
            skipped.add(f"{kind} with a transform")
        if kind == "path":
            out["paths"].append(tidy(e.get("d", "")))
        elif kind == "polygon":
            out["polygons"].append(tidy(e.get("points", "")))
        elif kind == "rect":
            out["rects"].append([float(e.get(k, 0)) for k in ("x", "y", "width", "height")])
        elif kind not in ("svg", "g", "title", "desc", "defs", "style", "metadata"):
            skipped.add(kind)
    return out, sorted(skipped)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("logo", type=Path)
    a.add_argument("out", type=Path)
    a.add_argument("--source", required=True)
    a = a.parse_args()
    if a.out.exists():
        sys.exit(f"FAIL | {a.out} exists")
    try:
        data, skipped = extract(a.logo.read_text(encoding="utf-8-sig"), a.source)
    except (ValueError, ET.ParseError) as e:
        sys.exit(f"FAIL | {e}")
    a.out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"{len(data['paths'])} paths, {len(data['polygons'])} polygons, {len(data['rects'])} rectangles" + (f" | check by eye, ignored: {', '.join(skipped)}" if skipped else ""))
