"""Page 1, Month. The departure board of the whole month, and a station clock whose full turn is one hundred flights in a hundred."""
import math

from flaps import DIGITS, PITCH, TALL, column_css, columns, defs, digits, lab, row, spell, strip
from frame import picture, slicer
from hall import case, field, ground, lamps, plate, start
from system import I, N, S, T, role, svg, text, tone, when, words

LINE = 85  # the watch line of v1's punctuality card
K = 1.15  # size of a module on this board
BOARD = (24, 158, 1112, 428)
X0, Y0, STEP = 150, 208, 49  # first module, first row, distance between two rows
DEST, FIGURES, REMARK = [(10, False)], [(3, False), (4, True), (3, True), (3, False), (3, False)], [(7, False)]
XS, STARTS, WIDTH = columns(*DEST, *FIGURES, *REMARK, gap=13)
NAMED, COUNTED = [*XS[:10], *XS[26:]], XS[10:26]
HEADS = ["Destination", "Flights", "On time, %", "Seats filled, %", "Late", "Missed conn.", "Remark"]
CLOCK = (1284, 262, 134)  # centre and radius
PLATES = {"late": (24, 612, 486, 264), "without": (528, 612, 396, 264), "seats": (942, 612, 474, 264)}


def rate(n, d):
    return f"ROUND ( 100 * DIVIDE ( {n}, {d} ), 1 )"


whole = lambda m: f"CALCULATE ( {m}, ALL ( Route ) )"
month = lambda m: f"CALCULATE ( {m}, ALL ( 'Calendar' ) )"
MAYBE = lambda m: f"COALESCE ( {m}, 0 )"

LIT = lambda test, yes, no: S(f'IF ( {test}, "{yes}", "{no}" )')

# Ground ---------------------------------------------------------------------
_y = lambda i: Y0 + STEP * i + (12 if i == 6 else 0)


def _clock():
    x, y, r = CLOCK
    ticks = "".join(f"<path d='M0 {-r + 15}v{13 if i % 5 == 0 else 6}' transform='rotate({3.6 * i:g})' stroke-width='{3 if i % 5 == 0 else 1.2}'/>" for i in range(0, 100))
    numbers = "".join(words(round((r - 41) * math.sin(math.tau * i / 10), 1), round(-(r - 41) * math.cos(math.tau * i / 10) + 5, 1), str(i * 10 or 100), "title", "dial-ink", anchor="middle") for i in range(10))
    return (f"<g transform='translate({x} {y})'><circle cx='14' cy='24' r='{r}' style='fill:{role('shade')}' opacity='.5' filter='url(#cast)'/><rect x='-5' y='{60 - y}' width='10' height='{y - 60 - r + 4}' fill='url(#rod)'/><rect x='-16' y='{-r - 7}' width='32' height='12' rx='3' fill='url(#al)'/>"
            f"<circle r='{r}' fill='url(#al)'/><circle r='{r - 1}' fill='none' stroke='#fff' stroke-opacity='.6'/><circle r='{r - 9}' style='fill:{role('metal-low')}'/><circle r='{r - 11}' style='fill:{role('dial')}'/><g style='stroke:{role('dial-ink')}'>{ticks}</g>{numbers}</g>")


_board = (case(*BOARD, rods=(44, 1114)) + "".join(lab(X0 + STARTS[i] * K, Y0 - 11, h, "night-muted") for i, h in enumerate(HEADS))
          + lab(44, Y0 - 11, "Route", "night-muted")
          + "".join(f"<use href='#row' y='{_y(i):g}'/>" for i in range(7)) + "".join(f"<rect x='44' y='{_y(i) - 2:g}' width='96' height='41' rx='3' style='fill:{role('flap')}'/><path d='M46 {_y(i) - 1.5:g}h92' stroke='#fff' stroke-opacity='.2'/>" for i in range(6)) + "".join(f"<circle cx='{X0 + STARTS[k] * K + (n - 1) * PITCH * K + 1.5:.1f}' cy='{_y(i) + TALL * K - 4:.1f}' r='2.1' style='fill:{role('letter')}'/>" for i in range(7) for k, n in ((2, 4), (3, 3)))
          + f"<path d='M{BOARD[0] + 16} {_y(6) - 8}h{BOARD[2] - 32}' style='stroke:{role('flap-hi')}'/>"
          + lab(44, _y(6) + 22, "Network", "letter"))
_x, _yy, _w, _h = PLATES["without"]
GROUND = ground(f"<rect x='826' y='100' width='264' height='42' rx='4' style='fill:{role('pit')}'/>" + words(828, 91, "Days of November", "small", "ink") + _board + _clock() + plate(*PLATES["late"], "Late flights", "one yellow flap, one flight") + plate(*PLATES["without"], "Take one route out", "computed")
                + plate(*PLATES["seats"], "Seats filled", "one flap, one seat in a hundred"), 40, field(XS, 0, K, X0).replace("<g ", "<g id='row' ", 1))

# What the choices mean --------------------------------------------------------
WEEK = "VAR __w = SELECTEDVALUE ( 'Calendar'[Days] ) "
PICKED = "VAR __r = SELECTEDVALUE ( Route[Route] ) VAR __one = NOT ( ISBLANK ( __r ) ) VAR __name = SELECTEDVALUE ( Route[Name] ) "
WHEN = WEEK + "VAR __when = IF ( ISBLANK ( __w ), \"in November\", SELECTEDVALUE ( 'Calendar'[Span] ) ) "
SCOPE = ("VAR __flights = COALESCE ( [Flights], 0 ) VAR __ok = COALESCE ( SUM ( Operations[Flights on time] ), 0 ) VAR __late = __flights - __ok VAR __rate = ROUND ( 100 * DIVIDE ( __ok, __flights ), 1 ) "
         "VAR __aflights = CALCULATE ( [Flights], ALL ( Route ) ) VAR __aok = CALCULATE ( SUM ( Operations[Flights on time] ), ALL ( Route ) ) VAR __alate = __aflights - __aok ")
F1 = lambda e: f'FORMAT ( {e}, "0.0", "en-US" )'
NUM = lambda e: f'FORMAT ( {e}, "#,0", "en-US" )'

# The route whose absence helps most
WORST = ("VAR __t = ADDCOLUMNS ( ALL ( Route ), \"@rest\", DIVIDE ( __aok - CALCULATE ( SUM ( Operations[Flights on time] ) ), __aflights - [Flights] ) ) "
         "VAR __best = MAXX ( __t, [@rest] ) VAR __out = IF ( __one, __name, MINX ( FILTER ( __t, [@rest] = __best ), Route[Name] ) ) VAR __rest = ROUND ( 100 * IF ( __one, DIVIDE ( __aok - __ok, __aflights - __flights ), __best ), 1 ) ")

HEAD = svg(750, 78, f"<g class='up'>{words(0, 30, T('__one_line'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(1, 57, T('__two_line'), 'lead', 'muted')}</g>", WHEN + PICKED + SCOPE + WORST
           + f'VAR __gap = ROUND ( __rate - {LINE}, 1 ) VAR __one_line = IF ( __one, __name, "The network" ) & ": " & {F1("__rate")} & "% on time, " & IF ( __gap = 0, "right on the line", {F1("ABS ( __gap )")} & " points " & IF ( __gap > 0, "over", "under" ) & " the line" ) '
           + f'VAR __two_line = IF ( __one, __late & " of the " & __alate & " late flights and " & COALESCE ( [Missed connections], 0 ) & " of the " & {whole("[Missed connections]")} & " missed connections " & __when & ".", "Without " & __out & ", the other five routes reach " & {F1("__rest")} & "% " & __when & "." )')

# The board --------------------------------------------------------------------
_ok = "SUM ( Operations[Flights on time] )"
_path = digits("__f", 3) + ' & "|" & ' + digits("__o", 4, 2) + ' & "|" & ' + digits("__s", 3, 2) + ' & "|" & ' + digits("__l", 3) + ' & "|" & ' + digits("__m", 3)


def _of(scope):
    """The figures of one row as a path. scope turns a measure into the measure of that row."""
    out = f"VAR __f = {MAYBE(scope('[Flights]'))} VAR __k = {scope(_ok)} VAR __o = ROUND ( 1000 * DIVIDE ( __k, __f ), 0 ) VAR __s = ROUND ( 1000 * {scope('[Load factor]')}, 0 ) VAR __l = __f - __k VAR __m = {MAYBE(scope('[Missed connections]'))} "
    return f"( {out}RETURN {_path} )"


_alone = "Route[Route] = __r"
_still = "__one && Route[Route] <> __r"


def _rows(per_route, network, parts):
    """Six routes, then the network. Only a route whose letters change turns, and the others go quiet. parts is (modules, first module, DAX test of the rows that turn)."""
    place = f"translate({X0 - BOARD[0]} {{}}) scale({K})"
    # The figures of the month stay readable for a moment before they turn.
    wait = "IF ( ISBLANK ( __w ), 0, 0.4 )"
    cells = lambda p, q, rest, odd: "".join(row(p, n, first, q, f"( {test} ) && {rest}", roll, odd) for n, first, test, roll in parts)
    one = f"<g transform='{place.format(N(f'{Y0 - BOARD[1]} + {STEP} * Route[Line]'))}' opacity='{LIT(_still, .34, 1)}' style='--r:{N(f'{wait} + 0.12 * Route[Line]')}s;color:{{hue}}'>{cells('__p', '__q', f'NOT ( {_still} )', 'MOD ( Route[Line], 2 ) = 1')}</g>"
    routes = f"CONCATENATEX ( ALL ( Route ), VAR __p = {per_route[0]} VAR __q = {per_route[1]} RETURN {text(one.replace('{hue}', per_route[2]))}, \"\", Route[Line], ASC )"
    total = f"<g transform='{place.format(_y(6) - BOARD[1])}' style='--r:{N(f'{wait} + 0.72')}s;color:{role('letter')}'>{cells('__np', '__nq', 'NOT ( __one )', '1 = 0')}</g>"
    return S(routes) + total, f"VAR __np = {network[0]} VAR __nq = {network[1]} "


_closed = "|".join("_" * 16)
_was = lambda e: f'IF ( ISBLANK ( __w ), "{_closed}", {e} )'
_numbers, _vars = _rows((_of(lambda m: f"CALCULATE ( {m} )"), _was(_of(month)), tone(_alone, "yellow", "letter")), (_of(whole), _was(_of(lambda m: f"CALCULATE ( {m}, ALL ( Route ), ALL ( 'Calendar' ) )"))), [(16, 1, "1 = 1", "R")])
FIGURES_CARD = svg(BOARD[2], BOARD[3], defs("0123456789", strip("R1", COUNTED, "3805172946150837") + strip("R2", COUNTED, "7164093852704619")) + column_css(COUNTED) + _numbers, WEEK + PICKED + _vars)

_word = {"good": spell("On time", 7), "watch": spell("Watch", 7), "late": spell("Delayed", 7)}
_remark = lambda scope: f'( VAR __o = {scope("[On-time rate]")} RETURN IF ( __o >= {LINE / 100}, "{_word["good"]}", IF ( __o >= 0.8, "{_word["watch"]}", "{_word["late"]}" ) ) )'
_blank = "|".join("_" * 17)
_names, _nvars = _rows((f'Route[Flaps] & "|" & {_remark(lambda m: f"CALCULATE ( {m} )")}', f'IF ( ISBLANK ( __w ), "{_blank}", Route[Flaps] & "|" & {_remark(month)} )', tone(_alone, "yellow", "letter")),
                       (f'"{spell("All routes", 10)}|" & {_remark(whole)}', f'IF ( ISBLANK ( __w ), "{_blank}", "{spell("All routes", 10)}|" & {_remark(lambda m: f"CALCULATE ( {m}, ALL ( Route ), ALL ( {chr(39)}Calendar{chr(39)} ) )")} )'),
                       [(10, 1, "ISBLANK ( __w )", "R"), (7, 11, "1 = 1", "K")])
_lx = X0 + WIDTH * K + 4  # left edge of the lamps
LAMPS_CARD = lamps(22, 300, 11, 2, STEP, 6, "[On-time rate] < 0.8", "yellow", _still, PICKED)
WORDS_CARD = svg(BOARD[2], BOARD[3], defs("".join(dict.fromkeys("PARISDAKARDUBAINEWYORKMADRIDMARRAKECHALLROUTESONTIMEWATCHDELAYED")), strip("R1", NAMED[:10], "ROTAKESLIM") + strip("R2", NAMED[:10], "MELDWYNTAU") + strip("K1", NAMED[10:], "DENOWAT") + strip("K2", NAMED[10:], "KIRSHCO")) + column_css(NAMED, .05)
                 + _names, WEEK + PICKED + _nvars)

# The clock ----------------------------------------------------------------------
_r = CLOCK[2]
_turn = "3.6 * __rate"
_sector = S(f'"M0 0L" & KR.Svg.Num ( {_r - 58} * SIN ( {math.tau / 100:.6f} * __rate ) ) & " " & KR.Svg.Num ( - {_r - 58} * COS ( {math.tau / 100:.6f} * __rate ) ) & "A{_r - 58} {_r - 58} 0 0 1 0 -{_r - 58}z"')
CLOCK_CARD = svg(276, 440, f"""<g transform='translate(138 {_r + 8})'>{when("__late > 0", f"<path class='fade' d='{_sector}' style='fill:{role('yellow')};animation-delay:1.1s' opacity='.8'/>")}
<g transform='rotate({3.6 * LINE:g})'><path d='M0 {-_r + 12}v34' style='stroke:{role('red')}' stroke-width='3'/><path d='M-6 {-_r + 5}h12l-6 12z' style='fill:{role('red')}'/></g>
<g transform='rotate({N(_turn)})'><g class='sweep'><path d='M-4.500 22L-3 {-_r + 30}h6L4.500 22z' transform='translate(3 5)' opacity='.22'/><path d='M-5 26L-3.4 {-_r + 26}L0 {-_r + 16}L3.4 {-_r + 26}L5 26z' style='fill:{role('dial-ink')}'/></g></g><circle r='9' style='fill:{role('dial-ink')}'/><circle r='3' style='fill:{role('yellow')}'/></g>
<g transform='translate(0 {2 * _r + 30})'><path d='M60 -14v18M216 -14v18' style='stroke:{role('metal-low')}' stroke-width='2'/><rect x='16' y='4' width='244' height='118' rx='6' style='fill:{role('plate')}'/><rect x='19.500' y='7.500' width='237' height='111' rx='4' style='fill:none;stroke:{role('rim')}' stroke-width='1.2'/>
{words(34, 48, T(F1("__rate") + ' & "%"'), "num")}{words(242, 34, T('IF ( __one, __name, "All six routes" )'), "small", "ink", True, "end")}{words(242, 50, "flights on time", "small", "muted", anchor="end")}
<path d='M34 64H242' style='stroke:{role('line')}'/><rect x='34' y='77' width='11' height='11' style='fill:{role('yellow')}'/>{words(52, 87, T('__late & " late of " & __flights'), "small")}<path d='M34 98h11l-5.500 10z' style='fill:{role('red')}'/>{words(52, 107, f"Watch line, {LINE}% on time", "small")}</g>""".replace(".500", ".5"), PICKED + SCOPE)

# The plates --------------------------------------------------------------------
SLOT, SLOTS = 7, 46  # one flap on the plate of late flights
_px, _py, _pw, _ph = PLATES["late"]
_flap = f"<g id='f'><rect width='6' height='20' rx='1' style='fill:{role('yellow')}'/><path d='M0 0h6v9.4H0z' fill='#fff' opacity='.3'/><path d='M0 10H6' style='stroke:{role('pit')}' stroke-width='1.2'/></g>"
_slots = f"<pattern id='e' width='{SLOT}' height='20' patternUnits='userSpaceOnUse'><rect width='6' height='20' rx='1' style='fill:{role('flap')}'/><path d='M0 10H6' style='stroke:{role('pit')}' stroke-width='1.2'/></pattern>"
_one_flap = f"<use href='#f' x='{N(f'{SLOT} * [Value] - {SLOT}')}' class='q' style='--d:{N('0.5 + 0.02 * [Value] + 0.08 * Route[Line]')}s'/>"
_late_row = (f"<g transform='translate(0 {N('54 + 33 * Route[Line]')})' ><g opacity='{LIT(_still, .35, 1)}'>{words(22, 15, T('Route[Name]'), 'body', bold=True)}{words(462, 16, I('__l'), 'title', anchor='end')}</g><rect x='100' y='-3' width='{SLOT * SLOTS + 5}' height='26' rx='2' style='fill:{role('pit')}'/>"
             f"<g transform='translate(103 0)'><rect width='{SLOT * SLOTS}' height='20' fill='url(#e)'/><g opacity='{LIT(_still, .3, 1)}'>{S(f'CONCATENATEX ( GENERATESERIES ( 1, __l, 1 ), {text(_one_flap)}, "" )')}</g></g></g>")
LATE_CARD = svg(_pw, _ph, f"<defs>{_flap}{_slots}</defs>" + S(f'CONCATENATEX ( ALL ( Route ), VAR __l = COALESCE ( [Flights], 0 ) - COALESCE ( CALCULATE ( {_ok} ), 0 ) RETURN {text(_late_row)}, "", Route[Line], ASC )'), PICKED)

_wx, _, _ww, _wh = PLATES["without"]
_pair = lambda x, path, hue, r: f"<g transform='translate({x} 78) scale(1.75)' style='--r:{r}s;color:{role(hue)}'>{''.join(f'''<g transform='translate({a} 0)' opacity='.8'><use href='#T_'/><use href='#B_'/></g>''' for a in (0, 22, 49))}{row(path, 3)}<circle cx='45.500' cy='28.500' r='1.700' fill='currentColor'/></g>".replace("500", "5").replace(".700", ".7")
SCALE = lambda v: f"( 24 + 8.7 * ( {v} - 60 ) )"  # the ruler runs from 60 to 100%
WITHOUT_CARD = svg(_ww, _wh, defs(DIGITS, strip("R1", (0, 22, 49), "384") + strip("R2", (0, 22, 49), "917")) + column_css((0, 22, 49), .12)
    + words(24, 66, T('"With " & __out'), "body", "ink", True) + words(224, 66, T('"Without " & __out'), "body", "ink", True)
    + f"<rect x='20' y='74' width='131' height='64' rx='3' style='fill:{role('pit')}'/><rect x='220' y='74' width='131' height='64' rx='3' style='fill:{role('pit')}'/>" + _pair(25, "__a", "letter", .2) + _pair(225, "__b", "letter", .7)
    + f"<path d='M164 106h40m-9 -8l9 8 -9 8' style='fill:none;stroke:{role('subtle')}' stroke-width='2'/>"
    + f"<path d='M24 176H372M24 172v8M111 172v8M198 172v8M285 172v8M372 172v8' style='stroke:{role('subtle')};fill:none'/>" + "".join(words(24 + 87 * i, 196, f"{60 + 10 * i}%", "cap", "muted", anchor="middle" if i else "start") for i in range(5) if i != 4) + words(372, 196, "100%", "cap", "muted", anchor="end")
    + f"<path d='M{24 + 8.7 * (LINE - 60):g} 160v24' style='stroke:{role('red')}' stroke-width='3'/>"
    + f"<g transform='translate({N(SCALE('MAX ( 60, __net )'))} 176)'><circle class='fade' r='6' style='fill:{role('plate')};stroke:{role('ink')}' stroke-width='2'/></g><g transform='translate({N(SCALE('MAX ( 60, __rest )'))} 176)'><circle class='fade' r='6' style='fill:{role('ink')};animation-delay:.9s'/></g>"
    + words(24, 222, T("__say"), "body", "ink", True) + words(24, 242, T("__whenline"), "small", "muted"),
    WHEN + PICKED + SCOPE + WORST + "VAR __net = ROUND ( 100 * DIVIDE ( __aok, __aflights ), 1 ) VAR __i = ROUND ( 10 * __net, 0 ) VAR __j = ROUND ( 10 * __rest, 0 ) "
    + f'VAR __a = IF ( __i >= 1000, "1|0|0", {digits("__i", 3, 3)} ) VAR __b = IF ( __j >= 1000, "1|0|0", {digits("__j", 3, 3)} ) VAR __d = ROUND ( __rest - __net, 1 ) '
    + f'VAR __say = IF ( __d = 0, "The network does not move", {F1("ABS ( __d )")} & " points " & IF ( __d > 0, "better", "worse" ) & ", " & IF ( __rest >= {LINE}, "over", "still under" ) & " the {LINE}% line" ) VAR __whenline = "Flights on time, the five other routes " & __when ')

_sx, _, _sw, _sh = PLATES["seats"]
_seat = f"<use href='#s' transform='translate({N('17.2 * MOD ( [Value] - 1, 25 )')} {N('22 * INT ( ( [Value] - 1 ) / 25 ) + IF ( [Value] > 50, 12, 0 )')})' class='x' />"
_shape = "<path d='M3 0H11a3 3 0 013 3V14a3 3 0 01-3 3H3a3 3 0 01-3 -3V3a3 3 0 013 -3z'/>"
SEATS_CARD = svg(_sw, _sh, f"""<defs><g id='s'>{_shape}<path d='M0 8.5H14' style='stroke:{role('pit')}' stroke-width='1.2'/><path d='M3 1H11' stroke='#fff' stroke-opacity='.5'/></g></defs>
<rect x='18' y='54' width='438' height='108' rx='3' style='fill:{role('pit')}'/><path d='M24 108H450' style='stroke:{role('flap')}' stroke-dasharray='6 5'/>
<g transform='translate(24 61)'><g style='fill:{role('flap')}'>{S(f'CONCATENATEX ( GENERATESERIES ( __full + 1, 100, 1 ), {text(_seat)}, "" )')}</g><g style='fill:{role('letter')}'>{S(f'CONCATENATEX ( GENERATESERIES ( 1, __full, 1 ), {text(_seat.replace(" class='x' ", f""" class='fade' style='animation-delay:{N('0.3 + 0.012 * [Value]')}s'"""))}, "" )')}</g></g>
{words(22, 202, T(F1('__load') + ' & "%"'), 'num')}{words(106, 190, T(NUM('__pax') + ' & " passengers on " & ' + NUM('__seats') + ' & " seats"'), 'body', 'ink', True)}{words(106, 208, T('IF ( __one, __name, "All six routes" ) & " " & __when'), 'small', 'muted')}
<path d='M22 220H452' style='stroke:{role('line')}'/>{words(22, 242, T('"Passengers " & FORMAT ( ABS ( __grow ), "0.0", "en-US" ) & "% " & IF ( __grow >= 0, "above", "below" ) & " the same days last year, " & ' + NUM('[Passengers LY]')), 'small')}""",
    WHEN + PICKED + "VAR __load = ROUND ( 100 * [Load factor], 1 ) VAR __full = ROUND ( 100 * [Load factor], 0 ) VAR __pax = [Passengers] VAR __seats = SUM ( Operations[Seats] ) VAR __grow = ROUND ( 100 * DIVIDE ( __pax - [Passengers LY], [Passengers LY] ), 1 ) ").replace(" class='x' ", "")

CARDS = {"Card hall month": GROUND, "Card headline": HEAD, "Card board words": WORDS_CARD, "Card board figures": FIGURES_CARD, "Card lamps": LAMPS_CARD, "Card clock": CLOCK_CARD, "Card late flights": LATE_CARD, "Card without": WITHOUT_CARD, "Card seats": SEATS_CARD}


def page(b, grid):
    p, _ = start(b, "Month", grid, "Card hall month")
    put = lambda name, at, alt: picture(b, p, name, at, alt, 0)
    put("Card headline", (66, 72, 750, 78), "Share of flights on time against the line, for the chosen route and days")
    put("Card board words", BOARD, "Destination and remark of each route, on time from 85%, delayed under 80%")
    put("Card board figures", BOARD, "Flights, share on time, seats filled, late flights and missed connections of each route")
    put("Card lamps", (round(_lx), Y0 - 2, 22, 300), "Two lamps blink beside a route under 80% on time")
    put("Card clock", (CLOCK[0] - 138, CLOCK[1] - CLOCK[2] - 8, 276, 440), "Station clock: a full turn is all flights, the yellow part is late")
    for name, key, alt in (("Card late flights", "late", "Late flights of each route, one flap for one flight"), ("Card without", "without", "Share of flights on time with and without one route"), ("Card seats", "seats", "Seats filled, one flap for one seat in a hundred")):
        put(name, PLATES[key], alt)
    slicer(b, p, "route", (44, round(Y0 - 2), 96, round(5 * STEP + TALL * K + 4)), "Route", "Route", None, count=1, rows=6, size=10, radius=3, gap=8)
    slicer(b, p, "days", (830, 104, 256, 34), "Calendar", "Days", None, count=4, size=10, radius=3, gap=2)
    return p
