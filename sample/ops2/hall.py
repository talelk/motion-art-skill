"""The place: a station hall with high windows, the fascia that carries the controls, and the aluminium case every board hangs in."""
import random

from flaps import NAMES, H, W
from frame import picture, slicer
from kit import blank
from native import Native
from system import N, S, role, svg, text, words

FASCIA = 60
TABS, THEME = (560, 12, 320, 36), (1268, 12, 148, 36)
DEFS = (f"<linearGradient id='wall' x2='.3' y2='1'><stop style='stop-color:{role('wall')}'/><stop offset='1' style='stop-color:{role('wall-low')}'/></linearGradient>"
        f"<linearGradient id='fa' x2='0' y2='1'><stop style='stop-color:{role('fascia')}'/><stop offset='1' style='stop-color:{role('fascia-low')}'/></linearGradient>"
        f"<linearGradient id='al' x2='0' y2='1'><stop style='stop-color:{role('metal-hi')}'/><stop offset='.12' style='stop-color:{role('metal')}'/><stop offset='.8' style='stop-color:{role('metal')}'/><stop offset='1' style='stop-color:{role('metal-low')}'/></linearGradient>"
        f"<linearGradient id='rod'><stop style='stop-color:{role('metal-low')}'/><stop offset='.35' style='stop-color:{role('metal-hi')}'/><stop offset='1' style='stop-color:{role('metal-low')}'/></linearGradient>"
        f"<linearGradient id='pl' x2='0' y2='1'><stop style='stop-color:{role('plate')}'/><stop offset='1' style='stop-color:{role('plate-low')}'/></linearGradient>"
        f"<linearGradient id='ray' x2='.4' y2='1'><stop style='stop-color:{role('sun')};stop-opacity:.95'/><stop offset='1' style='stop-color:{role('sun')};stop-opacity:.25'/></linearGradient>"
        "<filter id='soft' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='2.2'/></filter><filter id='cast' x='-10%' y='-15%' width='120%' height='140%'><feGaussianBlur stdDeviation='13'/></filter><filter id='near' x='-10%' y='-15%' width='120%' height='140%'><feGaussianBlur stdDeviation='4'/></filter>")


def wall(shift=0):
    """Limestone blocks and the light of three tall windows."""
    rng = random.Random(7)
    joints = "".join(f"M0 {y}H{W}" for y in range(150, H, 110)) + "".join(f"M{x + (90 if i % 2 else 0)} {y}v110" for i, y in enumerate(range(40, H, 110)) for x in range(0, W, 180))
    tint = "".join(f"M{x + (90 if i % 2 else 0)} {y}h180v110h-180z" for i, y in enumerate(range(40, H, 110)) for x in range(0, W, 180) if rng.random() < .22)
    panes = ""
    for k in range(3):
        x0 = 150 + shift + 440 * k
        for r in range(7):
            for c in range(3):
                x, y = x0 + c * 74 + r * 46, 66 + r * 104
                panes += f"M{x} {y}l66 14 43 92 -66 -14z"
    return (f"<rect width='{W}' height='{H}' fill='url(#wall)'/><path d='{tint}' style='fill:{role('joint')}' opacity='.07'/><path d='{joints}' style='fill:none;stroke:{role('joint')}' stroke-width='1.2' opacity='.3'/>"
            f"<path d='{joints}' transform='translate(1 1.2)' style='fill:none;stroke:{role('fascia')}' stroke-width='1' opacity='.3'/><path d='{panes}' fill='url(#ray)' filter='url(#soft)' opacity='.8'/>")


def fascia():
    """The enamel beam everything hangs from: name, tray of the tabs, tray of the hall light."""
    tray = lambda at: f"<rect x='{at[0]}' y='{at[1]}' width='{at[2]}' height='{at[3]}' rx='4' style='fill:{role('pit')}'/>"
    mark = (f"<g transform='translate(24 14)'><rect width='26' height='32' rx='3' style='fill:{role('flap')}'/><rect y='0' width='26' height='15.5' rx='3' style='fill:{role('flap-hi')}'/><path d='M13 6.500v19M6 10.500l7 -4 7 4' style='stroke:{role('yellow')}' stroke-width='2.600' fill='none'/><path d='M0 16H26' style='stroke:{role('pit')}' stroke-width='1.400'/></g>").replace("500", "5").replace(".600", ".6").replace(".400", ".4")
    return (f"<rect y='6' width='{W}' height='{FASCIA}' style='fill:{role('shade')}' opacity='.4' filter='url(#near)'/><rect width='{W}' height='{FASCIA}' fill='url(#fa)'/><path d='M0 {FASCIA - .5}H{W}' style='stroke:{role('metal-low')}'/><path d='M0 1H{W}' stroke='#fff' stroke-opacity='.5'/>"
            + mark + words(62, 28, "Operations board", "title") + words(62, 45, "Fictional airline, synthetic data", "small", "muted") + words(1252, 28, "November 2026", "body", "ink", True, "end") + words(1252, 45, "1 to 30, six routes from Casablanca", "cap", "muted", anchor="end") + tray(TABS) + tray(THEME))


def rod(x, y2):
    return f"<rect x='{x - 4}' y='{FASCIA}' width='8' height='{y2 - FASCIA}' fill='url(#rod)'/><rect x='{x - 13}' y='{y2 - 7}' width='26' height='9' rx='2' fill='url(#al)'/><rect x='{x - 11}' y='{FASCIA}' width='22' height='5' rx='1' fill='url(#al)'/>"


def case(x, y, w, h, edge=16, rods=()):
    """Aluminium case: shadow on the wall, bevelled frame, screws, dark pit."""
    screws = "".join(f"<g transform='translate({a:g} {b:g})'><circle r='3' style='fill:{role('metal-low')}'/><path d='M-2 -1.2L2 1.2' style='stroke:{role('metal-hi')}'/></g>" for a in (x + edge / 2, x + w - edge / 2) for b in (y + edge / 2, y + h - edge / 2))
    return (f"<rect x='{x + 14}' y='{y + 26}' width='{w}' height='{h}' rx='8' style='fill:{role('shade')}' opacity='.5' filter='url(#cast)'/><rect x='{x + 2}' y='{y + 5}' width='{w}' height='{h}' rx='6' style='fill:{role('shade')}' opacity='.45' filter='url(#near)'/>"
            + "".join(rod(r, y) for r in rods)
            + f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='5' fill='url(#al)'/><rect x='{x + .5}' y='{y + .5}' width='{w - 1}' height='{h - 1}' rx='4.5' fill='none' stroke='#fff' stroke-opacity='.55'/>"
            f"<rect x='{x + edge - 1.5}' y='{y + edge - 1.5}' width='{w - 2 * edge + 3}' height='{h - 2 * edge + 3}' rx='2' style='fill:{role('metal-low')}'/><rect x='{x + edge}' y='{y + edge}' width='{w - 2 * edge}' height='{h - 2 * edge}' rx='1.5' style='fill:{role('pit')}'/>"
            f"<path d='M{x + edge} {y + edge + 1}h{w - 2 * edge}' stroke='#000' stroke-width='3' opacity='.6'/>{screws}")


def plate(x, y, w, h, title, note="", rods=()):
    """Enamel sign for the smaller figures."""
    screws = "".join(f"<circle cx='{a}' cy='{b}' r='2.2' style='fill:{role('metal')};stroke:{role('metal-low')}' stroke-width='.8'/>" for a in (x + 10, x + w - 10) for b in (y + 10, y + h - 10))
    return (f"<rect x='{x + 8}' y='{y + 14}' width='{w}' height='{h}' rx='6' style='fill:{role('shade')}' opacity='.38' filter='url(#cast)'/>" + "".join(rod(r, y) for r in rods)
            + f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='6' fill='url(#pl)'/><rect x='{x + 3.5}' y='{y + 3.5}' width='{w - 7}' height='{h - 7}' rx='4' style='fill:none;stroke:{role('rim')}' stroke-width='1.2'/>{screws}"
            + words(x + 22, y + 32, title, "title") + (words(x + w - 22, y + 32, note, "small", "muted", anchor="end") if note else ""))


def field(xs, y, scale, x0):
    """A row of closed modules."""
    return f"<g transform='translate({x0:g} {y:g}) scale({scale:g})'>" + "".join(f"<use href='#F' x='{x:g}'/>" for x in xs) + "</g>"


def ground(body, shift=0, extra=""):
    closed = (f"<linearGradient id='u' x2='0' y2='1'><stop style='stop-color:{role('flap-hi')}'/><stop offset='1' style='stop-color:{role('flap')}'/></linearGradient><linearGradient id='w' x2='0' y2='1'><stop style='stop-color:{role('flap-low')}'/><stop offset='.45' style='stop-color:{role('flap')}'/><stop offset='1' style='stop-color:{role('flap-low')}'/></linearGradient>"
              "<g id='F' opacity='.8'><path d='M2 0H18L20 2V15.7H0V2z' fill='url(#u)'/><path d='M0 16.3H20V30L18 32H2L0 30z' fill='url(#w)'/><path d='M0 14.2H1.2V17.8H0zM18.8 14.2H20V17.8H18.8z'/></g>")
    return svg(W, H, f"<defs>{DEFS}{closed}{extra}</defs>{wall(shift)}{body}{fascia()}")


def lamps(w, h, x, y, step, rows, test, hue, quiet, variables):
    """Two signal lamps at the end of each row, blinking by turns where the DAX test holds. They blink for ever, so they have a small picture of their own."""
    off = "".join(f"<circle cx='{x}' cy='{y + step * i + dy:g}' r='4.5'/>" for i in range(rows) for dy in (9, 28))
    on = f"<g transform='translate({x} {N(f'{y} + {step} * Route[Line]')})' opacity='{S(f'IF ( {quiet}, {chr(34)}.3{chr(34)}, {chr(34)}1{chr(34)} )')}'><g class='fade' style='animation-delay:1.4s'><circle cy='9' r='4.5' class='lamp'/><circle cy='28' r='4.5' class='lamp late'/></g></g>"
    return svg(w, h, f"<g style='fill:{role('flap-hi')}'>{off}</g><g style='fill:{role(hue)}'>{S(f'CONCATENATEX ( ALL ( Route ), IF ( {test}, {text(on)}, {chr(34)}{chr(34)} ), {chr(34)}{chr(34)} )')}</g>", variables)


def start(b, name, grid, card):
    p = blank(b, name, grid, "canvas")
    picture(b, p, card, (0, 0, W, H), "Station hall and the empty boards", 0)
    n = Native(b, p)
    n.tabs((TABS[0] + 4, TABS[1] + 4, TABS[2] - 8, TABS[3] - 8), len(NAMES))
    p.visuals[-1]["visual"]["objects"]["shape"][0]["properties"]["rectangleRoundedCurve"] = b.lit("8L")
    slicer(b, p, "theme", (THEME[0] + 4, THEME[1] + 4, THEME[2] - 8, THEME[3] - 8), "Theme", "Theme", "Light", count=2, size=9, radius=3)
    return p, n

