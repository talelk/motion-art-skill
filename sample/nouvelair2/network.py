"""Page 2. The coast seen from the jet: an arc for each route, as wide as its flights, painted by punctuality or by seats, beside the departures board."""
import data
from jet import OUTLINE, PLAN_DEFS, logo, plan
from layout import SHIFT, ZOOM, _at
from poster import CLOUD, H, M, W, card, foot, header, num, pct, status
from system import I, N, S, T, after, box, each, role, svg, tone, when, words

BOARD, PASS, MAP_AT = (M, 148, 408, 736), (944, 684, 456, 200), (448, 64, 992, 620)
ROWS_TOP, ROW = 110, 24  # of the board

_land = f"transform='translate({SHIFT[0]} {SHIFT[1]}) scale({ZOOM / 2})'"
_bank = "".join(f"<g transform='translate({x} {y}) scale({s})' style='fill:{role('cloud')}'>{CLOUD}</g>" for x, y, s in ((20, 830, 1.7), (260, 830, 2), (490, 820, 1.6), (690, 830, 2.0), (860, 820, 1.3), (1010, 830, 2), (1210, 820, 1.6), (1400, 830, 2)))
GROUND = svg(W, H, f"""<defs><path id='land' d='{data.MAP['land']}'/><linearGradient id='top' x2='0' y2='1'><stop offset='.4' style='stop-color:{role('air-1')}'/><stop offset='1' style='stop-color:{role('air-1')};stop-opacity:0'/></linearGradient></defs><rect width='{W}' height='{H}' style='fill:{role('sea')}'/>
<g {_land} style='stroke-linejoin:round'><use href='#land' style='fill:none;stroke:{role('sea-3')}' stroke-width='30' opacity='.35'/><use href='#land' style='fill:none;stroke:{role('foam')}' stroke-width='9' opacity='.4'/><use href='#land' y='9' style='fill:{role('land-2')}'/><use href='#land' style='fill:{role('land')};stroke:{role('home')}' stroke-width='1.5'/><path d='{data.MAP['countries']['Tunis']}' style='fill:{role('yellow')};stroke:{role('home')}' stroke-width='2'/></g>
<rect width='{W}' height='190' fill='url(#top)'/><g class='sway' style='--go:26px'><rect x='-40' y='812' width='1520' height='88' style='fill:{role('cloud')}'/>{_bank}</g><path d='M0 874Q360 862 720 874T1440 874V900H0Z' style='fill:{role('cloud-2')}'/>{"".join(f"<rect class='glint' x='{x}' y='{y}' width='{w}' height='3' rx='1.5' style='fill:{role('foam')};animation-delay:-{i}s' opacity='.6'/>" for i, (x, y, w) in enumerate(((500, 330, 60), (470, 440, 40), (1120, 610, 70), (720, 540, 60))))}
{header()}{foot('Map: Natural Earth. Routes are published on nouvelair.com, every figure is invented. A city shows its weakest route. The aircraft is not to scale.', 'ink')}""")

# Values of the layer that the reader chose.
_layer = 'VAR __seats = SELECTEDVALUE ( Layers[Layer], "On time" ) = "Seats filled" VAR __base = SELECTEDVALUE ( Route[Base], "" ) '
_value = "IF ( __seats, [Load factor], [On-time rate] )"
_hue = S(f'IF ( __seats, IF ( ROUND ( [Load factor], 2 ) >= 0.82, "{role("yellow")}", IF ( ROUND ( [Load factor], 2 ) >= 0.8, "{role("halo")}", "{role("ice")}" ) ), {status("[On-time rate]", "lane", "yellow", "coral")} )')
_focus = _layer + f"""VAR __on = FILTER ( ALL ( Arcs ), NOT ISBLANK ( [Flights] ) ) VAR __low = MINX ( __on, {_value} ) VAR __high = MAXX ( __on, {_value} )
VAR __one = TOPN ( 1, ADDCOLUMNS ( __on, "@v", {_value} ), [@v], ASC, Arcs[Arc order], ASC ) VAR __route = MINX ( __one, Arcs[Route] ) VAR __to = CALCULATE ( MINX ( Route, Route[City] ), ALL ( Route ), Route[Route] = __route ) VAR __fromcode = MINX ( __one, Arcs[From code] ) VAR __tocode = MINX ( __one, Arcs[To code] ) VAR __from = CALCULATE ( MINX ( Route, Route[Base] ), ALL ( Route ), Route[Route] = __route ) """

_flights = "( [Flights] / 30 )"
_lit = "NOT ISBLANK ( [Flights] )"
ROUTES = svg(*MAP_AT[2:], f"""<defs>{PLAN_DEFS}{each('ALL ( Arcs )', f"<path id='r{N('Arcs[Arc order]')}' d='{S('Arcs[Path]')}' pathLength='100'/>")}<path id='j' d='M-11 0C-11-1.400-9-1.600-7-1.600H-2.500L2.500-9H4.800L2.400-1.600H6.600L8.800-4.400H10.400L9.400 0L10.400 4.400H8.800L6.600 1.600H2.400L4.800 9H2.500L-2.500 1.600H-7C-9 1.600-11 1.400-11 0Z'/></defs><g transform='translate(-{MAP_AT[0]} -{MAP_AT[1]})'>
<g style='fill:none;stroke-linecap:round'>{each('FILTER ( ALL ( Arcs ), ISBLANK ( [Flights] ) )', f"<use href='#r{N('Arcs[Arc order]')}' style='stroke:{role('navy')}' stroke-width='1.500' opacity='.28'/>")}
<g transform='translate(0 7)' style='stroke:#031A3D' opacity='.2'>{each('FILTER ( ALL ( Arcs ), NOT ISBLANK ( [Flights] ) )', f"<use class='draw' href='#r{N('Arcs[Arc order]')}' stroke-dasharray='100' stroke-width='{N(f'2 + 2 * {_flights}')}' style='{after('0.04 * Arcs[Arc order]')}'/>")}</g>
{each('FILTER ( ALL ( Arcs ), NOT ISBLANK ( [Flights] ) )', f"<g class='draw' stroke-dasharray='100' style='{after('0.04 * Arcs[Arc order]')}'><use href='#r{N('Arcs[Arc order]')}' style='stroke:{role('navy')}' stroke-width='{N(f'4 + 2 * {_flights}')}'/><use href='#r{N('Arcs[Arc order]')}' style='stroke:{_hue}' stroke-width='{N(f'1.5 + 2 * {_flights}')}'/></g>", f'- {_value}')}</g>
<g style='fill:{role('white')};stroke:{role('navy')}' stroke-width='1'>{each('FILTER ( ALL ( Arcs ), NOT ISBLANK ( [Flights] ) )', f"<g opacity='0'><use href='#j' transform='rotate(180)'/><animateMotion dur='{N('Arcs[Trip]')}s' begin='{N('1.5 + 0.4 * Arcs[Arc order]')}s' repeatCount='indefinite' rotate='auto'><mpath href='#r{N('Arcs[Arc order]')}'/></animateMotion><animate attributeName='opacity' values='0;1;1;0' keyTimes='0;.12;.88;1' dur='{N('Arcs[Trip]')}s' begin='{N('1.5 + 0.4 * Arcs[Arc order]')}s' repeatCount='indefinite'/></g>")}</g>
{each('ALL ( Places )', when(_lit, f"<g class='pop' style='{after('0.5 + 0.03 * Places[Place order]')}'><circle cx='{N('Places[X]')}' cy='{N('Places[Y]')}' r='5.500' style='fill:{role('lane')};stroke:{role('navy')}' stroke-width='2.500'/></g>", f"<circle cx='{N('Places[X]')}' cy='{N('Places[Y]')}' r='3' style='fill:{role('navy')}' opacity='.4'/>"))}
{"".join(f"<circle cx='{_at[b][0]}' cy='{_at[b][1]}' r='8' style='fill:{role('navy')};stroke:{role('lane')}' stroke-width='2.500'/><circle cx='{_at[b][0]}' cy='{_at[b][1]}' r='3' style='fill:{role('yellow')}'/>" for b in ('Tunis', 'Monastir', 'Djerba'))}
</g>""".replace(".500", ".5").replace(".400", ".4").replace(".600", ".6").replace(".800", ".8"), _layer)

# Names, the large aircraft over the route to look at first, and the answer.
# A city served from several bases shows its weakest route, the one that the board and the answer name.
_weak = f"MINX ( ALL ( Arcs ), {_value} )"
_shade = S(f'IF ( __seats, IF ( ROUND ( {_weak}, 2 ) >= 0.82, "{role("yellow")}", IF ( ROUND ( {_weak}, 2 ) >= 0.8, "{role("halo")}", "{role("ice")}" ) ), {status(_weak, "lane", "yellow", "coral")} )')
_name = (f"<text x='{N('Places[Name x]')}' y='{N('Places[Name y]')}' text-anchor='{S('Places[Side]')}' class='body b' stroke-width='4' stroke-linejoin='round' style='paint-order:stroke;stroke:{role('navy')};fill:{role('white')}' opacity='{when(_lit, '1', '.55')}'>{T('Places[City]')}"
         + when(_lit, f"<tspan dx='5' style='fill:{_shade}'>{T(pct(_weak))}</tspan>") + "</text>")
NAMES = svg(W, 620, f"""<defs>{PLAN_DEFS}<clipPath id='k'><rect x='448' y='0' width='992' height='620'/></clipPath></defs>
<g class='up'>{words(M, 34, T('__answer'), 'head', 'on-air')}</g><g class='up' style='animation-delay:.12s'>{words(M, 58, T('__second'), 'lead', 'on-air')}</g>
<g transform='translate(0 -72)'>{each('FILTER ( ALL ( Arcs ), Arcs[Route] = __route )', f"<g transform='translate({N('Arcs[Mid x]')} {N('Arcs[Mid y]')})'><g class='from' style='--x:{N('60 * COS ( Arcs[Heading] * 0.0174533 )')}px;--y:{N('60 * SIN ( Arcs[Heading] * 0.0174533 )')}px;animation-delay:.9s'><g transform='translate(16 26) rotate({N('Arcs[Heading]')}) scale(.4) translate(-170 0)' style='fill:#031A3D' opacity='.24'>{OUTLINE}</g><g transform='rotate({N('Arcs[Heading]')}) scale(.4) translate(-170 0)'>{plan(detail=False)}</g></g></g>")}
{each('ALL ( Places )', _name)}
{"".join(f"<text x='{_at[b][0] + dx}' y='{_at[b][1] + 5}' class='body b' text-anchor='{side}' stroke-width='4' stroke-linejoin='round' style='paint-order:stroke;stroke:{role('navy')};fill:{role('yellow')}'>{b}</text>" for b, dx, side in (('Tunis', -15, 'end'), ('Monastir', 15, 'start'), ('Djerba', 15, 'start')))}</g>""",
            _focus + f"""VAR __same = FILTER ( ALL ( Arcs ), NOT ISBLANK ( [Flights] ) && {_value} = __low && Arcs[To code] = MINX ( __one, Arcs[To code] ) )
VAR __bases = CONCATENATEX ( __same, SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( Arcs[From code], "TUN", "Tunis" ), "MIR", "Monastir" ), "DJE", "Djerba" ), " and ", Arcs[Arc order], ASC ) VAR __n = COUNTROWS ( __on )
VAR __good = COUNTROWS ( FILTER ( __on, ROUND ( [On-time rate], 2 ) >= 0.88 ) ) + 0 VAR __here = IF ( __base = "", "", " from " & __base )
VAR __answer = IF ( __seats, "Seats fill alike" & __here & ": " & {pct('__low')} & " to " & {pct('__high')} & ".", __to & " runs late: " & {pct('__low')} & " on time from " & __bases & "." )
VAR __second = IF ( __seats, __to & " from " & __from & " fills least. Routes differ by delays, not by demand.", __good & " of " & __n & " routes" & __here & IF ( __good = 1, " reaches", " reach" ) & " the 88% target. The wider the arc, the more flights." ) """)

# The board: blank flaps for the rows that a choice empties.
_flaps = "".join(f"<path d='M12 {ROWS_TOP + 27 + ROW * i + 23.5}H{BOARD[2] - 12}' style='stroke:{role('tray-line')}' stroke-width='1' opacity='.8'/>" for i in range(24))
BOARD_CARD = card(BOARD[2], BOARD[3], f"""{_flaps}{words(16, 26, 'Departures from', 'small', 'night-muted')}{words(232, 26, 'Paint the arcs by', 'small', 'night-muted')}{box(12, 34, 208, 40, 'night-line', 8)}{box(228, 34, 168, 40, 'night-line', 8)}
{words(16, 96, T('COUNTROWS ( VALUES ( Route[Route] ) ) & " routes, " & IF ( __seats, "emptiest first in yellow", "latest first in red" )'), 'small', 'night-muted')}""".replace('"emptiest first in yellow"', '"most late at the top"').replace('"latest first in red"', '"most late at the top"'), _layer, "night-raised")
TABLE = (BOARD[0] + 8, BOARD[1] + ROWS_TOP, BOARD[2] - 16, 27 + ROW * 24 + 4)
BASES, LAYER = (BOARD[0] + 16, BOARD[1] + 38, 200, 32), (BOARD[0] + 232, BOARD[1] + 38, 160, 32)

# A boarding pass for the route under the aircraft.
_rate = "DIVIDE ( [Flights] * [On-time rate], [Flights], 0 )"
_on = "CALCULATE ( {}, Arcs[Route] = __route )"
_fact = lambda x, label, value, color="ink": words(x, 114, label, "cap", "muted") + words(x, 134, value, "title", color)
_day = f"<rect class='rise' x='{N('20 + 10.2 * ( Days[Day] - 1 )')}' y='158' width='8' height='24' rx='4' style='fill:{S(status('CALCULATE ( [On-time rate], Arcs[Route] = __route )', 'sky', 'amber', 'red'))};{after('0.5 + 0.015 * Days[Day]')}'/>"
PASS_CARD = card(PASS[2], PASS[3], f"""<path d='M0 10Q0 0 10 0H446Q456 0 456 10V40H0Z' style='fill:{role('navy-2')}'/><g transform='translate(18 8) scale(.72)'>{logo(('sun', 'wave', 'word'), {'sun': 'yellow', 'wave': 'white', 'word': 'white'})}</g>{words(440, 26, T('IF ( __seats, "The route that fills least", "The route to fix first" )'), 'small', 'white', True, 'end')}
{words(19, 76, T('__fromcode'), 'num')}{words(20, 92, T('__from'), 'small', 'muted')}<path d='M96 66H160M152 60L160 66L152 72' style='fill:none;stroke:{role('red')}' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'/>{words(183, 76, T('__tocode'), 'num')}{words(184, 92, T('__to'), 'small', 'muted')}
{_fact(20, 'Flights', I(_on.format('[Flights]')))}{_fact(88, 'On time', T(pct(_on.format('[On-time rate]'))), tone(_on.format('[On-time rate]') + ' < 0.8', 'red-strong', 'ink'))}{_fact(160, 'Seats filled', T(pct(_on.format('[Load factor]'))))}{_fact(242, 'Passengers', I(_on.format('[Passengers]')))}
{words(20, 152, 'Flights on time, day by day, 1 to 30 November', 'cap', 'muted')}{each('ALL ( Days[Day] )', _day)}
<path d='M342 48V192' style='stroke:{role('line')}' stroke-width='2' stroke-dasharray='2 6' stroke-linecap='round'/>
{words(399, 78, 'On last year', 'cap', 'muted', anchor='middle')}{words(399, 106, T('FORMAT ( ' + _on.format('[Passenger growth]') + ', "+0.0%;-0.0%", "en-US" )'), 'title', 'ink', anchor='middle')}{words(399, 146, 'Empty seats', 'cap', 'muted', anchor='middle')}{words(399, 174, T(num(_on.format('[Seats offered] - [Passengers]'))), 'title', 'ink', anchor='middle')}""", _focus)

LEGEND = svg(472, 72, f"""{box(0, 0, 472, 72, 'tray', 10, " opacity='.92'")}{each('FILTER ( ALL ( Keys ), Keys[Layer] = __name )', f"<rect x='{N('18 + 150 * ( Keys[Rank] - 1 )')}' y='17' width='26' height='7' rx='3.5' style='fill:var(--{S('Keys[Color]')})'/>" + words(N('52 + 150 * ( Keys[Rank] - 1 )'), 25, T('Keys[Label]'), 'small', 'white'))}
{"".join(f"<rect x='{x}' y='{51 - w / 2}' width='26' height='{w}' rx='{w / 2}' style='fill:{role('night-muted')}'/>" + words(x + 34, 55, t, 'small', 'night-muted') for x, w, t in ((18, 3.5, '1 flight a day'), (168, 5.5, '2 flights a day'), (318, 9.5, '4 flights a day')))}""", 'VAR __name = SELECTEDVALUE ( Layers[Layer], "On time" ) ')
KEYS = ([("Layer", "string"), ("Rank", "int64"), ("Color", "string"), ("Label", "string")], [("On time", 1, "lane", "88% or more"), ("On time", 2, "yellow", "80 to 88%"), ("On time", 3, "coral", "under 80%"), ("Seats filled", 1, "yellow", "82% or more"), ("Seats filled", 2, "halo", "80 to 82%"), ("Seats filled", 3, "ice", "under 80%")])
CARDS = {"Card map": GROUND, "Card arcs": ROUTES, "Card names": NAMES, "Card board": BOARD_CARD, "Card pass": PASS_CARD, "Card legend": LEGEND}
