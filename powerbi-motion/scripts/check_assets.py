"""Asset Manager: every bundled image, model, font, map or animation needs a recorded source and licence.

Usage: python3 check_assets.py <folder> [--init]
--init lists unrecorded files in <folder>/assets.lock.json with blank fields for a person to fill in.
"""
import hashlib
import json
import sys
from pathlib import Path

KINDS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".glb", ".gltf", ".hdr", ".ttf", ".otf", ".woff", ".woff2", ".riv", ".mp4", ".topojson", ".geojson", ".lottie"}
FIELDS = ("source", "author", "licence", "redistribution")


def scan(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*"))
            if p.is_file() and p.suffix.lower() in KINDS and "node_modules" not in p.parts}


def check(folder):
    lock = folder / "assets.lock.json"
    known = json.loads(lock.read_text(encoding="utf-8")) if lock.exists() else {}
    files, issues = scan(folder), []
    for name, digest in files.items():
        entry = known.get(name)
        if not entry:
            issues.append(f"{name}: not recorded")
        elif entry["sha256"] != digest:
            issues.append(f"{name}: changed since it was recorded")
        elif blank := [k for k in FIELDS if not entry.get(k)]:
            issues.append(f"{name}: missing {', '.join(blank)}")
        elif entry["redistribution"] != "yes":
            issues.append(f"{name}: redistribution is {entry['redistribution']!r}, do not ship it to a client")
    issues += [f"{name}: recorded but missing" for name in known if name not in files]
    return files, known, issues


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    files, known, issues = check(folder)
    if "--init" in sys.argv:
        for name, digest in files.items():
            known.setdefault(name, {"sha256": digest, **{k: "" for k in FIELDS}})
        (folder / "assets.lock.json").write_text(json.dumps(known, indent=2) + "\n", encoding="utf-8")
        sys.exit(f"Recorded {len(files)} files. Fill in {', '.join(FIELDS)}, then run the check again.")
    print(*(f"  {i}" for i in issues), sep="\n")
    print(f"{len(files)} assets, {len(issues)} issues")
    sys.exit(bool(issues))
