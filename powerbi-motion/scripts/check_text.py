"""Visual QA: estimate whether literal card labels, notes and report titles fit.

Widths are estimates for Segoe UI. Dynamic text and translated text still need a look at page size.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/desk"))
from rules import Finding, show  # noqa: E402

NARROW, WIDE = set("iljtfrI.,:;'|!()[] "), set("mwMW@%")


def width(text, size, bold=False):
    return sum(0.3 if c in NARROW else 0.86 if c in WIDE else 0.64 if c.isupper() else 0.535 for c in text) * size * (1.06 if bold else 1)


def literals(call):
    """Top-level string arguments of a call, with their position."""
    depth, start, args, i = 0, 0, [], 0
    while i < len(call):
        c = call[i]
        if c == '"':
            i = call.index('"', i + 1)
            while call[i + 1:i + 2] == '"':
                i = call.index('"', i + 2)
        elif c == "(":
            depth += 1
        elif c == ")":
            if depth == 0:
                break
            depth -= 1
        elif c == "," and depth == 0:
            args.append(call[start:i].strip())
            start = i + 1
        i += 1
    args.append(call[start:i].strip())
    return [(n, a[1:-1].replace('""', '"')) for n, a in enumerate(args) if a.startswith('"') and a.endswith('"') and '" &' not in a], len(args)


def card_labels(path):
    """(words, pixels needed, pixels available) for each literal label and note of a KR card."""
    text = path.read_text(encoding="utf-8-sig")
    for m in re.finditer(r"\b(KR\.(?!Svg|Insight)\w+)\s*\(", text):
        call = text[m.end():]
        found, count = literals(call)
        ring = '"ring"' in call[:200] or m[1] in ("KR.RadialGauge", "KR.Countdown")
        for n, words in found:
            if n == 0:
                yield f"{path.stem} {m[1]} label", words, width(words, 13, True), 146 if ring else 232
            elif n == count - 2:
                yield f"{path.stem} {m[1]} note", words, width(words, 12), 232


def titles(path):
    v = json.loads(path.read_text(encoding="utf-8-sig"))
    for t in v.get("visual", {}).get("visualContainerObjects", {}).get("title", []):
        if value := t["properties"].get("text", {}).get("expr", {}).get("Literal", {}).get("Value"):
            yield f"title of {path.parent.name}", value, width(value.strip("'"), 18.7), v["position"]["width"] - 16


def inspect(project):
    """Returns the number of literal texts and the findings."""
    texts = [t for p in sorted(project.rglob("*.tmdl")) if p.name != "functions.tmdl" for t in card_labels(p)] + [t for p in sorted(project.rglob("visual.json")) for t in titles(p)]
    return len(texts), [Finding("LOOK", place, f"needs about {need:.0f} of {room:.0f} px: {words}") for place, words, need, room in texts if need > room]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    folder = parser.parse_args().project
    if not folder.is_dir():
        sys.exit(f"FAIL | {folder} is not a folder")
    total, found = inspect(folder)
    if not any(folder.rglob("*.tmdl")):
        sys.exit(f"FAIL | no model files (.tmdl) in {folder}")
    show(found)
    print(f"{total} literal texts checked, {len(found)} may not fit")
    sys.exit(bool(found))
