"""Connections desk, pages 2 to 4: network, cabin and the design system itself."""
import json
from pathlib import Path

from frame import TOP, head, picture, slicer, start
from native import Native
from system import I, N, PAD, RADIUS, S, T, TOKENS, after, box, chip, each, icon, key, line, panel, plate, role, star, svg, tone, when, words

MAP = json.loads((Path(__file__).parent / "land.json").read_text())  # Natural Earth 1:50m, public domain, equal-area projection around Casablanca
PICKED = 'VAR __names = CONCATENATEX ( VALUES ( Route[Route] ), Route[Route], " " ) VAR __one = SELECTEDVALUE ( Route[City], "" ) '
ON = "CONTAINSSTRING ( __names, Route[Route] )"
STATE = 'IF ( [On-time rate] >= 0.85, "teal", IF ( [On-time rate] >= 0.8, "amber", "red" ) )'
HUE = S(f'"var(--n-" & {STATE} & ")"')
PERCENT = lambda e, f="0.0%": T(f'FORMAT ( {e}, "{f}", "en-US" )')

WORST = head("Network", "Are we on time and within the delay budget?", "FALSE ()", "__line1", "__line2",
    'VAR __w = TOPN ( 1, ADDCOLUMNS ( ALL ( Route ), "@gap", [Delay cost] - [Delay budget], "@rate", [On-time rate] ), [@gap], DESC ) VAR __line1 = "Fix " & MINX ( __w, Route[City] ) & " first" '
    'VAR __line2 = FORMAT ( MINX ( __w, [@rate] ), "0%", "en-US" ) & " on time, " & FORMAT ( MINX ( __w, [@gap] ), "#,0", "en-US" ) & " MAD over its delay budget"')

# The world never changes with a filter, so it is one picture. Routes, aircraft and labels are a second, transparent picture on top.
MW, MH, (HX, HY) = 864, 460, MAP["at"]["Casablanca"]
WORLD = panel(MW, MH, None, None, f"""<g clip-path='url(#plate)'><rect width='{MW}' height='{MH}' fill='url(#sea)'/>
<g transform='scale(.5)' style='fill:none;stroke-linejoin:round'><path d='{MAP["grid"]}' style='stroke:{role('night-line')}' stroke-width='1.4' stroke-dasharray='2 8'/>
<path d='{MAP["land"]}' style='stroke:{role('n-teal')}' stroke-width='13' opacity='.07'/><path d='{MAP["land"]}' style='stroke:{role('n-teal')}' stroke-width='5' opacity='.16'/>
<path d='{MAP["land"]}' style='fill:{role('night-raised')};stroke:{role('n-teal')}' stroke-width='1.5' stroke-opacity='.6'/><path d='{MAP["borders"]}' style='stroke:{role('night-line')}' stroke-width='1.6'/></g>
<rect width='{MW}' height='{MH}' fill='url(#edge)'/></g>""", night=True,
    defs=f"<clipPath id='plate'><rect width='{MW}' height='{MH}' rx='{RADIUS['panel']}'/></clipPath><radialGradient id='sea' gradientUnits='userSpaceOnUse' cx='{HX}' cy='{HY}' r='420'><stop offset='0' style='stop-color:{role('night-line')}'/><stop offset='1' style='stop-color:{role('night')}'/></radialGradient>"
         f"<radialGradient id='edge' gradientUnits='userSpaceOnUse' cx='{HX}' cy='{HY}' r='560'><stop offset='.5' style='stop-color:{role('night')};stop-opacity:0'/><stop offset='1' style='stop-color:{role('night')}'/></radialGradient>").replace("<path d='" + MAP["land"] + "'", "<use href='#land'", 3).replace("<defs>", f"<defs><path id='land' d='{MAP['land']}'/>", 1)

_curve = f"M{HX} {HY} Q{N('Route[Curve x]')} {N('Route[Curve y]')} {N('Route[Map x]')} {N('Route[Map y]')}"
_back = f"M{N('Route[Map x]')} {N('Route[Map y]')} Q{N('Route[Curve x]')} {N('Route[Curve y]')} {HX} {HY}"
_wide = N("1.6 + 4 * DIVIDE ( [Passengers], __top )")
_gone = f"( Route[Map x] - {HX} ) * ( Route[Map x] - {HX} ) + ( Route[Map y] - {HY} ) * ( Route[Map y] - {HY} )"
_len = f"SQRT ( {_gone} )"
_wait = "0.12 * Route[Order]"
PLANE = "<path id='plane' d='M9 0 C9 -1 7.5 -1.3 6 -1.3 H2.2 L-2.4 -7.6 H-4.2 L-2 -1.3 H-5.4 L-7.2 -3.6 H-8.6 L-7.6 0 L-8.6 3.6 H-7.2 L-5.4 1.3 H-2 L-4.2 7.6 H-2.4 L2.2 1.3 H6 C7.5 1.3 9 1 9 0 Z'/>"
_fly = lambda path, late: f"<g opacity='0'><use href='#plane' style='fill:{role('night-ink')}'/><animateMotion dur='{N('5 + ' + _len + ' / 45')}s' begin='{N(late)}s' repeatCount='indefinite' rotate='auto' path='{path}'/><animate attributeName='opacity' values='0;1;1;0' keyTimes='0;.1;.88;1' dur='{N('5 + ' + _len + ' / 45')}s' begin='{N(late)}s' repeatCount='indefinite'/></g>"
_label = (f"<g transform='translate({N('Route[Chip x]')} {N('Route[Chip y]')})'><g class='{when(ON, 'up')}' style='{after('0.5 + ' + _wait)}'>" + "<g opacity='" + S(f'IF ( {ON}, "1", ".45" )') + f"'><rect width='118' height='42' rx='{RADIUS['tile']}' style='fill:{role('night')};stroke:{when(ON, HUE, role('night-line'))}'/>"
          + words(12, 18, T("Route[City]"), "small", "night-muted") + f"<text x='12' y='34' class='title' style='fill:{HUE}'>{PERCENT('[On-time rate]', '0%')}<tspan class='cap' dx='5' style='fill:{role('night-muted')}'>on time</tspan></text></g></g></g>")
ROUTES = svg(MW, MH, f"""<defs>{PLANE}<radialGradient id='corner' cx='0' cy='1' r='1'><stop offset='.45' style='stop-color:{role('night')}'/><stop offset='1' style='stop-color:{role('night')};stop-opacity:0'/></radialGradient><filter id='glow' x='-60%' y='-60%' width='220%' height='220%'><feGaussianBlur stdDeviation='5'/></filter></defs>
{each("ALL ( Route )", when(ON, f"<path class='fade' d='{S('Route[Shape]')}' transform='scale(.5)' style='fill:{HUE};stroke:{HUE};{after(_wait)}' fill-opacity='.22' stroke-width='2.5' stroke-linejoin='round'/>"))}
<g style='fill:none;stroke-linecap:round'>{each("ALL ( Route )", when(ON, f"<path class='fade' d='{_curve}' filter='url(#glow)' style='stroke:{HUE};{after('0.8 + ' + _wait)}' stroke-width='8' opacity='.5'/>")
     + f"<path class='{when(ON, 'draw')}' d='{_curve}' pathLength='100' stroke-dasharray='100' style='stroke:{when(ON, HUE, role('night-line'))};{after(_wait)}' stroke-width='{_wide}'/>"
     + when(ON, f"<g class='fade' style='{after('1.3 + ' + _wait)}'><path class='flow' d='{_curve}' pathLength='100' stroke-dasharray='5 95' style='stroke:{role('night-ink')}' stroke-width='1.6' opacity='.8'/></g>"), f"IF ( {ON}, 10, 0 ) + Route[Order]")}</g>
{each("ALL ( Route )", when(f"{ON} && [On-time rate] < 0.8", f"<circle class='ping' cx='{N('Route[Map x]')}' cy='{N('Route[Map y]')}' r='13' style='fill:none;stroke:{HUE}' stroke-width='2'/>")
      + f"<circle class='pop' cx='{N('Route[Map x]')}' cy='{N('Route[Map y]')}' r='5.5' style='fill:{role('night')};stroke:{when(ON, HUE, role('night-line'))};{after('0.4 + ' + _wait)}' stroke-width='3'/>")}
<circle class='ping' cx='{HX}' cy='{HY}' r='16' style='fill:none;stroke:{role('n-amber')}' stroke-width='1.5'/><g transform='translate({HX} {HY})'><circle r='12' style='fill:{role('night')};stroke:{role('n-amber')}'/><g class='turn'><polygon points='{star(0, 0, 8)}' style='fill:{role('n-amber')}'/></g></g>
<g class='fly'>{each("ALL ( Route )", when(f"{ON} && {_len} > 30", _fly(_curve, "1.2 + " + _wait) + _fly(_back, "3.6 + 0.7 * Route[Order]")))}</g>
{each("ALL ( Route )", _label, "Route[Order]")}
{box(20, 16, 520, 40, "night", "pill")}
<rect x='1' y='300' width='330' height='159' rx='{RADIUS['panel']}' fill='url(#corner)'/><g class='up'>{words(24, 388, T('IF ( __one = "", "All six routes", "Casablanca to " & __one )'), "title", "night-ink")}<text x='22' y='428' class='hero' style='fill:{role('night-ink')}'>{I("100 * [On-time rate]")}<tspan class='num'>%</tspan></text>{words(120, 412, "on time", "small", "night-muted")}{words(120, 427, T('FORMAT ( [Flights], "#,0", "en-US" ) & " flights"'), "small", "night-muted")}</g>
{key(474, 438, "n-teal", "85% or more", "night-muted")}{key(574, 438, "n-amber", "80 to 85%", "night-muted")}{key(664, 438, "n-red", "under 80%", "night-muted")}{words(844, 438, "Wider is busier", "small", "night-muted", anchor="end")}""",
    PICKED + "VAR __top = MAXX ( ALL ( Route ), [Passengers] )")

# Titles and plates behind the native charts and table.
_rates = """VAR __rates = ADDCOLUMNS ( ALL ( 'Calendar'[Date] ), "@r", [On-time rate] ) VAR __w = TOPN ( 1, __rates, [@r], ASC, 'Calendar'[Date], ASC ) """
P_ONTIME = plate(528, 222, "On time by day", "clock", note=T("""IF ( __one = "", "all routes", __one ) & ", worst " & FORMAT ( MINX ( __w, 'Calendar'[Date] ), "d mmm", "en-US" ) & " at " & FORMAT ( MINX ( __w, [@r] ), "0%", "en-US" )"""), variables=PICKED + _rates)
P_MISSED = plate(528, 222, "Missed connections by day", "split", note=T("""IF ( __one = "", "all routes", __one ) & ", " & FORMAT ( [Missed connections], "#,0", "en-US" ) & " in the month" """), accent="red", variables=PICKED)
P_TABLE = plate(1408, 256, "Every route, every day", "route", note="Click a row to filter the page")

# Pictures inside native table cells.
CW, CH = 224, 18
_rate = "DIVIDE ( Operations[Flights on time], Operations[Flights operated], 0 )"
_day = "DAY ( Operations[Date] )"
STRIP = svg(CW, CH, each("Operations", f"<rect class='rise' x='{N(f'7.4 * ( {_day} - 1 ) + 1')}' y='1' width='6' height='16' rx='{RADIUS['mark']}' style='fill:" + S(f'IF ( {_rate} >= 0.85, "{role("teal-soft")}", IF ( {_rate} >= 0.6, "{role("amber")}", "{role("red")}" ) )') + f";{after(f'0.02 * {_day}')}'/>", "Operations[Date]"), test="NOT ISBLANK ( [Flights] )")
BULLET = svg(CW, CH, box(0, 5, CW, 8, "sunken") + f"<rect class='wide' y='5' width='{N(f'{CW} * DIVIDE ( [Delay cost], __max )')}' height='8' rx='{RADIUS['bar']}' style='fill:{tone('[Delay cost] > [Delay budget]', 'red', 'teal')}'/>" + box(N(f"{CW - 2} * DIVIDE ( [Delay budget], __max )"), 1, 2, 16, "ink", "mark"),
             "VAR __max = MAXX ( ALL ( Route ), MAX ( [Delay cost], [Delay budget] ) )", test="NOT ISBLANK ( [Flights] )")

NETWORK = {"Card worst route": WORST, "Card world": WORLD, "Card routes": ROUTES, "Card on time plate": P_ONTIME, "Card missed plate": P_MISSED, "Card route plate": P_TABLE, "Card days cell": STRIP, "Card budget cell": BULLET}
ICON_SET = ["armchair", "banknote", "calendar-days", "circle-check", "clock", "gauge", "hourglass", "layout-dashboard", "list-ordered", "map", "moon", "moon-star", "palette", "plane", "plane-landing", "route", "split", "sun", "target", "ticket", "timer", "trending-up", "users", "wallet"]  # the icons of this report, out of the larger set in icons.json


def network_page(b, grid):
    p = start(b, "Network", grid, "Card worst route", "Route to fix first")
    n, col, m = Native(b, p), lambda t, c: b.projection("Column", t, c), b.measure
    picture(b, p, "Card world", (16, TOP, MW, MH), "Map of the region around Casablanca")
    picture(b, p, "Card routes", (16, TOP, MW, MH), "On-time rate and passengers of each route from Casablanca", 0)
    picked = slicer(b, p, "route", (40, TOP + 20, 512, 32), "Route", "City", count=6)
    picture(b, p, "Card on time plate", (896, TOP, 528, 222), "Title of the punctuality chart")
    picture(b, p, "Card missed plate", (896, TOP + 238, 528, 222), "Title of the missed connections chart")
    n.chart("ontime", (912, TOP + 52, 496, 158), "lineChart", col("Calendar", "Date"), m("On-time rate"), "Color line", "On-time rate for each day with the 85% target", line=(0.85, "Target 85%"), span=(0, 1))
    n.chart("missed", (912, TOP + 290, 496, 158), "columnChart", col("Calendar", "Date"), m("Missed connections"), "Color missed bar", "Missed connections for each day")
    picture(b, p, "Card route plate", (16, 628, 1408, 256), "Title of the route table")
    table = n.table("routes", (36, 676, 1368, 196), [
        (col("Route", "City"), "Destination", 120, {"left": True}), (m("On-time rate"), "On time", 80, {"color": "Color on time"}), (m("Card days cell"), "30 days, 1 to 30 November", 240, {"left": True}), (m("Flights"), "Flights", 80), (m("Missed connections"), "Missed", 80),
        (m("Delay cost"), "Delay cost, MAD", 130, {"color": "Color delay cost"}), (m("Card budget cell"), "Against budget", 240, {"left": True}), (m("Passengers"), "Passengers", 110), (m("Passenger growth"), "On last year", 110, {"color": "Color growth"}), (m("Load factor"), "Seats filled", 100)],
        (m("Delay cost"), "Descending"), "Punctuality, delay cost and passengers for each route", image=(CW, CH))
    p.interactions.append((picked, table))  # the table keeps every route for comparison
    return p


# Cabin ----------------------------------------------------------------------
STAGE = panel(1408, 400, None, None, f"""<rect x='1' y='1' width='1406' height='398' rx='{RADIUS['panel']}' fill='url(#spot)'/>
{box(PAD, 16, 204, 40, "night-sunken", "pill")}{box(240, 16, 300, 40, "night-sunken", "pill")}
<g class='up'><text x='1388' y='54' class='hero' text-anchor='end' style='fill:{role('night-ink')}'>{I("100 * [Seat occupancy]")}<tspan class='num'>%</tspan></text>{words(1282, 34, "of seat days sold", "small", "night-muted", anchor="end")}{words(1282, 50, T('ABS ( __gap ) & " points " & IF ( __gap < 0, "under", "over" ) & " the 80% plan"'), "small", tone("__gap < 0", "n-amber", "n-teal"), True, "end")}</g>
{key(PAD + 4, 380, "n-red", "under 60%", "night-muted")}{key(124, 380, "n-amber", "60 to 75%", "night-muted")}{key(224, 380, "n-teal-high", "75 to 85%", "night-muted")}{key(324, 380, "teal", "85% or more", "night-muted")}{words(1388, 380, "Drag to turn, click a seat to filter", "small", "night-muted", anchor="end")}""",
    "VAR __gap = ROUND ( 100 * [Seat occupancy], 0 ) - 80", night=True, defs=f"<radialGradient id='spot' cx='.5' cy='.5' r='.6'><stop offset='0' style='stop-color:{role('night-line')}'/><stop offset='1' style='stop-color:{role('night')}'/></radialGradient>")

# Three seats filled like a glass to the share of days they were sold.
_sx = 'SWITCH ( Seats[Position], "Window", 24, "Middle", 128, 232 )'
_lvl = "( 148 * [Seat occupancy] )"
CHAIR = "M20 0 H68 Q78 0 79 10 L83 84 Q88 86 88 94 V122 Q88 132 78 132 H74 V142 Q74 148 68 148 H20 Q14 148 14 142 V132 H10 Q0 132 0 122 V94 Q0 86 5 84 L9 10 Q10 0 20 0 Z"
POSITION = panel(344, 316, "Where you sit decides it", "armchair", f"""{each("FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) )",
    f"<g transform='translate({N(_sx)} 64)' opacity='{S('IF ( CONTAINSSTRING ( __places, Seats[Position] ), "1", ".3" )')}'><g clip-path='url(#chair)'><rect width='88' height='148' style='fill:{role('sunken')}'/><rect class='rise' y='{N('148 - ' + _lvl)}' width='88' height='{N(_lvl)}' style='fill:{tone('[Seat occupancy] < 0.75', 'amber', 'teal')};{after('IF ( Seats[Position] = "Window", 0, IF ( Seats[Position] = "Middle", 0.15, 0.3 ) )')}'/><path d='M12 92 H76' style='fill:none;stroke:{role('surface')}' stroke-width='3' opacity='.7'/></g>"
    + f"<text x='44' y='122' class='num' text-anchor='middle' style='fill:{tone('[Seat occupancy] < 0.75', 'shade', 'on-ink')}'>{I('100 * [Seat occupancy]')}%</text>" + words(44, 172, T("Seats[Position]"), "title", anchor="middle") + words(44, 190, I("[Weak seats]") + " of " + I("[Seat count]") + " weak", "small", "muted", anchor="middle") + "</g>")}
{line(PAD, 93.6, 324, 93.6, "ink", 1, "3 4")}{words(324, 58, "dashed line: 80% plan", "cap", "muted", anchor="end")}{line(PAD, 270, 324, 270)}{words(PAD, 294, "Weak seats sell under 60% of their days", "small", "muted")}""",
    'VAR __places = CONCATENATEX ( VALUES ( Seats[Position] ), Seats[Position], " " ) ', defs=f"<clipPath id='chair'><path d='{CHAIR}'/></clipPath>")
P_MIX = plate(400, 316, "Cabin and position", "users", note="Last 30 days")
P_ROW = plate(360, 316, "Share sold by row", "list-ordered", note="Plan 80%")
P_HARD = plate(256, 316, "Hardest to sell", "target", accent="amber")

MIDDLE = head("Cabin", "Which seats do we fail to sell?", "FALSE ()", "__line1", "__line2",
    'VAR __w = TOPN ( 1, ADDCOLUMNS ( FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) ), "@o", [Seat occupancy], "@gap", [Seat revenue] - [Seat revenue target] ), [@o], ASC ) VAR __gap = MINX ( __w, [@gap] ) '
    'VAR __line1 = MINX ( __w, Seats[Position] ) & " seats sell worst" VAR __line2 = FORMAT ( MINX ( __w, [@o] ), "0%", "en-US" ) & " of days sold, " & FORMAT ( ABS ( __gap ), "#,0", "en-US" ) & " MAD " & IF ( __gap < 0, "under", "over" ) & " target"')

# The system, drawn from the same tokens and parts as every other panel ------
_names = {"cap": "Axis and captions", "small": "Notes and legends", "body": "Labels and rows", "title": "Panel titles", "head": "Page title", "num": "57,400", "hero": "57,400"}

TYPE = panel(424, 348, "Type", "list-ordered", "".join(words(PAD, y + 8, _names[k], k) + words(404, y + 8, f"{k}, {TOKENS['type'][k][0]} px", "small", "muted", anchor="end") + (line(PAD, y + 24, 404, y + 24) if k != "hero" else "") for k, y in zip(TOKENS["type"], [70, 100, 132, 168, 210, 258, 316], strict=True)), note="Segoe UI")

COLOR = panel(968, 348, "Colour roles", "palette", "".join(
    words(PAD, 84 + i * 70, title, "body", bold=True) + words(PAD, 100 + i * 70, note, "small", "muted") + "".join(box(232 + j * 180, 64 + i * 70, 168, 36, n, "control") + words(232 + j * 180, 115 + i * 70, n, "cap", "muted") for j, n in enumerate(names))
    for i, (title, note, names) in enumerate((("Teal", "seated, on time, good", ("teal", "teal-strong", "teal-soft", "teal-tint")), ("Amber", "late connection, watch", ("amber", "amber-strong", "amber-soft", "amber-tint")), ("Red", "missed, over budget", ("red", "red-strong", "red-soft", "red-tint")), ("Neutral", "text, lines and plates", ("ink", "muted", "line", "sunken")))))
    + f"<text x='948' y='35' class='small' text-anchor='end' style='fill:{role('muted')}'>One meaning per colour on every page</text>")
PARTS = panel(696, 368, "Parts", "layout-dashboard", f"""
{words(PAD, 80, "Chips", "small", "muted")}{chip(100, 90, '"89% board"', "teal-tint", "teal-strong")}{chip(180, 90, '"46 late"', "red-tint", "red-strong")}{chip(272, 90, '"2 to plan"', "amber-tint", "amber-strong")}{chip(352, 90, '"Neutral"')}
{words(PAD, 142, "Bar against a budget", "small", "muted")}{box(PAD, 156, 280, 8, "sunken")}<g class='wide'>{box(PAD, 156, 210, 8, "teal")}</g>{box(250, 153, 2, 14, "ink", "mark")}{words(340, 142, "Selected and quiet", "small", "muted")}{box(340, 156, 120, 8, "teal")}{box(472, 156, 120, 8, "teal-soft")}
{words(PAD, 198, "Legend", "small", "muted")}{key(PAD, 220, "teal", "Already seated")}{key(140, 220, "amber", "Late connection")}{key(270, 220, "red", "Misses it")}
{words(PAD, 250, "Icons, 2 px line on a 24 grid", "small", "muted")}{"".join(box(PAD + i % 12 * 55, 260 + i // 12 * 44, 38, 38, "teal-tint", "control") + icon(n, PAD + 9 + i % 12 * 55, 269 + i // 12 * 44, 20) for i, n in enumerate(ICON_SET))}
{words(PAD, 358, "Lucide icons, ISC licence", "cap", "muted")}""")
_moves = (("Draw", "routes", "<path class='draw' d='M0 30 Q40 -10 80 12' pathLength='100' stroke-dasharray='100' style='fill:none;stroke:var(--n-teal)' stroke-width='4' stroke-linecap='round'/>"), ("Rise", "columns", "".join(f"<rect class='rise' x='{i * 16}' y='{36 - h}' width='11' height='{h}' rx='{RADIUS['mark']}' style='fill:var(--n-teal);animation-delay:{i * .1:.1f}s'/>" for i, h in enumerate((14, 24, 18, 34, 28)))),
          ("Pop", "people, places", "".join(f"<circle class='pop' cx='{8 + i * 20}' cy='22' r='7' style='fill:var(--n-amber);animation-delay:{i * .12:.2f}s'/>" for i in range(4))), ("Ping", "needs a look", "<circle class='ping' cx='40' cy='20' r='9' style='fill:none;stroke:var(--n-red)' stroke-width='2'/><circle cx='40' cy='20' r='6' style='fill:var(--n-red)'/>"), ("Flow", "live traffic", "<path d='M0 20 H80' style='stroke:var(--n-teal-dim)' stroke-width='4' stroke-linecap='round'/><path class='flow' d='M0 20 H80' pathLength='100' stroke-dasharray='14 86' style='stroke:var(--night-ink)' stroke-width='2' stroke-linecap='round'/>"))
SHAPE = panel(696, 368, "Shape, space and motion", "timer", f"""
{words(PAD, 80, "Corners", "small", "night-muted")}{"".join(box(PAD + i * 132, 90, 112, 52, "night-sunken", k) + words(PAD + i * 132 + 56, 160, f"{k}, {v}", "small", "night-muted", anchor="middle") for i, (k, v) in enumerate((k, RADIUS[k]) for k in ("mark", "bar", "control", "tile", "panel")))}
{words(PAD, 192, "Spacing in steps of 4", "small", "night-muted")}{"".join(box(x, 202, w, 20, "n-teal", "mark") + words(x + w / 2, 238, w, "small", "night-muted", anchor="middle") for x, w in ((20, 4), (44, 8), (72, 12), (104, 16), (140, 20), (180, 28), (228, 40), (288, 64)))}
{words(PAD, 270, "Motion, always with a meaning", "small", "night-muted")}{"".join(f"<g transform='translate({PAD + i * 132} 278)'>{art}</g>" + words(PAD + i * 132, 338, name, "body", "night-ink", True) + words(PAD + i * 132, 354, use, "cap", "night-muted") for i, (name, use, art) in enumerate(_moves))}""", night=True)
SYSTEM = head("Design system", "Every panel in this report is built from these tokens and parts", "TRUE ()", '"Light and dark from one measure"', '"Use the switch at the top right"', "")

CARDS = {**NETWORK, "Card weakest position": MIDDLE, "Card cabin stage": STAGE, "Card position": POSITION, "Card mix plate": P_MIX, "Card row plate": P_ROW, "Card hard plate": P_HARD,
         "Card system": SYSTEM, "Card type": TYPE, "Card colour": COLOR, "Card parts": PARTS, "Card shape": SHAPE}


def cabin_page(b, grid, guid):
    p = start(b, "Cabin", grid, "Card weakest position", "Seat position that sells worst")
    n, col, m = Native(b, p), lambda t, c: b.projection("Column", t, c), b.measure
    picture(b, p, "Card cabin stage", (16, TOP, 1408, 400), "Share of seat days sold against the plan")
    roles = {"Seat": b.projection("Column", "Seats", "Seat", True), "Share": m("Seat occupancy"), "Revenue": m("Seat revenue"), "Everything": m("Cabin plan")}
    p.add("cabin", (24, TOP + 60, 1392, 304), {"visualType": guid, "query": {"queryState": {r: {"projections": [x]} for r, x in roles.items()}}, "objects": {}, "visualContainerObjects": n.bare("Open cabin with each of the 302 seats coloured by its share of days sold")})
    picked = [slicer(b, p, "cabin slicer", (40, TOP + 20, 196, 32), "Seats", "Cabin", count=2), slicer(b, p, "position", (260, TOP + 20, 292, 32), "Seats", "Position", count=3)]
    picture(b, p, "Card position", (16, 568, 344, 316), "Share of days sold by window, middle and aisle")
    picture(b, p, "Card mix plate", (376, 568, 400, 316), "Title of the cabin and position table")
    mix = n.table("mix", (388, 620, 376, 252), [(col("Seats", "Cabin"), "Cabin", 84, {"left": True}), (col("Seats", "Position"), "Position", 76, {"left": True}), (m("Seat count"), "Seats", 54), (m("Seat occupancy"), "Sold", 62, {"color": "Color seat share"}), (m("Revenue gap"), "To target, MAD", 112, {"color": "Color revenue gap"})],
            (m("Seat occupancy"), "Ascending"), "Seats, share sold and revenue against target by cabin and position", total=True)
    p.interactions += [(s, mix) for s in picked]  # the table keeps every cabin and position
    picture(b, p, "Card row plate", (792, 568, 360, 316), "Title of the chart by row")
    n.chart("rows", (804, 620, 336, 252), "columnChart", col("Seats", "Row"), m("Seat occupancy"), "Color row bar", "Share of days sold for each row with the 80% plan", line=(0.8, "Plan 80%"), span=(0, 1), axis="Categorical")
    picture(b, p, "Card hard plate", (1168, 568, 256, 316), "Title of the table of hardest seats")
    n.table("hardest", (1180, 620, 232, 252), [(col("Seats", "Seat"), "Seat", 46, {"left": True}), (col("Seats", "Position"), "Position", 68, {"left": True}), (m("Seat occupancy"), "Sold", 58), (m("Bar sold"), " ", 60, {"bar": "amber", "left": True})], (m("Seat occupancy"), "Ascending"), "Seats with the lowest share of days sold")
    return p


def system_page(b, grid):
    p = start(b, "System", grid, "Card system", "Design system")
    picture(b, p, "Card type", (16, TOP, 424, 348), "Type scale")
    picture(b, p, "Card colour", (456, TOP, 968, 348), "Colour roles")
    picture(b, p, "Card parts", (16, 516, 696, 368), "Shared parts and icons")
    picture(b, p, "Card shape", (728, 516, 696, 368), "Corners, spacing and motion")
    return p


def pages(b, grid, cabin):
    return [network_page(b, grid), cabin_page(b, grid, cabin), system_page(b, grid)]
