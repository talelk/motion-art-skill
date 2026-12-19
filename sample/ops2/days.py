"""Page 2, Days. Every flight of the month is one flap: thirty columns of twenty-one, and the late ones show yellow."""
from flaps import DIGITS, defs, digits, row, spell
from frame import picture, slicer
from hall import case, field, ground, plate, start
from month import F1, LINE, LIT, NUM
from native import Native, pick
from system import I, N, S, T, role, svg, text, tone, when, words

CASE, UNIT = (24, 148, 1064, 528), (1112, 148, 304, 528)
X0, STEP = 184, 29  # first day, distance between two days
FW, FH, FP = 26, 14, 16  # one flight
TOP, GAP = 190, 11
DAILY = [("CMN-CDG", 6), ("CMN-DKR", 3), ("CMN-DXB", 1), ("CMN-JFK", 2), ("CMN-MAD", 4), ("CMN-RAK", 5)]
BANDS, _at = {}, TOP
for _code, _n in DAILY:
    BANDS[_code] = _at
    _at += _n * FP + GAP
FOOT = _at - GAP  # under the last flight
COUNT_Y, PICK_Y = FOOT + 10, FOOT + 52
COLUMNS = [("Band", "int64"), ("A day", "int64")]
CHART, SHEET = (24, 696, 700, 188), (744, 696, 672, 188)
WEEKDAYS = "SMTWTFS"
RUN = 4  # length of the worst run, in days


def band(code):
    return BANDS[code], dict(DAILY)[code]


# Ground -------------------------------------------------------------------------
_names = {"CMN-CDG": "PARIS", "CMN-DKR": "DAKAR", "CMN-DXB": "DUBAI", "CMN-JFK": "NEW YORK", "CMN-MAD": "MADRID", "CMN-RAK": "MARRAKECH"}
_flight = f"<pattern id='on' x='{X0}' width='{STEP}' height='{FP}' patternUnits='userSpaceOnUse'><rect width='{FW}' height='{FH}' rx='1.5' style='fill:{role('flap')}'/><path d='M0 0h{FW}v6.5H0z' style='fill:{role('flap-hi')}'/><path d='M0 7H{FW}' style='stroke:{role('pit')}'/></pattern>"
_wall = "".join(f"<g transform='translate(0 {BANDS[c]})'><rect x='{X0}' width='{30 * STEP}' height='{n * FP}' fill='url(#on)'/></g>" for c, n in DAILY)
_week = "".join(words(X0 + STEP * i + FW / 2, TOP - 8, WEEKDAYS[i % 7], "cap", "quiet", anchor="middle") for i in range(30))
GROUND = ground(case(*CASE, rods=(44, 1066)) + _week + _wall + field([STEP * i / 1.2 for i in range(30)], COUNT_Y, 1.2, X0 + 1)
                + words(44, COUNT_Y + 16, "Late flights", "small", "letter") + words(44, COUNT_Y + 32, "each day", "cap", "quiet") + words(44, PICK_Y + 9, "November", "small", "letter") + words(44, PICK_Y + 23, "choose a day", "cap", "quiet")
                + case(*UNIT, rods=(1264,)) + f"<rect x='828' y='100' width='588' height='42' rx='4' style='fill:{role('pit')}'/>" + plate(*CHART, "Missed connections", "each day of November") + plate(*SHEET, "The month on one sheet", "share of flights on time, weeks from Sunday"), 130, _flight)

# What the choices mean ------------------------------------------------------------
PICKED = "VAR __r = SELECTEDVALUE ( Route[Route] ) VAR __one = NOT ( ISBLANK ( __r ) ) VAR __name = IF ( __one, SELECTEDVALUE ( Route[Name] ), \"The network\" ) VAR __n = SELECTEDVALUE ( 'Calendar'[Day] ) VAR __day = NOT ( ISBLANK ( __n ) ) "
OPS = "VAR __ops = FILTER ( ALL ( Operations ), NOT ( __one ) || Operations[Route] = __r ) VAR __all = SUMX ( __ops, Operations[Flights operated] ) VAR __late = SUMX ( __ops, Operations[Flights operated] - Operations[Flights on time] ) "
# The run of four days that holds most of the late flights. With a tie, the first one.
WORST = (f"VAR __runs = ADDCOLUMNS ( GENERATESERIES ( 1, {31 - RUN}, 1 ), \"@late\", VAR __v = [Value] RETURN SUMX ( FILTER ( __ops, DAY ( Operations[Date] ) >= __v && DAY ( Operations[Date] ) < __v + {RUN} ), Operations[Flights operated] - Operations[Flights on time] ) ) "
         "VAR __top = MAXX ( __runs, [@late] ) VAR __from = MINX ( FILTER ( __runs, [@late] = __top ), [Value] ) ")
REST = f"VAR __rest = ROUND ( 100 * ( 1 - DIVIDE ( __late - __top, __all * {30 - RUN} / 30 ) ), 1 ) "

HEAD = svg(740, 78, f"<g class='up'>{words(0, 30, T('__a'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(1, 57, T('__b'), 'lead', 'muted')}</g>", PICKED + OPS + WORST + REST
           + "VAR __f = COALESCE ( [Flights], 0 ) VAR __l = __f - COALESCE ( SUM ( Operations[Flights on time] ), 0 ) VAR __c = COALESCE ( [Delay cost], 0 ) VAR __g = COALESCE ( [Delay budget], 0 ) "
           + 'VAR __a = IF ( __day, SELECTEDVALUE ( \'Calendar\'[Long] ) & ": " & IF ( __l = 0, IF ( __f = 1, "its one flight on time", "all " & __f & " flights on time" ), __l & " of " & __f & IF ( __f = 1, " flight late", " flights late" ) ), __top & " of " & IF ( __one, __name & "\'s ", "the " ) & __late & " late flights in four days" ) '
           + f'VAR __b = IF ( __day, IF ( __one, __name & ". ", "All six routes. " ) & IF ( __c = 0, "No delay cost, for a budget of " & {NUM("__g")} & " MAD.", "Delay cost " & {NUM("__c")} & " MAD, " & {F1("DIVIDE ( __c, __g )")} & " times the day\'s budget of " & {NUM("__g")} & " MAD." ), '
           + f'__from & " to " & ( __from + {RUN - 1} ) & " November. On the other {30 - RUN} days, " & IF ( __one, __name, "the network" ) & " ran " & {F1("__rest")} & "% on time, " & IF ( __rest >= {LINE}, "over", "under" ) & " the {LINE}% line." )')

# The wall -----------------------------------------------------------------------------
_flap = f"<g id='f'><rect width='{FW}' height='{FH}' rx='1.5' style='fill:{role('yellow')}'/><path d='M1 0h24v6H0V1z' fill='#fff' opacity='.32'/><path d='M0 7H{FW}' style='stroke:{role('pit')}'/></g>"
_x = f"{STEP} * ( DAY ( Operations[Date] ) - 1 )"
_one_late = f"<use href='#f' x='{N('__x')}' y='{N(f'__y - {FP} * [Value]')}' class='q' style='--d:{N('0.3 + __x / 900 + 0.06 * [Value]')}s'/>"
_quiet = "__one && Route[Route] <> __r"
_late_of = ("CONCATENATEX ( FILTER ( ALL ( Operations ), Operations[Route] = __code && Operations[Flights on time] < Operations[Flights operated] ), "
            f"VAR __x = {_x} VAR __y = __base RETURN CONCATENATEX ( GENERATESERIES ( 1, Operations[Flights operated] - Operations[Flights on time], 1 ), {text(_one_late)}, \"\" ), \"\" )")
_bands = S(f'CONCATENATEX ( ALL ( Route ), VAR __code = Route[Route] VAR __base = Route[Band] - {CASE[1]} + {FP} * Route[A day] RETURN ' + text(f"<g opacity='{LIT(_quiet, .22, 1)}'>{S(_late_of)}</g>") + ', "" )')
_labels = S(f"CONCATENATEX ( ALL ( Route ), {text(f'''<g transform='translate(20 {N(f'Route[Band] - {CASE[1]} + {FP} * Route[A day] / 2')})' opacity='{LIT(_quiet, .4, 1)}'>{words(0, 0, T('Route[Name]'), 'title', S(f'IF ( Route[Route] = __r, {chr(34)}{role('yellow')}{chr(34)}, {chr(34)}{role('letter')}{chr(34)} )'))}{words(0, 14, T('Route[A day] & IF ( Route[A day] = 1, {chr(34)} flight a day{chr(34)}, {chr(34)} a day{chr(34)} )'.replace('{chr(34)}', chr(34))), 'cap', 'quiet')}</g>''')}, \"\" )")
_per_day = "VAR __s = CONCATENATEX ( GENERATESERIES ( 1, 30, 1 ), VAR __v = [Value] VAR __k = SUMX ( FILTER ( __ops, DAY ( Operations[Date] ) = __v ), Operations[Flights operated] - Operations[Flights on time] ) RETURN IF ( __k = 0, \"_\", \"\" & __k ), \"|\", [Value], ASC ) "
_css = "<style>" + "".join(f".c{i + 1}{{transform:translate({STEP * i / 1.2:.2f}px);--d:{.5 + .03 * i:.2f}s}}" for i in range(30)) + "</style>"
WALL = svg(CASE[2], 486, defs(DIGITS) + f"<defs>{_flap}</defs>{_css}<g transform='translate({X0 - CASE[0]} 0)'>{_bands}</g>{_labels}<g transform='translate({X0 + 1 - CASE[0]} {COUNT_Y - CASE[1]}) scale(1.2)' style='--r:.2s;color:{role('letter')}'>{row('__s', 30, roll="")}</g>",
           PICKED + OPS + _per_day)

# The light on the chosen day, or on the worst run --------------------------------------
_h = COUNT_Y + 38 - TOP + 8
_left = f"( {X0 - CASE[0]} + {STEP} * ( __first - 1 ) - 3 )"
_veil = lambda x, w: f"<rect x='{N(x)}' y='{TOP - CASE[1] - 4}' width='{N(f'MAX ( 0, {w} )')}' height='{_h}' style='fill:{role('pit')}' opacity='.6'/>"
DAY_LIGHT = svg(CASE[2], 486, when("__day", f"<g class='fade'>{_veil(str(X0 - CASE[0] - 3), f'{STEP} * ( __first - 1 )')}{_veil(f'{_left} + {STEP} * __wide + 3', f'{STEP} * ( 31 - __first - __wide )')}</g>")
                + f"<g transform='translate({N(_left)} {TOP - CASE[1] - 5})'><g class='fade' style='animation-delay:1.6s'><path d='M0 8V0H{N(f'{STEP} * __wide + 3')}V8M0 {_h - 8}V{_h}H{N(f'{STEP} * __wide + 3')}V{_h - 8}' style='fill:none;stroke:{role('letter')}' stroke-width='2'/>"
                + when("NOT ( __day )", f"<g transform='translate({N(f'{STEP} * __wide / 2')} -26)'><rect x='-60' y='-10' width='120' height='18' rx='3' style='fill:{role('letter')}'/>{words(0, 3, 'Worst four days', 'small', 'pit', True, 'middle')}</g>") + "</g></g>",
                PICKED + OPS + WORST + f"VAR __first = IF ( __day, __n, __from ) VAR __wide = IF ( __day, 1, {RUN} ) ")

# The unit of one day ---------------------------------------------------------------------
_ux, _uy, _uw, _uh = UNIT
_line = lambda y, name, value, note: f"<path d='M28 {y - 19}H276' style='stroke:{role('flap-hi')}'/>" + words(28, y, name, "body", "night-muted") + words(276, y + 1, T(value), "title", "letter", anchor="end") + words(28, y + 17, T(note), "small", "quiet")
_big = "<style>.c1,.c4{transform:translate(0)}.c2,.c5{transform:translate(22px)}.c3{transform:translate(44px)}" + "".join(f".c{i}{{--d:calc(var(--r) + {.3 + .14 * i:.2g}s)}}" for i in range(1, 6)) + "</style>"
_strips = "".join(f"<g id='R{k}'>" + "".join(f"<g transform='translate({22 * i} 0)'><use href='#T{c}'/><use href='#B{c}'/></g>" for i, c in enumerate(s)) + "</g>" for k, s in ((1, "TAO"), (2, "NUS")))
UNIT_CARD = svg(_uw, _uh, defs("ALSUNMOTEWDHFRI" + DIGITS, _strips) + _big
    + f"<g transform='translate(40 36) scale(3.4)' style='--r:.5s;color:{role('letter')}'><g opacity='.5'>{''.join(f'''<use href='#T_' x='{22 * i}'/><use href='#B_' x='{22 * i}'/>''' for i in range(3))}</g>{row('__p', 3, 1, '__q')}</g>"
    + f"<g transform='translate(45 158) scale(4.9)' style='--r:.6s;color:{tone('__day', 'yellow', 'letter')}'><g opacity='.5'>{''.join(f'''<use href='#T_' x='{22 * i}'/><use href='#B_' x='{22 * i}'/>''' for i in range(2))}</g>{row('__p', 2, 4, '__q', roll="")}</g>"
    + _line(344, "On time", f'{F1("__o")} & "%"', f'IF ( __o >= {LINE}, "Over the {LINE}% line", IF ( __o >= 80, "Under the {LINE}% line", "Under 80%, delayed" ) )')
    + _line(390, "Late flights", '"" & __l', '"of " & __f & IF ( __f = 1, " flight", " flights" )') + _line(436, "Missed connections", '"" & __m', f'"on average " & {F1("DIVIDE ( __mm, 30 )")} & " a day"')
    + _line(482, "Delay cost, MAD", NUM("__c"), f'"budget " & {NUM("__g")}'),
    PICKED + "VAR __f = COALESCE ( [Flights], 0 ) VAR __l = __f - COALESCE ( SUM ( Operations[Flights on time] ), 0 ) VAR __o = ROUND ( 100 * [On-time rate], 1 ) VAR __m = COALESCE ( [Missed connections], 0 ) VAR __c = COALESCE ( [Delay cost], 0 ) VAR __g = COALESCE ( [Delay budget], 0 ) VAR __mm = CALCULATE ( [Missed connections], ALL ( 'Calendar' ) ) "
    + f"VAR __whole = \"{spell('ALL', 3)}|3|0\" VAR __q = IF ( __day, __whole, \"_|_|_|_|_\" ) VAR __p = IF ( __day, SELECTEDVALUE ( 'Calendar'[Week flaps] ) & \"|\" & {digits('__n', 2)}, __whole ) ")

# The sheet ---------------------------------------------------------------------------------
_sx, _sy, _sw, _sh = SHEET
_cx, _cy = "( MOD ( __v - 1, 7 ) * 45 )", "( INT ( ( __v - 1 ) / 7 ) * 25 )"
_state = lambda good, watch, bad: S(f'IF ( __o >= {LINE / 100}, "{role(good)}", IF ( __o >= 0.8, "{role(watch)}", "{role(bad)}" ) )')
_cell = (f"<g transform='translate({N(_cx)} {N(_cy)})'><g class='q' style='--d:{N('0.2 + 0.03 * __v')}s'><rect width='42' height='22' rx='2' style='fill:{_state('flap', 'flap', 'yellow')}'/><path d='M0 11H5M37 11H42' style='stroke:{role('pit')}' stroke-width='1.5'/>"
         f"{words(21, 16, I('__v'), 'body', _state('letter', 'yellow', 'pit'), True, 'middle')}</g>{when('__v = __n', f'''<rect x='-2' y='-2' width='46' height='26' rx='3' style='fill:none;stroke:{role('ink')}' stroke-width='2'/>''')}</g>")
_legend = lambda y, fill, ink, n, note: f"<rect x='362' y='{y - 15}' width='42' height='22' rx='2' style='fill:{role(fill)}'/>" + words(383, y + 1, I(n), "body", ink, True, "middle") + words(416, y + 1, note, "body")
SHEET_CARD = svg(_sw, _sh, f"<g transform='translate(22 48)'>{S(f'CONCATENATEX ( __days, VAR __v = [Value] VAR __o = [@rate] RETURN {text(_cell)}, {chr(34)}{chr(34)} )')}</g>"
    + _legend(70, "flap", "letter", "__good", f"days at {LINE}% or more") + _legend(98, "flap", "yellow", "__watch", f"days from 80 to {LINE}%") + _legend(126, "yellow", "pit", "__bad", "days under 80%, delayed") + words(362, 160, T('IF ( __one, __name, "All six routes" )'), "small", "muted"),
    PICKED + OPS + "VAR __days = ADDCOLUMNS ( GENERATESERIES ( 1, 30, 1 ), \"@rate\", VAR __w = [Value] RETURN DIVIDE ( SUMX ( FILTER ( __ops, DAY ( Operations[Date] ) = __w ), Operations[Flights on time] ), SUMX ( FILTER ( __ops, DAY ( Operations[Date] ) = __w ), Operations[Flights operated] ) ) ) "
    + f"VAR __good = COALESCE ( COUNTROWS ( FILTER ( __days, [@rate] >= {LINE / 100} ) ), 0 ) VAR __bad = COALESCE ( COUNTROWS ( FILTER ( __days, [@rate] < 0.8 ) ), 0 ) VAR __watch = 30 - __good - __bad ")

CARDS = {"Card hall days": GROUND, "Card days headline": HEAD, "Card wall": WALL, "Card day light": DAY_LIGHT, "Card day unit": UNIT_CARD, "Card sheet": SHEET_CARD}
COLORS = {"Color missed": pick([("[Missed connections] = MAXX ( ALL ( 'Calendar'[Day] ), [Missed connections] )", "ink")], "subtle")}


def page(b, grid):
    p, _ = start(b, "Days", grid, "Card hall days")
    put = lambda name, at, alt: picture(b, p, name, at, alt, 0)
    put("Card days headline", (66, 72, 740, 78), "How many late flights fell in the worst four days, or on the chosen day")
    wall = put("Card wall", (*CASE[:3], 486), "Every flight of the month, one flap for one flight, yellow when it was late")
    put("Card day light", (*CASE[:3], 486), "Frame around the worst four days, or around the chosen day")
    put("Card day unit", UNIT, "Figures of the chosen day, or of the whole month")
    put("Card sheet", SHEET, "Calendar of November, yellow under 80% of flights on time")
    slicer(b, p, "route", (832, 104, 580, 34), "Route", "Route", None, count=6, size=9, radius=3, gap=2)
    day = slicer(b, p, "day", (X0, PICK_Y, 30 * STEP - 3, 30), "Calendar", "Day", None, count=30, size=8, radius=2, gap=3)
    x, y, w, h = CHART
    chart = Native(b, p).chart("missed", (x + 16, y + 42, w - 34, h - 52), "columnChart", b.projection("Column", "Calendar", "Day"), b.measure("Missed connections"), "Color missed", "Missed connections of each day")
    p.interactions += [(day, wall), (day, chart)]
    return p
