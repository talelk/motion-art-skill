"""Page 4. The same jet seen from above with its roof off: 180 real seats, coloured by the days they were sold. Its rows are the axis of the chart below."""
from jet import FIRST, OUTLINE, PITCH, PLAN_DEFS, plan
from poster import CLOUD, H, M, W, card, foot, header, pct, pill
from system import I, N, S, T, after, each, role, svg, when, words

NOSE, AXIS, SCALE = 28, 396, 4.4
SEATS, WHERE, LIST, BARS = (0, 72, W, 560), (900, 72, 500, 192), (40, 664, 244, 220), (300, 664, 1100, 220)
LEFT, STEP = NOSE + SCALE * (FIRST - PITCH / 2), SCALE * PITCH  # left edge of row 1 and width of a row on the page
ZONE_TILES = (round(LEFT), 500, round(30 * STEP), 32)

_fairings = "".join(f"<path d='M{x} {y}h13l6 1.7l-6 1.7h-13q-2 -1.7 0 -3.4z'/>" for x, y in ((174, -50), (188, -92), (198, -128)))
_puffs = "".join(f"<g class='sway' style='--go:{g}px'><g transform='translate({x} {y}) scale({s})' style='fill:{role('cloud')}' opacity='.92'>{CLOUD}</g></g>" for x, y, s, g in ((130, 620, 1.5, 24), (1180, 640, 1.8, -20), (420, 300, .8, 16)))
GROUND = svg(W, H, f"""<defs>{PLAN_DEFS}<linearGradient id='top' x2='0' y2='1'><stop offset='.3' style='stop-color:{role('air-1')}'/><stop offset='1' style='stop-color:{role('air-1')};stop-opacity:0'/></linearGradient></defs><rect width='{W}' height='{H}' style='fill:{role('sea')}'/>
<g style='stroke-linejoin:round'><path id='isle' d='M900 560C980 520 1060 560 1150 548C1260 534 1330 590 1560 570V900H840C800 820 820 610 900 560Z' style='fill:{role('sand')};stroke:{role('sea-3')}' stroke-width='60' opacity='.5'/><path d='M900 560C980 520 1060 560 1150 548C1260 534 1330 590 1560 570V900H840C800 820 820 610 900 560Z' style='fill:{role('sand')};stroke:{role('foam')}' stroke-width='5'/><path d='M960 640C1040 590 1140 630 1240 610C1330 596 1380 640 1560 630V900H920C890 800 900 680 960 640Z' style='fill:{role('hill')}'/></g>
<path d='M0 60C120 110 200 60 300 130C380 190 360 300 240 330C140 350 60 300 0 320Z' style='fill:{role('sea-3')}' opacity='.28'/><rect width='{W}' height='170' fill='url(#top)'/>
{"".join(f"<rect class='glint' x='{x}' y='{y}' width='{w}' height='3' rx='1.5' style='fill:{role('foam')};animation-delay:-{i}s' opacity='.6'/>" for i, (x, y, w) in enumerate(((60, 560, 90), (330, 600, 70), (470, 640, 60), (1000, 320, 80), (1300, 310, 70), (720, 590, 60))))}
{_puffs}<g class='arrive' style='animation-duration:1.5s'><g transform='translate({NOSE + 70} {AXIS + 96}) scale({SCALE * .94:.2f})' style='fill:#031A3D' opacity='.22'>{OUTLINE}</g><g transform='translate({NOSE} {AXIS}) scale({SCALE})'>{plan()}<g style='fill:{role('wing-3')}'>{_fairings}<g transform='scale(1 -1)'>{_fairings}</g></g>
<circle class='ping' cx='200' cy='-171' r='2' style='fill:#35D07F'/><circle cx='200' cy='-171' r='1.4' style='fill:#35D07F'/><circle class='ping' cx='200' cy='171' r='2' style='fill:{role('red')}'/><circle cx='200' cy='171' r='1.4' style='fill:{role('red')}'/>
<path d='M47-18.2H312Q320-17.6 322-14V14Q320 17.6 312 18.2H47Q44 16 44 0T47-18.2Z' style='fill:{role('floor')};stroke:{role('hull-4')}' stroke-width='.9'/><path d='M47-18.2H312Q320-17.6 322-14V-11Q320-15 312-15.6H46Z' style='fill:{role('hull-4')}' opacity='.5'/><path d='M44.600-2.800H322V2.800H44.600Z' style='fill:{role('floor-2')}'/>
<g style='fill:{role('hull-1')};stroke:{role('hull-4')}' stroke-width='.4'><path d='M48-16H56V-5H48ZM48 5H53V16H48ZM306-15.600H317V-5H306ZM306 5H317V15.600H306Z'/></g><path d='M50-13h4v5h-4zM308-13h7M308-9h7M308 9h7M308 13h7' style='fill:none;stroke:{role('hull-4')}' stroke-width='.5'/>
<path d='M151-19.700h12M151 19.700h12M50-19.500h8M50 19.500h8M302-19h7M302 19h7' style='stroke:{role('red')}' stroke-width='1.1'/></g></g>{header()}{foot('Seats, rows and doors follow a 180-seat cabin of one class. Position and days sold are invented. The nose is on the left, so seat A is at the bottom.')}""".replace(".600", ".6").replace(".800", ".8").replace(".700", ".7").replace(".500", ".5"))

_slot = "MOD ( Seats[Plan order], 6 )"
_sx, _sy = f"{FIRST} + {PITCH} * ( Seats[Row] - 1 )", f"SWITCH ( {_slot}, 0, 15.4, 1, 10.6, 2, 5.8, 3, -5.8, 4, -10.6, -15.4 )"
_sold = "DIVIDE ( Seats[Days sold], Seats[Days offered] )"
_mine = '( CONTAINSSTRING ( __places, Seats[Position] ) && CONTAINSSTRING ( __rows, "," & Seats[Row] & "," ) )'
_tone = S(f'IF ( {_sold} < 0.6, "r", IF ( {_sold} < 0.75, "y", IF ( {_sold} < 0.85, "i", "b" ) ) )')
_seat = f"<use href='#{_tone}' x='{N(_sx)}' y='{N(_sy)}'{when(_mine, '', ' opacity=' + chr(39) + '.14' + chr(39))}/>"
_shape = lambda id, color: f"<g id='{id}'><rect x='-2.900' y='-2.200' width='5' height='4.400' rx='1.200' style='fill:{role(color)}'/><rect x='1.300' y='-2.200' width='1.900' height='4.400' rx='.8' style='fill:{role(color)}'/><rect x='1.300' y='-2.200' width='1.900' height='4.400' rx='.8' style='fill:{role('navy')}' opacity='.28'/><path d='M-2.200-2.200H1M-2.200 2.200H1' style='stroke:{role('navy')}' stroke-width='.4' opacity='.4'/></g>".replace("00'", "'").replace("900", "9").replace("200", "2").replace("400", "4").replace("300", "3")
_vars = """VAR __places = CONCATENATEX ( VALUES ( Seats[Position] ), Seats[Position], " " ) VAR __rows = "," & CONCATENATEX ( VALUES ( Zones[Row] ), "" & Zones[Row], "," ) & "," VAR __pos = SELECTEDVALUE ( Seats[Position], "" ) VAR __zone = SELECTEDVALUE ( Zones[Rows], "" ) """
_row_group = each("GENERATESERIES ( 1, 30, 1 )", f"<g class='from' style='--x:30px;{after('IF ( __first, 1.2, 0 ) + 0.025 * [Value]')}'>" + each("FILTER ( ALL ( Seats ), Seats[Row] = [Value] )", _seat) + "</g>")
_px, _py = f"( {NOSE} + {SCALE} * ( {_sx} ) )", f"( {AXIS} + {SCALE} * ( {_sy} ) )"
_worst = each("FILTER ( ALL ( Seats ), Seats[Plan order] = __bad )", f"<g class='from' style='--y:-8px;{after('IF ( __first, 2, 0.6 )')}'><path d='M{N(_px)} {N(_py)}V298' style='stroke:{role('navy')}' stroke-width='1.5'/><circle cx='{N(_px)}' cy='{N(_py)}' r='4.5' style='fill:{role('navy')};stroke:{role('white')}' stroke-width='2'/>"
              + pill(f"MAX ( 560, MIN ( 1290, {_px} ) )", 273, '"Seat " & Seats[Seat] & ": " & Seats[Days sold] & " of 30 days"', dot=S('IF ( ' + _sold + f' < 0.6, "{role("coral")}", IF ( {_sold} < 0.75, "{role("yellow")}", IF ( {_sold} < 0.85, "{role("ice")}", "{role("sky")}" ) ) )')) + "</g>")
_key = lambda x, color, text: f"<rect x='{x}' y='0' width='12' height='14' rx='4' style='fill:{role(color)}'/>" + words(x + 18, 11.5, text, "small", "white", True)
CABIN = svg(W, SEATS[3], f"""<defs>{_shape('r', 'coral')}{_shape('y', 'yellow')}{_shape('i', 'ice')}{_shape('b', 'sky')}</defs>
<g class='up'>{words(M - 1, 42, T('__l1'), 'head', 'white')}</g><g class='up' style='animation-delay:.08s'>{words(M - 1, 78, T('__l2'), 'head', 'white')}</g><g class='up' style='animation-delay:.16s'>{words(M - 1, 114, T('__l3'), 'head', 'white')}</g><g class='up' style='animation-delay:.26s'>{words(M, 148, T('__s1'), 'lead', 'white')}{words(M, 170, T('__s2'), 'lead', 'white')}</g>
<g transform='translate(0 -{SEATS[1]})'><g transform='translate({NOSE} {AXIS}) scale({SCALE})'>{_row_group}</g>
{"".join(f"<text x='{LEFT - 18:.0f}' y='{AXIS + SCALE * y + 4:.0f}' class='cap b m' style='fill:{role('muted')}'>{a}</text>" for a, y in zip('ABCDEF', (15.4, 10.6, 5.8, -5.8, -10.6, -15.4), strict=True))}
{_worst}<rect x='{ZONE_TILES[0] - 6}' y='{ZONE_TILES[1] - 4}' width='{ZONE_TILES[2] + 12}' height='40' rx='8' style='fill:{role('tray')}' opacity='.94'/>
<g transform='translate(316 552)'><rect x='-14' y='-9' width='560' height='32' rx='16' style='fill:{role('tray')}' opacity='.9'/>{words(0, 11.5, 'Days sold', 'small', 'night-muted')}{_key(76, 'coral', 'under 60%')}{_key(182, 'yellow', '60 to 75%')}{_key(290, 'ice', '75 to 85%')}{_key(398, 'sky', '85% or more')}</g></g>""",
            _vars + f"""VAR __first = __pos = "" && __zone = "" VAR __weak = TOPN ( 1, ADDCOLUMNS ( ALL ( Seats[Position] ), "@o", [Seat occupancy] ), [@o], ASC ) VAR __name = IF ( __pos = "", MINX ( __weak, Seats[Position] ), __pos )
VAR __share = IF ( __pos = "" && __zone = "", MINX ( __weak, [@o] ), [Seat occupancy] ) VAR __gap = IF ( __first, SUMX ( FILTER ( ALL ( Seats ), Seats[Position] = __name ), Seats[Revenue TND] - Seats[Target TND] ), [Revenue gap] )
VAR __count = IF ( __first, COUNTROWS ( FILTER ( ALL ( Seats ), Seats[Position] = __name ) ), [Seat count] ) VAR __few = IF ( __first, COUNTROWS ( FILTER ( ALL ( Seats ), Seats[Position] = __name && Seats[Days sold] < 0.6 * Seats[Days offered] ) ) + 0, [Weak seats] )
VAR __pool = FILTER ( ALL ( Seats ), {_mine} ) VAR __min = MINX ( __pool, Seats[Days sold] ) VAR __bad = MINX ( FILTER ( __pool, Seats[Days sold] = __min ), Seats[Plan order] )
VAR __l1 = IF ( __pos = "" && __zone <> "", "All seats", __name & " seats" ) VAR __l2 = IF ( __zone = "", "sell " & {pct('__share')}, "in rows " & __zone ) VAR __l3 = IF ( __zone = "", "of their days.", "sell " & {pct('__share')} & " of their days." )
VAR __s1 = "TND " & FORMAT ( ABS ( __gap ), "#,0", "en-US" ) & IF ( __gap < 0, " under", " over" ) & " the target of the month." VAR __s2 = __few & " of " & __count & " sell less than 60% of their days." """)

# The four colours of the seats serve the chairs and the rows too. The share is rounded first, so a printed 75 always has the colour of 75.
_class = lambda share: f'IF ( ROUND ( {share}, 2 ) < 0.6, "{role("coral")}", IF ( ROUND ( {share}, 2 ) < 0.75, "{role("yellow")}", IF ( ROUND ( {share}, 2 ) < 0.85, "{role("ice")}", "{role("sky")}" ) ) )'
# Window, middle, aisle: the same seat, large, filled to its share of days sold ----------------------------------------------------
CHAIR = "M20 0H68Q78 0 79 10L83 84Q88 86 88 94V122Q88 132 78 132H10Q0 132 0 122V94Q0 86 5 84L9 10Q10 0 20 0Z"
_at = 'SWITCH ( Seats[Position], "Aisle", 0, "Middle", 1, 2 )'
WHERE_CARD = card(WHERE[2], WHERE[3], f"""{words(20, 30, 'Where you sit decides it', 'title')}{words(480, 30, 'share of days sold', 'small', 'muted', anchor='end')}
{each('ALL ( Seats[Position] )', f"<g transform='translate({N(f'20 + 156 * {_at}')} 40) scale(.72)' opacity='{S('IF ( CONTAINSSTRING ( __places, Seats[Position] ), "1", ".35" )')}'><g clip-path='url(#chair)'><rect width='88' height='132' style='fill:{role('pale')}'/><rect class='rise' y='{N('132 - 132 * [Seat occupancy]')}' width='88' height='{N('132 * [Seat occupancy]')}' style='fill:{S(_class('[Seat occupancy]'))}'/><path d='M8 88H80' style='stroke:{role('navy')}' stroke-width='2' opacity='.25'/></g><path d='{CHAIR}' style='fill:none;stroke:{role('subtle')}' stroke-width='1.5'/></g><g opacity='{S('IF ( CONTAINSSTRING ( __places, Seats[Position] ), "1", ".35" )')}'>{words(N(f'94 + 156 * {_at}'), 78, I('100 * [Seat occupancy]') + "<tspan class='lead'>%</tspan>", 'num')}{words(N(f'94 + 156 * {_at}'), 98, I('[Weak seats]') + S('IF ( [Weak seats] = 1, " weak seat", " weak seats" )'), 'small', 'muted')}</g>")}
<rect x='12' y='140' width='476' height='44' rx='8' style='fill:{role('night-raised')}'/>""", _vars, defs=f"<clipPath id='chair'><path d='{CHAIR}'/></clipPath>")
WHERE_TILES = (WHERE[0] + 16, WHERE[1] + 144, 468, 36)

# Rows: thirty columns that stand exactly under the thirty rows of the cabin ---------------------------------------------------------
_bx = f"( {LEFT - BARS[0]:.1f} + {STEP:.2f} * ( Seats[Row] - 1 ) )"
_high = "( 140 * [Seat occupancy] )"
BARS_CARD = card(BARS[2], BARS[3], f"""{words(20, 28, 'Share of days sold by row, right under the cabin', 'title')}{words(1080, 28, 'dashed: target of 80%', 'small', 'muted', anchor='end')}
{each('ALL ( Seats[Row] )', f"<g opacity='{S('IF ( CONTAINSSTRING ( __rows, "," & Seats[Row] & "," ), "1", ".3" )')}'><g class='rise' style='{after('0.02 * Seats[Row]')}'><path d='M{N(f'{_bx} + 4')} 192v-{N(f'{_high} - 8')}q0 -8 8 -8h{STEP - 24:.1f}q8 0 8 8V192Z' style='fill:{S(_class('[Seat occupancy]').replace('[Seat occupancy]', 'CALCULATE ( [Seat occupancy], ALL ( Zones ) )'))}'/></g>" + words(N(f'{_bx} + {STEP / 2:.1f}'), N(f'210 - {_high}'), I('100 * CALCULATE ( [Seat occupancy], ALL ( Zones ) )'), 'cap', 'navy', True, 'middle') + words(N(f'{_bx} + {STEP / 2:.1f}'), 208, I('Seats[Row]'), 'small', 'muted', anchor='middle') + "</g>")}
<path d='M4 {192 - .8 * 140:.0f}H1060' style='stroke:{role('ink')}' stroke-width='1.2' stroke-dasharray='5 4' opacity='.55'/>""".replace("( 140 * [Seat occupancy] )", "( 140 * CALCULATE ( [Seat occupancy], ALL ( Zones ) ) )"), _vars)
LIST_CARD = card(LIST[2], LIST[3], words(16, 28, "Hardest seats to sell", "title"))
TABLE = (LIST[0] + 8, LIST[1] + 38, LIST[2] - 16, 172)
CARDS = {"Card cabin": GROUND, "Card seats": CABIN, "Card where": WHERE_CARD, "Card rows": BARS_CARD, "Card list": LIST_CARD}
