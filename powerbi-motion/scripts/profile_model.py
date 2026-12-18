"""Performance Profiler: static DAX and report review, plus a Performance Analyzer export summary.

Usage: python3 profile_model.py <project-folder> [--trace PowerBIPerformanceData.json]
Static findings are candidates. Only a trace from Power BI Desktop measures time.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

RULES = [
    (r"\bFILTER\s*\(\s*(?:'[^']+'|[A-Za-z_]\w*)\s*,", "filters a whole table, filter the column instead where possible"),
    (r"(?<![\w.])(?:SUMX|AVERAGEX|MAXX|MINX)\s*\([^()]*\b(?:SUMX|AVERAGEX|MAXX|MINX)\s*\(", "nests iterators"),
    (r"\bIFERROR\s*\(|\bISERROR\s*\(", "error trapping slows evaluation, test the input instead"),
    (r"(?<!/)/(?!/)\s*(?:\[|SUM|COUNT)", "divides with /, DIVIDE handles zero"),
    (r"\bEARLIER\s*\(", "uses EARLIER, a variable is clearer and safer"),
]


def measures(project):
    for path in sorted(project.rglob("*.tmdl")):
        text = path.read_text(encoding="utf-8-sig")
        for m in re.finditer(r"(?m)^\tmeasure\s+('(?:[^']|'')+'|\S+)\s*=(.*(?:\n\t{3,}.*|\n\s*$)*)", text):
            yield path.stem, m[1].strip("'"), m[2]


def static(project):
    found, items = [], list(measures(project))
    for table, name, dax in items:
        bare = re.sub(r'"(?:[^"]|"")*"', '""', dax)
        for pattern, why in RULES:
            if re.search(pattern, bare, re.I):
                found.append((f"{table}[{name}]", why))
        refs = re.findall(r"(?<![\w'\]])\[([^\]@]+)\]", bare)
        for r in sorted({r for r in refs if refs.count(r) >= 3 and not r.startswith("UI ")}):
            found.append((f"{table}[{name}]", f"evaluates [{r}] {refs.count(r)} times, store it in a variable"))
    for pages in project.rglob("pages"):
        for page in (p for p in pages.iterdir() if p.is_dir()):
            visuals = list(page.glob("visuals/*/visual.json"))
            if len(visuals) > 20:
                found.append((json.loads((page / "page.json").read_text(encoding="utf-8")).get("displayName", page.name), f"has {len(visuals)} visuals, each sends its own query"))
    return len(items), found


def trace(path):
    """Sum durations by visual and event name from a Performance Analyzer export."""
    events = json.loads(Path(path).read_text(encoding="utf-8-sig"))["events"]
    from datetime import datetime
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    by_id, total = {e["id"]: e for e in events if "id" in e}, defaultdict(lambda: defaultdict(float))
    for e in events:
        if "start" not in e or "end" not in e:
            continue
        owner, seen = e, set()
        while not (owner.get("metrics") or {}).get("visualTitle") and owner.get("parentId") in by_id and owner["id"] not in seen:
            seen.add(owner["id"])
            owner = by_id[owner["parentId"]]
        title = (owner.get("metrics") or {}).get("visualTitle")
        if title:
            total[title][e["name"]] += (parse(e["end"]) - parse(e["start"])).total_seconds() * 1000
    return total


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=Path)
    p.add_argument("--trace", type=Path)
    a = p.parse_args()
    try:
        count, found = static(a.project)
        print(f"{count} measures read, {len(found)} candidates")
        for where, why in found:
            print(f"  {where}: {why}")
        if a.trace:
            for title, parts in sorted(trace(a.trace).items(), key=lambda t: -max(t[1].values())):
                print(f"  {title}: " + ", ".join(f"{n} {ms:.0f} ms" for n, ms in sorted(parts.items(), key=lambda x: -x[1])[:3]))
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"FAIL | {e!r}")
