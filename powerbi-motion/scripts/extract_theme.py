"""Theme Extractor: propose a token profile from a CSS, SVG, HTML, JSON or text file, or a screenshot.

Usage: python3 extract_theme.py source new-tokens.json --name "Client name"
Images need Pillow. The result is a proposal: confirm colors and font rights with the brand owner.
"""
import argparse
import colorsys
import json
import re
import sys
from collections import Counter
from pathlib import Path


def lum(c):
    v = [x / 255 for x in c]
    r, g, b = (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def to_hex(c):
    return "#" + "".join(f"{round(x):02X}" for x in c)


def readable(c, card, want=4.55):
    """Keep the hue, move lightness until small text passes on the card."""
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in c))
    step = -0.01 if lum(card) > 0.4 else 0.01
    out = c
    while contrast(out, card) < want and 0 <= l + step <= 1:
        l += step
        out = tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l, s))
    return out


def colors(path):
    if path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
        from PIL import Image
        image = Image.open(path).convert("RGB")
        image.thumbnail((240, 240))
        data = image.tobytes()
        count = Counter(tuple(round(v / 12) * 12 if v < 250 else 255 for v in data[i:i + 3]) for i in range(0, len(data), 3))
        return Counter({tuple(min(255, v) for v in c): n for c, n in count.items()}), None
    text = path.read_text(encoding="utf-8", errors="replace")
    found = Counter()
    for m in re.finditer(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text):
        h = m[1] if len(m[1]) == 6 else "".join(x * 2 for x in m[1])
        found[tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))] += 1
    for m in re.finditer(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})", text):
        c = tuple(map(int, m.groups()))
        if max(c) <= 255:
            found[c] += 1
    font = re.search(r"font-family\s*[:=]\s*[\"']?\s*([A-Za-z][\w ]+)", text)
    return found, font and font[1].strip()


def propose(found, name, font=None):
    if not found:
        raise ValueError("No colors found")
    vivid = lambda c: (max(c) - min(c)) / 255
    strong = sorted((c for c in found if vivid(c) > 0.25 and 0.02 < lum(c) < 0.8), key=lambda c: -found[c] * (0.3 + vivid(c)))
    if not strong:
        raise ValueError("Only neutral colors found. Pick the accent by hand")
    hue = lambda c: colorsys.rgb_to_hls(*(x / 255 for x in c))[0]
    far = lambda a, b: min(abs(hue(a) - hue(b)), 1 - abs(hue(a) - hue(b)))
    accent = strong[0]
    second = next((c for c in strong[1:] if far(c, accent) > 0.08), None)
    if second is None:
        h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in accent))
        second = tuple(round(x * 255) for x in colorsys.hls_to_rgb((h + 0.45) % 1, 0.35, min(s, 0.6)))
    modes = {}
    for mode, base in (("Light", dict(Canvas="#F0F3F6", Card="#FFFFFF", Ink="#14273A", Muted="#53667B", Line="#D9E3EC", Good="#00776C", Warning="#95510A", Bad="#B1201F")),
                       ("Dark", dict(Canvas="#0B1621", Card="#14273A", Ink="#F6FAFC", Muted="#B6CBDD", Line="#31485C", Good="#58D9BE", Warning="#FFBB62", Bad="#FF9A87"))):
        card = tuple(int(base["Card"][i:i + 2], 16) for i in (1, 3, 5))
        modes[mode] = {**base, "Accent": to_hex(readable(accent, card)), "Secondary": to_hex(readable(second, card))}
    supported = font if font in ("Segoe UI", "Arial", "Georgia") else "Segoe UI"
    notes = [f"Accent source {to_hex(accent)}, secondary source {to_hex(second)}."]
    if font and font != supported:
        notes.append(f"Source uses {font}. {supported} is the fallback until its licence and availability are confirmed.")
    return {"name": name[:64], "font": supported, "grid": {"width": 1440, "height": 900, "columns": 12, "margin": 36, "gap": 12, "radius": 12}, "duration": 900, **modes}, notes


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("--name", required=True)
    a = p.parse_args()
    try:
        tokens, notes = propose(*(lambda c, f: (c, a.name, f))(*colors(a.source)))
        with open(a.target, "x", encoding="utf-8") as f:
            json.dump(tokens, f, indent=2)
        print("\n".join(notes + [f"Wrote {a.target}. Next: node scripts/design.cjs {a.target} new-folder"]))
    except (OSError, ValueError, ImportError) as e:
        sys.exit(f"FAIL | {e}")
