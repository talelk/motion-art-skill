"""What every page shares: the night, the glass and the light. Light always travels from the right to the left.

Glass is drawn with three strokes and no blur: the dark body, the colour that runs inside, and a thin white reflection that is always above the middle.
"""
from frame import picture, slicer
from kit import blank, color
from native import Native
from system import I, N, S, T, TOKENS, box, each, role, svg, when, words  # noqa: F401  the pages take them from here
import system

W, H, M = 1440, 900, 40
RIGHT = W - M  # Arabic text starts there
NAMES = ["المشتركون", "الاستخدام", "السرعات", "التركيب"]
TAB = (464, 20, 512, 32)
THREAD = 72  # the strand that crosses every page under the tabs
LTR = lambda text: f"\u2066{text}\u2069"  # Unicode isolate: "5%" and "2026 Q2" keep their order inside an Arabic sentence
ltr = lambda dax: f'"\u2066" & {dax} & "\u2069"'
whole = lambda e: ltr(f'FORMAT ( {e}, "#,0", "en-US" )')
pct = lambda e, f="0%": ltr(f'FORMAT ( {e}, "{f}", "en-US" )')
signed = lambda e: ltr(f'FORMAT ( {e}, "+#,0;-#,0;0", "en-US" )')
QUARTER = ltr('SELECTEDVALUE ( Quarters[Quarter], "2026 Q2" )')

CSS = (".light{animation:flow 7s linear infinite}.grow{transform-box:fill-box;transform-origin:100% 50%;animation:wide .9s cubic-bezier(.2,.9,.25,1) both}"
       "@keyframes breathe{50%{opacity:.35}}.breathe{animation:breathe 4s ease-in-out infinite}")
system.add_motion(CSS, endless=".light")


def style(extra=""):
    """Right to left for every text: x is then the right edge. No letter spacing, it would break the joins between Arabic letters."""
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Tahoma,'Noto Kufi Arabic',sans-serif;fill:var(--ink);direction:rtl}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + extra + system.MOTION
    return f'"<style>{sheet}</style>"'


def stack(w, h, parts, variables="", defs=""):
    """One picture from several parts, each in its own variable: a very long chain of & is hard to read and stops the simulator."""
    own = " ".join(f"VAR __part{i} = {system.text(part)}" for i, part in enumerate(parts))
    return svg(w, h, (f"<defs>{defs}</defs>" if defs else "") + "".join(S(f"__part{i}") for i in range(len(parts))), f"{variables} {own}")


def gradient(name, stops, x2=0, y2=1):
    """stops: (offset, role, opacity)."""
    return f"<linearGradient id='{name}' x1='0' y1='0' x2='{x2}' y2='{y2}'>" + "".join(f"<stop offset='{o}' style='stop-color:{role(c)};stop-opacity:{a}'/>" for o, c, a in stops) + "</linearGradient>"


def halo(name, hue, strength=.5):
    return f"<radialGradient id='{name}'><stop offset='0' style='stop-color:{role(hue)};stop-opacity:{strength}'/><stop offset='.35' style='stop-color:{role(hue)};stop-opacity:{strength * .38:.3g}'/><stop offset='1' style='stop-color:{role(hue)};stop-opacity:0'/></radialGradient>"


SLAB = gradient("slab", [(0, "ice", .5), (.25, "edge", .7), (1, "edge", .25)], .4)  # edge of a glass slab, lit from above


def slab(x, y, w, h):
    """Opaque plate of dark glass, so a native table on it can have the same colour."""
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' style='fill:{role('surface')}'/><rect x='{x + .5}' y='{y + .5}' width='{w - 1}' height='{h - 1}' rx='13.5' fill='none' stroke='url(#slab)'/>"


def strand(d, width, hue="glass", inside=.35):
    """A glass strand without light of its own: body, colour, reflection."""
    return (f"<g fill='none' stroke-linecap='round'><path d='{d}' style='stroke:{role('deep')}' stroke-width='{width + 3}'/><path d='{d}' style='stroke:{role('edge')}' stroke-width='{width}'/><path d='{d}' style='stroke:{role(hue)}' stroke-opacity='{inside}' stroke-width='{width * .6:.3g}'/>"
            f"<path d='{d}' transform='translate(0 {-width * .24:.2g})' style='stroke:{role('white')}' stroke-opacity='.5' stroke-width='{max(.7, width * .1):.2g}'/></g>")


def pulses(d, width, dash="4 46", seconds=7, hue="white", late=0):
    """Points of light inside a strand, with a soft trail: a wide pale stroke under a narrow bright one."""
    look = f"animation-duration:{seconds}s;animation-delay:-{late}s"
    return (f"<g fill='none' stroke-linecap='round'><path class='light' d='{d}' pathLength='100' stroke-dasharray='{dash}' style='stroke:{role(hue)};{look}' stroke-opacity='.28' stroke-width='{width * 2.6:.3g}'/>"
            f"<path class='light' d='{d}' pathLength='100' stroke-dasharray='{dash}' style='stroke:{role('white')};{look}' stroke-width='{width}'/></g>")


def rod(right, y, long, width, h=10, hue="cyan", late="0"):
    """A glass rod that lies to the left of its label. `width` is DAX, `long` the length of the empty glass. The unit of the length is printed beside the group."""
    paint = hue if "{{" in hue else role(hue)
    return (f"<rect x='{right - long}' y='{y}' width='{long}' height='{h}' rx='{h / 2}' style='fill:{role('empty')}'/><g class='grow' style='{system.after(late)}'>"
            f"<rect x='{N(f'{right} - {width}')}' y='{y}' width='{N(width)}' height='{h}' rx='{h / 2}' style='fill:{paint}'/>"
            f"<rect x='{N(f'{right} - {width} + 3')}' y='{y + h * .2:.1f}' width='{N(f'MAX ( 0, {width} - 6 )')}' height='{h * .22:.1f}' rx='1' fill-opacity='.6' style='fill:{role('white')}'/></g>")


def pill(x, y, w, name, value, hue, strong=True):
    """Label of a part: name then value. x is the right edge."""
    return (f"<rect x='{x - w}' y='{y}' width='{w}' height='26' rx='13' style='fill:{role('tray')};stroke:{hue}' stroke-opacity='.8'/><circle cx='{x - 13}' cy='{y + 13}' r='3.5' style='fill:{hue}'/>"
            + words(x - 23, y + 17.5, name, "small") + words(x - w + 12, y + 17.5, value, "small", "ink", strong, "end"))


def pin(end, x, y, w, name, value, hue):
    """Pill with a wire to the end of one strand. `end` is a row whose last two values are a place."""
    ex, ey = end[-2:]
    side = x - w if ex < x - w else x
    return f"<path d='M{side} {y + 13}L{ex} {ey}' style='stroke:{role(hue)}' stroke-width='1.2'/><circle cx='{ex}' cy='{ey}' r='4' style='fill:{role('deep')};stroke:{role(hue)}' stroke-width='2'/>" + pill(x, y, w, name, value, role(hue))


def header(page, until):
    """Name, tabs and date on one strand of glass. Where the strand passes under the open tab it lets its light out."""
    x, d = TAB[0] + TAB[2] * (1 - (page + .5) / 4), f"M{W + 10} {THREAD}H-10"
    return (strand(d, 4, "cyan", .45) + pulses(d, 2, "2.5 22.5", 11, "cyan") + box(TAB[0] - 4, TAB[1] - 4, TAB[2] + 8, TAB[3] + 8, "tray", "pill") + f"<rect x='{TAB[0] - 3.5}' y='{TAB[1] - 3.5}' width='{TAB[2] + 7}' height='{TAB[3] + 7}' rx='21.5' fill='none' stroke='url(#slab)'/>"
            f"<ellipse cx='{x}' cy='{THREAD}' rx='86' ry='20' fill='url(#tabglow)'/><path d='M{x + 34} {THREAD}h-68' style='stroke:{role('flame')}' stroke-width='3' stroke-linecap='round'/>"
            + words(RIGHT, 36, "بي نت وألياف البحرين", "title") + words(RIGHT, 55, "تقرير غير رسمي من أرقام منشورة", "small", "muted") + words(M, 44, until, "small", "muted", anchor="end"))


def ground(page, body, defs="", until="حتى الربع الثاني من 2026", front=""):
    """The picture no choice redraws: the night, the endless light and what never changes."""
    return svg(W, H, f"<defs>{SLAB}{halo('tabglow', 'amber', .75)}{defs}</defs>{body}{header(page, until)}{front}")


def sources(text, y=881):
    return words(RIGHT, y, text, "cap", "muted")


# Pages ------------------------------------------------------------------------
def start(b, index, grid):
    p = blank(b, NAMES[index], grid, "deep")
    return p


def tabs(b, p):
    Native(b, p).tabs(TAB, len(NAMES))
    dark_text(p.visuals[-1], "text")


def dark_text(v, part):
    """On the amber tile the chosen word is dark. The shared parts take it from the role ink, which is light in this report."""
    for e in v["visual"]["objects"][part]:
        if "selected" in json_id(e) and "fontColor" in e["properties"]:
            e["properties"]["fontColor"] = {"solid": {"color": {"expr": {"Literal": {"Value": f"'{TOKENS['Light']['deep']}'"}}}}}


def json_id(e):
    return (e.get("selector") or {}).get("id", "")


def column_of_choices(b, p, key, at, entity, field, start, rows, size=10, gap=2):
    """Choices in one column: the order reads the same from right to left, and each choice stands at the right end of its glass rod."""
    name = slicer(b, p, key, at, entity, field, start, count=1, rows=rows, size=size, radius=6, gap=gap)
    dark_text(p.visuals[-1], "value")
    return name


def dark_table(b, p, padding=3):
    """Quiet header, thin rules, and data bars that grow from the right."""
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"), rowPadding=b.lit(f"{padding}D"))
    for part in o["columnFormatting"]:
        if "dataBars" in part["properties"]:
            part["properties"]["dataBars"]["reverseDirection"] = b.lit("true")


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted")}
__all__ = ["picture"]
