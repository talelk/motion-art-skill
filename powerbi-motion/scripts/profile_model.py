"""Performance Profiler: static DAX review, plus a Performance Analyzer export summary.

Usage: python3 profile_model.py <project-folder> [--trace PowerBIPerformanceData.json]
Static findings are candidates. Only a trace from Power BI Desktop measures time.
"""
import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/desk"))
import rules  # noqa: E402


def static(project):
    """Returns the number of measures read and the candidates as (table[measure], words)."""
    found, count = [], 0
    for path in sorted(project.rglob("*.tmdl")):
        for _, name, dax in rules.measures(path.read_text(encoding="utf-8-sig")):
            count += 1
            found += [(f"{path.stem}[{name}]", why) for why in rules.dax_hints(dax)]
    return count, found


def trace(path):
    """Sum durations by visual and event name from a Performance Analyzer export."""
    events = json.loads(Path(path).read_text(encoding="utf-8-sig"))["events"]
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
    if not a.project.is_dir():
        sys.exit(f"FAIL | {a.project} is not a folder")
    try:
        count, found = static(a.project)
        if not count:
            sys.exit(f"FAIL | no measures found in {a.project}")
        print(f"{count} measures read, {len(found)} candidates")
        for where, why in found:
            print(f"  {where}: {why}")
        if a.trace:
            for title, parts in sorted(trace(a.trace).items(), key=lambda t: -max(t[1].values())):
                print(f"  {title}: " + ", ".join(f"{n} {ms:.0f} ms" for n, ms in sorted(parts.items(), key=lambda x: -x[1])[:3]))
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"FAIL | {e!r}")
