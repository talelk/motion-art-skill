"""Put captures side by side on one sheet, one row for each report, for a reviewer who has not seen the code.

Usage: python3 contact_sheet.py sheet.png new/captures [old/captures ...] [--gallery] [--states 0,dark] [--width 640]
Each folder gives one row, labelled with the folder above it. --states keeps the captures whose name ends with one of those words.
--gallery adds one row for each report of assets/gallery, best first: the level a new report must reach.
Needs Pillow.
"""
import argparse
import sys
from pathlib import Path

GALLERY = Path(__file__).resolve().parents[1] / "assets/gallery"


def order(p):
    """Captures are numbered by page: 10 comes after 2."""
    head = p.stem.split("-", 1)[0]
    return (int(head) if head.isdigit() else 0, p.stem)


def sheet(target, folders, states=("0",), width=640, gallery=False):
    from PIL import Image, ImageDraw
    rows = []
    for folder in folders:
        shots = sorted((p for p in Path(folder).glob("*.png") if p.stem.rsplit("-", 1)[-1] in states), key=order)
        if not shots:
            sys.exit(f"FAIL | no capture ending in {'/'.join(states)} in {folder}")
        rows.append((Path(folder).resolve().parent.name, [Image.open(p).convert("RGB") for p in shots]))
    if gallery:
        rows += [(f"gallery {d.name}", [Image.open(p).convert("RGB") for p in sorted(d.glob("*.jpg"), key=order)]) for d in sorted(GALLERY.iterdir(), key=order) if d.is_dir()]
    height = max(round(width * i.height / i.width) for _, shots in rows for i in shots)
    label, gap = 28, 8
    out = Image.new("RGB", (max(len(s) for _, s in rows) * (width + gap) + gap, len(rows) * (height + label + gap) + gap), "white")
    pen = ImageDraw.Draw(out)
    for r, (name, shots) in enumerate(rows):
        y = gap + r * (height + label + gap)
        pen.text((gap, y + 6), name, fill="black")
        for c, shot in enumerate(shots):
            out.paste(shot.resize((width, round(width * shot.height / shot.width))), (gap + c * (width + gap), y + label))
    out.save(target)
    return out.size


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("target", type=Path)
    a.add_argument("folders", type=Path, nargs="+")
    a.add_argument("--states", default="0", help="comma separated ends of capture names, such as 0,dark")
    a.add_argument("--width", type=int, default=640)
    a.add_argument("--gallery", action="store_true", help="add the reports of assets/gallery below")
    a = a.parse_args()
    if a.target.exists():
        sys.exit(f"FAIL | {a.target} exists")
    print("Wrote {} | {} x {}".format(a.target, *sheet(a.target, a.folders, tuple(a.states.split(",")), a.width, a.gallery)))
