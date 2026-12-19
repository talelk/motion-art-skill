"""Page 2, Network. The same inks on an en-route chart: where the people who missed their connection were going.

Network | question: where were the missed passengers going, and when | object: airways from the hub, one cloud of people at each destination
        | one mark: a dot is one passenger, all 846 of them; the dashed circle is the route's share of flights | a choice moves: the clouds, the airway, the month, the sentence
        | native figures: table Routes
"""
import math

import build as v1
from desk_pages import MAP
from field import rose
from frame import picture, slicer
from inks import FOLD, LIFT, NUM, AIRCRAFT, desk, f, lab, sheet, start
from native import pick
from system import N, S, T, after, box, each, line, role, svg, when, words

W, H = 1408, 812
K = 1.63  # the v1 map, enlarged
STEP = 4  # radius of the cloud of n people: STEP * SQRT ( n )
ROW, DAY = 5.4, 19.8  # pitch of the people in a day, width of a day
spot = lambda city: tuple(round(K * c, 1) for c in MAP["at"][city])
HUB = spot("Casablanca")
# city: centre of the cloud, place of the label and its anchor
CLOUDS = {"Paris": (936, 196, 1034, 192, 1), "Madrid": (528, 336, 464, 332, -1), "Marrakech": (466, 470, 396, 466, -1), "Dakar": (716, 494, 776, 490, 1), "New York": (318, 224, 284, 286, 1), "Dubai": (1262, 392, 1230, 446, 1)}
GOLDEN = math.pi * (3 - math.sqrt(5))
SPIRAL = ([("N", "int64"), ("Spot", "string"), ("Pile", "string"), ("Five", "string")], [(i, f"M{f(STEP * math.sqrt(i - .5) * math.cos(i * GOLDEN))} {f(STEP * math.sqrt(i - .5) * math.sin(i * GOLDEN))}h0", f"M{f((i - 1) % 3 * ROW)} {f(-((i - 1) // 3) * ROW)}h0", f"M{(i - 1) % 5 * 9} {-((i - 1) // 5) * 9}h0") for i in range(1, 1 + max(
    sum(r[7] for r in v1.TABLES["Operations"][1] if r[1] == route) for route, *_ in v1.ROUTES))])
AIRWAYS = ([("City", "string"), ("Cloud x", "double"), ("Cloud y", "double"), ("Name x", "double"), ("Name y", "double"), ("Side", "int64"), ("Airway", "string"), ("Box x", "double"), ("Box y", "double"), ("Wire", "string")], [])


def airway(city):
    """The v1 curve of this route and its middle."""
    _, bx, by, *_ = next(p for p in v1.PLACES.values() if p[0] == city)
    (x0, y0), (x1, y1), (cx, cy) = HUB, spot(city), (K * bx, K * by)
    return f"M{f(x0)} {f(y0)}Q{f(cx)} {f(cy)} {f(x1)} {f(y1)}", lambda t: ((1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1)


for _c, (_x, _y, _lx, _ly, _side) in CLOUDS.items():
    _d, _point = airway(_c)
    _bx, _by = _point({"Madrid": .62, "Marrakech": .5, "Paris": .62}.get(_c, .5))
    _bx, _by = (590, 432) if _c == "Marrakech" else (_bx, _by)
    AIRWAYS[1].append((_c, float(_x), float(_y), float(_lx), float(_ly), _side, _d, round(_bx, 1), round(_by, 1), f"M{spot(_c)[0]} {spot(_c)[1]}L{_x} {_y}"))

PERIODS = ["1 to 10 Nov", "11 to 20 Nov", "21 to 30 Nov"]
period = lambda day: PERIODS[min(2, (day.day - 1) // 10)]
TABLES = {"Spiral": SPIRAL, "Route": ([*v1.TABLES["Route"][0], *AIRWAYS[0][1:]], [(*r, *next(a[1:] for a in AIRWAYS[1] if a[0] == r[2])) for r in v1.TABLES["Route"][1]]),
          "Calendar": ([("Date", "dateTime"), ("Period", "string")], [(d, period(d)) for d, in v1.TABLES["Calendar"][1]])}
MEASURES = {
    "Fair share": ("DIVIDE ( CALCULATE ( [Missed connections], ALL ( Route ) ) * [Flights], CALCULATE ( [Flights], ALL ( Route ) ) )", "#,0"),
    "Over share": ("[Missed connections] - [Fair share]", "+#,0;-#,0;0"), "Budget gap": ("[Delay cost] - [Delay budget]", "+#,0;-#,0;0")}

# The chart under everything -----------------------------------------------------
_fly = lambda city, wait: f"<g class='run' style='offset-path:path(&quot;{airway(city)[0]}&quot;);animation-duration:{11 + 5 * (city in ('New York', 'Dubai'))}s;animation-delay:-{wait}s'><use href='#jet' transform='scale(.2)'/></g>"
CHART = svg(W, H, f"<defs><path id='land' d='{MAP['land']}'/><path id='jet' d='{AIRCRAFT}'/>{FOLD}<clipPath id='c'><rect width='{W}' height='{H}'/></clipPath></defs><g clip-path='url(#c)'><rect width='{W}' height='{H}' style='fill:{role('sea')}'/>"
    f"<g transform='scale({K / 2})' style='fill:none;stroke-linejoin:round'><use href='#land' style='stroke:{role('coast')}' stroke-width='22' opacity='.12'/><use href='#land' style='stroke:{role('coast')}' stroke-width='11' opacity='.18'/><use href='#land' transform='translate(4 6)' style='fill:{role('coast')}' opacity='.35'/><use href='#land' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='1.6'/><path d='{MAP['grid']}' style='stroke:{role('rule')}' stroke-width='1' opacity='.5'/></g>"
    + "".join(words(x, y, t, "small sky", "coast", anchor="middle").replace("<text", f"<text font-style='italic' textLength='{w}'") for x, y, t, w in ((250, 400, "ATLANTIC OCEAN", 200), (905, 330, "MEDITERRANEAN SEA", 170)))
    + f"<g style='fill:none;stroke:{role('ink')}' stroke-width='1' opacity='.55'>{''.join(f'<path d={chr(39)}{airway(c)[0]}{chr(39)}/>' for c in CLOUDS)}</g><rect y='748' width='{W}' height='64' style='fill:{role('paper')}'/><path d='M0 748H{W}' style='stroke:{role('ink')}' stroke-width='1.2'/>{words(660, 776, 'Places from', 'small', 'muted', anchor='middle')}{words(660, 792, 'Natural Earth', 'small', 'muted', anchor='middle')}{rose(*HUB, 44)}"
    + f"<g style='fill:{role('ink')}'>{''.join(_fly(c, 2.3 * i) for i, c in enumerate(CLOUDS) if c != 'Marrakech')}</g>" + "".join(f"<rect x='{W * k:.0f}' width='26' height='{H}' fill='url(#fold)'/>" for k in (.335, .668)) + "</g>")

# The people --------------------------------------------------------------------
ROUTES = 'ADDCOLUMNS ( ALL ( Route ), "@m", [Missed connections], "@f", [Fair share], "@o", [On-time rate] )'
ON = "CONTAINSSTRING ( __names, Route[Route] )"
PICKED = 'VAR __names = CONCATENATEX ( VALUES ( Route[Route] ), Route[Route], " " ) VAR __one = SELECTEDVALUE ( Route[City], "" ) VAR __when = SELECTEDVALUE ( \'Calendar\'[Period], "" ) '
_hue = S(f'IF ( [@o] >= 0.85, "{role("blue")}", IF ( [@o] >= 0.8, "{role("ink")}", "{role("magenta")}" ) )')
_late = "0.12 * Route[Order]"
_dots = lambda test: S(f"CONCATENATEX ( FILTER ( Spiral, {test} ), Spiral[Spot], \"\" )")
_road = when(ON, f"<path class='draw' pathLength='100' stroke-dasharray='100' d='{S('Route[Airway]')}' style='fill:none;stroke:{_hue};{after(_late)}' stroke-width='3.4' stroke-linecap='round'/>")
_cloud = (f"<g opacity='{S(f'IF ( {ON}, {chr(34)}1{chr(34)}, {chr(34)}.35{chr(34)} )')}'><path d='{S('Route[Wire]')}' style='stroke:{role('ink')}' stroke-width='1'/><circle cx='{N(f'{K} * Route[Map x]')}' cy='{N(f'{K} * Route[Map y]')}' r='5' style='fill:{role('paper')};stroke:{role('ink')}' stroke-width='2'/>"
    + f"<g transform='translate({N('Route[Cloud x]')} {N('Route[Cloud y]')})'><circle r='{N(f'6 + {STEP} * SQRT ( MAX ( [@m], [@f] ) )')}' style='fill:{role('paper')};stroke:{role('rule')}' stroke-width='.8'/>"
    + f"<g class='dots pop' style='{after('0.3 + ' + _late)}'><path d='{_dots('Spiral[N] <= MIN ( [@m], [@f] )')}' style='stroke:{role('magenta')}' stroke-width='5' opacity='.5'/><path d='{_dots('Spiral[N] > [@f] && Spiral[N] <= [@m]')}' style='stroke:{role('magenta')}' stroke-width='5.8'/></g>"
    + f"<circle r='{N(f'{STEP} * SQRT ( [@f] )')}' style='fill:none;stroke:{role('ink')}' stroke-width='1.6' stroke-dasharray='5 4'/></g></g>")
_end = 'IF ( Route[Side] > 0, "start", "end" )'
_name = (f"<g transform='translate({N('Route[Name x]')} {N('Route[Name y]')})' opacity='{S(f'IF ( {ON}, {chr(34)}1{chr(34)}, {chr(34)}.5{chr(34)} )')}'><g class='up' style='{after('0.5 + ' + _late)}' text-anchor='{S(_end)}'><g style='stroke:{role('halo')}' stroke-width='5' stroke-linejoin='round' paint-order='stroke'>"
    + words(0, 0, T("Route[City]") + f"<tspan dx='7' style='fill:{role('magenta')}'>{T(NUM('[@m]'))}</tspan>", "title") + words(0, 17, T('IF ( ( [@m] - [@f] ) >= 0.5, FORMAT ( ( [@m] - [@f] ), "#,0", "en-US" ) & " above its share", FORMAT ( ABS ( ( [@m] - [@f] ) ), "#,0", "en-US" ) & " below its share" )'), "small", "muted") + "</g></g></g>")
_sign = when(ON, f"<g transform='translate({N('Route[Box x]')} {N('Route[Box y]')})'><g class='pop' style='{after('0.8 + ' + _late)}'><rect x='-21' y='-9' width='42' height='18' rx='2' style='fill:{role('paper')};stroke:{_hue}' stroke-width='1.4'/><text y='4' text-anchor='middle' class='cap b' style='fill:{_hue}'>{T('FORMAT ( [@o], "0%", "en-US" )')}</text></g></g>")
PEOPLE = svg(W, 590, each("ADDCOLUMNS ( ALL ( Route ), \"@o\", [On-time rate] )", _road) + each(ROUTES, _cloud) + each(ROUTES, _sign) + f"<circle class='ping' cx='{HUB[0]}' cy='{HUB[1]}' r='12' style='fill:none;stroke:{role('magenta')}' stroke-width='2'/><circle cx='{HUB[0]}' cy='{HUB[1]}' r='5' style='fill:{role('magenta')}'/>" + each(ROUTES, _name) + words(1388, 78, "Boxes: share of flights on time", "small", "muted", anchor="end"), PICKED)

_f = lambda m: f"CALCULATE ( {m}, Route[City] = __city )"
HEADLINE = svg(664, 76, f"<defs>{LIFT}</defs><rect width='664' height='76' rx='3' filter='url(#lift)' style='fill:{role('paper')}'/><g class='up'>{words(18, 36, T('__line1'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(19, 61, T('__line2'), 'lead', 'muted')}</g>", PICKED
    + 'VAR __top = TOPN ( 1, ADDCOLUMNS ( ALL ( Route ), "@m", [Missed connections] ), [@m], DESC ) VAR __city = IF ( __one = "", MINX ( __top, Route[City] ), __one ) '
    + f"VAR __m = {_f('[Missed connections]')} VAR __all = CALCULATE ( [Missed connections], ALL ( Route ) ) VAR __gap = {_f('[Budget gap]')} VAR __rate = {_f('[On-time rate]')} "
    + f'VAR __line1 = IF ( __one = "", "Fix " & __city & " first: ", __city & ": " ) & {NUM("__m")} & " of " & {NUM("__all")} & " missed connections" '
    + f'VAR __line2 = IF ( __when = "", "In November, ", "From " & __when & ", " ) & FORMAT ( __rate, "0%", "en-US" ) & " of its flights on time and " & {NUM("ABS ( __gap )")} & " MAD " & IF ( __gap > 0, "over", "under" ) & " its delay budget."', 12)

# The month ----------------------------------------------------------------------
MX, FOOT = 24, 188
_day = "( DAY ( 'Calendar'[Date] ) - 1 )"
_in = "CONTAINSSTRING ( __periods, 'Calendar'[Period] )"
_pile = (f"<g transform='translate({N(f'{MX} + 4.5 + {DAY} * {_day}')} {FOOT - 4})' opacity='{S(f'IF ( {_in}, {chr(34)}1{chr(34)}, {chr(34)}.25{chr(34)} )')}'><g class='up dots' style='{after('0.02 * ' + _day)}'><path d='{S('CONCATENATEX ( FILTER ( Spiral, Spiral[N] <= [@m] ), Spiral[Pile], \"\" )')}' style='stroke:{role('magenta')}' stroke-width='4.2'/></g>"
    + when("[@m] = __high", words(5, N(f"-8 - {ROW} * INT ( ( __high - 1 ) / 3 )"), T('"" & [@m]'), "small", "ink", True, "middle")) + "</g>")
_days = "FILTER ( ADDCOLUMNS ( ALL ( 'Calendar' ), \"@m\", [Missed connections] ), [@m] > 0 )"
MONTH = svg(642, 244, f"<defs>{LIFT}</defs><rect width='642' height='244' rx='3' filter='url(#lift)' style='fill:{role('paper')}'/>{lab(24, 28, 'Missed connections, day by day', 'ink')}{words(618, 28, T('__note'), 'small', 'muted', anchor='end')}"
    + each(_days, _pile) + line(MX - 4, FOOT, MX + 598, FOOT, "ink", 1.4) + f"<path d='{''.join(f'M{MX + DAY * i:.1f} {FOOT}v{8 if i % 10 == 0 else 4}' for i in range(31))}' style='stroke:{role('ink')}'/>" + box(MX - 4, 200, 602, 34, "holder", "control"),
    PICKED + "VAR __periods = CONCATENATEX ( VALUES ( 'Calendar'[Period] ), 'Calendar'[Period], \" \" ) VAR __high = MAXX ( ALL ( 'Calendar'[Date] ), [Missed connections] ) VAR __worst = MINX ( TOPN ( 1, ALL ( 'Calendar'[Date] ), [Missed connections], DESC, 'Calendar'[Date], ASC ), 'Calendar'[Date] ) "
    + 'VAR __note = IF ( __one = "", "All routes", __one ) & IF ( __high = 0, ", none missed in this period", ", worst day " & FORMAT ( __worst, "d mmm", "en-US" ) )', 12).replace("[Missed connections] ) VAR __worst", "CALCULATE ( [Missed connections], ALL ( 'Calendar' ) ) ) VAR __worst").replace("MAXX ( ALL ( 'Calendar'[Date] ), CALCULATE ( [Missed connections], ALL ( 'Calendar' ) ) )", "MAXX ( ALL ( 'Calendar'[Date] ), [Missed connections] )")

PLATE = svg(552, 244, f"<defs>{LIFT}</defs><rect width='552' height='244' rx='3' filter='url(#lift)' style='fill:{role('paper')}'/>{lab(20, 28, 'Routes', 'ink')}{words(532, 28, 'One dot, one passenger. Dashed: its share by flights.', 'small', 'muted', anchor='end')}", bleed=12)
DESK = desk(sheet(16, 72, W, H))
CARDS = {"Card desk network": DESK, "Card chart": CHART, "Card people": PEOPLE, "Card network headline": HEADLINE, "Card month": MONTH, "Card routes plate": PLATE, "Card route tray": svg(560, 40, box(0, 0, 560, 40, "holder", "control"))}
COLORS = {"Color on time": pick([("[On-time rate] >= 0.85", "blue"), ("[On-time rate] >= 0.8", "ink")], "magenta"), "Color budget": pick([("[Budget gap] > 0", "magenta")], "blue"), "Color missed": pick([], "magenta")}


def page(b, grid):
    p, n = start(b, "Network", grid, "Card desk network")
    m, col = b.measure, lambda t, c: b.projection("Column", t, c)
    picture(b, p, "Card chart", (16, 72, W, H), "En-route chart around Casablanca", 0)
    picture(b, p, "Card people", (16, 72, W, 590), "Missed passengers by destination, one dot for each, with the share of flights as a dashed circle", 0)
    picture(b, p, "Card network headline", (32, 88, 664, 76), "Route to fix first, or the chosen route", 12)
    picture(b, p, "Card route tray", (848, 88, 560, 40), "Tray of the route buttons", 0)
    routes = slicer(b, p, "route", (852, 92, 552, 32), "Route", "City", count=6, size=9, radius=3)
    picture(b, p, "Card routes plate", (32, 624, 552, 244), "Title of the route table", 12)
    table = n.table("routes", (44, 662, 528, 200), [(col("Route", "City"), "To", 92, {"left": True}), (m("Flights"), "Flights", 62), (m("On-time rate"), "On time", 70, {"color": "Color on time"}), (m("Missed connections"), "Missed", 66, {"color": "Color missed"}), (m("Over share"), "Vs share", 74), (m("Budget gap"), "Vs budget, MAD", 118, {"color": "Color budget"})],
                    (m("Missed connections"), "Descending"), "Flights, punctuality, missed passengers and delay budget of each route")
    picture(b, p, "Card month", (766, 624, 642, 244), "Missed passengers for each day of November", 12)
    slicer(b, p, "period", (766 + MX, 624 + 202, 594, 30), "Calendar", "Period", count=3, size=10, radius=3, gap=4)
    p.interactions.append((routes, table))  # the table keeps every route
    return p
