"""Inspect the rectangles of a PBIR report offline: visuals outside the page, controls over controls, missing descriptions for screen readers.

A drawer is hidden until a bookmark shows it: it must fit the page, and it covers what is behind on purpose.
A control over a picture is the normal way to build a page with this skill, so it is counted and not listed.
"""
import argparse
import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/desk"))
from rules import PAGE_VISUALS, Finding, show  # noqa: E402

LAYERS = {"image", "shape", "basicShape", "textbox"}  # made to stand under or over other visuals
SILENT = {"textbox", "shape", "basicShape", "pageNavigator", "advancedSlicerVisual", "slicer", "actionButton"}  # read aloud from their own text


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


def has_description(visual):
    return any("altText" in e.get("properties", {}) for e in visual.get("visualContainerObjects", {}).get("general", []))


def moved_by_bookmarks(report):
    """Names of the visuals that a bookmark shows or hides."""
    return {n for p in (report / "definition/bookmarks").glob("*.bookmark.json") for n in read(p).get("options", {}).get("targetVisualNames", [])}


def inspect_page(page, drawers=frozenset()):
    """drawers: names of the visuals that a bookmark shows. Returns the page title, its rectangles, the findings and the number of layered pairs."""
    meta = read(page / "page.json")
    title, boxes, found, layered = meta.get("displayName", page.name), [], [], 0
    for path in sorted((page / "visuals").glob("*/visual.json")):
        item = read(path)
        visual, kind = item.get("visual", {}), item.get("visual", {}).get("visualType", "group")
        tag = f"{kind} {item['name']}"
        drawer = bool(item.get("isHidden")) and item["name"] in drawers
        if item.get("parentGroupName") or item.get("visualGroup") or (item.get("isHidden") and not drawer):
            found.append(Finding("LOOK", title, f"hidden or grouped, place it by eye: {tag}"))
            continue
        box = rectangle(item)
        if min(box[:2]) < -0.01 or box[2] > meta["width"] + 0.01 or box[3] > meta["height"] + 0.01:
            found.append(Finding("STOP", title, f"outside the page: {tag}"))
        if kind not in SILENT and not has_description(visual):
            found.append(Finding("HINT", title, f"no alternative text: {tag}"))
        if not drawer:
            boxes.append((kind, tag, box))
    for (kind, a, p), (other, b, r) in itertools.combinations(boxes, 2):
        w, h = min(p[2], r[2]) - max(p[0], r[0]), min(p[3], r[3]) - max(p[1], r[1])
        if min(w, h) <= 0.01:
            continue
        if LAYERS & {kind, other}:
            layered += 1
        else:
            found.append(Finding("LOOK", title, f"overlap {w:.0f} x {h:.0f}: {a} + {b}"))
    if len(boxes) > PAGE_VISUALS:
        found.append(Finding("LOOK", title, f"{len(boxes)} visuals, each sends its own query. Aim for {PAGE_VISUALS} or fewer"))
    return title, boxes, found, layered


def inspect(report):
    """report: an extracted .Report folder. Returns the findings and one line of totals."""
    pages = Path(report) / "definition/pages"
    order = read(pages / "pages.json")["pageOrder"]
    if not order:
        raise ValueError("No ordered PBIR pages")
    if any(Path(n).name != n or n in ("", ".", "..") or "\\" in n for n in order):
        raise ValueError("Invalid page name")
    drawers = moved_by_bookmarks(Path(report))
    results = [inspect_page(pages / n, drawers) for n in order]
    found = [f for r in results for f in r[2]]
    return found, f"{len(order)} pages | {sum(len(r[1]) for r in results)} rectangles | {sum(r[3] for r in results)} layered pairs | {len(found)} findings"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Extracted .Report directory")
    try:
        findings, totals = inspect(parser.parse_args().report)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"FAIL | {exc}")
    code = show(findings)
    print(totals)
    sys.exit(code)
