"""Visual QA: estimate whether literal card labels, notes and report titles fit. Usage: python3 check_text.py <project-folder>

Widths are estimates for Segoe UI. Dynamic text and translated text still need a look at page size.
"""
import json
import re
import sys
from pathlib import Path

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


def check(project):
    issues = total = 0
    for path in sorted(project.rglob("*.tmdl")):
        if path.name == "functions.tmdl":
            continue
        for m in re.finditer(r"\b(KR\.(?!Svg|Insight)\w+)\s*\(", path.read_text(encoding="utf-8-sig")):
            texts, count = literals(m.string[m.end():])
            ring = '"ring"' in m.string[m.end():m.end() + 200] or m[1] in ("KR.RadialGauge", "KR.Countdown")
            for n, text in texts:
                size, room, what = (13, 232, "label") if n == 0 else (12, 232, "note") if n == count - 2 else (0, 0, "")
                if what:
                    total += 1
                    need = width(text, size, what == "label")
                    room = 146 if ring and what == "label" else room
                    if need > room:
                        issues += 1
                        print(f"  {path.stem} {m[1]} {what} needs about {need:.0f} of {room} px: {text}")
    for path in project.rglob("visual.json"):
        v = json.loads(path.read_text(encoding="utf-8-sig"))
        for t in v.get("visual", {}).get("visualContainerObjects", {}).get("title", []):
            value = t["properties"].get("text", {}).get("expr", {}).get("Literal", {}).get("Value")
            if value:
                total += 1
                if width(value.strip("'"), 18.7) > v["position"]["width"] - 16:
                    issues += 1
                    print(f"  Title may clip in {path.parent.name}: {value}")
    return total, issues


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    n, bad = check(Path(sys.argv[1]))
    print(f"{n} literal texts checked, {bad} may not fit")
    sys.exit(bool(bad))
