"""Connections desk, pages 2 to 4: network, cabin and the design system itself."""
import json
from pathlib import Path

from frame import head, picture, slicer, start, track
from system import ICONS, I, N, PAD, RADIUS, S, T, TOKENS, box, chip, dot_defs, dots, each, icon, key, line, panel, role, star, text, tone, when, words

MAP = json.loads((Path(__file__).parent / "land.json").read_text())  # Natural Earth 1:110m, public domain, projected around Casablanca
PICKED = 'VAR __names = CONCATENATEX ( VALUES ( Route[Route] ), Route[Route], " " ) VAR __one = SELECTEDVALUE ( Route[City], "" ) '
ON = "CONTAINSSTRING ( __names, Route[Route] )"
STATE = 'IF ( [On-time rate] >= 0.85, "teal", IF ( [On-time rate] >= 0.8, "amber", "red" ) )'
HUE = S(f'"var(--" & {STATE} & IF ( {ON}, "", "-soft" ) & ")"')
INKED, QUIET = tone(ON, "ink", "subtle"), tone(ON, "muted", "subtle")
PERCENT = lambda e, f="0.0%": T(f'FORMAT ( {e}, "{f}", "en-US" )')

WORST = head("Network", "Are we on time and within the delay budget?", "FALSE ()", "__line1", "__line2",
    'VAR __w = TOPN ( 1, ADDCOLUMNS ( ALL ( Route ), "@gap", [Delay cost] - [Delay budget], "@rate", [On-time rate] ), [@gap], DESC ) VAR __line1 = "Fix " & MINX ( __w, Route[City] ) & " first" '
    'VAR __line2 = FORMAT ( MINX ( __w, [@rate] ), "0%", "en-US" ) & " on time, " & FORMAT ( MINX ( __w, [@gap] ), "#,0", "en-US" ) & " MAD over its delay budget"')

CX, CY, R = 388, 300, 236
_edge = "IF ( Route[Chip x] < 300, Route[Chip x] + 128, Route[Chip x] )"
ROUTES = panel(776, 552, None, None, f"""{track(PAD, 16, 736, 40)}
<circle cx='{CX}' cy='{CY}' r='{R}' fill='url(#sea)' style='stroke:{role('line')}'/><path clip-path='url(#disc)' d='{MAP["land"]}' style='fill:{role('map')};stroke:{role('surface')}' stroke-width='.6'/>
{"".join(f"<circle cx='{CX}' cy='{CY}' r='{r}' style='fill:none;stroke:{role('subtle')}' stroke-dasharray='2 4'/>" + f"<text x='{CX + r * .5:.0f}' y='{CY + 4 + r * .866:.0f}' class='cap' text-anchor='middle' style='fill:{role('muted')};stroke:{role('map')}' stroke-width='4' paint-order='stroke'>{km:,} km</text>" for km, r in MAP["rings"])}
{each("ALL ( Route )", f"<path d='M{N('Route[Map x]')} {N('Route[Map y]')} L{N(_edge)} {N('Route[Chip y] + 24')}' style='stroke:{role('subtle')}' fill='none'/>")}
{each("ALL ( Route )", f"<line x1='{CX}' y1='{CY}' x2='{N('Route[Map x]')}' y2='{N('Route[Map y]')}' style='stroke:{HUE}' stroke-width='{N('1.5 + 7 * DIVIDE ( [Passengers], __top )')}' stroke-linecap='round'/>", f"IF ( {ON}, 10, 0 ) + Route[Order]")}
{each("ALL ( Route )", f"<circle cx='{N('Route[Map x]')}' cy='{N('Route[Map y]')}' r='6' style='fill:{role('surface')};stroke:{HUE}' stroke-width='3'/>")}
<rect x='{CX - 12}' y='{CY - 12}' width='24' height='24' rx='{RADIUS['control']}' style='fill:{role('ink')}'/><polygon points='{star(CX, CY, 7.5)}' style='fill:{role('amber')}'/>
{each("ALL ( Route )", f"<g transform='translate({N('Route[Chip x]')} {N('Route[Chip y]')})'><rect width='128' height='48' rx='{RADIUS['tile']}' style='fill:{role('surface')};stroke:{tone(ON, 'line', 'sunken')}'/><circle cx='16' cy='17' r='4' style='fill:{HUE}'/>" + words(28, 21, T("Route[City]"), "body", INKED, True) + words(28, 37, PERCENT("[On-time rate]", "0%") + " on time", "small", QUIET) + "</g>", "Route[Order]")}
{key(PAD, 508, "teal", "85% on time or more")}{key(PAD, 528, "amber", "80 to 85%")}{key(106, 528, "red", "under 80%")}{words(756, 528, "Line width shows passengers", "small", "muted", anchor="end")}""",
    PICKED + "VAR __top = MAXX ( ALL ( Route ), [Passengers] )",
    defs=f"<clipPath id='disc'><circle cx='{CX}' cy='{CY}' r='{R}'/></clipPath><radialGradient id='sea'><stop offset='.55' style='stop-color:{role('surface')}'/><stop offset='1' style='stop-color:{role('sunken')}'/></radialGradient>")

# One calendar, three readings on the same 30 day columns.
_d = lambda e: f"112 + 13.5 * ( DAY ( {e} ) - 1 )"
_rate = "DIVIDE ( Operations[Flights on time], Operations[Flights operated], 0 )"

_cell = f'"var(--" & IF ( CONTAINSSTRING ( __names, Operations[Route] ), IF ( {_rate} >= 0.85, "n-teal-dim", IF ( {_rate} >= 0.6, "n-amber", "n-red" ) ), "night-raised" ) & ")"'
_days = lambda y: "".join(words(f"{117.5 + 13.5 * (d - 1):.1f}", y, d, "cap", "night-muted", anchor="middle") for d in (1, 5, 10, 15, 20, 25, 30))
CALENDAR = panel(536, 552, "Every day, every route", "calendar-days", f"""
{each("ALL ( Route )", words(PAD, N("51 + 32 * Route[Order]"), T("Route[City]"), "body", tone(ON, "night-ink", "night-muted")))}
{each("ALL ( Operations )", box(N(_d("Operations[Date]")), N("34 + 32 * RELATED ( Route[Order] )"), 11.5, 26, S(_cell), "mark"))}{_days(268)}
{key(PAD, 296, "n-teal-dim", "85% on time or more", "night-muted")}{key(176, 296, "n-amber", "60 to 85%", "night-muted")}{key(274, 296, "n-red", "under 60%", "night-muted")}{line(PAD, 312, 516, 312, "night-line")}
{words(PAD, 340, "Missed", "body", "night-ink", True)}{words(PAD, 356, "connections", "small", "night-muted")}<text x='{PAD}' y='392' class='num' style='fill:{role('night-ink')}'>{I("[Missed connections]")}</text>
{each("ALL ( 'Calendar'[Date] )", box(N(_d("'Calendar'[Date]")), N("408 - 66 * DIVIDE ( [Missed connections], __most, 0 )"), 11.5, N("66 * DIVIDE ( [Missed connections], __most, 0 )"), tone("[Missed connections] = __most", "n-red", "n-teal"), "mark") + when("[Missed connections] = __most", words(N(_d("'Calendar'[Date]") + " + 5.75"), 336, I("__most"), "small", "n-red", True, "middle")), "'Calendar'[Date]")}{line(112, 408.5, 516, 408.5, "night-line")}
{words(PAD, 452, "On time", "body", "night-ink", True)}{words(PAD, 468, "target 85%", "small", "night-muted")}<text x='{PAD}' y='504' class='num' style='fill:{role('night-ink')}'>{I("100 * [On-time rate]")}%</text>
<path d='M117.75 520 {each("ALL ( 'Calendar'[Date] )", f"L{N(_d(chr(39) + 'Calendar' + chr(39) + '[Date]') + ' + 5.75')} {N('520 - 84 * [On-time rate]')} ", "'Calendar'[Date]")}L509.25 520 Z' fill='url(#fade)'/>
<polyline points='{each("ALL ( 'Calendar'[Date] )", f"{N(_d(chr(39) + 'Calendar' + chr(39) + '[Date]') + ' + 5.75')},{N('520 - 84 * [On-time rate]')} ", "'Calendar'[Date]")}' style='fill:none;stroke:{role('n-teal')}' stroke-width='2' stroke-linejoin='round'/>
{line(112, f"{520 - 84 * .85:.1f}", 516, f"{520 - 84 * .85:.1f}", "night-ink", 1, "2 4")}{_days(538)}""",
    PICKED + """VAR __rates = ADDCOLUMNS ( ALL ( 'Calendar'[Date] ), "@r", [On-time rate] ) VAR __worst = TOPN ( 1, __rates, [@r], ASC, 'Calendar'[Date], ASC ) VAR __most = MAXX ( ALL ( 'Calendar'[Date] ), [Missed connections] ) """,
    night=True, note=T("""IF ( __one = "", "All routes", __one ) & ", worst " & FORMAT ( MINX ( __worst, 'Calendar'[Date] ), "d mmm", "en-US" ) & ", " & FORMAT ( MINX ( __worst, [@r] ), "0%", "en-US" )"""),
    defs=f"<linearGradient id='fade' x1='0' y1='0' x2='0' y2='1'><stop offset='0' style='stop-color:{role('n-teal')};stop-opacity:.35'/><stop offset='1' style='stop-color:{role('n-teal')};stop-opacity:0'/></linearGradient>")

ONTIME = panel(304, 236, "Flights on time", "clock", f"""
<text x='{PAD - 2}' y='102' class='hero'>{I("100 * [On-time rate]")}<tspan class='num'>%</tspan><tspan dx='8' class='body' style='fill:{role('muted')}'>{I("__ok")} of {I("__all")}</tspan></text>
{chip(284, 78, '( __all - __ok ) & " late"', "red-tint", "red-strong")}{dots("__all", PAD, "116", "red", 264, "__p")}
<rect x='{PAD}' y='116' width='264' height='{N("INT ( __ok / __c ) * __p")}' style='fill:{role('surface')}'/><rect x='{PAD}' y='{N("116 + INT ( __ok / __c ) * __p")}' width='{N("MOD ( __ok, __c ) * __p")}' height='{N("__p")}' style='fill:{role('surface')}'/>{dots("__ok", PAD, "116", "teal", 264, "__p")}""",
    "VAR __ok = COALESCE ( SUM ( Operations[Flights on time] ), 0 ) VAR __all = COALESCE ( [Flights], 0 ) VAR __p = MIN ( 20, SQRT ( 25600 / __all ) ) VAR __c = INT ( 264 / __p ) ", defs=dot_defs("teal", "red"))

# Route lists share one row: name, mark, value.
_y = "( 82 + 22 * Route[Order] )"
_name = words(PAD, N(_y + " + 4"), T("Route[City]"), "body", INKED)
MONEY = panel(344, 236, "Delay cost against budget", "wallet", f"""
<text x='{PAD}' y='84' class='num'>{I("[Delay cost] / 1000")}k<tspan dx='6' class='body' style='fill:{role('muted')}'>MAD</tspan></text>{chip(324, 62, "__note", tone("__gap > 0", "red-tint", "teal-tint"), tone("__gap > 0", "red-strong", "teal-strong"))}
{each("ALL ( Route )", _name + box(100, N(_y + " - 4"), 172, 8, "sunken", "bar") + box(100, N(_y + " - 4"), N("172 * DIVIDE ( [Delay cost], __max )"), 8, S(f'"var(--" & IF ( [Delay cost] > [Delay budget], "red", "teal" ) & IF ( {ON}, "", "-soft" ) & ")"'), "bar")
      + box(N("99 + 172 * DIVIDE ( [Delay budget], __max )"), N(_y + " - 7"), 2, 14, tone(ON, "ink", "subtle"), "mark") + words(324, N(_y + " + 4"), I("[Delay cost] / 1000") + "k", "body", INKED, True, "end"), "Route[Order]")}""",
    PICKED + 'VAR __gap = [Delay cost] - [Delay budget] VAR __max = MAXX ( ALL ( Route ), MAX ( [Delay cost], [Delay budget] ) ) VAR __note = FORMAT ( ABS ( __gap ) / 1000, "#,0", "en-US" ) & "k " & IF ( __gap > 0, "over", "under" )')

GROWTH = lambda: 'FORMAT ( DIVIDE ( [Passengers], [Passengers LY] ) - 1, "+0.0%;-0.0%", "en-US" )'
PEOPLE = panel(336, 236, "Passengers", "users", f"""
<text x='{PAD}' y='84' class='num'>{I("[Passengers]")}</text>{chip(316, 62, GROWTH() + ' & " on last year"', "teal-tint", "teal-strong")}
{each("ALL ( Route )", _name + box(100, N(_y + " - 4"), N("108 * DIVIDE ( [Passengers], __max )"), 8, tone(ON, "teal", "teal-soft"), "bar") + words(264, N(_y + " + 4"), I("[Passengers]"), "body", INKED, True, "end") + words(316, N(_y + " + 4"), T(GROWTH()), "small", QUIET, anchor="end"), "Route[Order]")}""",
    PICKED + "VAR __max = MAXX ( ALL ( Route ), [Passengers] )")

LOAD = panel(296, 236, "Seats filled", "armchair", f"""
<text x='{PAD}' y='84' class='num'>{PERCENT("[Load factor]")}</text>{words(276, 84, "75% to 85% shown", "small", "muted", anchor="end")}
{each("ALL ( Route )", _name + line(100, N(_y), 220, N(_y), "line", 2) + f"<circle cx='{N('100 + 1200 * ( [Load factor] - 0.75 )')}' cy='{N(_y)}' r='5' style='fill:{tone(ON, 'teal', 'teal-soft')}'/>" + words(276, N(_y + " + 4"), PERCENT("[Load factor]"), "body", INKED, True, "end"), "Route[Order]")}""", PICKED)

# Cabin ----------------------------------------------------------------------
SOLD = "DIVIDE ( Seats[Days sold], Seats[Days offered] )"
KEEP = 'VAR __cabins = CONCATENATEX ( VALUES ( Seats[Cabin] ), Seats[Cabin], " " ) VAR __places = CONCATENATEX ( VALUES ( Seats[Position] ), Seats[Position], " " ) '
SEAT = f'"var(--" & IF ( CONTAINSSTRING ( __cabins, Seats[Cabin] ) && CONTAINSSTRING ( __places, Seats[Position] ), IF ( {SOLD} < 0.6, "n-red", IF ( {SOLD} < 0.75, "n-amber", IF ( {SOLD} < 0.85, "n-teal", "n-teal-high" ) ) ), "night-raised" ) & ")"'
K = .95
_row = f"{K} * IF ( Seats[Row] < 10, 138 + 34 * Seats[Row] + 4, 122 + 29 * Seats[Row] )"
PLAN = panel(1328, 440, "Share of days each seat was sold", "armchair", f"""
{track(716, 16, 204, 40, True)}{track(932, 16, 376, 40, True)}
<g clip-path='url(#plate)'><g transform='scale({K})'><path d='M460 84 L540 0 H690 L660 84 Z M460 296 L500 338 H676 L660 296 Z M1330 120 L1376 72 H1420 V308 H1376 L1330 260 Z' style='fill:{role('night-raised')}'/>
<path d='M34 190 C48 122 108 78 206 78 H1290 C1350 78 1400 120 1440 160 V220 C1400 260 1350 302 1290 302 H206 C108 302 48 258 34 190 Z' fill='url(#hull)'/><path d='M122 190 C122 130 140 94 206 94 H1304 C1336 94 1356 130 1362 190 C1356 250 1336 286 1304 286 H206 C140 286 122 250 122 190 Z' style='fill:{role('night')}'/>
<path d='M58 178 C66 156 80 140 98 128 L108 178 Z M58 202 C66 224 80 240 98 252 L108 202 Z' style='fill:{role('night')}'/>
{each("ALL ( Seats )", "<use href='#" + S('IF ( Seats[Cabin] = "Business", "b", "s" )') + f"' x='{N('Seats[Plan x]')}' y='{N('Seats[Plan y]')}' style='fill:{S(SEAT)}'/>")}</g></g>
{words(PAD, 352, "Sold by row", "body", "night-ink", True)}{words(PAD, 368, "plan 80%", "small", "night-muted")}
{each("VALUES ( Seats[Row] )", box(N(_row), N("404 - 76 * [Seat occupancy]"), 18, N("76 * [Seat occupancy]"), tone("[Seat occupancy] < 0.7", "n-amber", "n-teal"), "mark"), "Seats[Row]")}{line(160, 404.5, 1262, 404.5, "night-line")}{line(160, 343.2, 1262, 343.2, "night-ink", 1, "2 4")}
{each("FILTER ( ALL ( Seats[Row] ), MOD ( Seats[Row], 5 ) = 0 || Seats[Row] = 1 )", words(N(f"9 + {_row}"), 422, I("Seats[Row]"), "cap", "night-muted", anchor="middle"), "Seats[Row]")}
{key(716, 310, "n-red", "under 60%", "night-muted")}{key(806, 310, "n-amber", "60 to 75%", "night-muted")}{key(896, 310, "n-teal", "75 to 85%", "night-muted")}{key(986, 310, "n-teal-high", "85% or more", "night-muted")}""",
    KEEP, night=True, defs=f"<linearGradient id='hull' x1='0' y1='0' x2='0' y2='1'><stop offset='0' style='stop-color:{role('hull-low')}'/><stop offset='.45' style='stop-color:{role('hull')}'/><stop offset='1' style='stop-color:{role('hull-low')}'/></linearGradient><rect id='s' width='19' height='15' rx='{RADIUS['bar']}'/><rect id='b' width='28' height='19' rx='{RADIUS['bar']}'/><clipPath id='plate'><rect width='1328' height='440' rx='{RADIUS['panel']}'/></clipPath>")

_fact = lambda y, label, value, color="ink": words(PAD, y, label, "body", "muted") + words(284, y, value, "body", color, True, "end")
SOLDCARD = panel(304, 348, "Seats sold", "target", f"""
<text x='{PAD - 2}' y='102' class='hero'>{I("100 * [Seat occupancy]")}<tspan class='num'>%</tspan></text>{chip(284, 78, '__gap & " points to plan"', tone("__gap < 0", "amber-tint", "teal-tint"), tone("__gap < 0", "amber-strong", "teal-strong"), 6.3)}
{words(PAD, 126, "of the seat days on offer", "body", "muted")}{box(PAD, 146, 264, 12, "sunken", "pill")}{box(PAD, 146, N("264 * [Seat occupancy]"), 12, "teal", "pill")}{box(PAD + 264 * .8 - 1, 140, 2, 24, "ink", "mark")}{words(PAD + 264 * .8, 182, "plan 80%", "cap", "muted", anchor="middle")}
{line(PAD, 200, 284, 200)}{_fact(226, "Seats", I("[Seat count]"))}{line(PAD, 240, 284, 240)}{_fact(264, "Sold under 60% of days", I("[Weak seats]"), tone("[Weak seats] > 0", "red-strong", "ink"))}{line(PAD, 278, 284, 278)}{_fact(302, "Revenue per day sold", I("[Revenue per day sold]") + " MAD")}""",
    'VAR __gap = ROUND ( 100 * [Seat occupancy], 0 ) - 80')

_py = 'SWITCH ( Seats[Position], "Window", 80, "Middle", 168, 256 )'
_in = "CONTAINSSTRING ( __places, Seats[Position] )"
SEATS_HERE = "FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) )"
POSITION = panel(344, 348, "Where you sit decides it", "users", each(SEATS_HERE,
    words(PAD, N(_py), T("Seats[Position]"), "title", tone(_in, "ink", "subtle")) + words(PAD, N(_py + " + 18"), I("[Seat count]") + " seats, " + I("[Weak seats]") + " sell badly", "small", tone(_in, "muted", "subtle"))
    + f"<text x='324' y='{N(_py + ' + 8')}' class='num' text-anchor='end' style='fill:{tone(_in, 'ink', 'subtle')}'>{I('100 * [Seat occupancy]')}%</text>"
    + box(PAD, N(_py + " + 32"), 304, 12, "sunken", "pill") + box(PAD, N(_py + " + 32"), N("304 * [Seat occupancy]"), 12, S(f'"var(--" & IF ( [Seat occupancy] < 0.75, "amber", "teal" ) & IF ( {_in}, "", "-soft" ) & ")"'), "pill") + box(PAD + 304 * .8 - 1, N(_py + " + 28"), 2, 20, tone(_in, "ink", "subtle"), "mark")), KEEP)

_gap = "( ( [Seat revenue] - [Seat revenue target] ) / 24000 )"
_bar = lambda name, y, test: words(PAD, N(y + " + 4"), T(name), "body", tone(test, "ink", "subtle")) + box(N(f"200 + MIN ( 0, {_gap} )"), N(y + " - 8"), N(f"ABS ( {_gap} )"), 16, S(f'"var(--" & IF ( {_gap} < 0, "red", "teal" ) & IF ( {test}, "", "-soft" ) & ")"'), "bar") + f"<text x='{N(f'200 + IF ( {_gap} < 0, 8, -8 )')}' y='{N(y + ' + 4')}' class='body b' text-anchor='{S(f'IF ( {_gap} < 0, {chr(34)}start{chr(34)}, {chr(34)}end{chr(34)} )')}' style='fill:{tone(test, 'ink', 'subtle')}'>{T('FORMAT ( ( [Seat revenue] - [Seat revenue target] ) / 1000000, "+0.0;-0.0", "en-US" )')}M</text>"
_cy = 'IF ( Seats[Cabin] = "Business", 280, 312 )'
REVENUE = panel(336, 348, "Revenue against target", "banknote", f"""
<text x='{PAD}' y='84' class='num'>{T('FORMAT ( [Seat revenue] / 1000000, "0.0", "en-US" )')}M<tspan dx='6' class='body' style='fill:{role('muted')}'>MAD</tspan></text>{chip(316, 62, "__note", tone("__gap < 0", "red-tint", "teal-tint"), tone("__gap < 0", "red-strong", "teal-strong"))}
{words(PAD, 120, "By position", "small", "muted")}{each(SEATS_HERE, _bar("Seats[Position]", 'SWITCH ( Seats[Position], "Window", 144, "Middle", 176, 208 )', _in))}{line(PAD, 232, 316, 232)}
{words(PAD, 256, "By cabin", "small", "muted")}{each("ALL ( Seats[Cabin] )", when("ISBLANK ( [Seat count] )", words(PAD, N(_cy + " + 4"), T('Seats[Cabin] & " has no such seat"'), "small", "muted"), _bar("Seats[Cabin]", _cy, "CONTAINSSTRING ( __cabins, Seats[Cabin] )")))}
{line(200, 130, 200, 222, "ink")}{line(200, 266, 200, 326, "ink")}""",
    KEEP + 'VAR __gap = [Seat revenue] - [Seat revenue target] VAR __note = FORMAT ( ABS ( __gap ) / 1000000, "0.0", "en-US" ) & "M " & IF ( __gap < 0, "under", "over" )')

_rank = "( RANKX ( __few, [@k],, ASC ) - 1 )"
_hy = f"( 64 + 34 * {_rank} )"
HARDEST = panel(296, 348, "Hardest seats to sell", "list-ordered", each("__few",
    box(PAD, N(_hy), 44, 24, "sunken", "control") + words(PAD + 22, N(_hy + " + 16.5"), T("Seats[Seat]"), "body", bold=True, anchor="middle") + words(76, N(_hy + " + 16.5"), T("Seats[Position]"), "body", "muted")
    + box(136, N(_hy + " + 9"), 88, 6, "line", "mark") + box(136, N(_hy + " + 9"), N(f"88 * {SOLD}"), 6, tone(f"{SOLD} < 0.6", "red", "amber"), "mark") + words(276, N(_hy + " + 16.5"), I(f"100 * {SOLD}") + "%", "body", bold=True, anchor="end"), "[@k]"),
    'VAR __key = ADDCOLUMNS ( Seats, "@k", Seats[Days sold] * 1000 + Seats[Plan order] ) VAR __few = TOPN ( 8, __key, [@k], ASC )', note="days sold", accent="amber")

MIDDLE = head("Cabin", "Which seats do we fail to sell?", "FALSE ()", "__line1", "__line2",
    'VAR __w = TOPN ( 1, ADDCOLUMNS ( FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) ), "@o", [Seat occupancy], "@gap", [Seat revenue] - [Seat revenue target] ), [@o], ASC ) VAR __gap = MINX ( __w, [@gap] ) '
    'VAR __line1 = MINX ( __w, Seats[Position] ) & " seats sell worst" VAR __line2 = FORMAT ( MINX ( __w, [@o] ), "0%", "en-US" ) & " of days sold, " & FORMAT ( ABS ( __gap ), "#,0", "en-US" ) & " MAD " & IF ( __gap < 0, "under", "over" ) & " target"')

# The system, drawn from the same tokens and parts as every other panel ------
_names = {"cap": "Axis and captions", "small": "Notes and legends", "body": "Labels and rows", "title": "Panel titles", "head": "Page title", "num": "57,400", "hero": "57,400"}

TYPE = panel(424, 372, "Type", "list-ordered", "".join(words(PAD, y + 8, _names[k], k) + words(404, y + 8, f"{k}, {TOKENS['type'][k][0]} px", "small", "muted", anchor="end") + (line(PAD, y + 24, 404, y + 24) if k != "hero" else "") for k, y in zip(TOKENS["type"], [74, 106, 140, 178, 222, 274, 336])), note="Archivo")

COLOR = panel(888, 372, "Colour roles", "palette", "".join(
    words(PAD, 84 + i * 72, title, "body", bold=True) + words(PAD, 100 + i * 72, note, "small", "muted") + "".join(box(232 + j * 162, 64 + i * 72, 150, 36, n, "control") + words(232 + j * 162, 116 + i * 72, n, "cap", "muted") for j, n in enumerate(names))
    for i, (title, note, names) in enumerate((("Teal", "seated, on time, good", ("teal", "teal-strong", "teal-soft", "teal-tint")), ("Amber", "late connection, watch", ("amber", "amber-strong", "amber-soft", "amber-tint")), ("Red", "missed, over budget", ("red", "red-strong", "red-soft", "red-tint")), ("Neutral", "text, lines and plates", ("ink", "muted", "line", "sunken")))))
    + f"<text x='868' y='35' class='small' text-anchor='end' style='fill:{role('muted')}'>One meaning per colour on every page</text>")
PARTS = panel(656, 416, "Parts", "layout-dashboard", f"""
{words(PAD, 84, "Chips", "small", "muted")}{chip(100, 96, '"89% board"', "teal-tint", "teal-strong")}{chip(180, 96, '"46 late"', "red-tint", "red-strong")}{chip(272, 96, '"2 to plan"', "amber-tint", "amber-strong")}{chip(352, 96, '"Neutral"')}
{words(PAD, 156, "Bar against a budget", "small", "muted")}{box(PAD, 172, 280, 8, "sunken")}{box(PAD, 172, 210, 8, "teal")}{box(250, 169, 2, 14, "ink", "mark")}{words(340, 156, "Selected and quiet", "small", "muted")}{box(340, 172, 120, 8, "teal")}{box(472, 172, 120, 8, "teal-soft")}
{words(PAD, 216, "Legend", "small", "muted")}{key(PAD, 240, "teal", "Already seated")}{key(140, 240, "amber", "Late connection")}{key(270, 240, "red", "Misses it")}
{words(PAD, 276, "Icons, 2 px line on a 24 grid", "small", "muted")}{"".join(box(PAD + i % 12 * 51, 288 + i // 12 * 46, 40, 40, "teal-tint", "control") + icon(n, PAD + 10 + i % 12 * 51, 298 + i // 12 * 46, 20) for i, n in enumerate(ICONS))}
{words(PAD, 400, "Lucide icons, ISC licence. Archivo typeface, Open Font License.", "small", "muted")}""")
SHAPE = panel(656, 416, "Shape and space", "target", f"""
{words(PAD, 84, "Corners", "small", "night-muted")}{"".join(box(PAD + i * 124, 98, 104, 64, "night-sunken", k) + words(PAD + i * 124 + 52, 182, f"{k}, {v if v < 99 else 'round'}", "small", "night-muted", anchor="middle") for i, (k, v) in enumerate((k, RADIUS[k]) for k in ("mark", "bar", "control", "tile", "panel")))}
{words(PAD, 224, "Spacing in steps of 4", "small", "night-muted")}{"".join(box(x, 240, w, 24, "n-teal", "mark") + words(x + w / 2, 282, w, "small", "night-muted", anchor="middle") for x, w in ((20, 4), (44, 8), (72, 12), (104, 16), (140, 20), (180, 28), (228, 40), (288, 64)))}
{words(PAD, 312, "Colours on the dark panel", "small", "night-muted")}{"".join(box(PAD + i * 88, 324, 76, 36, n, "control") + words(PAD + i * 88 + 38, 376, n[2:], "cap", "night-muted", anchor="middle") for i, n in enumerate(("n-teal-high", "n-teal", "n-teal-dim", "n-amber", "n-amber-dim", "n-red", "n-red-dim")))}
{words(PAD, 400, "One dark panel per page, for the decision or the densest view.", "small", "night-muted")}""", night=True)
SYSTEM = head("Design system", "Every panel in this report is built from these tokens and parts", "TRUE ()", '"Light and dark from one measure"', '"Use the switch at the bottom left"', "")

CARDS = {"Card worst route": WORST, "Card routes": ROUTES, "Card calendar": CALENDAR, "Card flights on time": ONTIME, "Card delay money": MONEY, "Card people carried": PEOPLE, "Card seats filled": LOAD,
         "Card weakest position": MIDDLE, "Card seat plan": PLAN, "Card seats sold": SOLDCARD, "Card position": POSITION, "Card revenue gap": REVENUE, "Card hardest seats": HARDEST,
         "Card system": SYSTEM, "Card type": TYPE, "Card colour": COLOR, "Card parts": PARTS, "Card shape": SHAPE}


def pages(b, grid):
    n = start(b, "Network", grid, "Card worst route", "Route to fix first")
    picture(b, n, "Card routes", (96, 80, 776, 552), "On-time rate and passengers of each route from Casablanca")
    picture(b, n, "Card calendar", (888, 80, 536, 552), "On-time rate, missed connections and punctuality for each day")
    picture(b, n, "Card flights on time", (96, 648, 304, 236), "Share of flights that left on time")
    picture(b, n, "Card delay money", (416, 648, 344, 236), "Delay cost against budget for each route")
    picture(b, n, "Card people carried", (776, 648, 336, 236), "Passengers for each route against last year")
    picture(b, n, "Card seats filled", (1128, 648, 296, 236), "Load factor for each route")
    slicer(b, n, "route", (120, 100, 728, 32), "Route", "City", count=6)
    c = start(b, "Cabin", grid, "Card weakest position", "Seat position that sells worst")
    picture(b, c, "Card seat plan", (96, 80, 1328, 440), "Share of days each of the 302 seats was sold")
    picture(b, c, "Card seats sold", (96, 536, 304, 348), "Share of seat days sold")
    picture(b, c, "Card position", (416, 536, 344, 348), "Share of days sold by window, middle and aisle")
    picture(b, c, "Card revenue gap", (776, 536, 336, 348), "Seat revenue above or below target by position and cabin")
    picture(b, c, "Card hardest seats", (1128, 536, 296, 348), "Eight seats with the lowest share of days sold")
    slicer(b, c, "cabin", (816, 100, 196, 32), "Seats", "Cabin", count=2, night=True)
    slicer(b, c, "position", (1032, 100, 368, 32), "Seats", "Position", count=3, night=True)
    s = start(b, "System", grid, "Card system", "Design system")
    picture(b, s, "Card type", (96, 80, 424, 372), "Type scale")
    picture(b, s, "Card colour", (536, 80, 888, 372), "Colour roles")
    picture(b, s, "Card parts", (96, 468, 656, 416), "Shared parts and icons")
    picture(b, s, "Card shape", (768, 468, 656, 416), "Corners, spacing and colours on dark")
    return [n, c, s]
