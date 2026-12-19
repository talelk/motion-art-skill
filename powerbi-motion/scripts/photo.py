"""Cut a photograph to the shape of its card: crop, size for sharp screens, round the corners.

Usage: python3 photo.py source.jpg out.png WIDTH HEIGHT [--radius 20] [--focus 0.5 0.5] [--duo 061431 4FB3E3]
WIDTH and HEIGHT are those of the card on the page. Needs Pillow. Record the source, author and licence with check_assets.py.
"""
import argparse
import sys
from pathlib import Path


def cut(source, out, width, height, radius=20, focus=(.5, .5), scale=2, duo=None):
    """focus: the point of the photograph to keep in view, as two shares from the top left corner. duo: colour of the shadows and of the lights, to bring any photograph to the colours of the brand."""
    from PIL import Image, ImageDraw, ImageOps
    with Image.open(source) as raw:
        photo = raw.convert("RGB")
    if duo:
        photo = ImageOps.colorize(ImageOps.autocontrast(photo.convert("L"), cutoff=1), *("#" + c.lstrip("#") for c in duo))
    scale = max(1, min(scale, 1.2 * min(photo.width / width, photo.height / height)))  # enlarging adds weight and no detail
    size = (round(width * scale), round(height * scale))
    k = max(size[0] / photo.width, size[1] / photo.height)
    w, h = size[0] / k, size[1] / k
    x, y = (min(max(f * full - part / 2, 0), full - part) for f, full, part in zip(focus, photo.size, (w, h), strict=True))
    photo = photo.resize(size, Image.Resampling.LANCZOS, box=(x, y, x + w, y + h))
    mask = Image.new("L", (size[0] * 2, size[1] * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] * 2 - 1, size[1] * 2 - 1), radius * scale * 2, fill=255)
    photo.putalpha(mask.resize(size, Image.Resampling.LANCZOS))
    photo.save(out, optimize=True)  # no reduced palette: it breaks skies into bands
    return k


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("width", type=int)
    parser.add_argument("height", type=int)
    parser.add_argument("--radius", type=int, default=20)
    parser.add_argument("--focus", type=float, nargs=2, default=(.5, .5), help="point to keep in view, from 0 to 1, left then top")
    parser.add_argument("--duo", nargs=2, help="two colours, shadows then lights, such as 061431 4FB3E3")
    a = parser.parse_args()
    try:
        grown = cut(a.source, a.out, a.width, a.height, a.radius, a.focus, duo=a.duo)
    except ImportError:
        sys.exit("FAIL | Pillow is not installed")
    except OSError as exc:
        sys.exit(f"FAIL | {exc}")
    print(f"Wrote {a.out} | {a.out.stat().st_size // 1024} KB" + (f" | LOOK: the photograph is enlarged {grown:.1f} times" if grown > 1.2 else ""))
