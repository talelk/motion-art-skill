"""Network and Cabin panels and pages for the Connections desk edition. Plain templates: $NAME inserts a colour or a prepared loop."""
import json
import math
from pathlib import Path

from desk import AMBER, GROUND, INK, LINE, MUTED, PALE, PILLS, RED, TEAL, blank, dots, each, panel, pattern, picture, slicer, star, t, text

COLORS = {"INK": INK, "TEAL": TEAL, "AMBER": AMBER, "RED": RED, "MUTED": MUTED, "LINE": LINE, "PALE": PALE, "GROUND": GROUND}
MAP = json.loads((Path(__file__).parent / "land.json").read_text())  # Natural Earth 1:110m, public domain, projected around Casablanca


def fill(s, parts=None):
    for k, v in sorted({**COLORS, **(parts or {})}.items(), key=lambda kv: -len(kv[0])):
        s = s.replace("$" + k, v)
    return s


def draw(w, h, body, variables="", plate="#FFFFFF", ink=INK, radius=14, **loops):
    rows = {k: "{{s: " + each(table, fill(body_), order) + "}}" for k, (table, body_, order) in loops.items()}
    return panel(w, h, fill(body, rows), fill(variables), plate, ink, radius)


PICKED = 'VAR __names = CONCATENATEX ( VALUES ( Route[Route] ), Route[Route], " " ) VAR __one = SELECTEDVALUE ( Route[City], "" ) '
ON = 'IF ( CONTAINSSTRING ( __names, Route[Route] ), "1", ".25" )'
HUE = 'IF ( [On-time rate] >= 0.85, "$TEAL", IF ( [On-time rate] >= 0.8, "$AMBER", "$RED" ) )'
HEAD = lambda s, x=20: t(x, 32, s, 14.5, weight=600)
WHERE = '"{{t: IF ( __one = "", "all routes", __one )}}"'

ROUTES = draw(790, 572, f"""
<defs><clipPath id='disc'><circle cx='395' cy='318' r='250'/></clipPath></defs>
<circle cx='395' cy='318' r='250' fill='#fff'/><path clip-path='url(#disc)' d='{MAP["land"]}' fill='#CFDDE0'/>
{"".join(f"<circle cx='395' cy='318' r='{r}' fill='none' stroke='$TEAL' stroke-opacity='.45' stroke-dasharray='2 4'/><text x='{395 + r * .707:.0f}' y='{322 + r * .707:.0f}' text-anchor='middle' font-size='12' fill='$MUTED' stroke='#fff' stroke-width='5' paint-order='stroke'>{km:,} km</text>" for km, r in MAP["rings"])}
$lines<rect x='384' y='307' width='22' height='22' rx='6' fill='$INK'/><polygon points='{star(395, 318, 7)}' fill='$AMBER'/>
$chips""", PICKED + "VAR __top = MAXX ( ALL ( Route ), [Passengers] )",
    lines=("ALL ( Route )", f"""<g opacity='{{{{s: {ON}}}}}'><line x1='395' y1='318' x2='{{{{n: Route[Map x]}}}}' y2='{{{{n: Route[Map y]}}}}' stroke='{{{{s: {HUE}}}}}' stroke-width='{{{{n: 2 + 9 * DIVIDE ( [Passengers], __top )}}}}' stroke-linecap='round'/>
<circle cx='{{{{n: Route[Map x]}}}}' cy='{{{{n: Route[Map y]}}}}' r='7.5' fill='#fff' stroke='{{{{s: {HUE}}}}}' stroke-width='4'/></g>""", "Route[Order]"),
    chips=("ALL ( Route )", f"""<g opacity='{{{{s: {ON}}}}}'><rect x='{{{{n: Route[Chip x]}}}}' y='{{{{n: Route[Chip y]}}}}' width='124' height='44' rx='11' fill='$INK'/><text x='{{{{n: Route[Chip x] + 12}}}}' y='{{{{n: Route[Chip y] + 18}}}}' font-size='14' font-weight='700' fill='#fff'>{{{{t: Route[City]}}}}</text>
<text x='{{{{n: Route[Chip x] + 12}}}}' y='{{{{n: Route[Chip y] + 35}}}}' font-size='12.5' fill='#D4E2E6'>{{{{i: 100 * [On-time rate]}}}}% on time</text></g>""", "Route[Order]"), plate=None)

ONTIME = draw(296, 296, f"""<defs>{pattern("a", TEAL)}{pattern("b", RED)}</defs>{HEAD("Flights on time")}
<text x='18' y='92' font-size='58' font-weight='700' letter-spacing='-1.5'>{{{{i: 100 * [On-time rate]}}}}<tspan font-size='30' letter-spacing='0'>%</tspan><tspan dx='8' font-size='14' font-weight='400' letter-spacing='0' fill='$MUTED'>{{{{i: __ok}}}} of {{{{i: __all}}}} flights</tspan></text>
{dots("__all", "106", "b")}<rect x='20' y='106' width='260' height='{{{{n: INT ( __ok / 32 ) * 8.1}}}}' fill='#fff'/><rect x='20' y='{{{{n: 106 + INT ( __ok / 32 ) * 8.1}}}}' width='{{{{n: MOD ( __ok, 32 ) * 8.1}}}}' height='8.1' fill='#fff'/>{dots("__ok", "106", "a")}
{t(20, 286, "{{t: __note}}", 13, MUTED)}""",
    "VAR __ok = COALESCE ( SUM ( Operations[Flights on time] ), 0 ) VAR __all = COALESCE ( [Flights], 0 ) " + PICKED + 'VAR __note = ( __all - __ok ) & " left late, " & IF ( __one = "", "all routes", __one )')

MONEY = draw(296, 264, f"""{HEAD("Delay cost against budget")}
<text x='18' y='78' font-size='38' font-weight='700' letter-spacing='-1'>{{{{i: [Delay cost] / 1000}}}}k<tspan dx='8' font-size='14' font-weight='400' letter-spacing='0' fill='{{{{s: IF ( __gap > 0, "$RED", "$MUTED" )}}}}'>{{{{t: __note}}}}</tspan></text>$rows""",
    PICKED + 'VAR __gap = [Delay cost] - [Delay budget] VAR __max = MAXX ( ALL ( Route ), MAX ( [Delay cost], [Delay budget] ) ) VAR __note = FORMAT ( ABS ( __gap ) / 1000, "#,0", "en-US" ) & "k MAD " & IF ( __gap > 0, "over", "under" )',
    rows=("ALL ( Route )", f"""<g opacity='{{{{s: {ON}}}}}'><text x='20' y='{{{{n: 82 + 27 * Route[Order]}}}}' font-size='13'>{{{{t: Route[City]}}}}</text>
<rect x='98' y='{{{{n: 71 + 27 * Route[Order]}}}}' width='178' height='13' rx='3' fill='$GROUND'/><rect x='98' y='{{{{n: 71 + 27 * Route[Order]}}}}' width='{{{{n: 178 * DIVIDE ( [Delay cost], __max )}}}}' height='13' rx='3' fill='{{{{s: IF ( [Delay cost] > [Delay budget], "$RED", "$TEAL" )}}}}'/>
<rect x='{{{{n: 97 + 178 * DIVIDE ( [Delay budget], __max )}}}}' y='{{{{n: 67 + 27 * Route[Order]}}}}' width='2.5' height='21' fill='$INK'/></g>""", "Route[Order]"))

DAYS = draw(304, 572, f"""{t(20, 33, "Every day, every route", 14.5, "#fff", 600)}{t(20, 54, "{{t: __note}}", 13, "#C9DADF")}$heads$days$cells
{"".join(f"<rect x='{x}' y='546' width='11' height='11' rx='2.5' fill='{c}'/>" + t(x + 16, 556, s, 12, "#C9DADF") for x, c, s in ((20, "#3F8D9B", "85% or more"), (120, AMBER, "60 to 85%"), (206, "#FF6A55", "under 60%")))}""",
    PICKED + """VAR __rates = ADDCOLUMNS ( ALL ( 'Calendar'[Date] ), "@r", [On-time rate] ) VAR __worst = TOPN ( 1, __rates, [@r], ASC, 'Calendar'[Date], ASC )
VAR __note = "Worst day: " & FORMAT ( MINX ( __worst, 'Calendar'[Date] ), "d mmm", "en-US" ) & ", " & FORMAT ( MINX ( __worst, [@r] ), "0%", "en-US" ) & " on time" """.replace("\n", " "),
    plate=INK, radius=18,
    heads=("ALL ( Route )", "<text x='{{n: 26.5 + 40 * Route[Order]}}' y='80' text-anchor='middle' font-size='12' font-weight='600' fill='#fff'>{{t: SUBSTITUTE ( Route[Route], \"CMN-\", \"\" )}}</text>", "Route[Order]"),
    days=("GENERATESERIES ( 1, 30, 1 )", "<text x='38' y='{{n: 85 + 15 * [Value]}}' text-anchor='end' font-size='11' fill='#A9C2C9'>{{s: IF ( MOD ( [Value], 5 ) = 0 || [Value] = 1, [Value] & \"\", \"\" )}}</text>", "[Value]"),
    cells=("ALL ( Operations )", "<rect x='{{n: 8 + 40 * RELATED ( Route[Order] )}}' y='{{n: 74 + 15 * DAY ( Operations[Date] )}}' width='37' height='12.5' rx='3' fill='{{s: IF ( Operations[Flights on time] >= 0.85 * Operations[Flights operated], \"#3F8D9B\", IF ( Operations[Flights on time] >= 0.6 * Operations[Flights operated], \"$AMBER\", \"#FF6A55\" ) )}}' opacity='{{s: IF ( CONTAINSSTRING ( __names, Operations[Route] ), \"1\", \".2\" )}}'/>", None))

PEOPLE = draw(536, 196, f"""{t(20, 30, "Passengers", 14.5, weight=600)}<text x='516' y='30' text-anchor='end' font-size='13' fill='$MUTED'>{{{{i: [Passengers]}}}} carried, {{{{t: FORMAT ( DIVIDE ( [Passengers], [Passengers LY] ) - 1, "+0.0%;-0.0%", "en-US" )}}}} on last year</text>$rows""",
    PICKED + "VAR __max = MAXX ( ALL ( Route ), MAX ( [Passengers], [Passengers LY] ) )",
    rows=("ALL ( Route )", f"""<g opacity='{{{{s: {ON}}}}}'><text x='20' y='{{{{n: 34 + 24 * Route[Order]}}}}' font-size='13'>{{{{t: Route[City]}}}}</text><rect x='108' y='{{{{n: 23 + 24 * Route[Order]}}}}' width='{{{{n: 290 * DIVIDE ( [Passengers], __max )}}}}' height='14' rx='3' fill='$TEAL'/>
<rect x='{{{{n: 107 + 290 * DIVIDE ( [Passengers LY], __max )}}}}' y='{{{{n: 20 + 24 * Route[Order]}}}}' width='2.5' height='20' fill='$INK'/><text x='456' y='{{{{n: 34 + 24 * Route[Order]}}}}' text-anchor='end' font-size='13' font-weight='600'>{{{{i: [Passengers]}}}}</text><text x='516' y='{{{{n: 34 + 24 * Route[Order]}}}}' text-anchor='end' font-size='13' fill='$MUTED'>{{{{t: FORMAT ( DIVIDE ( [Passengers], [Passengers LY] ) - 1, "+0.0%;-0.0%", "en-US" )}}}}</text></g>""", "Route[Order]"))

MISSED = draw(432, 196, f"""{t(20, 30, "Missed connections by day", 14.5, weight=600)}<text x='412' y='30' text-anchor='end' font-size='13' fill='$MUTED'>{{{{i: [Missed connections]}}}} in the month</text>
<line x1='20' x2='412' y1='164' y2='164' stroke='$INK' stroke-width='1.5'/>$bars{"".join(t(20 + 13.1 * (d - 1) + 5.3, 182, d, 12, MUTED, anchor="middle") for d in (1, 10, 20, 30))}""",
    PICKED + "VAR __max = MAXX ( ALL ( 'Calendar'[Date] ), [Missed connections] )",
    bars=("ALL ( 'Calendar'[Date] )", """<rect x='{{n: 20 + 13.1 * ( DAY ( 'Calendar'[Date] ) - 1 )}}' y='{{n: 164 - 100 * DIVIDE ( [Missed connections], __max )}}' width='10.6' height='{{n: 100 * DIVIDE ( [Missed connections], __max )}}' rx='2' fill='{{s: IF ( [On-time rate] < 0.7, "$RED", "$PALE" )}}'/>{{s: IF ( [Missed connections] = __max, $peak, "" )}}""".replace("$peak", text("<text x='{{n: 25.3 + 13.1 * ( DAY ( 'Calendar'[Date] ) - 1 )}}' y='58' text-anchor='middle' font-size='13' font-weight='700'>{{i: __max}}</text>")), "'Calendar'[Date]"))

LOAD = draw(400, 196, f"""{t(20, 30, "Seats filled", 14.5, weight=600)}<text x='380' y='30' text-anchor='end' font-size='13' fill='$MUTED'>{{{{t: FORMAT ( [Load factor], "0.0%", "en-US" )}}}} on average</text>
{"".join(f"<line x1='{108 + 13.2 * (p - 75)}' x2='{108 + 13.2 * (p - 75)}' y1='44' y2='178' stroke='$LINE'/>" + t(108 + 13.2 * (p - 75), 190, f"{p}%", 11.5, MUTED, anchor="middle") for p in (75, 80, 85, 90))}$rows""", PICKED,
    rows=("ALL ( Route )", f"""<g opacity='{{{{s: {ON}}}}}'><text x='20' y='{{{{n: 34 + 22 * Route[Order]}}}}' font-size='13'>{{{{t: Route[City]}}}}</text><line x1='108' x2='{{{{n: 108 + 1320 * ( [Load factor] - 0.75 )}}}}' y1='{{{{n: 29.5 + 22 * Route[Order]}}}}' y2='{{{{n: 29.5 + 22 * Route[Order]}}}}' stroke='$TEAL' stroke-width='2.5'/><circle cx='{{{{n: 108 + 1320 * ( [Load factor] - 0.75 )}}}}' cy='{{{{n: 29.5 + 22 * Route[Order]}}}}' r='6.5' fill='$TEAL'/>
<text x='{{{{n: 122 + 1320 * ( [Load factor] - 0.75 )}}}}' y='{{{{n: 34 + 22 * Route[Order]}}}}' font-size='13' font-weight='600' stroke='#fff' stroke-width='4' paint-order='stroke'>{{{{t: FORMAT ( [Load factor], "0.0%", "en-US" )}}}}</text></g>""", "Route[Order]"))

MARK = "<rect width='470' height='56' rx='28' fill='#fff'/><circle cx='28' cy='28' r='14' fill='$RED'/><path d='M28 20.5 V30 M28 35 V35.2' stroke='#fff' stroke-width='2.8' stroke-linecap='round'/>" + t(54, 25, "{{t: __line1}}", 15.5, weight=700) + t(54, 43, "{{t: __line2}}", 13, MUTED)
WORST = draw(470, 56, MARK, 'VAR __w = TOPN ( 1, ADDCOLUMNS ( ALL ( Route ), "@gap", [Delay cost] - [Delay budget], "@rate", [On-time rate] ), [@gap], DESC ) VAR __line1 = "Fix " & MINX ( __w, Route[City] ) & " first" VAR __line2 = FORMAT ( MINX ( __w, [@rate] ), "0%", "en-US" ) & " on time, " & FORMAT ( MINX ( __w, [@gap] ), "#,0", "en-US" ) & " MAD over its delay budget"', plate=None)

# Cabin: the seat plan and the sold share per row share one axis.
SOLD = "DIVIDE ( Seats[Days sold], Seats[Days offered] )"
SEAT_HUE = f'IF ( {SOLD} < 0.6, "#FF6A55", IF ( {SOLD} < 0.75, "#F7B34C", IF ( {SOLD} < 0.85, "#4FA3B0", "#A6E0E6" ) ) )'
KEEP = "VAR __cabins = CONCATENATEX ( VALUES ( Seats[Cabin] ), Seats[Cabin], \" \" ) VAR __places = CONCATENATEX ( VALUES ( Seats[Position] ), Seats[Position], \" \" ) "
PLAN = draw(1392, 452, f"""<defs><linearGradient id='hull' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#E9F0F1'/><stop offset='.5' stop-color='#fff'/><stop offset='1' stop-color='#D3DFE2'/></linearGradient><rect id='s' width='19' height='15' rx='4'/><rect id='b' width='28' height='19' rx='5'/><clipPath id='plate'><rect width='1392' height='452' rx='18'/></clipPath></defs>
<g clip-path='url(#plate)'><path d='M560 84 L640 0 H790 L760 84 Z M560 296 L600 338 H776 L760 296 Z' fill='#214B57'/><path d='M1290 120 L1350 56 H1420 V324 H1350 L1290 260 Z' fill='#214B57'/>
<path d='M34 190 C48 122 108 78 206 78 H1250 C1330 78 1400 120 1440 170 V210 C1400 260 1330 302 1250 302 H206 C108 302 48 258 34 190 Z' fill='url(#hull)'/>
<path d='M122 190 C122 130 140 94 206 94 H1246 C1300 94 1336 126 1350 190 C1336 254 1300 286 1246 286 H206 C140 286 122 250 122 190 Z' fill='#17404C'/><path d='M58 178 C66 156 80 140 98 128 L108 178 Z M58 202 C66 224 80 240 98 252 L108 202 Z' fill='#17404C'/></g>
$seats{t(24, 34, "Share of days each seat was sold", 14.5, "#fff", 600)}
{"".join(f"<rect x='{x}' y='23' width='13' height='13' rx='3' fill='{c}'/>" + t(x + 19, 34, s, 12.5, "#C9DADF") for x, c, s in ((960, "#FF6A55", "under 60%"), (1058, "#F7B34C", "60 to 75%"), (1156, "#4FA3B0", "75 to 85%"), (1254, "#A6E0E6", "85% and more")))}
{t(24, 372, "By row", 13, "#C9DADF")}<line x1='160' x2='1330' y1='{{{{n: 420 - 70 * 0.8}}}}' y2='{{{{n: 420 - 70 * 0.8}}}}' stroke='#fff' stroke-opacity='.6' stroke-dasharray='3 4'/>{t(1338, 368, "80%", 12, "#C9DADF")}$rows$labels""",
    KEEP, plate=INK, radius=18,
    seats=("ALL ( Seats )", "<use href='#{{s: IF ( Seats[Cabin] = \"Business\", \"b\", \"s\" )}}' x='{{n: Seats[Plan x]}}' y='{{n: Seats[Plan y]}}' fill='{{s: " + SEAT_HUE + "}}'{{s: IF ( CONTAINSSTRING ( __cabins, Seats[Cabin] ) && CONTAINSSTRING ( __places, Seats[Position] ), \"\", \" opacity='.14'\" )}}/>", None),
    rows=("VALUES ( Seats[Row] )", "<rect x='{{n: $ROWX}}' y='{{n: 420 - 70 * [Seat occupancy]}}' width='19' height='{{n: 70 * [Seat occupancy]}}' rx='3' fill='{{s: IF ( [Seat occupancy] < 0.7, \"#F7B34C\", \"#4FA3B0\" )}}'/>".replace("$ROWX", "IF ( Seats[Row] < 10, 138 + 34 * Seats[Row], 122 + 29 * Seats[Row] )"), "Seats[Row]"),
    labels=("FILTER ( ALL ( Seats[Row] ), MOD ( Seats[Row], 5 ) = 0 || Seats[Row] = 1 )", "<text x='{{n: 9.5 + $ROWX}}' y='438' text-anchor='middle' font-size='12' fill='#C9DADF'>{{i: Seats[Row]}}</text>".replace("$ROWX", "IF ( Seats[Row] < 10, 138 + 34 * Seats[Row], 122 + 29 * Seats[Row] )"), "Seats[Row]"))

OCCUPANCY = draw(300, 252, f"""{HEAD("Seats sold")}
<text x='18' y='96' font-size='60' font-weight='700' letter-spacing='-1.5'>{{{{i: 100 * [Seat occupancy]}}}}<tspan font-size='30' letter-spacing='0'>%</tspan></text>{t(20, 122, "of the days on offer, {{i: [Seat count]}} seats", 13, MUTED)}
<rect x='20' y='146' width='260' height='16' rx='8' fill='$GROUND'/><rect x='20' y='146' width='{{{{n: 260 * [Seat occupancy]}}}}' height='16' rx='8' fill='$TEAL'/><rect x='227' y='140' width='2.5' height='28' fill='$INK'/>{t(228, 186, "Plan 80%", 12.5, MUTED, anchor="middle")}
<text x='20' y='228' font-size='24' font-weight='700' fill='{{{{s: IF ( [Weak seats] > 0, "$RED", "$INK" )}}}}'>{{{{i: [Weak seats]}}}}<tspan dx='8' font-size='13' font-weight='400' fill='$MUTED'>seats sold under 60% of days</tspan></text>""")

POSITION = draw(388, 252, f"""{HEAD("Where you sit decides it")}$rows<line x1='{20 + 348 * .8:.1f}' x2='{20 + 348 * .8:.1f}' y1='52' y2='218' stroke='$INK' stroke-width='1.5' stroke-dasharray='3 4'/>{t(20 + 348 * .8, 238, "Plan 80%", 12.5, MUTED, anchor="middle")}""", KEEP,
    rows=("FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) )", """<g opacity='{{s: IF ( CONTAINSSTRING ( __places, Seats[Position] ), "1", ".3" )}}'><text x='20' y='{{n: $RY}}' font-size='14' font-weight='600'>{{t: Seats[Position]}} <tspan font-weight='400' fill='$MUTED'>{{i: [Seat count]}} seats</tspan></text><text x='368' y='{{n: $RY}}' text-anchor='end' font-size='17' font-weight='700'>{{i: 100 * [Seat occupancy]}}%</text>
<rect x='20' y='{{n: $RY + 8}}' width='348' height='14' rx='4' fill='$GROUND'/><rect x='20' y='{{n: $RY + 8}}' width='{{n: 348 * [Seat occupancy]}}' height='14' rx='4' fill='{{s: IF ( [Seat occupancy] < 0.75, "$AMBER", "$TEAL" )}}'/></g>""".replace("$RY", 'SWITCH ( Seats[Position], "Window", 68, "Middle", 124, 180 )'), None))

REVENUE = draw(340, 252, f"""{t(20, 32, "Seat revenue against target", 14.5, weight=600)}
<text x='18' y='80' font-size='40' font-weight='700' letter-spacing='-1'>{{{{t: FORMAT ( [Seat revenue] / 1000000, "0.0", "en-US" )}}}}M<tspan dx='8' font-size='14' font-weight='400' letter-spacing='0' fill='{{{{s: IF ( [Seat revenue] < [Seat revenue target], "$RED", "$MUTED" )}}}}'>{{{{t: __note}}}}</tspan></text>$rows
<line x1='180' x2='180' y1='102' y2='232' stroke='$INK' stroke-width='1.5'/>""",
    KEEP + 'VAR __gap = [Seat revenue] - [Seat revenue target] VAR __note = FORMAT ( ABS ( __gap ) / 1000000, "0.0", "en-US" ) & "M MAD " & IF ( __gap < 0, "under", "over" )',
    rows=("FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) )", """<g opacity='{{s: IF ( CONTAINSSTRING ( __places, Seats[Position] ), "1", ".3" )}}'><text x='20' y='{{n: $RY + 5}}' font-size='14'>{{t: Seats[Position]}}</text><rect x='{{n: 180 + MIN ( 0, $GAP )}}' y='{{n: $RY - 11}}' width='{{n: ABS ( $GAP )}}' height='22' rx='3' fill='{{s: IF ( $GAP < 0, "$RED", "$TEAL" )}}'/><text x='{{n: 180 + IF ( $GAP < 0, 8, -8 )}}' y='{{n: $RY + 5}}' text-anchor='{{s: IF ( $GAP < 0, "start", "end" )}}' font-size='13' font-weight='600'>{{t: FORMAT ( ( [Seat revenue] - [Seat revenue target] ) / 1000000, "+0.0;-0.0", "en-US" )}}M</text></g>"""
          .replace("$RY", 'SWITCH ( Seats[Position], "Window", 122, "Middle", 167, 212 )').replace("$GAP", "( ( [Seat revenue] - [Seat revenue target] ) / 25000 )"), None))

WEAK = draw(328, 252, f"""{HEAD("Ten hardest seats to sell")}$rows""",
    'VAR __key = ADDCOLUMNS ( Seats, "@k", Seats[Days sold] * 1000 + Seats[Plan order] ) VAR __ten = TOPN ( 10, __key, [@k], ASC )',
    rows=("__ten", "<g transform='translate({{n: 20 + 148 * INT ( $RANK / 5 )}} {{n: 60 + 38 * MOD ( $RANK, 5 )}})'><rect y='-14' width='42' height='28' rx='7' fill='$GROUND'/><text x='21' y='5' text-anchor='middle' font-size='14' font-weight='700'>{{t: Seats[Seat]}}</text><text x='52' y='5' font-size='14'>{{i: 100 * DIVIDE ( Seats[Days sold], Seats[Days offered] )}}%</text></g>".replace("$RANK", "( RANKX ( __ten, [@k],, ASC ) - 1 )"), "[@k]"))

MIDDLE = draw(470, 56, MARK, 'VAR __w = TOPN ( 1, ADDCOLUMNS ( FILTER ( ALL ( Seats[Position] ), NOT ISBLANK ( [Seat count] ) ), "@o", [Seat occupancy], "@gap", [Seat revenue] - [Seat revenue target] ), [@o], ASC ) VAR __line1 = MINX ( __w, Seats[Position] ) & " seats hold the cabin back" VAR __line2 = FORMAT ( MINX ( __w, [@o] ), "0%", "en-US" ) & " sold, " & FORMAT ( ABS ( MINX ( __w, [@gap] ) ), "#,0", "en-US" ) & " MAD under target"', plate=None)

CARDS = {"Card routes": ROUTES, "Card flights on time": ONTIME, "Card delay money": MONEY, "Card days": DAYS, "Card people carried": PEOPLE, "Card missed by day": MISSED, "Card seats filled": LOAD, "Card worst route": WORST,
         "Card seat plan": PLAN, "Card seats sold": OCCUPANCY, "Card position": POSITION, "Card revenue gap": REVENUE, "Card hardest seats": WEAK, "Card weakest position": MIDDLE}


def network_page(b, grid):
    p = blank(b, "Network", grid, "Is the network on time and within its delay budget?", "Card worst route", "Route to fix first")
    picture(b, p, "Card routes", (322, 92, 790, 572), "On-time rate and passengers of each route from Casablanca")
    picture(b, p, "Card flights on time", (24, 92, 296, 296), "Share of flights that left on time")
    picture(b, p, "Card delay money", (24, 400, 296, 264), "Delay cost against budget for each route")
    picture(b, p, "Card days", (1112, 92, 304, 572), "On-time rate for every day and route")
    picture(b, p, "Card people carried", (24, 680, 536, 196), "Passengers for each route against last year")
    picture(b, p, "Card seats filled", (572, 680, 400, 196), "Load factor for each route")
    picture(b, p, "Card missed by day", (984, 680, 432, 196), "Missed connections for each day")
    slicer(b, p, "route", (346, 92, 740, 42), "Route", "City", None, PILLS, count=6)
    return p


def cabin_page(b, grid):
    p = blank(b, "Cabin", grid, "Which seats do we fail to sell?", "Card weakest position", "Seat position that sells worst")
    slicer(b, p, "cabin", (24, 92, 260, 42), "Seats", "Cabin", None, PILLS, count=2)
    slicer(b, p, "position", (300, 92, 390, 42), "Seats", "Position", None, PILLS, count=3)
    picture(b, p, "Card seat plan", (24, 148, 1392, 452), "Share of days each of the 302 seats was sold")
    picture(b, p, "Card seats sold", (24, 612, 300, 252), "Share of seat days sold")
    picture(b, p, "Card position", (336, 612, 388, 252), "Share of days sold by window, middle and aisle")
    picture(b, p, "Card revenue gap", (736, 612, 340, 252), "Seat revenue above or below target by position")
    picture(b, p, "Card hardest seats", (1088, 612, 328, 252), "Ten seats with the lowest share of days sold")
    return p
