"""Inspect PBIR page-space rectangles offline. Review intended overlaps manually."""
import argparse
import itertools
import json
import math
import sys
from pathlib import Path


def read(path):
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError(f"Inspect large file separately: {path}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rectangle(item):
    p = item["position"]
    x, y, w, h = [p[k] for k in ("x", "y", "width", "height")]
    if not all(math.isfinite(i) for i in (x, y, w, h)) or w <= 0 or h <= 0:
        raise ValueError(f"Invalid geometry on {item['name']}")
    return x, y, x + w, y + h


def check(root):
    pages = root / "definition" / "pages"
    order = read(pages / "pages.json")["pageOrder"]
    if not order:
        raise ValueError("No ordered PBIR pages")
    problems = reviews = total = 0
    for name in order:
        if Path(name).name != name or name in ("", ".", "..") or "\\" in name:
            raise ValueError("Invalid page name")
        page = pages / name
        meta = read(page / "page.json")
        title = meta.get("displayName", name)
        boxes = []
        for path in sorted((page / "visuals").glob("*/visual.json")):
            item = read(path)
            tag = item["name"] + " / " + item.get("visual", {}).get("visualType", "group")
            if item.get("parentGroupName") or item.get("isHidden") or item.get("visualGroup"):
                print(f"REVIEW {title} | hidden or grouped | {tag}")
                reviews += 1
                continue
            x, y, right, bottom = rectangle(item)
            if min(x, y) < -0.01 or right > meta["width"] + 0.01 or bottom > meta["height"] + 0.01:
                problems += 1
                print(f"OUTSIDE {title} | {tag}")
            boxes.append((tag, x, y, right, bottom))
        total += len(boxes)
        for a, b in itertools.combinations(boxes, 2):
            w = min(a[3], b[3]) - max(a[1], b[1])
            h = min(a[4], b[4]) - max(a[2], b[2])
            if min(w, h) > 0.01:
                reviews += 1
                print(f"REVIEW {title} | overlap {w:.1f} x {h:.1f} | {a[0]} + {b[0]}")
    print(f"{len(order)} pages | {total} rectangles | {problems} outside | {reviews} to review")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Extracted .Report directory")
    try:
        sys.exit(int(check(parser.parse_args().report) > 0))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"Cannot inspect layout: {exc}")
