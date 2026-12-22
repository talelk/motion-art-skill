"""Grammar of SVG panels in Power BI: tokens, text templates, motion and components. It says how marks behave, each report decides what they are.

Every colour, text size and corner comes from tokens.json. Panels name roles such as var(--teal), and one measure, [Desk style],
supplies the values, the motion and the light or dark theme. Text is Segoe UI, the same as the native visuals. N, I, T and S write a coordinate, a whole number, escaped text and raw SVG.
"""
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).parent
TOKENS, ICONS = (json.loads((HERE / f).read_text()) for f in ("tokens.json", "icons.json"))
SEGOE = "'Segoe UI',Selawik,Arial,sans-serif"
FONTS = {"text": SEGOE}  # kit.dress() reads the report's own: display, text and data
THEMES = ["Light", "Dark"]  # values of Theme[Theme], in the language of the report. kit.dress() changes them
RADIUS, PAD, BLEED = TOKENS["radius"], TOKENS["grid"]["pad"], 16

N = lambda e: "{{n: " + str(e) + "}}"
I = lambda e: "{{i: " + str(e) + "}}"
T = lambda e: "{{t: " + str(e) + "}}"
S = lambda e: "{{s: " + str(e) + "}}"
TAG = re.compile(r"\{\{(\w): (.*?)\}\}", re.S)
WRAP = {"n": "KR.Svg.Num ( 0 + ( {} ) )", "i": 'FORMAT ( 0 + ( {} ), "#,0", "en-US" )', "t": "KR.Svg.Text ( {} )", "s": "{}"}


def text(template):
    """Turn a template into a DAX text expression."""
    template, out, at = template.replace("\n", ""), [], 0
    if bare := re.search(r"&(?!#?\w+;).{0,12}", TAG.sub("", template)):
        raise ValueError(f"Write &amp; in SVG text, near {bare[0]!r}: a bare & breaks the whole picture")
    for m in TAG.finditer(template):
        out += [f'"{template[at:m.start()]}"'] if m.start() > at else []
        out.append(WRAP[m[1]].format(m[2].strip()))
        at = m.end()
    out += [f'"{template[at:]}"'] if at < len(template) else []
    return " & ".join(out) or '""'


def each(table, template, order=None):
    return S(f'CONCATENATEX ( {table}, {text(template)}, ""{f", {order}, ASC" if order else ""} )')


def when(test, yes, no=""):
    return S(f"IF ( {test}, {text(yes)}, {text(no)} )")


def role(name):
    return f"var(--{name})"


def tone(test, yes, no):
    """Colour role chosen by a DAX test."""
    return S(f'IF ( {test}, "{role(yes)}", "{role(no)}" )')


# Motion. Every keyframe starts from the hidden state and ends at rest, so a host that does not animate shows the finished panel.
# Power BI loads a new image after each selection, so the entrance plays again with the new numbers.
MOTION = ("@keyframes rise{from{transform:scaleY(0)}}@keyframes wide{from{transform:scaleX(0)}}@keyframes pop{from{transform:scale(0);opacity:0}}@keyframes up{from{transform:translateY(10px);opacity:0}}@keyframes fade{from{opacity:0}}"
          "@keyframes draw{from{stroke-dashoffset:100}}@keyframes flow{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}@keyframes turn{to{transform:rotate(360deg)}}@keyframes ping{from{transform:scale(.4);opacity:.9}to{transform:scale(2.6);opacity:0}}"
          ".rise,.wide,.pop,.ping{transform-box:fill-box}.rise{transform-origin:50% 100%;animation:rise .8s cubic-bezier(.2,.9,.25,1) both}.wide{transform-origin:0 50%;animation:wide .9s cubic-bezier(.2,.9,.25,1) both}.pop{transform-origin:50% 50%;animation:pop .5s cubic-bezier(.3,1.5,.5,1) both}"
          ".up{animation:up .6s cubic-bezier(.2,.9,.25,1) both}.fade{animation:fade .6s both}.draw{animation:draw 1.3s cubic-bezier(.4,0,.2,1) both}.flow{animation:flow 3.2s linear infinite}.turn{transform-origin:0 0;animation:turn 16s linear infinite}.ping{transform-origin:50% 50%;animation:ping 2.6s ease-out infinite}"
          "@media(prefers-reduced-motion:reduce){*{animation:none!important}.fly,.flow,.ping{display:none}}")


def add_motion(css, endless=""):
    """Add a report's own keyframes and classes, before the rule that stops motion for readers who ask for less. Adding the same text twice changes nothing.

    endless: classes such as ".coins,.sweep" whose marks are hidden, not frozen, for those readers.
    """
    global MOTION
    if css not in MOTION:
        MOTION = MOTION.replace("@media(", css + "@media(", 1)
        MOTION = MOTION.replace(".fly,.flow,.ping", f".fly,.flow,.ping,{endless}", 1) if endless else MOTION


def set_locale(locale):
    """Language of the numbers that I() writes."""
    WRAP["i"] = re.sub(r'"[a-z]{2}-[A-Z]{2}"', f'"{locale}"', WRAP["i"])


def after(seconds):
    """Delay for one animated mark. `seconds` is DAX."""
    return f"animation-delay:{N(seconds)}s"


def is_dark():
    """DAX test: the reader chose the dark theme."""
    return f'SELECTEDVALUE ( Theme[Theme], "{THEMES[0]}" ) = "{THEMES[1]}"'


def style():
    """DAX for the style element. Theme is a disconnected one-column table."""
    sheet = lambda m: "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS[m].items()) + "}"
    fixed = "text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.hero{letter-spacing:-.02em;font-variant-numeric:tabular-nums}"
    fixed += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}.i{fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}" + MOTION
    return f'''"<style>{fixed}" & IF ( {is_dark()}, "{sheet("Dark")}", "{sheet("Light")}" ) & "</style>"'''


def svg(w, h, body, variables="", bleed=0, test=None):
    """Data URI expression. With `test`, the measure stays blank where the test fails, so native tables skip the row."""
    b = bleed
    markup = f"<svg xmlns='http://www.w3.org/2000/svg' width='{w + 2 * b}' height='{h + 2 * b}' viewBox='{-b} {-b} {w + 2 * b} {h + 2 * b}'>{S('[Desk style]')}{body}</svg>"
    uri = '"data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( __svg, "%", "%25" ), "#", "%23" )'
    return f'{variables} VAR __svg = {text(markup)} RETURN {f"IF ( {test}, {uri} )" if test else uri}'.strip()


# Components -----------------------------------------------------------------

def words(x, y, s, kind="body", color="ink", bold=False, anchor=None):
    return f"<text x='{x}' y='{y}' class='{kind}{' b' if bold else ''}'" + ("" if color == "ink" else f" style='fill:{color if '{{' in color else role(color)}'") + (f" text-anchor='{anchor}'" if anchor else "") + f">{s}</text>"


def picture(file, ink=None):
    """Inner markup of an SVG file from a free set (see concept.md, Objects): the outer <svg> dropped, quotes made single,
    coordinates rounded to a tenth. ink replaces currentColor, so a plain set takes a role. Define it once in <defs>, repeat it with <use>."""
    body = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", Path(file).read_text(), flags=re.S).strip()
    body = re.sub(r"\s(fill-rule|clip-rule)=\"[^\"]*\"", "", body).replace('"', "'")
    body = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.1f}".rstrip("0").rstrip("."), body)
    return body.replace("currentColor", ink) if ink else body


def icon(name, x, y, size=16, color="teal-strong"):
    return f"<g class='i' transform='translate({x} {y}) scale({size / 24:.4f})' style='stroke:{color if '{{' in color else role(color)}'>{ICONS[name]}</g>"


def box(x, y, w, h, color, radius="bar", extra=""):
    r = h / 2 if radius == "pill" else RADIUS.get(radius, radius)
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' style='fill:{color if '{{' in str(color) else role(color)}'{extra}/>"


def line(x1, y1, x2, y2, color="line", width=1, dash=None):
    return f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' style='stroke:{role(color)}' stroke-width='{width}'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>"


def chip(right, y, dax, fill="sunken", ink="muted", wide=6.7):
    """Pill ending at `right`. Its width follows the text length, so the label is centred."""
    w = f"( 20 + {wide} * LEN ( {dax} ) )"
    return f"<rect x='{N(f'{right} - {w}')}' y='{y}' width='{N(w)}' height='24' rx='12' style='fill:{fill if '{{' in fill else role(fill)}'/>" + words(N(f"{right} - {w} / 2"), y + 16.5, T(dax), "small", ink, True, "middle")


def key(x, y, color, label, ink="muted"):
    return f"<circle cx='{x + 4}' cy='{y - 4}' r='4' style='fill:{role(color)}'/>" + words(x + 14, y, label, "small", ink)


def star(cx, cy, r):
    """Eight-pointed star, the motif on the aircraft tail."""
    return " ".join(f"{cx + (r if i % 2 == 0 else r * .765) * math.sin(math.pi * i / 8):.2f},{cy - (r if i % 2 == 0 else r * .765) * math.cos(math.pi * i / 8):.2f}" for i in range(16))


def dots(n, x, y, color, width, pitch):
    """n dots as two pattern-filled blocks, so 600 people cost two rectangles. `pitch` is DAX."""
    cols, full = f"INT ( {width} / {pitch} )", f"INT ( {n} / INT ( {width} / {pitch} ) )"
    return (f"<g transform='translate({x} {N(y)}) scale({N(f'{pitch} / 10')})' fill='url(#d-{color})'><rect width='{N(f'{cols} * 10')}' height='{N(f'{full} * 10')}'/>"
            f"<rect y='{N(f'{full} * 10')}' width='{N(f'MOD ( {n}, {cols} ) * 10')}' height='10'/></g>")


def dot_defs(*colors):
    return "".join(f"<pattern id='d-{c}' width='10' height='10' patternUnits='userSpaceOnUse'><circle cx='4.2' cy='4.2' r='3.5' style='fill:{role(c)}'/></pattern>" for c in colors)


def plate(w, h, title, mark, accent=None, note=None, variables=""):
    """Plate and title behind a native visual."""
    return panel(w, h, title, mark, "", variables, accent=accent, note=note)


def panel(w, h, title, mark, body, variables="", night=False, note=None, defs="", accent=None):
    """Plate with elevation and the shared header: icon tile, title, optional note on the right. The image is 16 larger on each side for the shadow."""
    ink, muted, plate, edge = ("night-ink", "night-muted", "night", "night-edge") if night else ("ink", "muted", "surface", "edge")
    tile, stroke = ("night-raised", "n-teal") if night else (f"{accent or 'teal'}-tint", f"{accent or 'teal'}-strong")
    head = box(PAD, 16, 28, 28, tile, "control") + icon(mark, PAD + 6, 22, 16, stroke) + words(PAD + 38, 35.5, title, "title", ink) if title else ""
    head += words(w - PAD, 35, note, "small", muted, anchor="end") if note else ""
    shadow = "<filter id='lift' color-interpolation-filters='sRGB' x='-10%' y='-10%' width='120%' height='125%'><feDropShadow dx='0' dy='1' stdDeviation='1' style='flood-color:var(--shade);flood-opacity:var(--shade-opacity)'/><feDropShadow dx='0' dy='5' stdDeviation='5' style='flood-color:var(--shade);flood-opacity:var(--shade-opacity)'/></filter>"
    plate = f"<rect width='{w}' height='{h}' rx='{RADIUS['panel']}' filter='url(#lift)' style='fill:{role(plate)}'/><rect x='.5' y='.5' width='{w - 1}' height='{h - 1}' rx='{RADIUS['panel']}' style='fill:none;stroke:{role(edge)}'/>"
    return svg(w, h, f"<defs>{shadow}{defs}</defs>{plate}{head}{body}", variables, BLEED)
