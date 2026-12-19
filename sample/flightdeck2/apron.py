"""Page 1, Wait. The apron seen from the captain's seat, and the instrument that carries the decision.

The one idea of the report: the taxi light reaches as far as you wait. Distance on the ground is minutes of walk, so whoever stands in the light boards.
Left out: a countdown clock alone (no people, so no cost), a seat map filling up (it shows who sits, never who is late).

Wait | question: do we wait, and for whom | object: apron lit by the taxi light, dial of nine costs
     | one mark: a figure with a light is one passenger, a ring is ten minutes of walk, a blade is the cost of one wait
     | a choice moves: the reach of the light, who is lit, the needle, the legends, every sentence | native figures: table on the left display
"""
import math
import random

import kit
from night import (CLOCK, COST, DEPARTURE, H, HOLDS, HULL, MAD, NEXT, NUM, ONE, PEOPLE, START, STEEL, TURN, W, Camera, arc, bezel, choose_flight, choose_wait, f, fade, glow, jet, lab, overhead, polar, quiet, screen, screw, shine,
                   stars, start, ticks, well)
from system import N, S, T, after, each, role, svg, tone, when, words

CAM = Camera(632, 236, 214, 8)  # minute 0 is the nose of the aircraft, just above the glareshield
VIEW = (0, 56, 1440, 400)  # the part of the page that a choice redraws outside
CITY = {"CDG": "Paris", "MAD": "Madrid", "RAK": "Marrakech", "TUN": "Tunis", "LIS": "Lisbon", "BCN": "Barcelona", "FCO": "Rome", "BRU": "Brussels", "AGA": "Agadir", "DKR": "Dakar", "ABJ": "Abidjan", "NDR": "Nador", "OUD": "Oujda"}
ANGLE = {1: -19, 2: 17, 3: 37, 4: -31, 5: -7}  # direction of each group on the ground, by order within the departure
TAG = {1: -134, 2: 168, 3: 462, 4: -372, 5: 18}  # middle of its label, from the axis of the aircraft
HALF = 37  # half angle of the taxi light
LAMP = 7  # the light starts this far behind the nose


# Tables the drawing reads -------------------------------------------------------
def walkers(connections):
    """One row for each late passenger, where they stand when the doors should close. The first row of a group stands at its exact minutes, nobody stands closer."""
    rows = []
    for inbound, departure, people, short, order in connections:
        rng, rank = random.Random(f"{inbound}{departure}"), (7 if people > 10 else 5 if people > 6 else 4 if people > 3 else 3)
        for i in range(people):
            line, spot = i // rank, i % rank
            wide = min(rank, people - line * rank)
            z = short * math.cos(math.radians(ANGLE[order])) + line * .5 + (rng.random() * .14)
            x = short * math.sin(math.radians(ANGLE[order])) + (spot - (wide - 1) / 2) * .36 * (1 + short / 40) + (line % 2) * .2 + rng.uniform(-.05, .05)
            px, py = CAM.at(x, z)
            rows.append((inbound, departure, short, i + 1, round(px, 1), round(py - VIEW[1], 1), round(CAM.down(z) * .0037, 4), rng.randint(1, 5)))
    return [("Inbound", "string"), ("Departure", "string"), ("Short", "int64"), ("Person", "int64"), ("X", "double"), ("Y", "double"), ("Size", "double"), ("Pose", "int64")], sorted(rows, key=lambda r: (r[1], r[5]))


def tags(connections):
    """Place of the label of each group, and the head of the group its wire points to."""
    people = walkers(connections)[1]
    rows = []
    for inbound, _, _, _, order in connections:
        mine = [r for r in people if r[0] == inbound]
        rows.append((inbound, CITY[inbound[-3:]], CAM.cx + TAG[order], round(sum(r[4] for r in mine) / len(mine), 1), round(min(r[5] - 100 * r[6] for r in mine) - 4, 1)))
    return [("Inbound", "string"), ("City", "string"), ("Tag x", "double"), ("Head x", "double"), ("Head y", "double")], rows


def ring(r, a0, a1, step=6):
    """Points of a circle of r minutes around the nose."""
    n = max(2, round((a1 - a0) / step))
    return [(r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), r * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def reach(r, half):
    """Angle, seen from the nose, where the edge of the light crosses the circle of r minutes."""
    return min(90, half + math.degrees(math.asin(min(1, LAMP * math.sin(math.radians(half)) / r)))) if r else 90


def beam():
    """The light of each step of five minutes: a band of ground, and the edge where the light stops."""
    low = lambda d: shift(d, -VIEW[1])
    rows = []
    for h in HOLDS[1:]:
        a, b = reach(h, HALF), reach(h - 5, HALF)
        near = ring(h - 5, -b, b) if h > 5 else [(-LAMP * math.tan(math.radians(HALF)), 0), (LAMP * math.tan(math.radians(HALF)), 0)]
        rows.append((h, low(CAM.path([*ring(h, -a, a), *reversed(near)])), low(CAM.path(ring(h, -a, a, 4), False))))
    return [("Minute", "int64"), ("Band", "string"), ("Edge", "string")], rows


def shift(d, dy):
    """Move a path made of M and L only."""
    return "L".join(" ".join((p.split()[0], f(float(p.split()[1].rstrip("Z")) + dy))) for p in d.split("L")) + ("Z" if d.endswith("Z") else "")


TABLES = lambda v1: {"Walkers": walkers(v1.CONNECTIONS), "Tags": tags(v1.CONNECTIONS), "Beam": beam(),
                     "Gates": ([("Departure", "string"), ("City", "string"), ("Minute", "int64")], [(d[0], {"JFK": "New York", "DKR": "Dakar", "DXB": "Dubai", "CDG": "Paris"}[d[0][:3]], int(d[0][4:6]) * 60 + int(d[0][7:])) for d in v1.DEPARTURES])}


# Outside, nothing here follows a choice ------------------------------------------
def wall(cam, side, z0, z1, high, seed, pane=1.15):
    """A glass terminal along the apron: two lit floors between dark mullions, people waiting inside, its roof, its reflection on the wet ground."""
    rng, out, back, crowd, z = random.Random(seed), {}, "", "", z0
    hall, gate = .42 * high, .5 * high  # top of the ground floor, floor of the gate lounge
    while z < z1:
        a, b = z + .05, min(z + pane - .05, z1)
        for low, top, hues in ((.3, hall, ("#4A4B5A", "#6B5D57", "#39425A", "#8A6F55")), (gate, high * .93, ("#F2C486", "#FFD59B", "#E9B877", "#FFDDAB"))):
            hue = rng.choice(hues)
            out[hue] = out.get(hue, "") + cam.path([(side, a, low), (side, b, low), (side, b, top), (side, a, top)])
        back += cam.path([(side, a, -gate), (side, b, -gate), (side, b, -high * .93), (side, a, -high * .93)])
        if z < 22:
            for _ in range(rng.choice((0, 1, 1, 2))):
                at = a + (b - a) * rng.uniform(.2, .8)
                crowd += cam.path([(side, at + dx, gate + up) for dx, up in ((-.08, 0), (-.13, .42), (-.05, .48), (-.07, .55), (-.05, .62), (.05, .62), (.07, .55), (.05, .48), (.13, .42), (.08, 0))])
        z += pane
    body = cam.path([(side, z0, 0), (side, z1, 0), (side, z1, high), (side, z0, high)])
    inward = -1 if side > 0 else 1
    roof = cam.path([(side + inward * 1.4, z0, high), (side + inward * 1.4, z1, high), (side, z1, high + .35), (side, z0, high + .35)])
    lamps = "".join("M{} {}h0".format(*map(f, cam.at(side + .3, z, high * .455))) for z in (z0 + 1 + 2.6 * i for i in range(19)))
    return (f"<g filter='url(#smear)'><path d='{back}' fill='url(#wet)'/></g><path d='{body}' fill='#0A1322'/>" + "".join(f"<path d='{d}' fill='{c}'/>" for c, d in out.items())
            + f"<path d='{crowd}' fill='#2A2430' opacity='.85'/><path d='{body}' fill='url(#far)'/><path class='r' d='{lamps}' stroke='#FFF1D0' stroke-width='2.4'/><path d='{roof}' fill='#162339' stroke='#4C6796' stroke-width='.8'/>")


def mast(cam, x, z, up=8.5):
    (px, foot), (_, top) = cam.at(x, z), cam.at(x, z, up)
    k = cam.f / (z + cam.z0) / 30
    return f"<path d='M{f(px)} {f(foot)}V{f(top)}' stroke='#0C1526' stroke-width='{max(1, 1.6 * k):.1f}'/><circle cx='{f(px)}' cy='{f(top)}' r='{f(46 * k)}' fill='url(#flood)'/><path d='M{f(px - 7 * k)} {f(top)}h{f(14 * k)}' stroke='#FFF6E2' stroke-width='{f(max(1.2, 2.6 * k))}'/><ellipse cx='{f(px)}' cy='{f(foot)}' rx='{f(60 * k)}' ry='{f(10 * k)}' fill='url(#flood)' opacity='.45'/>"


def place(cam, x, z, long=19, flip=False):
    """Transform of a parked airliner."""
    px, py = cam.at(x, z)
    k = cam.f / (z + cam.z0) * long / 100
    return f"translate({f(px)} {f(py)}) scale({-k if flip else k:.3f} {k:.3f})"


def lights(cam, points, color, size, opacity=1):
    """Rows of ground lights, smaller with the distance. Two soft rings around each make its glow."""
    out = {}
    for x, z in points:
        px, py = cam.at(x, z)
        if -20 < px < W + 20:
            out.setdefault(min(6, max(.8, round(size * cam.down(z) / 60 * 2) / 2)), []).append(f"M{f(px)} {f(py)}h0")
    return "".join(f"<path id='{color[1:]}{i}' d='{''.join(d)}'/>".join(("<defs>", "</defs>")) + "".join(f"<use href='#{color[1:]}{i}' stroke='{color}' stroke-width='{s * k:.1f}' opacity='{opacity * a:.2f}'/>" for k, a in ((4.5, .08), (2.6, .2), (1, 1)))
                   for i, (s, d) in enumerate(out.items()))


SKY = fade("sky", ((0, "#050A1A"), (.35, "#0B1B40"), (.68, "#1E4178"), (.88, "#5E7FAE"), (1, "#E9A876")))
DEFS = ("<defs>" + SKY + HULL + fade("ground", ((0, "#4D5E7E"), (.07, "#26385A"), (.3, "#15233C"), (1, "#0A1220"))) + fade("wet", ((0, "#FFC98A", .6), (1, "#FFC98A", .08))) + fade("far", ((0, "#0A1322", 0), (1, "#1E4178", .22)))
        + "<filter id='smear' x='-5%' y='-5%' width='110%' height='120%'><feGaussianBlur stdDeviation='2 12'/></filter>" + glow("flood", "#FFE9C4") + glow("sun", "#FF9A5A", ((0, .75), (.45, .22), (1, 0))) + glow("red", "#FF4B3A") + glow("dot", "#DDF3FF") + "</defs>")


def outside():
    cam, hor = CAM, CAM.hor
    joints = "".join(cam.path([(x, -1), (x, 90)], False) for x in range(-60, 61, 6)) + "".join(cam.path([(-70, z), (70, z)], False) for z in (1, 4, 8, 13, 19, 26, 34, 44))
    rings = "".join(f"<path d='{cam.path(ring(m, -78, 78, 4), False)}' stroke-dasharray='{f(cam.down(m) / 6)} {f(cam.down(m) / 9)}' stroke-width='{f(max(1, cam.down(m) / 36))}'/>" for m in (10, 20, 30, 40))
    numbers = "".join(f"<g transform='translate({f(cam.at(0, m)[0] + 14 + 52 * cam.down(m) / 95)} {f(cam.at(0, m)[1] + cam.down(m) * .15 + 2)}) scale({cam.down(m) / 60:.2f} {cam.down(m) / 150:.2f})'><text text-anchor='middle' font-size='26' style='fill:{role('paint')}' font-weight='600'>{m} min</text></g>" for m in (10, 20, 30))
    streaks = "".join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' fill='{c}' opacity='{o}'/>" for x, y, rx, ry, c, o in ((300, 168, 420, 7, "#0B1B40", .5), (820, 186, 360, 5, "#0B1B40", .45), (1180, 150, 320, 8, "#0B1B40", .5), (560, 206, 460, 4, "#F3B184", .3), (1080, 214, 340, 3, "#F3B184", .35), (200, 212, 240, 3, "#F7C09A", .35)))
    rng = random.Random(4)
    town = "".join(f"M{rng.randint(440, 1440)} {hor - rng.randint(0, 5)}h0" for _ in range(70))
    tower = f"<path d='M1004 {hor}l3 -42h-5l-3 -13h24l-3 13h-5l3 42z' fill='#0B1528'/><path d='M1000.5 {hor - 52}h21l-1.6 7h-17.800z' fill='#FFD9A0' opacity='.85'/><path d='M1011 {hor - 55}v-12' stroke='#0B1528' stroke-width='1.5'/>".replace("800z", "8z")
    puddles = "".join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' fill='#6F93C4' opacity='{o}'/>" for x, y, rx, ry, o in ((250, 352, 170, 9, .13), (930, 338, 150, 6, .14), (470, 404, 210, 12, .1), (1240, 384, 190, 12, .12), (720, 298, 120, 4, .14)))
    blink = lambda x, y, r, d: f"<g transform='translate({f(x)} {f(y)})'><circle class='lamp' r='{r}' fill='url(#red)' style='animation-delay:{d}s'/></g>"
    ax, ay = cam.at(17, 34)
    body = (f"{DEFS}<rect width='{W}' height='{hor + 2}' fill='url(#sky)'/><ellipse cx='300' cy='{hor}' rx='620' ry='96' fill='url(#sun)'/>{stars(7, 90, 60, 1400, 58, 190)}{streaks}"
            f"<path d='M0 {hor}V{hor - 8}Q180 {hor - 20} 420 {hor - 9}T900 {hor - 11}T1440 {hor - 7}V{hor}Z' fill='#13233F'/><path class='r' d='{town}' stroke='#FFD9A0' stroke-width='1.3' opacity='.8'/>{tower}"
            f"<rect y='{hor}' width='{W}' height='{H - hor}' fill='url(#ground)'/><ellipse cx='300' cy='{hor + 2}' rx='560' ry='46' fill='url(#sun)' opacity='.5'/>{puddles}"
            f"<path d='{joints}' fill='none' style='stroke:{role('joint')}' stroke-width='1' opacity='.55'/>"
            f"<g class='r'>{lights(cam, [(s * 38, z) for s in (-1, 1) for z in range(6, 150, 6)], '#4F8DFF', 2.6)}{lights(cam, [(x, 92) for x in range(-84, 85, 4)], '#FFF3D6', 4.4)}{lights(cam, [(x, 70) for x in range(-66, 67, 5)], '#4F8DFF', 3.2)}</g>"
            f"{wall(cam, -15, 5, 58, 4.6, 11)}{mast(cam, -9, 90)}{mast(cam, 31, 62)}{mast(cam, 24, 22)}{mast(cam, 4, 84)}"
            f"{jet()}".replace("<g id='jet'>", "<defs><g id='jet'>") + "</defs>"
            f"<use href='#jet' transform='{place(cam, 6, 74, 19)}'/><use href='#jet' transform='{place(cam, 46, 58, 19, True)}'/><use href='#jet' transform='{place(cam, 17, 34, 19)}'/><use href='#jet' transform='{place(cam, -13.5, 48, 12)}'/>"
            f"<path d='{cam.path([(-.06, 0), (-.06, 60), (.06, 60), (.06, 0)])}' style='fill:{role('paint')}' opacity='.75'/><g style='fill:none;stroke:{role('paint')}' opacity='.5'>{rings}</g><g opacity='.8'>{numbers}</g>"
            # signs of life: beacons, the tower light, an approach far away
            f"{blink(ax + 180, ay - 60, 9, 0)}{blink(1011, hor - 68, 8, .7)}{blink(*cam.at(13.6, 74, 1.6), 6, 1.1)}"
            f"<g transform='translate(1090 96)'><g class='cruise' style='--dx:-420px;--dy:118px'><circle r='13' fill='url(#dot)'/><circle r='1.6' fill='#FFFFFF'/></g></g>")
    return svg(W, 520, body)


# The cockpit in front of it --------------------------------------------------------
DIAL = (632, 706, 188)
SMALL = ((936, 622, "Boards"), (1128, 622, "Doors close"), (1320, 622, "Next flight"))
RS = 88  # radius of a small instrument
LAMPS = ((852, 736), (1136, 736), (852, 812), (1136, 812))
LEFT = "M108 64Q104 56 114 56H892Q902 56 904 64L950 452Q952 470 936 470H40Q22 470 26 452Z"
RIGHT = "M962 64Q961 56 970 56H1404Q1414 56 1416 64L1440 120V470H1024Q1010 470 1008 456Z"
SIDE = "M0 108L60 56H76Q84 56 82 66L14 470H0Z"


def cockpit():
    x, y, r = DIAL
    shield = "M0 462Q160 446 632 444T1440 462V516H0Z"
    panel = f"<rect y='510' width='{W}' height='390' fill='url(#pan)'/><path d='M0 510.5H{W}' stroke='#03050A' stroke-width='3'/><path d='M0 513H{W}' stroke='#3A4A60' stroke-width='1' opacity='.7'/>"
    seams = "<path d='M426 516V900M838 516V900' stroke='#05080D' stroke-width='2'/><path d='M428 516V900M840 516V900' stroke='#33435A' stroke-width='1' opacity='.6'/>"
    lcd = "".join(f"<rect x='{x0}' y='458' width='176' height='44' rx='4' fill='#04070B' stroke='url(#rim2)' stroke-width='1.5'/>" for x0 in (860, 1046, 1232))
    lamps = "".join(f"<rect x='{a}' y='{b}' width='272' height='64' rx='5' fill='url(#rim)'/><rect x='{a + 3}' y='{b + 3}' width='266' height='58' rx='3' fill='#05080D'/>" for a, b in LAMPS)
    return svg(W, H, f"<defs>{STEEL}{fade('shell', ((0, '#05080E'), (.5, '#0B1018'), (1, '#10161F')))}{fade('leather', ((0, '#222C3A'), (.2, '#10161F'), (1, '#070A10')))}{fade('mirror', ((0, '#5FE0F2', 0), (1, '#5FE0F2', .05)))}</defs>"
        f"<path fill-rule='evenodd' d='M0 0H{W}V500H0Z{LEFT}{RIGHT}{SIDE}' fill='url(#shell)'/><g fill='none' stroke='#4C6184' stroke-width='1.4' opacity='.75'><path d='{LEFT}'/><path d='{RIGHT}'/><path d='{SIDE}'/></g><g fill='none' stroke='#000' stroke-width='5' opacity='.5'><path d='{LEFT}'/><path d='{RIGHT}'/></g>"
        # the post has a lit side, two bolts; the instruments shine faintly in the lower glass
        f"<path d='M918 60L968 462' stroke='#33445C' stroke-width='2' opacity='.8'/><path d='M948 60L996 462' stroke='#05080D' stroke-width='6' opacity='.8'/>{screw(930, 92, 60)}{screw(973, 418, 20)}"
        f"<path d='M470 452Q632 372 794 452Z' fill='url(#mirror)'/><path d='M120 62L420 62L250 452H60Z' fill='#BFD6FF' opacity='.025'/><path d='M1120 62H1200L1290 452H1180Z' fill='#BFD6FF' opacity='.03'/>"
        f"<path d='{shield}' fill='url(#leather)'/><path d='M0 462Q160 446 632 444T1440 462' fill='none' stroke='#8195B4' stroke-width='1.4' opacity='.8'/><path d='M0 468Q160 452 632 450T1440 468' fill='none' stroke='#4B5B70' stroke-width='1' stroke-dasharray='5 4' opacity='.7'/>"
        f"{panel}{seams}{overhead()}"
        f"{well(22, 458, 396, 44)}{well(436, 458, 392, 44)}{lcd}"
        f"{screen(16, 528, 400, 356)}{words(40, 564, 'Still on the way', 'title')}<path d='M36 806H396' style='stroke:{role('line')}'/><circle cx='44' cy='826' r='4' style='fill:{role('green')}'/><circle cx='60' cy='826' r='4' style='fill:{role('amber')}'/>{words(76, 830, 'One light is one passenger. Green boards, amber misses.', 'small', 'muted')}<path d='M38 848q14 -6 28 0' style='fill:none;stroke:{role('cyan')}' stroke-width='2'/>{words(76, 852, 'The taxi light reaches as far as the chosen wait.', 'small', 'muted')}"
        f"{bezel(x, y, r)}{ticks(x, y, 148, 14, 10, 6, 161, 15)}{screw(x - 168, y - 168)}{screw(x + 168, y - 168, 70)}{screw(x - 168, y + 168, 10)}{screw(x + 168, y + 168, 50)}"
        + "".join(bezel(a, b, RS, 11) for a, b, _ in SMALL) + lamps + "".join(screw(a, b, (a + b) % 180) for a, b in ((1422, 530), (856, 530), (1032, 530), (1224, 530), (856, 718), (1422, 718))))


# What the choice redraws outside ---------------------------------------------------
MADE = "Walkers[Short] <= __h"
LATE = "0.2 + 0.035 * Walkers[Short]"
COAT = "M-5 -78C-11 -77 -14 -73 -14 -66L-16 -43C-16 -40 -12 -39 -12 -43L-10 -58L-11 -33H11L10 -58L12 -43C12 -39 16 -40 16 -43L14 -66C14 -73 11 -77 5 -78Z"
LEGS = ("M-10 -34L-9 -3L-13 0H-4L-1 -28L3 -8L2 -5H9L10 -34Z", "M-10 -34L-5 -8L-7 -5H0L1 -28L4 -3L3 0H12L8 -3L10 -34Z", "M-10 -34L-9 0H-2L0 -29L2 0H9L10 -34Z")
PEOPLE_LOOK = (("#5B7396", "#2A3246", "#E9BE97", "#2B1E18", 0), ("#A9573F", "#3A3340", "#C78F66", "#1B1412", 1), ("#D8C3A0", "#4A4B57", "#F0CBA8", "#6B4A2E", 2), ("#3F6E66", "#262C3C", "#8E5F42", "#120E0D", 1), ("#7D6A9A", "#33303F", "#E5B48C", "#3A2A20", 0))
CASE = ("M19 -27h12v25h-12zM22 -27v-15h6v15", "M-32 -25h12v23h-12zM-29 -25v-17h6v17", "", "M19 -27h12v25h-12zM22 -27v-15h6v15", "")


def figures():
    """Five passengers walking towards us, in the light and by night. Unit: 100 is the height. The face of the coat turned to the aircraft catches the light."""
    out = f"<path id='coat' d='{COAT}'/>"
    for i, ((coat, legs, skin, hair, step), case) in enumerate(zip(PEOPLE_LOOK, CASE, strict=True), 1):
        shape = lambda c, l, s, h, bag, d=LEGS[step], case=case: (f"<path d='{case}' fill='{bag}' stroke='{bag}'/>" if case else "") + f"<path d='{d}' fill='{l}'/><use href='#coat' fill='{c}'/><circle cy='-86.5' r='6.4' fill='{s}'/><path d='M-6.8 -87C-8 -96 8 -96 6.8 -87C4 -91 -4 -91 -6.8 -87Z' fill='{h}'/>"
        out += (f"<g id='l{i}'><path d='M-13 2L-10 60H10L13 2Z' fill='{coat}' opacity='.28'/><ellipse rx='22' ry='3.5' opacity='.5'/>{shape(coat, legs, skin, hair, '#6E5844')}<path d='M-5 -78C-11 -77 -14 -73 -14 -66L-15 -50L-9 -60L-10 -34H0V-78ZM-6 -87A6 6 0 0 0 0 -80V-89H-6Z' fill='#FFE9BE' opacity='.6'/></g>"
                f"<g id='d{i}'><path d='M-11 2L-8 44H8L11 2Z' fill='#FFB43A' opacity='.09'/><ellipse rx='20' ry='3' opacity='.4'/>{shape('#24375A', '#16233C', '#3C5070', '#101A2C', '#1A2945')}</g>")
    return out


_on = lambda table: f"FILTER ( {table}, {table}[Departure] = __d )"
_person = (f"<g transform='translate({N('Walkers[X]')} {N('Walkers[Y]')}) scale({N('Walkers[Size]')} {N('Walkers[Size]')})'><use href='{S(f'IF ( {MADE}, {chr(34)}#l{chr(34)}, {chr(34)}#d{chr(34)} )')}{S('Walkers[Pose]')}' class='light' style='{after(LATE)}'/>"
           f"<use href='{S(f'IF ( {MADE}, {chr(34)}#g{chr(34)}, {chr(34)}#a{chr(34)} )')}'/></g>").replace("KR.Svg.Num ( 0 + ( Walkers[Size] ) )", 'FORMAT ( Walkers[Size], "0.000", "en-US" )')
_made = "Connections[Minutes short] <= __h"
_tx, _hx, _hy = (f"MINX ( FILTER ( Tags, Tags[Inbound] = Connections[Inbound] ), Tags[{c}] )" for c in ("Tag x", "Head x", "Head y"))
_city = "MINX ( FILTER ( Tags, Tags[Inbound] = Connections[Inbound] ), Tags[City] )"
_hue = tone(_made, "green", "amber")
TAG_Y = 112
_tag = (f"<g class='light' style='{after('0.5 + 0.05 * Connections[Order]')}'><path d='M{N(_tx)} {TAG_Y + 38}L{N(_hx)} {N(_hy)}' style='stroke:{_hue}' stroke-width='1' opacity='.8'/><circle cx='{N(_hx)}' cy='{N(_hy)}' r='2.2' style='fill:{_hue}'/>"
        f"<g transform='translate({N(_tx)} {TAG_Y})'><rect x='-58' width='116' height='38' rx='5' fill='#060B15' fill-opacity='.86' style='stroke:{_hue}' stroke-opacity='.65'/>"
        + words(0, 16, T(f'{_city} & ", " & Connections[Connecting passengers]'), "body", bold=True, anchor="middle") + words(0, 31, T(f'IF ( {_made}, "boards", ( Connections[Minutes short] - __h ) & " min too late" )'), "small", _hue, anchor="middle") + "</g></g>")
LINE1 = ('VAR __who = IF ( __all = 1, "late passenger", "late passengers" ) VAR __line1 = IF ( __h = 0, "Leave on time: all " & __all & " " & __who & " miss the flight.", "Wait " & __h & " minutes: " & '
         'IF ( __made = 0, "none of the " & __all & " " & __who & " boards.", IF ( __miss = 0, "all " & __all & " " & __who & " board.", __made & " of " & __all & " " & __who & IF ( __made = 1, " boards.", " board." ) ) ) ) ')
LINE2 = (f'VAR __line2 = __d & " to " & __city & ". " & IF ( __h = __best, "This is the cheapest choice, " & {MAD("__cost")} & ".", IF ( __best = 0, "Leaving on time", "Waiting " & __best & " minutes" ) & " would cost " & {MAD("__cost - __low")} & " less." ) ')
APRON = svg(VIEW[2], VIEW[3], f"""<defs>{glow("ga", "#FFB43A", ((0, 1), (.2, .55), (1, 0)))}{glow("gg", "#62E08A", ((0, 1), (.2, .5), (1, 0)))}
<linearGradient id='side' gradientUnits='userSpaceOnUse' x1='{CAM.cx - 660}' x2='{CAM.cx + 660}'>{"".join(f"<stop offset='{o}' stop-color='#FFC873' stop-opacity='{a}'/>" for o, a in ((0, 0), (.2, .17), (.38, .33), (.62, .33), (.8, .17), (1, 0)))}</linearGradient>
<radialGradient id='pool' gradientUnits='userSpaceOnUse' cx='0' cy='0' r='1' gradientTransform='translate({CAM.cx} {f(CAM.hor + 210 - VIEW[1])}) scale(560 190)'><stop offset='0' stop-color='#FFEFC9' stop-opacity='.62'/><stop offset='.5' stop-color='#FFDFA0' stop-opacity='.26'/><stop offset='1' stop-color='#FFE3B0' stop-opacity='0'/></radialGradient>{figures()}
<g id='a'><circle cx='10' cy='-60' r='34' fill='url(#ga)'/><circle cx='10' cy='-60' r='6' fill='#FFF1D0'/></g><g id='g'><circle cx='10' cy='-60' r='26' fill='url(#gg)'/><circle cx='10' cy='-60' r='6' fill='#E9FFF0'/></g></defs>
{each("FILTER ( Beam, Beam[Minute] <= __h )", f"<g class='light' style='{after('0.03 * Beam[Minute]')}' ><path d='{S('Beam[Band]')}' fill='url(#side)'/><path d='{S('Beam[Band]')}' fill='url(#pool)'/></g>", "Beam[Minute]")}
{each("FILTER ( Beam, Beam[Minute] = __h )", f"<g class='light' style='{after('0.04 * __h')}'><path d='{S('Beam[Edge]')}' style='fill:none;stroke:{role('cyan')}' stroke-width='6' opacity='.2'/><path d='{S('Beam[Edge]')}' style='fill:none;stroke:{role('cyan')}' stroke-width='1.8'/></g>")}
{each(_on("Walkers"), _person, "Walkers[Y]")}
{each(_on("Connections"), _tag)}
<g class='up'>{words(124, 48, T("__line1"), "head")}</g><g class='up' style='animation-delay:.12s'>{words(126, 76, T("__line2"), "lead", "steel")}</g>
""", ONE + PEOPLE + COST + f"VAR __city = MINX ( FILTER ( Gates, Gates[Departure] = __d ), Gates[City] ) {LINE1}{LINE2}")


# The instruments ---------------------------------------------------------------------
BASE, LONG = 68, 62  # foot of a blade and the longest blade, from the hub
_a = f"( {START} + {TURN} * Hold[Minutes] )"
_len = lambda m, long=LONG: f"{long} * DIVIDE ( CALCULATE ( {m}, Departures[Departure] = __d ), __max, 0 )"


def blades(base, long, wide):
    """Nine costs on the dial, one blade for each wait: waiting in steel, new tickets in amber, from the hub outwards."""
    w, t = _len("[Holding cost]", long), _len("[Rebooking cost]", long)
    rect = lambda top, tall, hue: f"<rect x='{-wide / 2:g}' y='{N(top)}' width='{wide}' height='{N(tall)}' style='fill:{role(hue)}'/>"
    return (f"<g transform='rotate({N(_a)})' opacity='{S('IF ( Hold[Minutes] = __h, ' + chr(34) + '1' + chr(34) + ', ' + chr(34) + '.6' + chr(34) + ' )')}'><g class='rise' style='{after('0.03 * Hold[Minutes] / 5')}'>" + rect(f"-{base} - {w}", w, "steel-2") + rect(f"-{base} - {w} - {t}", t, "amber") + "</g></g>")


def bug(r, value, hue, wide=12, tall=15):
    """Marker of the computed target: two blocks around the tick, as the heading bug of a compass."""
    return f"<g style='transform:rotate({N(f'{START} + {TURN} * {value}')}deg)'><path d='M{-wide} {-r}h5v{tall}h-5zM{wide} {-r}h-5v{tall}h5z' style='fill:{role(hue)}'/></g>"


NEEDLE = lambda r0, r1, w: f"<g class='swing' style='transform:rotate({N(f'{START} + {TURN} * __h')}deg)'><path d='M{-w} {-r0}L-.8 {-r1}H.8L{w} {-r0}Z' fill='#FFFFFF' stroke='#05080D' stroke-width='1'/><path d='M0 {-r1 - 3}l-8 14h16z' style='fill:{role('cyan')}' stroke='#05080D'/></g>"
MAX = "VAR __max = MAXX ( ALL ( Hold[Minutes] ), CALCULATE ( [Disruption cost], Departures[Departure] = __d ) ) "
GAUGE = svg(384, 384, f"""<defs>{STEEL}</defs><g transform='translate(192 192)'>{each("ALL ( Hold[Minutes] )", blades(BASE, LONG, 22), "Hold[Minutes]")}
<circle r='{BASE - 4}' fill='url(#face)' stroke='#2B3B52'/>{bug(149, '__best', 'magenta')}{NEEDLE(BASE - 8, 130, 3)}
<circle r='58' fill='#070B12' stroke='#2B3B52'/>{words(0, -30, "Cost, MAD", "small", "muted", anchor="middle")}<text y='6' text-anchor='middle' font-size='28' class='thin' letter-spacing='-.5'>{T(NUM("__cost"))}</text>{words(0, 30, T('"at " & __h & " min"'), "body", "cyan", True, "middle")}
{words(0, 98, "Cheapest", "small", "muted", anchor="middle")}{words(0, 117, T('__best & " min"'), "title", "magenta", anchor="middle")}<rect x='-76' y='136' width='9' height='9' style='fill:{role('amber')}'/>{words(-62, 144.5, "New tickets", "cap", "muted")}<rect x='18' y='136' width='9' height='9' style='fill:{role('steel-2')}'/>{words(32, 144.5, "Waiting", "cap", "muted")}</g>{shine(192, 192, 168)}""", ONE + COST + MAX)

_seg = lambda: "GENERATESERIES ( 1, __all, 1 )"
_turn = lambda n, total: f"-130 + 260 * ( {n} - 0.5 ) / MAX ( 1, {total} )"
_cx = lambda i: SMALL[i][0] - 840
_cy = SMALL[0][1] - 520
HAND = lambda deg, long, w, hue="#FFFFFF": f"<g style='transform:rotate({N(deg)}deg)'><path d='M{-w} 8L-.7 {-long}H.7L{w} 8Z' fill='{hue}' stroke='#05080D' stroke-width='.8'/></g>"
DIAL_LATE = lambda m: f"-130 + 6.5 * {m}"  # small dial: 40 minutes in 260 degrees


def lamp(i, test, hue, number, label):
    """A legend that lights up when its state is true."""
    x, y = LAMPS[i][0] - 840, LAMPS[i][1] - 520
    lit = tone(test, hue, "subtle")
    return (f"<rect x='{x + 3}' y='{y + 3}' width='266' height='58' rx='3' style='fill:{lit}' opacity='{S(f'IF ( {test}, {chr(34)}.16{chr(34)}, {chr(34)}.05{chr(34)} )')}'/><rect x='{x + 3}' y='{y + 3}' width='4' height='58' style='fill:{lit}'/>"
            + f"<text x='{x + 20}' y='{y + 41}' font-size='25' class='thin' letter-spacing='-.5' style='fill:{lit}'>{T(number)}</text>" + words(x + 256, y + 38, T(label), "body", "ink", anchor="end"))


LATE_ARC = 'IF ( __late > 0, "1", ".3" )'
CLUSTER = svg(600, 376, f"""<g transform='translate({_cx(0)} {_cy})'>{each(_seg(), f"<g transform='rotate({N(_turn('[Value]', '__all'))})'><rect class='light' x='{N('-0.5 * MIN ( 9, 250 / MAX ( 1, __all ) )')}' y='-70' width='{N('MIN ( 9, 250 / MAX ( 1, __all ) )')}' height='15' rx='1' style='fill:{tone('[Value] <= __made', 'green', 'amber')};{after('0.012 * [Value]')}'/></g>")}
<text y='6' text-anchor='middle' font-size='34' class='thin'>{T('"" & __made')}</text>{words(0, 25, T('"of " & __all')  , "small", "muted", anchor="middle")}{words(0, 58, "Board", "small", "ink", True, "middle")}</g>
<g transform='translate({_cx(1)} {_cy})'>{"".join(f"<path d='M0 -70v{9 if m % 3 == 0 else 5}' stroke='#F1F5F9' stroke-width='{2 if m % 3 == 0 else 1}' transform='rotate({30 * m})'/>" for m in range(12) if not 4 < m < 8)}
{each("FILTER ( GENERATESERIES ( 1, 40, 1 ), [Value] <= __h )", f"<path class='light' d='M0 -64v-6' style='stroke:{role('cyan')};{after('0.02 * [Value]')}' stroke-width='5' transform='rotate({N('6 * ( __t - __h + [Value] - 0.5 )')})'/>")}
{HAND("0.5 * __t", 36, 3.4)}{HAND("6 * __t", 56, 2.6)}<circle r='4.5' fill='#C6D3E2'/><g transform='translate(0 {N('IF ( __mm > 20 && __mm < 40, -52, 0 )')})'><rect x='-28' y='15' width='56' height='24' rx='3' fill='#04070B' stroke='#2B3B52'/>{words(0, 32.5, T("__close"), "title", "cyan", anchor="middle")}</g><rect x='-35' y='46' width='70' height='16' rx='3' fill='#080D15'/>{words(0, 58, "Doors close", "small", "ink", True, "middle")}</g>
<g transform='translate({_cx(2)} {_cy})'>{when("__next > 0", f"<path d='{arc(64, -130, 130)}' style='fill:none;stroke:{role('amber')}' stroke-width='9' opacity='{S(LATE_ARC)}'/>" + each("FILTER ( GENERATESERIES ( 1, 40, 1 ), [Value] <= __buffer )", f"<path d='M-3.8 -64h7.6' style='stroke:{role('green')}' stroke-width='9' transform='rotate({N(DIAL_LATE('( [Value] - 0.5 )'))})'/>") + f"<g style='transform:rotate({N(DIAL_LATE('__h'))}deg)'><path d='M-3 -30L-.7 -70H.7L3 -30Z' fill='#FFFFFF' stroke='#05080D' stroke-width='.8'/></g>", f"<path d='{arc(64, -130, 130)}' style='fill:none;stroke:{role('line')}' stroke-width='9'/>")}
<text y='6' text-anchor='middle' font-size='{S('IF ( __next = 0, "22", "30" )')}' class='thin' style='fill:{tone('__late > 0', 'amber', 'ink')}'>{T('IF ( __next = 0, "None", IF ( __late > 0, "+" & __late, "0" ) )')}</text>{words(0, 24, T('IF ( __next = 0, "booked", "min late" )'), "small", "muted", anchor="middle")}{words(0, 58, "Next flight", "small", "ink", True, "middle")}</g>
{"".join(shine(_cx(i), _cy, RS - 11) for i in range(3))}
{lamp(0, "__miss > 0", "amber", '"" & __miss', 'IF ( __miss = 1, "person misses the flight", "people miss the flight" )')}
{lamp(1, "__h > 0", "steel", f'IF ( __h = 0, "0", {NUM("__board")} )', '"bookings delayed, this flight"')}
{lamp(2, "__late > 0", "amber", f'IF ( __late > 0, {NUM("__next")}, "0" )', 'IF ( __next = 0, "nobody on a later flight", "bookings delayed, next flight" )')}
{lamp(3, "__cost < __zero", "green", f'IF ( __cost <= __zero, {NUM("__zero - __cost")}, "+" & {NUM("__cost - __zero")} )', 'IF ( __h = 0, "MAD, leaving on time", IF ( __cost <= __zero, "MAD saved by waiting", "MAD lost by waiting" ) )')}""",
    ONE + PEOPLE + COST + NEXT + CLOCK + "VAR __board = " + "COALESCE ( CALCULATE ( SUM ( Departures[Onboard] ), Departures[Departure] = __d ), 0 )")

_lcd = lambda x, label, dax, hue: words(x + 10, 15, label, "cap", "muted") + f"<text x='{x + 166}' y='35' text-anchor='end' font-size='18' style='fill:{role(hue) if '{{' not in hue else hue}' class='b'>{T(dax)}</text>"
READOUT = svg(552, 48, _lcd(0, T('"This wait, MAD"'), NUM("__cost"), "cyan") + _lcd(186, T('"Leave on time, MAD"'), NUM("__zero"), "ink") + _lcd(372, T('"Cheapest, " & __best & " min"'), NUM("__low"), "magenta"), ONE + COST)

CARDS = {"Card outside": outside(), "Card cockpit": cockpit(), "Card apron": APRON, "Card gauge": GAUGE, "Card cluster": CLUSTER, "Card readout": READOUT}
MEASURES = {"Outcome": ('IF ( ISBLANK ( [Connecting passengers] ), BLANK (), IF ( [Missed at hold] = 0, "Boards", "Misses" ) )', None), "City": ("MINX ( FILTER ( Tags, Tags[Inbound] = SELECTEDVALUE ( Connections[Inbound] ) ), Tags[City] )", None)}
COLORS = {"Color outcome": kit.color([('[Outcome] = "Boards"', "green")], "amber")}


def page(b, grid):
    x, y, _ = DIAL
    p, n = start(b, 0, grid, (("Card outside", (0, 0, W, 520), "The apron at the blue hour, seen from the captain's seat"), ("Card apron", VIEW, "Late passengers on the apron. The taxi light reaches as far as the chosen wait, and whoever stands in it boards"),
                              ("Card cockpit", (0, 0, W, H), "Windscreen frame, glareshield and instrument panel"), ("Card gauge", (x - 192, y - 192, 384, 384), "Dial of the cost of each wait from 0 to 40 minutes, with the chosen and the cheapest one"),
                              ("Card cluster", (840, 520, 600, 376), "Passengers who board, time the doors close, delay of the next flight, and four legends"), ("Card readout", (860, 456, 552, 48), "Cost of the chosen wait, of leaving on time, and of the cheapest wait")))
    choose_flight(b, p, 26, 462, 388, 36)
    choose_wait(b, p, 440, 462, 384, 36)
    m, col = b.measure, lambda t, c: b.projection("Column", t, c)
    left = {"left": True}
    table = n.table("late", (30, 576, 372, 220), [(col("Connections", "Inbound"), "Flight", 92, left), (m("City"), "City", 92, left), (m("Connecting passengers"), "People", 62), (col("Connections", "Minutes short"), "Min short", 74), (m("Outcome"), "At this wait", 88, {"color": "Color outcome"})],
            (col("Connections", "Minutes short"), "Ascending"), "Late passengers by inbound flight, minutes short and outcome at the chosen wait")
    p.visuals[-1]["visual"]["objects"]["grid"][0]["properties"]["rowPadding"] = b.lit("8D")
    quiet(p, table)
    return p


assert DEPARTURE and lab and polar
