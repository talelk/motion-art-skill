"""One single-aisle jet, drawn once in true profile and once in true plan, for every page.

Unit: 0.1 m. The nose is at x = 0, the tail cone ends at x = 376 and the axis of the fuselage is y = 0.
The proportions follow the published size of the A320: 37.6 m long, 34 m of wing, a body 4 m wide, a fin that ends 7.9 m above the axis.
One liberty: thirty windows on each side, one for each row of seats, a little larger than in life.
"""
import json
from pathlib import Path

from system import role

LOGO = json.loads((Path(__file__).resolve().parents[1] / "nouvelair/logo.json").read_text())
ROWS, FIRST, PITCH = 30, 66, 7.9  # rows of seats, x of the first one, distance between two
fill = lambda name: f"style='fill:{role(name)}'"


def logo(parts, colors):
    """Some parts of the airline's logo, in its own units: 192 by 33."""
    return "".join(f"<path d='{p['d']}' transform='translate({p['move'][0]} {p['move'][1]})' {fill(colors[p['part']])}/>" for p in LOGO["paths"] if p["part"] in parts)


def ramp(name, stops, across=False):
    """Linear gradient, from top to bottom or from left to right."""
    return f"<linearGradient id='{name}' {'' if across else "x2='0' y2='1'"}>" + "".join(f"<stop offset='{at}' style='stop-color:{role(c)}'/>" for at, c in stops) + "</linearGradient>"


BODY = "M0 5C0 0 7-4 18-8C24-12.5 31-17 41-19.2C48-20.6 54-20.7 62-20.7H262C300-20.7 342-18 374-11Q377.5-9 374-6C340 4 296 20.7 246 20.7H60C28 20.7 2 15 0 5Z"
FIN = "M266-20.5C280-21 287-23.5 292-28.5L339-76.5Q341.5-79 345-79H360.5Q364-79 363.4-75.6L352.5-14.5L330-17Z"
DEFS = (ramp("h", ((0, "hull-3"), (.09, "hull-1"), (.36, "hull-1"), (.58, "hull-2"), (.8, "hull-3"), (1, "hull-4"))) + ramp("f", ((0, "navy-2"), (.55, "navy"), (1, "navy")))
        + ramp("w", ((0, "wing-1"), (1, "wing-2"))) + ramp("e", ((0, "navy-2"), (.3, "navy-2"), (.62, "navy"), (1, "navy"))) + ramp("m", ((0, "hull-1"), (.5, "metal"), (1, "wing-3"))))


def profile(word=True):
    """The jet seen from its left side, in flight. The windows are closed: the page opens them with the figures."""
    thin = f"style='fill:none;stroke:{role('hull-line')}'"
    windows = "".join(f"M{FIRST + PITCH * i - 1.6:.1f}-8.4h3.2v4.6h-3.2z" for i in range(ROWS))
    fairings = "".join(f"<path d='M{x} {y}q8 -1 15 -5l3 -1.2q-5 7.6 -12 8.4q-5 .4 -6 -2.2z' {fill('wing-3')}/>" for x, y in ((150, 19.5), (166, 16.5), (181, 12.5)))
    return (
        f"<path d='M318-14L345-30Q348-31.6 350-31.4L356-31L352-13Z' {fill('wing-3')}/>"  # far tailplane
        f"<path d='{FIN}' fill='url(#f)'/><path d='M292-28.5L339-76.5Q341.5-79 345-79H350L299-27Q293-21 270-20.4Q286-22.6 292-28.5Z' {fill('sky')} opacity='.6'/><path d='M349-78.6L339.5-17' {thin} stroke-width='.35' opacity='.6'/>"
        f"<g transform='translate(312.5 -59.5) scale(.6)'>{logo(('sun', 'wave'), {'sun': 'yellow', 'wave': 'white'})}</g>"
        f"<path d='{BODY}' fill='url(#h)'/>"
        f"<path d='M108 18.6C120 24.6 134 25.8 150 25.8H184C200 25.8 212 22.6 222 18.9Q165 15 108 18.6Z' {fill('hull-4')}/><path d='M108 18.6C120 22 134 22.6 150 22.6H184C200 22.6 212 21 222 18.9Q165 13.6 108 18.6Z' {fill('hull-3')}/>"
        f"<path d='M372.5-10.6Q377-9 373-6.4L368-5Z' {fill('wing-3')}/>"  # exhaust of the auxiliary power unit
        f"<path d='M62-17.6H262C296-17.6 330-16 356-12.4' style='fill:none;stroke:{role('hull-1')}' stroke-width='1.6' opacity='.8'/>"
        f"<path d='M47-20V20M112-20.6V19M222-20.6V19M262-20.7V20M312-18.6V10' {thin} stroke-width='.25' opacity='.45'/>"
        f"<path d='M19.2-8.5L28.6-14.6Q30-15 30.2-13.8L31.4-9.4Q31.4-8.4 30-8.4ZM31.8-15.8L37-16.4Q38-16.4 38.1-15.4L38.6-9.6Q38.6-8.6 37.6-8.6L33.6-8.5ZM39.8-16L43.6-15.2Q44.8-14.8 44.9-13.6L45-11Q44.8-10 43.6-9.6L40.4-9Z' {fill('glass')}/><path d='M24-11.2L29-14.2L29.6-12.4ZM33-14.8L37-15.4L37.1-13.6Z' {fill('ice')} opacity='.7'/>"
        f"<path d='M50.5-12.4h7.2q1 0 1 1V5.4q0 1 -1 1h-7.2q-1 0 -1 -1V-11.4q0 -1 1 -1ZM302-12h6.6q1 0 1 1V5q0 1 -1 1h-6.6q-1 0 -1 -1V-11q0 -1 1 -1ZM150.6-11h12.4v13h-12.4z' {thin} stroke-width='.45'/><path d='M53-8.4h2.4v3.6h-2.4zM304-8.2h2.4v3.6h-2.4z' {fill('pane')}/>"
        f"<path d='{windows}' style='fill:{role('pane')};stroke:{role('hull-3')}' stroke-width='.5' stroke-linejoin='round'/>"
        + (f"<g transform='translate(66 -18.9) scale(.36)'>{lettering()}</g>" if word else "")
        + f"<path d='M126 18C156 24 190 18 210 10C200 18 184 21.4 160 21.4C146 21.4 134 20.6 126 18Z' {fill('hull-4')} opacity='.5'/>"  # shade of the wing on the body
        f"<path d='M311-8.8L349-13.4Q353-14 355.4-13.4L356.4-12.2L352-8.2C340-5.6 325-5.8 311-8.8Z' fill='url(#w)'/><path d='M311-8.8C325-5.8 340-5.6 352-8.2L356.4-12.2C345-9 326-8.4 311-8.8Z' {fill('wing-3')}/>"
        f"{fairings}<path d='M117 13.6C138 8.6 188 0 206-2.6L221-3.4C212 4 200 12 186 16.6C165 20.4 134 20 117 13.6Z' fill='url(#w)'/><path d='M117 13.6C134 20 165 20.4 186 16.6C200 12 212 4 221-3.4C204 4.4 180 11.6 160 14.2C142 16 128 15.4 117 13.6Z' {fill('wing-3')}/><path d='M126 13.2C150 9.6 186 3 206-.4' style='fill:none;stroke:{role('hull-1')}' stroke-width='.7' opacity='.8'/>"
        f"{winglet()}"
        f"<path d='M112 12.4L131 8.6C142 8.4 152 9.4 160 11.4L145 18Z' {fill('hull-3')}/>"  # pylon
        f"<g transform='translate(0 3)'><path d='M140 13.6L150 16.8L158 21.8L150 26.4L140 29.6Z' {fill('wing-3')}/><path d='M140 17L149 19.4L158 21.8L149 23.8L140 25.4Z' {fill('metal')}/>"
        f"<path d='M103 9.8Q98.4 21.6 103 33.4C116 36.2 131 34.6 142 29.8V13.6C131 8.8 116 7 103 9.8Z' fill='url(#e)'/><path d='M103 9.8Q98.4 21.6 103 33.4L107.4 34.1Q102.6 21.6 107.4 9.1Z' fill='url(#m)'/><path d='M110 12.4C120 10.8 130 11.8 140 15' style='fill:none;stroke:{role('ice')}' stroke-width='1.3' stroke-linecap='round' opacity='.65'/><path d='M126.5 8.6Q124.6 21 126.5 34.6' {thin} stroke-width='.35' opacity='.7'/>"
        f"<g transform='translate(110.5 17.4) scale(.15)'>{lettering('white')}</g></g>")


def winglet():
    return f"<path d='M205.6-2.5C214-4.6 219-14 222-27.6Q222.4-29.4 224-29.4H227.2Q228.6-29.4 228.4-27.8C226.8-14 224.6-7 221-3.3Z' {fill('navy-2')}/><path d='M205.6-2.5C214-4.6 219-14 222-27.6L224-29.4C222-14 216-5 209-2.7Z' {fill('sky')}/>"


def lettering(color="word"):
    """The name of the airline without its sign."""
    return f"<g transform='translate(-53 -8)'>{logo(('word',), {'word': color})}</g>"


HALF = "M111-19C116-21 119-23 122-26L197-167Q199-171.6 203.6-171.6L213.6-171Q215-170.6 214.4-169L186-64L187.5-18Z"
TAIL = "M311-11L346.6-61.4Q348-63.4 350.6-63.4L360-62.8Q361.6-62.6 361.2-61L353-8Z"
TUBE = "M0 0C0-7 9-14 27-18C39-19.7 52-19.75 60-19.75H250C300-19.75 345-9 374-2.5Q377 0 374 2.5C345 9 300 19.75 250 19.75H60C52 19.75 39 19.7 27 18C9 14 0 7 0 0Z"


def plan(body="url(#p)", detail=True):
    """The jet seen from above, nose to the left. Light comes from the top of the picture."""
    thin = f"style='fill:none;stroke:{role('wing-3')}' stroke-width='.4'"
    pod = f"<path d='M140-62L168-60.5V-54.5L140-53Z' {fill('wing-3')}/><path d='M103-66.5Q100.5-57.5 103-48.5C116-45.4 136-46.6 150-52L158-57.5L150-63C136-68.4 116-69.6 103-66.5Z' {fill('navy-2')}/><path d='M103-66.5Q100.5-57.5 103-48.5L106.5-48Q104-57.5 106.5-67Z' {fill('metal')}/><path d='M108-67Q128-67.6 148-61.4L152-59Q128-64 107-63.6Z' {fill('sky')} opacity='.75'/><path d='M107-51.4Q128-50.6 152-55.6L150-52C136-46.6 116-45.4 106.5-48Z' {fill('navy')} opacity='.7'/><path d='M126-68.3Q124.4-57.5 126-46.7' {thin}/>"
    lines = f"<path d='M133-41L198.6-164.5M172-18L180-64L206-168M186-64L206.8-140' {thin}/><path d='M150-62l36 -2.6M158-100l36 -2.6M176-134l28 -2M176-22L179-60M166-21L171-61M166-34h11M183-68L198-118M176-70L191-121M180-84h8M186-102h8' {thin}/>" if detail else ""
    half = f"{pod}<path d='{HALF}'/>{lines}<path d='M197-167Q199-171.6 203.6-171.6L213.6-171Q215-170.6 214.4-169L213-165.6L196-165Z' {fill('navy-2')}/><path d='{TAIL}'/>" + (f"<path d='M336-14L355.6-61.5' {thin}/>" if detail else "")
    return (f"<g {fill('wing-1')}>{half}</g><g transform='scale(1 -1)' {fill('hull-3')}>{half}</g><path d='{TUBE}' fill='{body}'/>"
            f"<path d='M284 0L330-1.5H362Q366 0 362 1.5H330Z' {fill('navy')}/><path d='M13-9.5L21-12.6L24.6-5.4L16-4.4ZM15.6-3.4L24.8-4.2V4.2L15.6 3.4ZM13 9.5L21 12.6L24.6 5.4L16 4.4Z' {fill('glass')}/>")


PLAN_DEFS = ramp("p", ((0, "hull-3"), (.16, "hull-1"), (.55, "hull-1"), (1, "hull-4")))
OUTLINE = f"<path d='{TUBE}'/><path d='{HALF}'/><path d='{HALF}' transform='scale(1 -1)'/><path d='{TAIL}'/><path d='{TAIL}' transform='scale(1 -1)'/>"  # for a shadow
