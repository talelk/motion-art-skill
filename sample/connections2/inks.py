"""The hand of the report: a printed chart on a dark desk, flight strips in their holders, a ruler whose ticks are minutes.

Black ink is what is built, blue is what gets through, magenta is what is missed. Yellow is only for the reader's choice, like taxiway signs.
"""
import math

from frame import picture, slicer
from kit import blank
from native import Native
from system import N, T, box, each, role, svg, when, words

W, H = 1440, 900
MINUTE = 12  # pixels for one minute, on the plan and on the ruler
HOLDS = range(0, 45, 5)
NAMES = ["Wait", "Network", "Passengers"]
SMALL_PRINT = "Fictional airline, synthetic data"
CSS = (".lab{font-size:11px;font-weight:600;letter-spacing:.1em}.sky{letter-spacing:.02em}.i{fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}"
       ".dots{fill:none;stroke-linecap:round;stroke-linejoin:round}")
MOTION = ("@keyframes walk{from{offset-distance:0%}}@keyframes board{0%{offset-distance:0%;opacity:1}92%{opacity:1}100%{offset-distance:100%;opacity:0}}@keyframes grow{from{transform:scale(0)}}@keyframes run{from{offset-distance:0%}to{offset-distance:100%}}"
          "@keyframes sweep{from{transform:scaleX(0)}}.sweep{transform-box:fill-box;transform-origin:100% 50%;animation:sweep 1.1s .2s cubic-bezier(.3,.1,.3,1) both}@keyframes pull{from{transform:translateX(-18px)}}"
          ".walk{offset-distance:100%;offset-rotate:0deg;animation:walk 1s cubic-bezier(.3,.1,.3,1) both}.board{offset-distance:100%;offset-rotate:0deg;opacity:0;animation:board .9s linear both}.grow{transform-origin:0 0;animation:grow .7s 1s cubic-bezier(.2,.8,.2,1) both}"
          ".run{offset-rotate:auto;animation:run 14s linear infinite}.pull{animation:pull .5s cubic-bezier(.2,.9,.25,1) both}")

MAD = lambda e: f'FORMAT ( {e}, "#,0", "en-US" ) & " MAD"'
NUM = lambda e: f'FORMAT ( {e}, "#,0", "en-US" )'


def lab(x, y, s, color="muted", anchor=None):
    """Chart lettering: small spaced capitals."""
    return words(x, y, s.upper() if "{{" not in s else s, "lab", color, anchor=anchor)


def turn(x, y, degrees):
    a = math.radians(degrees)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def f(v):
    """Shortest text of a coordinate."""
    return f"{v:.1f}".removesuffix(".0").replace("-0.", "-.").lstrip("0") if abs(v) >= .05 and abs(v) < 1 else f"{v:.1f}".removesuffix(".0")


def path(points):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in points)


HATCH = f"<pattern id='hatch' width='5' height='5' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><path d='M0 0V5' style='stroke:{role('ink')}' stroke-width='1' opacity='.34'/></pattern>"
# Aircraft seen from above, nose on the right at 0, 100 long.
AIRCRAFT = ("M0 0C-1 -3 -6 -4.7 -13 -4.7L-35 -4.7L-60 -43L-67 -45L-66 -41L-56 -14L-55 -4.7L-82 -4.2L-94 -16L-99 -16.5L-96 -3.2L-101 0L-96 3.2L-99 16.5L-94 16L-82 4.2L-55 4.7L-56 14L-66 41L-67 45L-60 43L-35 4.7L-13 4.7C-6 4.7 -1 3 0 0Z"
            "M-39 -13.6h-9v-5.4h8q2 2.700 1 5.400ZM-39 13.6h-9v5.4h8q2 -2.700 1 -5.400Z").replace(".700", ".7").replace(".400", ".4")


def sheet(x, y, w, h):
    """The printed chart: soft shadow, two folds that catch the light."""
    folds = "".join(f"<rect x='{x + w * k:.0f}' y='{y}' width='26' height='{h}' fill='url(#fold)'/>" for k in (.335, .668) if w * k + 26 < w)
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='3' filter='url(#under)' style='fill:{role('paper')}'/><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='3' fill='url(#light)'/>{folds}"
            f"<rect x='{x + .5}' y='{y + .5}' width='{w - 1}' height='{h - 1}' rx='3' style='fill:none;stroke:{role('paper-low')}'/>")


FOLD = f"<linearGradient id='fold'><stop offset='0' stop-color='#000' stop-opacity='0'/><stop offset='.48' stop-color='#000' stop-opacity='.07'/><stop offset='.52' style='stop-color:{role('crease')};stop-opacity:.28'/><stop offset='1' style='stop-color:{role('crease')};stop-opacity:0'/></linearGradient>"
DESK_DEFS = (f"<defs><radialGradient id='lamp' cx='.62' cy='.05' r='1'><stop offset='0' style='stop-color:{role('desk-lit')}'/><stop offset='1' style='stop-color:{role('desk')}'/></radialGradient>"
             f"<linearGradient id='light' x1='0' y1='0' x2='1' y2='1'><stop offset='.2' style='stop-color:{role('paper-low')};stop-opacity:0'/><stop offset='1' style='stop-color:{role('paper-low')};stop-opacity:.4'/></linearGradient>"
             f"{FOLD}"
             "<filter id='under' color-interpolation-filters='sRGB' x='-4%' y='-4%' width='108%' height='110%'><feDropShadow dx='5' dy='10' stdDeviation='12' flood-color='#000' flood-opacity='.5'/></filter></defs>")


def desk(body, extra=""):
    """Everything that no choice changes: the desk, the sheet, the name, the trays of the tabs."""
    name = (f"<g transform='translate(24 18)'><rect width='36' height='36' rx='4' style='fill:{role('n-amber')}'/><path d='M8 29L28 7' style='stroke:{role('desk')}' stroke-width='5'/><circle cx='23.500' cy='12.500' r='6.500' style='fill:none;stroke:{role('desk')}' stroke-width='2'/></g>".replace(".500", ".5")
            + words(72, 34, "Connections desk", "title", "night-ink") + words(72, 51, SMALL_PRINT, "small", "night-muted"))
    trays = box(472, 16, 392, 40, "holder", "control") + box(1252, 16, 164, 40, "holder", "control") + words(1236, 32, "Casablanca hub", "small", "night-ink", True, "end") + words(1236, 48, "November 2026", "cap", "night-muted", anchor="end")
    return svg(W, H, f"{DESK_DEFS}{extra}<rect width='{W}' height='{H}' fill='url(#lamp)'/>{body}{name}{trays}")


def start(b, name, grid, ground):
    p = blank(b, name, grid, "desk")
    picture(b, p, ground, (0, 0, W, H), "Chart sheet on a desk", 0)
    n = Native(b, p)
    n.tabs((476, 20, 384, 32), len(NAMES))
    p.visuals[-1]["visual"]["objects"]["shape"][0]["properties"]["rectangleRoundedCurve"] = b.lit("8L")
    slicer(b, p, "theme", (1256, 20, 156, 32), "Theme", "Theme", "Light", count=2, size=9, radius=3)
    return p, n


def sync(p, group):
    """The last slicer keeps its choice on every page that shows it."""
    p.visuals[-1]["visual"]["syncGroup"] = {"groupName": group, "fieldChanges": True, "filterChanges": True}


# The ruler ------------------------------------------------------------------
def ruler(x, y, w, lead=30):
    """A black ruler: one tick is one minute. x is the place of minute 0. The nine choices of the native slicer stand on it."""
    long = {0: 11, 5: 8}
    ticks = "".join(f"M{x + m * MINUTE} {y + 1}v{long.get(m % 10, 4)}" for m in range(41))
    return (f"<rect x='{x - lead}' y='{y}' width='{w}' height='48' rx='3' filter='url(#lift)' style='fill:{role('holder')}'/><path d='M{x - lead + 2} {y + .5}h{w - 4}' stroke='#fff' stroke-opacity='.35'/>"
            f"<path d='{ticks}' style='fill:none;stroke:{role('night-ink')}' stroke-width='1'/>")


LIFT = "<filter id='lift' color-interpolation-filters='sRGB' x='-10%' y='-12%' width='120%' height='140%'><feDropShadow dx='2' dy='4' stdDeviation='4' flood-color='#000' flood-opacity='.34'/></filter>"


def wait_slicer(b, p, x, y):
    """x is the place of minute 0 on the page."""
    slicer(b, p, "wait", (x - 30, y + 14, 9 * 60, 30), "Hold", "Minutes", 25, count=9, size=11, radius=3, gap=8)
    sync(p, "Wait")


# Flight strips ----------------------------------------------------------------
ORDER = ["CDG 19:15", "DKR 18:20", "DXB 18:55", "JFK 17:45"]  # the native slicer sorts by name, so the strips do too


def strips(pitch, tall):
    """One paper strip for each departure, in a black holder. The holder is the native button. The chosen strip is pulled out, as controllers do."""
    top = "( " + " + ".join(f'IF ( Departures[Departure] = "{d}", {i * pitch}, 0 )' for i, d in enumerate(ORDER) if i) + " )"
    on, half = "Departures[Departure] = __d", tall // 2
    cells = (("124", 0, "Best wait", '[Lowest-cost hold] & " min"', "strip-ink"), ("208", 0, "Booked", '"" & Departures[Onboard]', "strip-ink"), ("124", half, "Saves, MAD", NUM("[Hold saving]"), "strip-ink"), ("208", half, "Late", '"" & [Connecting passengers]', "strip-red"))
    paper = (f"<rect x='88' width='186' height='{tall}' rx='2' filter='url(#lift)' style='fill:{role('strip')}'/><path d='M200 0V{tall}M90 {half}H274' style='stroke:{role('strip-quiet')}' opacity='.4'/>"
             + "".join(words(x, y + 14, name, "cap", "strip-quiet") + words(x, y + 31, T(dax), "title", hue) for x, y, name, dax, hue in cells))
    strip = (f"<g transform='translate(0 {N(top)})'><g transform='translate({N(f'IF ( {on}, 20, 0 )')} 0)'><g class='{when(on, 'pull')}'>{paper}</g></g>"
             f"<rect x='0' y='-3' width='114' height='{tall + 6}' rx='3' style='fill:{role('holder')}'/><path d='M1 -2.5h112' stroke='#fff' stroke-opacity='.25'/><path d='M111 2v{tall - 4}' stroke='#fff' stroke-opacity='.18'/></g>")
    return svg(304, 4 * pitch, f"<defs>{LIFT}</defs>" + each("ALL ( Departures )", strip), 'VAR __d = SELECTEDVALUE ( Departures[Departure], "JFK 17:45" )', 8)


def strip_slicer(b, p, x, y, pitch, tall):
    slicer(b, p, "departures", (x, y - 3, 114, 4 * pitch - pitch + tall + 6), "Departures", "Departure", "JFK 17:45", count=1, rows=4, size=11, radius=3, gap=pitch - tall - 6)
    sync(p, "Departure")


def legend(items, y, x=0):
    """(mark, label, width) in a row."""
    out = ""
    for mark, label, w in items:
        out += f"<g transform='translate({x} {y})'>{mark}</g>" + words(x + 14, y + 4, label, "small", "muted")
        x += w
    return out


DOT = lambda hue, r=3: f"<circle cx='4' r='{r}' style='fill:{role(hue)}'/>"
RING = f"<circle cx='4' r='2.6' style='fill:{role('paper')};stroke:{role('blue')}' stroke-width='1.4'/>"
