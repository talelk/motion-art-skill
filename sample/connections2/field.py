"""Geometry of the airport, invented for this report: seen strictly from above, one spine, four staggered piers.

Distance on this chart has one meaning: 12 pixels from the gate door are one minute short. Each group of late passengers is
placed on the corridor it walks, at its [Minutes short] from the door. So the cut-off ring, 12 pixels for each minute of wait,
holds exactly the passengers who board. The positions are a layout, not a survey.
"""
import math

from inks import AIRCRAFT, FOLD, HATCH, MINUTE, f, path, turn
from system import role, svg, words

W, H = 1120, 540
TILT, CX, CY = -7, 560, 296  # north of the chart is up, the field is turned
SPINE = 20
PIERS = {"A": (-360, -1), "B": (-110, 1), "C": (140, -1), "D": (380, 1)}  # place on the spine, side
TIP = 132  # from the spine to the end of a pier


def at(u, v):
    x, y = turn(u, v, TILT)
    return CX + x, CY + y


# departure: pier, door (u, v), side of the aircraft, gate number
GATES = {"JFK 17:45": ("C", (153, -92), 1, "C7"), "DKR 18:20": ("B", (-123, 132), -1, "B6"), "DXB 18:55": ("D", (367, 132), -1, "D4"), "CDG 19:15": ("A", (-347, -92), 1, "A5")}
# inbound: stand (u, v) where its aircraft is parked, heading of the aircraft in the field, place of its label from the group
STANDS = {
    "From CDG": ((192, 35), 270, (-82, -22)), "From MAD": ((300, 35), 270, (30, -44)), "From RAK": ((-97, 112), 180, (-74, 40)), "From TUN": ((393, 112), 180, (46, -46)), "From LIS": ((-373, -62), 0, (30, 44)),
    "From BCN": ((-52, 5), 90, (70, 0)), "From FCO": ((62, 35), 270, (60, -44)), "From BRU": ((-500, 20), 0, (-6, -50)),
    "From AGA": ((442, 5), 90, (-84, -8)), "From DKR": ((127, -62), 0, (-64, 46)), "From ABJ": ((-97, 70), 180, (-20, -50)),
    "From NDR": ((-373, -22), 0, (78, 24)), "From OUD": ((-123, 92), 0, (34, -46))}


def walk(inbound, departure):
    """Corners of the walk in the field, from the stand to the door, along the corridors."""
    (u, v), (pier, door, _, _) = STANDS[inbound][0], GATES[departure]
    mid = PIERS[pier][0]
    start = next((p for p, (x, side) in PIERS.items() if abs(u - x) == 13 and (v - SPINE) * side > 20), None)
    points = [(u, v)] + ([(PIERS[start][0], v)] if start else [])
    if start != pier:
        points += [(points[-1][0], SPINE), (mid, SPINE)]
    points += [(mid, door[1]), door]
    return [p for i, p in enumerate(points) if not i or p != points[i - 1]]


def cut(points, radius):
    """The last place of the walk at this distance from the door, and the walk split there."""
    door = points[-1]
    for i in range(len(points) - 1, 0, -1):
        (ax, ay), (bx, by) = points[i - 1], points[i]
        if math.dist((ax, ay), door) >= radius:
            low, high = 0, 1
            for _ in range(50):
                k = (low + high) / 2
                low, high = (k, high) if math.dist((ax + (bx - ax) * k, ay + (by - ay) * k), door) >= radius else (low, k)
            here = (ax + (bx - ax) * low, ay + (by - ay) * low)
            return here, points[:i] + [here], [here] + points[i:], (bx - ax, by - ay)
    raise ValueError(f"the stand is closer than {radius}")


def crowd(people, along):
    """Places of one group in a corridor: three lanes, 6.4 apart, around the middle of the group."""
    lanes = min(3, people)
    length = math.ceil(people / lanes)
    a = math.atan2(along[1], along[0])
    out = []
    for i in range(people):
        x, y = (i // lanes - (length - 1) / 2) * 6.4, (i % lanes - (lanes - 1) / 2) * 6.4
        out.append((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    return out


COLUMNS = [("Way in", "string"), ("Way out", "string"), ("People", "string"), ("X", "double"), ("Y", "double"), ("Label x", "double"), ("Label y", "double"), ("Plane", "string")]


def place(inbound, departure, people, short):
    """The columns this report adds to Connections."""
    here, before, after, along = cut(walk(inbound, departure), short * MINUTE)
    x, y = at(*here)
    (u, v), heading, (dx, dy) = STANDS[inbound]
    turned = [turn(*p, TILT) for p in crowd(people, along)]
    px, py = at(u, v)
    return (path([at(*p) for p in before]), path([at(*p) for p in after]), "".join(f"M{f(a)} {f(b)}h0" for a, b in turned), round(x, 1), round(y, 1), round(x + dx, 1), round(y + dy, 1), f"translate({f(px)} {f(py)}) rotate({heading + TILT}) translate(-8 0) scale(.74)".replace("translate(-8 0)", "translate(-7 0)"))


GATE_COLUMNS = [("Gate", "string"), ("Gate x", "double"), ("Gate y", "double"), ("Nose", "string"), ("Note x", "double"), ("Note y", "double"), ("Mark x", "double"), ("Mark y", "double"), ("Minute", "int64")]
# direction of the label on the ring, from the gate
MARKS = {"JFK 17:45": 180, "DKR 18:20": 348, "DXB 18:55": 205, "CDG 19:15": 28}


def gate(departure):
    """The columns this report adds to Departures. Minute is the departure in minutes after midnight."""
    _, (u, v), side, number = GATES[departure]
    x, y = at(u, v)
    nx, ny = at(u + 14 * side, v)
    lx, ly = at(u + 92 * side, v + (-74 if side > 0 else 72))
    a = math.radians(MARKS[departure])
    hour, minute = map(int, departure[-5:].split(":"))
    return number, round(x, 1), round(y, 1), f"translate({f(nx)} {f(ny)}) rotate({(180 if side > 0 else 0) + TILT})", round(lx, 1), round(ly, 1), round(math.cos(a), 3), round(math.sin(a), 3), 60 * hour + minute


# The ground, which no choice changes --------------------------------------------
def band(u, v, w, h, style, extra=""):
    return f"<rect x='{f(u)}' y='{f(v)}' width='{f(w)}' height='{f(h)}' style='{style}'{extra}/>"


def building():
    rects = [(-512, 5, 1024, 30)] + [(u - 13, 35 if s > 0 else SPINE - TIP, 26, TIP - 15) for u, s in PIERS.values()] + [(-470, 35, 250, 62)]
    shape = "".join(f"M{u} {v}h{w}v{h}h-{w}z" for u, v, w, h in rects)
    walkway = "M-506 20H506" + "".join(f"M{u} 20V{SPINE + s * (TIP - 8)}" for u, s in PIERS.values())
    hall = "".join(f"M{-462 + i * 26} 42v48" for i in range(10))
    return (f"<path d='{shape}' transform='translate(5 8)' style='fill:#000' opacity='.2'/><path d='{shape}' style='fill:{role('ink')};stroke:{role('ink')}' stroke-width='2.4'/><path d='{shape}' style='fill:{role('build')}'/><path d='{shape}' fill='url(#hatch)'/>"
            f"<path d='{walkway}' style='fill:none;stroke:{role('paper')}' stroke-width='21'/><path d='{walkway}' style='fill:none;stroke:{role('rule')}' stroke-width='.8' stroke-dasharray='1 5'/>"
            f"<path d='{hall}' style='stroke:{role('ink')}' stroke-width='1' opacity='.35'/><path d='M-470 62h250' style='stroke:{role('ink')}' opacity='.5'/>")


def parked():
    """Other aircraft at their stands, the same drawing as those of the story."""
    spots = [(-300, 5, 90, .5), (-240, 5, 90, .5), (-180, 5, 90, .5), (20, 5, 90, .55), (300, 5, 90, .62), (-30, 35, 270, .5), (250, 35, 270, .5), (127, -118, 0, .42), (505, 35, 270, .5)]
    lead = "".join(f"M{u} {v}{'v-74' if h == 90 else 'v74' if h == 270 else 'h-74' if h == 0 else 'h74'}" for u, v, h, _ in spots)
    planes = "".join(f"<use href='#jet' transform='translate({u} {v}) rotate({h}) translate(-9 0) scale({k})'/>" for u, v, h, k in spots)
    return f"<path d='{lead}' style='fill:none;stroke:{role('yellow')}' stroke-width='.9' opacity='.7'/><g style='fill:{role('plane')};stroke:{role('rule')}' stroke-width='1.6' stroke-linejoin='round'>{planes}</g>"


def runway(u, v, length, wide, name, other):
    keys = "".join(f"M{u + 12} {v + k}h34M{u + length - 46} {v + k}h34" for k in range(5, int(wide) - 2, 4))
    return (band(u - 6, v - 5, length + 12, wide + 10, f"fill:none;stroke:{role('rule')}", " stroke-width='.8' stroke-dasharray='2 4'") + band(u, v, length, wide, f"fill:{role('tarmac')}")
            + f"<path d='{keys}' style='stroke:{role('tarmac-ink')}' stroke-width='1.8'/><path d='M{u + 100} {v + wide / 2}H{u + length - 100}' style='stroke:{role('tarmac-ink')}' stroke-width='1.4' stroke-dasharray='18 12'/>"
            + f"<text transform='translate({u + 66} {v + wide / 2}) rotate(90)' text-anchor='middle' y='5' style='fill:{role('tarmac-ink')};font-size:15px;font-weight:600'>{name}</text><text transform='translate({u + length - 66} {v + wide / 2}) rotate(-90)' text-anchor='middle' y='5' style='fill:{role('tarmac-ink')};font-size:15px;font-weight:600'>{other}</text>")


def rose(x, y, r):
    """Compass rose, in magenta as on every chart."""
    star = "".join(f"<path d='M0 {-r * .62:.0f}L{r * .09:.1f} {-r * .09:.1f}L0 0Z' transform='rotate({a})' style='fill:{role('magenta')}'/><path d='M0 {-r * .62:.0f}L{-r * .09:.1f} {-r * .09:.1f}L0 0Z' transform='rotate({a})' style='fill:{role('paper')};stroke:{role('magenta')}' stroke-width='.8'/>" for a in (0, 90, 180, 270))
    return (f"<g transform='translate({x} {y})'><circle r='{r}' style='fill:{role('paper')};stroke:{role('magenta')}' fill-opacity='.7' stroke-width='1.2'/><circle r='{r - 3}' pathLength='360' style='fill:none;stroke:{role('magenta')}' stroke-width='5' stroke-dasharray='.6 4.4'/>"
            f"<circle r='{r - 6}' pathLength='360' style='fill:none;stroke:{role('magenta')}' stroke-width='10' stroke-dasharray='.9 29.1' stroke-dashoffset='.45'/>{star}</g>" + words(x, y - r - 5, "N", "small", "magenta", True, "middle"))


def sign(x, y, letter):
    """Taxiway designator, yellow on black."""
    return f"<g transform='translate({f(x)} {f(y)})'><rect x='-8' y='-8' width='16' height='16' rx='2' style='fill:{role('holder')}'/><text y='4.5' text-anchor='middle' class='small b' style='fill:{role('yellow-on')}'>{letter}</text></g>"


def ground():
    contours = "".join(f"<path d='M{-20 - i * 4} {505 - i * 26}C{120 + i * 8} {470 - i * 24} {190 - i * 22} {560 - i * 12} {330 - i * 34} {548 + i * 4}' style='fill:none;stroke:{role('rule')}' stroke-width='.8' opacity='.45'/>" for i in range(4))
    taxi = (f"<path d='M-620 -146H620M-500 -146V-190M-60 -146L-110 -190M300 -146L350 -190M560 -146V-190M-235 -146V-12M15 -146V-12M262 -146V-12M520 -146V188M-520 30V188M-560 188H620M-235 188V100M8 188V40M240 188V40' style='fill:none;stroke:{role('taxi')}' stroke-width='17' stroke-linejoin='round'/>"
            f"<path d='M-620 -146H620M-500 -146V-190M-60 -146L-110 -190M300 -146L350 -190M560 -146V-190M-235 -146V-12M15 -146V-12M262 -146V-12M520 -146V188M-520 30V188M-560 188H620M-235 188V100M8 188V40M240 188V40' style='fill:none;stroke:{role('yellow')}' stroke-width='1' opacity='.75'/>")
    cars = "".join(f"M{-452 + i * 9} {v}v7" for v in (122, 138) for i in range(24))
    signs = "".join(sign(*at(u, v), letter) for u, v, letter in ((-440, -146, "A"), (200, -146, "A"), (-160, 188, "B"), (330, 188, "B"), (520, 20, "C"), (90, -60, "D")))
    piers = "".join(f"<text x='{f(at(u, SPINE + s * (TIP + 13))[0])}' y='{f(at(u, SPINE + s * (TIP + 13))[1] + 5)}' text-anchor='middle' class='title' style='fill:{role('ink')}'>{p}</text>" for p, (u, s) in PIERS.items())
    fly = path([at(640, -203.5), at(-660, -203.5)])
    roll = path([at(640, 188), at(8, 188), at(8, 120)])
    lagoon = "M452 560C520 520 560 500 640 506S790 486 850 496 900 530 880 560Z"
    water = f"<path d='{lagoon}' style='fill:{role('water')};stroke:{role('coast')}' stroke-width='1.2'/><path d='M500 560C560 530 590 518 650 522S780 504 836 512 866 536 852 560M560 560C600 540 620 534 660 538S770 522 812 530 826 546 816 560' style='fill:none;stroke:{role('coast')}' stroke-width='.8' opacity='.6'/>"
    numbers = "".join(f"<text x='{f(at(u, v)[0])}' y='{f(at(u, v)[1] + 4)}' text-anchor='middle' class='cap' style='fill:{role('muted')}'>{name}</text>" for u, v, name in (
        (-330, -92, "A5"), (-390, -40, "A2"), (-143, 120, "B6"), (172, -78, "C7"), (348, 118, "D4"), (412, 88, "D1")))
    folds = "".join(f"<rect x='{1160 * k:.0f}' width='26' height='{H}' fill='url(#fold)'/>" for k in (.335, .668))
    return svg(W, H, f"<defs>{HATCH}{FOLD}<path id='jet' d='{AIRCRAFT}'/><clipPath id='view'><rect width='{W}' height='{H}'/></clipPath></defs>"
               f"<g clip-path='url(#view)'><g transform='translate({CX} {CY}) rotate({TILT})'><path d='M-700 -236H700V330H-560C-610 250 -640 200 -700 190Z' style='fill:{role('grass')}'/></g>{contours}{water}"
               f"<g transform='translate({CX} {CY}) rotate({TILT})'><path d='M-540 -168H548V176H-200L-226 106H-540Z' style='fill:{role('apron')};stroke:{role('line')}'/>{taxi}{runway(-640, -216, 1320, 25, '09L', '27R')}"
               f"<path d='M-500 112h318v46h-318z' style='fill:{role('paper-low')};stroke:{role('line')}'/><path d='{cars}' style='stroke:{role('rule')}' stroke-width='5'/>{parked()}{building()}</g>{piers}{numbers}{signs}{rose(1046, 474, 46)}"
               f"<g style='fill:{role('plane')}'><g class='run' style='offset-path:path(&quot;{fly}&quot;)'><use href='#jet' transform='scale(.3)'/></g></g><g style='fill:{role('plane')};stroke:{role('rule')}' stroke-width='2'><g class='run' style='offset-path:path(&quot;{roll}&quot;);animation-duration:46s'><use href='#jet' transform='scale(.45)'/></g></g>{folds}</g>")
