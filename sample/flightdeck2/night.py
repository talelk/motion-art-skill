"""The hand of the report: what the crew sees from the captain's seat, drawn with one pinhole camera.

Colours keep their avionics meaning. Cyan: selected by the crew. Magenta: computed target. Green: normal. Amber: caution. White: a reading.
"""
import math
import random

import frame
import kit
from native import Native
from system import TOKENS, role, words

W, H = 1440, 900
NAMES = ["Wait", "Cost", "Next flight"]
HOLDS = range(0, 45, 5)
START, TURN = -120, 6  # dial: angle of minute 0, degrees for one minute. A minute takes 6 degrees, as on a clock
DEPARTURE = "JFK 17:45"
CSS = (".lab{font-size:11px;font-weight:600;letter-spacing:.06em}.thin{font-weight:300}.i{fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.r{stroke-linecap:round}")
MOTION = ("@keyframes swing{from{transform:rotate(-120deg)}}@keyframes lamp{0%,100%{opacity:1}8%,60%{opacity:.08}}@keyframes sweep{0%,100%{opacity:0}50%{opacity:1}}@keyframes cruise{from{transform:translate(0,0)}to{transform:translate(var(--dx),var(--dy))}}"
          "@keyframes light{from{opacity:0}}@keyframes run{0%,80%{opacity:0}86%{opacity:1}100%{opacity:0}}"
          ".swing{animation:swing 1.5s .15s cubic-bezier(.3,.9,.3,1) both}.lamp{animation:lamp 1.6s linear infinite}.sweep{animation:sweep 5s ease-in-out infinite}.cruise{animation:cruise 46s linear infinite}"
          ".light{animation:light .35s ease-out both}.run{animation:run 2.4s linear infinite}")

NUM = lambda e: f'FORMAT ( {e}, "#,0", "en-US" )'
MAD = lambda e: f'FORMAT ( {e}, "#,0", "en-US" ) & " MAD"'
# Every picture speaks about one departure. Without a single choice it is the first one of the evening, and the sentence names it.
OF = lambda e: f"COALESCE ( CALCULATE ( {e}, Departures[Departure] = __d ), 0 )"
ONE = f'VAR __d = SELECTEDVALUE ( Departures[Departure], "{DEPARTURE}" ) VAR __h = [Selected hold] '
PEOPLE = f"VAR __all = {OF('[Connecting passengers]')} VAR __miss = {OF('[Missed at hold]')} VAR __made = __all - __miss "
COST = f"VAR __cost = {OF('[Disruption cost]')} VAR __zero = {OF('[Cost without hold]')} VAR __best = {OF('[Lowest-cost hold]')} VAR __low = {OF('[Lowest cost]')} "
PARTS = f"VAR __crew = {OF('[Crew and aircraft cost]')} VAR __seat = {OF('[This flight delay cost]')} VAR __after = {OF('[Next flight cost]')} VAR __ticket = {OF('[Rebooking cost]')} "
NEXT = f"VAR __next = {OF('SUM ( Departures[Downstream passengers] )')} VAR __buffer = {OF('MINX ( Departures, Departures[Buffer minutes] )')} VAR __late = IF ( __next = 0, 0, MAX ( 0, __h - __buffer ) ) "
CLOCK = 'VAR __t = MINX ( FILTER ( Gates, Gates[Departure] = __d ), Gates[Minute] ) + __h VAR __mm = MOD ( __t, 60 ) VAR __close = INT ( __t / 60 ) & ":" & IF ( __mm < 10, "0", "" ) & __mm '


def f(v):
    """Shortest text of a coordinate."""
    t = f"{v:.1f}".removesuffix(".0")
    return "0" if t == "-0" else t


def lab(x, y, s, color="muted", anchor=None):
    return words(x, y, s, "lab", color, anchor=anchor)


def polar(r, degrees):
    """Point of a dial: 0 degrees is the top, clockwise."""
    a = math.radians(degrees)
    return r * math.sin(a), -r * math.cos(a)


def arc(r, a, b):
    (x0, y0), (x1, y1) = polar(r, a), polar(r, b)
    return f"M{f(x0)} {f(y0)}A{f(r)} {f(r)} 0 {int(abs(b - a) > 180)} {int(b > a)} {f(x1)} {f(y1)}"


class Camera:
    """Pinhole camera. Distances on the ground are in minutes of walk, so one drawing gives the scene and its scale."""

    def __init__(self, cx, horizon, near, z0, focal=900):
        self.cx, self.hor, self.k, self.z0, self.f = cx, horizon, near * z0, z0, focal
        self.eye = self.k / focal  # height of the eye, in ground units

    def at(self, x, z, up=0):
        d = z + self.z0
        return self.cx + self.f * x / d, self.hor + (self.k - self.f * up) / d

    def down(self, z):
        return self.k / (z + self.z0)

    def path(self, points, close=True):
        return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in (self.at(*p) for p in points)) + ("Z" if close else "")


def glow(id, color, stops=((0, .9), (.25, .35), (1, 0))):
    return f"<radialGradient id='{id}'>" + "".join(f"<stop offset='{o}' stop-color='{color}' stop-opacity='{a}'/>" for o, a in stops) + "</radialGradient>"


def fade(id, stops, flat=False):
    return f"<linearGradient id='{id}'" + ("" if flat else " x2='0' y2='1'") + ">" + "".join(f"<stop offset='{o}' stop-color='{c}'" + (f" stop-opacity='{a[0]}'" if a else "") + "/>" for o, c, *a in stops) + "</linearGradient>"


def stars(seed, n, x0, x1, y0, y1):
    rng = random.Random(seed)
    parts = ["", ""]
    for i in range(n):
        parts[i % 2] += f"M{rng.randint(x0, x1)} {round(y0 + (y1 - y0) * rng.random() ** 1.5)}h0"
    return f"<g class='r' stroke='#DCE8FF'><path d='{parts[0]}' stroke-width='1.1' opacity='.5'/><path d='{parts[1]}' stroke-width='1.7' opacity='.75'/></g>"


# An airliner from the side, nose on the left, 100 long, wheels at 0.
JET = "M0 -8.8C1.5 -12 6 -15 13 -15.4L77 -15.4C81 -16.5 83 -20 86 -27L89 -33.5L95.5 -33.8L94 -16.5L101 -14.4C94 -10.5 84 -6 74 -4.8L12 -4.6C5 -4.6 .6 -6 0 -8.8Z"
WING = "M35 -7.5L64 -10.8L70 -13.5L66 -9.6L50 -5.8L36 -5.6Z"


def jet(body="#16233A", top="#2B4163", fin="#35567F"):
    """Symbol of a parked airliner at night: lit windows, engine, tail motif, wheels."""
    return (f"<g id='jet'><ellipse cx='50' cy='.6' rx='52' ry='1.6' fill='#03060C' opacity='.7'/><path d='M17 -5v4.5M55 -5v4.5M59 -5v4.5' stroke='#0A1220' stroke-width='1.6'/><path d='M15.8 -.8h2.4M53.5 -.8h7' stroke='#05090F' stroke-width='2.2' stroke-linecap='round'/>"
            f"<path d='{JET}' fill='url(#hull)'/><path d='M3 -12.4C6 -14.6 9 -15.2 13 -15.4H77' fill='none' stroke='{top}' stroke-width='.5'/><path d='M83.5 -20.5L89 -33.5L95.5 -33.8L94.6 -22Z' fill='{fin}'/><path d='M87 -27l3 -3l3 3l-3 3z' fill='#8FB7E8' opacity='.7'/>"
            f"<path d='M4.5 -12.2l3.2 -1.7l1 1.7z' fill='#FFE2B0'/><path d='M15 -11.7H80' stroke='#FFDCA3' stroke-width='1' stroke-dasharray='.8 .85'/><path d='M12.5 -12.6v5M31 -12.6v5M72 -12.6v5' stroke='#0A1220' stroke-width='.35'/>"
            f"<path d='{WING}' fill='{body}' stroke='{top}' stroke-width='.35'/><path d='M36 -6.2h9.5l2.5 1.2l-2.5 2.6H36.8C35.4 -3.4 35.4 -5.2 36 -6.2Z' fill='#0E1829' stroke='{top}' stroke-width='.4'/><path d='M90 -15.5l8 -1.2l2.5 -.2l-3 1.8z' fill='{top}'/></g>")


HULL = fade("hull", ((0, "#3D5C88"), (.55, "#22344F"), (.8, "#16223A"), (1, "#0B1424")))


# The cockpit ------------------------------------------------------------------
def screw(x, y, turn=30):
    a, b = polar(3, turn)
    return f"<circle cx='{x}' cy='{y}' r='4.5' fill='url(#scr)'/><path d='M{f(x - a)} {f(y - b)}L{f(x + a)} {f(y + b)}' stroke='#05080D' stroke-width='1.3'/>"


STEEL = ("<linearGradient id='rim' x1='.2' y1='0' x2='.8' y2='1'><stop offset='0' stop-color='#6C7F98'/><stop offset='.35' stop-color='#2A3646'/><stop offset='.7' stop-color='#141B25'/><stop offset='1' stop-color='#3A4A5E'/></linearGradient>"
         "<linearGradient id='rim2' x1='.2' y1='0' x2='.8' y2='1'><stop offset='0' stop-color='#05080D'/><stop offset='1' stop-color='#415269'/></linearGradient>"
         "<radialGradient id='scr' cx='.35' cy='.3'><stop offset='0' stop-color='#5B6C82'/><stop offset='1' stop-color='#1A222D'/></radialGradient>"
         "<radialGradient id='face' cx='.5' cy='.42' r='.6'><stop offset='0' stop-color='#0E1622'/><stop offset='1' stop-color='#04070B'/></radialGradient>"
         + fade("pan", ((0, "#263241"), (.08, "#1C2632"), (1, "#0D131B"))) + fade("gla", ((0, "#FFFFFF", .16), (.5, "#FFFFFF", .03), (.52, "#FFFFFF", 0))))


def bezel(cx, cy, r, ring=16):
    """A round instrument without its figures: shadow, machined ring, four screws, black face."""
    return (f"<circle cx='{cx + 3}' cy='{cy + 8}' r='{r + 5}' fill='#020409' opacity='.55'/><circle cx='{cx}' cy='{cy}' r='{r}' fill='url(#rim)'/><circle cx='{cx}' cy='{cy}' r='{r - ring * .55:.1f}' fill='#0C1119'/><circle cx='{cx}' cy='{cy}' r='{r - ring}' fill='url(#face)' stroke='url(#rim2)' stroke-width='3'/>")


def shine(cx, cy, r):
    """Light from the window on the glass of an instrument, above its figures."""
    (a, b), (c, d) = polar(r, -62), polar(r, 48)
    return f"<path d='M{f(cx + a)} {f(cy + b)}A{r} {r} 0 0 1 {f(cx + c)} {f(cy + d)}Q{cx} {f(cy - r * .42)} {f(cx + a)} {f(cy + b)}Z' fill='url(#gla)' opacity='.5'/>"


def ticks(cx, cy, r, big=12, mid=8, small=5, label=0, size=14, upto=40):
    """The scale of minutes: one tick a minute, a numeral every five."""
    marks = {0: "", 1: "", 2: ""}
    for m in range(upto + 1):
        kind = 0 if m % 10 == 0 else 1 if m % 5 == 0 else 2
        a = START + TURN * m
        (x0, y0), (x1, y1) = polar(r, a), polar(r - (big, mid, small)[kind], a)
        marks[kind] += f"M{f(cx + x0)} {f(cy + y0)}L{f(cx + x1)} {f(cy + y1)}"
    out = "".join(f"<path d='{d}' style='fill:none;stroke:{role('ink' if k < 2 else 'steel-2')}' stroke-width='{(2.4, 1.8, 1)[k]}'/>" for k, d in marks.items())
    if label:
        for m in range(0, upto + 1, 5):
            x, y = polar(label, START + TURN * m)
            out += f"<text x='{f(cx + x)}' y='{f(cy + y + size * .36)}' text-anchor='middle' font-size='{size}'>{m}</text>"
    return out


def screen(x, y, w, h):
    """A flat display in its frame."""
    return (f"<rect x='{x + 2}' y='{y + 6}' width='{w}' height='{h}' rx='10' fill='#020409' opacity='.5'/><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='url(#rim)'/><rect x='{x + 3}' y='{y + 3}' width='{w - 6}' height='{h - 6}' rx='8' fill='#10161F'/>"
            f"<rect x='{x + 10}' y='{y + 10}' width='{w - 20}' height='{h - 20}' rx='4' style='fill:{role('surface')};stroke:#000' stroke-width='2'/>")


def well(x, y, w, h, r=4):
    """Recess for a row of native buttons."""
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='#05080D' stroke='url(#rim2)' stroke-width='1.5'/>"


def overhead():
    """Name, trays of the tabs, label of the data. They sit on the frame above the windscreen."""
    plane = "<path d='M0 -12C1.5 -12 2 -9 2 -6L2 -3L12 4V6.5L2 3.5L1.5 9L5 11.5V13L0 11.8L-5 13V11.5L-1.5 9L-2 3.5L-12 6.5V4L-2 -3L-2 -6C-2 -9 -1.5 -12 0 -12Z'"
    return (f"<g transform='translate(42 29) rotate(40)'>{plane} style='fill:{role('cyan')}'/></g>" + words(66, 26, "Flight deck", "title") + words(66, 43, "Fictional airline, synthetic data", "small", "muted")
            + well(472, 10, 404, 38, 6) + words(1408, 26, "Casablanca, evening departures", "small", "ink", True, "end") + words(1408, 43, "Scene is schematic, not for navigation", "cap", "muted", anchor="end"))


def on_cyan(p):
    """The last slicer or tab bar writes its chosen value in black: white on cyan cannot be read."""
    dark = TOKENS["Light"]["black"]
    for part, key in (("value", "fontColor"), ("text", "fontColor")):
        for e in p.visuals[-1]["visual"]["objects"].get(part, []):
            if "selected" in str(e.get("selector", {}).get("id")) and key in e["properties"]:
                e["properties"][key] = {"solid": {"color": {"expr": {"Literal": {"Value": f"'{dark}'"}}}}}


def start(b, number, grid, layers):
    """Page with its full-size layers, from the sky to the panel, then the native tabs. layers: (measure, box, words for screen readers)."""
    p = kit.blank(b, NAMES[number], grid, "canvas")
    for name, at, alt in layers:
        frame.picture(b, p, name, at, alt, 0)
    n = Native(b, p)
    n.tabs((476, 14, 396, 30), len(NAMES))
    p.visuals[-1]["visual"]["objects"]["shape"][0]["properties"]["rectangleRoundedCurve"] = b.lit("12L")
    on_cyan(p)
    return p, n


def sync(p, group):
    """The last slicer keeps its choice on every page that shows it."""
    p.visuals[-1]["visual"]["syncGroup"] = {"groupName": group, "fieldChanges": True, "filterChanges": True}


def choose_wait(b, p, x, y, w, h):
    frame.slicer(b, p, "wait", (x, y, w, h), "Hold", "Minutes", 15, count=9, size=11, radius=3, gap=3)
    on_cyan(p)
    sync(p, "Wait")
    return p.visuals[-1]["name"]


def choose_flight(b, p, x, y, w, h, count=4):
    frame.slicer(b, p, "flight", (x, y, w, h), "Departures", "Departure", DEPARTURE, count=count, rows=4 // count, size=10, radius=3, gap=3)
    on_cyan(p)
    sync(p, "Departure")
    return p.visuals[-1]["name"]


def quiet(p, table):
    """A click on a row of a table must not empty the pictures: the two slicers alone hold the choice."""
    p.interactions += [(table, v["name"]) for v in p.visuals if v["name"] != table and v["visual"]["visualType"] != "pageNavigator"]
