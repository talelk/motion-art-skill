"""Page 3, Passengers. The same chart, closer: one aircraft at its gate, seen strictly from above.

Passengers | question: what does the wait change for everybody else, and what does it cost | object: the cabin of the aircraft that waits, with its gate and the gate room of its next flight
           | one mark: a seat or a dot is one passenger | a choice moves: seats fill, the late ones stay at the bridge, the next gate room turns magenta, the cost splits again
           | native figures: table Late flights coming in
"""
import random

import build as v1
from frame import picture, slicer
from inks import FOLD, HATCH, LIFT, MAD, MINUTE, NUM, desk, f, lab, ruler, sheet, start, sync, wait_slicer
from native import pick
from system import N, S, T, after, box, each, line, role, svg, tone, when, words

W, H = 1408, 424
MID = 246  # axis of the aircraft
WIDE = ("JFK 17:45", "DXB 18:55")


def cabin(departure):
    """Places of the seats. The wide aircraft has the 302 seats of v1, the narrow one six abreast."""
    if departure in WIDE:
        return [((1196 - (r[2] - 1) * 34) if r[1] == "Business" else 948 - (r[2] - 10) * 27, (slot - 4) * 15.5 + 11 * ((slot > 2.5) + (slot > 5.5) - 1), 9 if r[1] == "Business" else 5) for slot, r in v1.seats()]
    rows = 29 if departure.startswith("DKR") else 30
    return [(1190 - i * 33.5, (s - 2.5) * 16.5 + (7 if s > 2 else -7), 7) for i in range(rows) for s in range(6)]


def seating(departure, booked, late):
    """Who sits where is not in the data: the seats are spread by chance, the same way at every build. The first and the last late passenger get a window seat on the gate side."""
    seats = sorted(cabin(departure))
    random.Random(departure).shuffle(seats)
    top = min(s[1] for s in seats)
    swap = lambda i, x: (lambda j: seats.__setitem__(slice(None), [seats[j] if k == i else seats[i] if k == j else s for k, s in enumerate(seats)]))(min(range(len(seats)), key=lambda k: (seats[k][1] != min(s[1] for s in seats if abs(s[0] - seats[k][0]) < 1), abs(seats[k][0] - x))))
    assert top < 0
    swap(booked - late, 800)
    swap(booked - 1, 520)
    return [(departure, i, f"M{f(x)} {f(MID + y)}h{w}", round(x + w / 2, 1), round(MID + y, 1)) for i, (x, y, w) in enumerate(seats, 1)]


_people = {d[0]: (d[1], sum(c[2] for c in v1.CONNECTIONS if c[1] == d[0])) for d in v1.DEPARTURES}
TABLES = {"Cabin": ([("Departure", "string"), ("N", "int64"), ("Seat", "string"), ("X", "double"), ("Y", "double")], [row for d, (n, late) in _people.items() for row in seating(d, n, late)])}
RELATIONSHIPS = [("Cabin", "Departures", "Departure")]
_each_minute = "Departures[Delay MAD per passenger minute]"
MEASURES = {"Crew and aircraft cost": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, __h * Departures[Hold MAD per minute] )", "#,0"),
            "This flight cost": (f"VAR __h = [Selected hold] RETURN SUMX ( Departures, __h * Departures[Onboard] * {_each_minute} )", "#,0"),
            "Next flight cost": (f"VAR __h = [Selected hold] RETURN SUMX ( Departures, MAX ( 0, __h - Departures[Buffer minutes] ) * Departures[Downstream passengers] * {_each_minute} )", "#,0")}

# Ground -------------------------------------------------------------------------
_term = "M1150 -6H1420V88H1284V44H1150Z"
GROUND = svg(W, H, f"<defs>{HATCH}{FOLD}<clipPath id='c'><rect width='{W}' height='{H}'/></clipPath></defs><g clip-path='url(#c)'><rect width='{W}' height='{H}' style='fill:{role('apron')}'/><path d='M0 0H{W}M0 {H - .5}H{W}' style='stroke:{role('ink')}' stroke-width='1.2'/>"
    f"<path d='M-10 {MID}H{W}M1320 {H}V{MID}M60 -10L240 {MID}M60 {H}L240 {MID}' style='fill:none;stroke:{role('taxi')}' stroke-width='26'/><path d='M-10 {MID}H{W}M1320 {H}V{MID}M60 -10L240 {MID}M60 {H}L240 {MID}' style='fill:none;stroke:{role('yellow')}' stroke-width='1.4' opacity='.7'/>"
    f"<path d='{_term}' transform='translate(5 8)' opacity='.2'/><path d='{_term}' style='fill:{role('build')};stroke:{role('ink')}' stroke-width='1.6'/><path d='{_term}' fill='url(#hatch)'/><path d='M1150 8H1400' style='stroke:{role('paper')}' stroke-width='22'/>"
    f"<path class='flow' d='M1150 8H1400' pathLength='100' stroke-dasharray='.6 9.4' style='stroke:{role('rule')}' stroke-width='5' stroke-linecap='round'/>"
    + "".join(f"<rect x='{W * k:.0f}' width='26' height='{H}' fill='url(#fold)'/>" for k in (.335, .668)) + "</g>")


def body(half, nose=1362, tail=-20):
    """Fuselage seen from above, nose on the right."""
    t, b = MID - half, MID + half
    return (f"M{nose} {MID}C{nose - 4} {MID - half * .5:.0f} {nose - 60} {t} {nose - 128} {t}H{tail + 190}C{tail + 90} {t} {tail} {MID - half * .36:.0f} {tail - 110} {MID - half * .2:.0f}V{MID + half * .2:.0f}C{tail} {MID + half * .36:.0f} {tail + 90} {b} {tail + 190} {b}H{nose - 128}C{nose - 60} {b} {nose - 4} {MID + half * .5:.0f} {nose} {MID}Z")


def wing(half, side):
    y = MID + side * half
    far = MID + side * 330
    engine = MID + side * (half + 62)
    return (f"M{836} {y}L{640} {far}H{560}L{610} {y}Z", f"M{800} {engine - 17}H{716}V{engine + 17}H{800}Q{816} {engine} {800} {engine - 17}Z", f"M{170} {MID + side * half * .62:.0f}L{60} {MID + side * 200}H{10}L{70} {MID + side * half * .4:.0f}Z")


def aircraft(half):
    out = ""
    for side in (-1, 1):
        plan, engine, tailplane = wing(half, side)
        out += f"<path d='{plan}{tailplane}' transform='translate(8 12)' opacity='.16'/><path d='{engine}' style='fill:{role('build')};stroke:{role('ink')}' stroke-width='1.6'/><path d='{plan}{tailplane}' style='fill:{role('plane')};stroke:{role('ink')}' stroke-width='1.8' stroke-linejoin='round'/>"
        out += f"<path d='M{800} {MID + side * (half + 26)}L{636} {MID + side * 322}M{624} {MID + side * (half + 8)}L{578} {MID + side * 322}' style='stroke:{role('rule')}' stroke-width='1'/>"
    shell = body(half)
    return (out + f"<path d='{shell}' transform='translate(8 14)' opacity='.18'/><path d='{shell}' style='fill:{role('plane')};stroke:{role('ink')}' stroke-width='2.2'/><path d='{body(half - 9, 1346, -30)}' style='fill:{role('paper')};stroke:{role('rule')}' stroke-width='1'/>"
            + f"<path d='M1322 {MID - half * .42:.0f}Q1340 {MID} 1322 {MID + half * .42:.0f}L1306 {MID + half * .46:.0f}Q1322 {MID} 1306 {MID - half * .46:.0f}Z' style='fill:{role('ink')}'/><path d='M1276 {MID - half + 10}V{MID + half - 10}' style='stroke:{role('rule')}' stroke-width='1.4'/>"
            + f"<path d='M1226 {MID - half + 1}h26M1226 {MID + half - 1}h26M300 {MID - half + 1}h20M300 {MID + half - 1}h20' style='stroke:{role('ink')}' stroke-width='5'/>"
            + f"<path d='M1226 {MID - half}V40H1252V{MID - half}' style='fill:{role('paper')};stroke:{role('ink')}' stroke-width='1.6'/><path d='M1226 {(MID - half) // 2 + 30}H1252' style='stroke:{role('ink')}' stroke-width='1'/>")


_seats = lambda test: S(f'CONCATENATEX ( FILTER ( Cabin, {test} ), Cabin[Seat], "" )')
_ring = lambda d, edge, wide=11: f"<path d='{d}' style='stroke:{role(edge)}' stroke-width='{wide}'/><path d='{d}' style='stroke:{role('paper')}' stroke-width='{wide - 2.6}'/>"
_pin = lambda x, y, w, name, note, edge, sx, sy: (f"<path class='fade' d='M{N(sx)} {N(sy)}L{x} {y + 18}' style='stroke:{role(edge)};animation-delay:.9s' stroke-width='1.2'/><circle cx='{N(sx)}' cy='{N(sy)}' r='3' style='fill:{role(edge)}'/><g transform='translate({x} {y})'><g class='up' style='animation-delay:.8s'><rect x='{-w / 2}' y='-19' width='{w}' height='38' rx='3' style='fill:{role('paper')};stroke:{role(edge)}' stroke-width='1.2'/>"
    + words(0, -3, T(name), "body", edge if edge != "ink" else "ink", True, "middle") + words(0, 12, T(note), "small", "muted", anchor="middle") + "</g></g>")
_wait = "1.1 + 0.05 * [Value]"
CABIN = svg(W, H, f"<defs><clipPath id='c'><rect y='2' width='{W}' height='{H - 4}'/></clipPath><clipPath id='in'><rect class='sweep' width='{W}' height='{H}'/></clipPath></defs><g clip-path='url(#c)'>" + when("__wide", aircraft(92), aircraft(64)) + "</g><g class='dots' clip-path='url(#in)'>"
    + _ring(_seats("Cabin[N] > __booked"), "line") + f"<path class='fade' d='{_seats('Cabin[N] <= __booked - __all')}' style='stroke:{role('seated')}' stroke-width='11'/>"
    + f"<path class='fade' d='{_seats('Cabin[N] > __booked - __all && Cabin[N] <= __booked - __missed')}' style='stroke:{role('blue')};animation-delay:1.4s' stroke-width='11.5'/>" + when("__missed > 0", _ring(_seats("Cabin[N] > __booked - __missed && Cabin[N] <= __booked"), "magenta", 12)) + "</g>"
    + f"<g style='--p:path(&quot;M1160 8H1239V170&quot;);fill:{role('blue')}'>{each('GENERATESERIES ( 1, __made, 1 )', f'<circle class={chr(39)}board{chr(39)} r={chr(39)}4.6{chr(39)} style={chr(39)}offset-path:var(--p);{after(_wait)}{chr(39)}/>')}</g>"
    + "<g class='dots'>" + each("GENERATESERIES ( 1, __missed, 1 )", f"<circle class='pop' cx='{N('1302 + 12 * MOD ( [Value] - 1, 8 )')}' cy='{N('76 - 12 * INT ( ( [Value] - 1 ) / 8 )')}' r='5' style='fill:{role('magenta')};{after('0.5 + 0.02 * [Value]')}'/>") + "</g>"
    + when("__missed > 0", f"<path d='M1223 46H1255' style='stroke:{role('magenta')}' stroke-width='5'/>" + words(1408 - 16, 112, T('__missed & " too late for the doors"'), "small", "magenta", True, "end"))
    + _pin(980, 34, 208, '__seated & " already seated"', 'IF ( __h = 0, "leave on time", "wait " & __h & " minutes" )', "ink", "__ax", "__ay")
    + when("__made > 0", _pin(770, 34, 180, '__made & IF ( __made = 1, " boards late", " board late" )', '"and keep their trip"', "blue", "__bx", "__by")) + when("__missed > 0", _pin(540, 34, 216, '__missed & IF ( __missed = 1, " seat leaves empty", " seats leave empty" )', '"their passengers need a new ticket"', "magenta", "__mx", "__my")),
    'VAR __d = SELECTEDVALUE ( Departures[Departure], "JFK 17:45" ) VAR __wide = __d = "JFK 17:45" || __d = "DXB 18:55" VAR __h = [Selected hold] VAR __booked = SUM ( Departures[Onboard] ) VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __missed = COALESCE ( [Missed at hold], 0 ) VAR __made = __all - __missed VAR __seated = __booked - __all '
    + "VAR __first = __seated + 1 VAR __b = FILTER ( Cabin, Cabin[N] = __first ) VAR __bx = MAXX ( __b, Cabin[X] ) VAR __by = MAXX ( __b, Cabin[Y] ) VAR __m = FILTER ( Cabin, Cabin[N] = __booked ) VAR __mx = MAXX ( __m, Cabin[X] ) VAR __my = MAXX ( __m, Cabin[Y] ) "
    + "VAR __near = TOPN ( 1, FILTER ( Cabin, Cabin[N] <= __seated ), ABS ( Cabin[X] - 1000 ) + 2 * Cabin[Y], ASC, Cabin[N], ASC ) VAR __ax = MAXX ( __near, Cabin[X] ) VAR __ay = MAXX ( __near, Cabin[Y] )")

HEADLINE = svg(900, 64, f"<g class='up'>{words(0, 30, T('__line1'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(1, 54, T('__line2'), 'lead', 'muted')}</g>",
    'VAR __h = [Selected hold] VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __missed = COALESCE ( [Missed at hold], 0 ) VAR __made = __all - __missed VAR __delayed = COALESCE ( [Passengers delayed], 0 ) VAR __cost = COALESCE ( [Disruption cost], 0 ) VAR __gap = __cost - [Cost without hold] '
    f'VAR __line1 = IF ( __h = 0, "Nobody waits, " & __missed & " people miss their flight", {NUM("__delayed")} & " bookings leave late" & IF ( __made = 0, ", no latecomer boards", " so that " & __made & IF ( __made = 1, " boards", " board" ) ) ) '
    f'VAR __line2 = IF ( __h = 0, "Leaving on time costs " & {MAD("__cost")} & ", all of it new tickets.", "A wait of " & __h & " minutes costs " & {MAD("__cost")} & ", " & {MAD("ABS ( __gap )")} & IF ( __gap > 0, " more", " less" ) & " than leaving on time." )')

# Below: every wait in people, the next gate room, the money -----------------------
X0 = 66
_col = f"{X0} - 30 + {MINUTE} * Hold[Minutes]"
_stack = lambda test, hue: f"<path d='{S(f'CONCATENATEX ( FILTER ( Spiral, {test} ), Spiral[Five], {chr(34) * 2} )')}' style='stroke:{role(hue)}' stroke-width='7.4'/>"
EVERY = svg(600, 300, f"<defs>{LIFT}</defs>{lab(16, 26, 'Who boards, for every wait', 'ink')}"
    + each('ADDCOLUMNS ( ALL ( Hold[Minutes] ), "@m", __all - [Missed at hold] )', f"<g transform='translate({N(_col)} 14)'>" + when("Hold[Minutes] = __h", f"<rect x='2' y='34' width='56' height='162' rx='2' style='fill:{role('blue-soft')}'/>")
           + f"<g transform='translate(12 186)'><g class='up dots' style='{after('0.04 * Hold[Minutes] / 5')}'>" + _stack("Spiral[N] > [@m] && Spiral[N] <= __all", "magenta-soft") + _stack("Spiral[N] <= [@m]", "blue") + "</g></g>"
           + words(30, N("172 - 9 * INT ( ( __all - 1 ) / 5 )"), T('[@m] & " of " & __all'), "small", tone("Hold[Minutes] = __h", "ink", "muted"), True, "middle") + "</g>", "Hold[Minutes]")
    + line(X0 - 40, 212, X0 + 520, 212, "ink", 1.4) + ruler(X0, 222, 548) + words(16, 292, "Minutes of wait. Blue dots board, faded ones miss the flight.", "small", "muted"),
    "VAR __h = [Selected hold] VAR __all = COALESCE ( [Connecting passengers], 0 )")
_cost = lambda y, name, m, hue: words(20, y, name, "body") + words(372, y, T(NUM(f"COALESCE ( {m}, 0 )")), "body", "ink", True, "end") + box(150, y - 9, 140, 9, "paper-low", "mark") + f"<g class='wide'>{box(150, y - 9, N(f'140 * DIVIDE ( {m}, __cost, 0 )'), 9, hue, 'mark')}</g>"
NEXT = svg(392, 300, f"{lab(20, 26, 'Gate room of its next flight', 'ink')}"
    + when("__next > 0", f"<g class='dots'><path class='fade' d='{S('CONCATENATEX ( GENERATESERIES ( 1, __next, 1 ), {0}, {1}{1} )'.format(chr(34) + 'M' + chr(34) + ' & ( 24 + 8 * INT ( ( [Value] - 1 ) / 7 ) ) & ' + chr(34) + ' ' + chr(34) + ' & ( 44 + 8 * MOD ( [Value] - 1, 7 ) ) & ' + chr(34) + 'h0' + chr(34), chr(34)))}' style='stroke:{tone('__late > 0', 'magenta', 'seated')}' stroke-width='6'/></g>" + words(20, 116, T('__next & " people, " & IF ( __late > 0, __late & " min late", "still on time" ) & ". It can absorb " & __buffer & " min."'), "body", tone("__late > 0", "magenta", "ink"), True),
           words(20, 60, "No next flight tonight.", "body", bold=True) + words(20, 80, "The aircraft stays, nobody else waits.", "small", "muted"))
    + line(20, 134, 372, 134, "rule") + lab(20, 158, "Where the cost comes from, MAD", "ink") + _cost(184, "New tickets", "[Rebooking cost]", "magenta") + _cost(208, "Crew and aircraft", "[Crew and aircraft cost]", "blue") + _cost(232, "This flight", "[This flight cost]", "blue") + _cost(256, "Its next flight", "[Next flight cost]", "blue")
    + line(20, 268, 372, 268, "ink", 1.2) + words(20, 288, "Total", "body", bold=True) + words(372, 288, T(NUM("__cost")), "title", anchor="end"),
    "VAR __h = [Selected hold] VAR __cost = COALESCE ( [Disruption cost], 0 ) VAR __next = COALESCE ( SUM ( Departures[Downstream passengers] ), 0 ) VAR __buffer = SUM ( Departures[Buffer minutes] ) VAR __late = IF ( __next = 0, 0, MAX ( 0, __h - __buffer ) )")
DESK = desk(sheet(16, 72, W, 812) + f"<path d='M624 584V884M1024 584V884' style='stroke:{role('ink')}' stroke-width='1.2'/>" + lab(1044, 610, "Late flights coming in", "ink") + words(1044, 856, "One seat, one passenger. Seats are spread by chance,", "small", "muted") + words(1044, 872, "the data does not say who sits where.", "small", "muted") + box(960, 88, 448, 40, "holder", "control"))
CARDS = {"Card desk passengers": DESK, "Card ground": GROUND, "Card cabin": CABIN, "Card passengers headline": HEADLINE, "Card every wait": EVERY, "Card next flight": NEXT}
COLORS = {"Color outcome": pick([('[Connection outcome] = "Misses"', "magenta")], "blue")}


def page(b, grid):
    p, n = start(b, "Passengers", grid, "Card desk passengers")
    m, col = b.measure, lambda t, c: b.projection("Column", t, c)
    picture(b, p, "Card ground", (16, 148, W, H), "Apron, taxi lines and terminal", 0)
    picture(b, p, "Card cabin", (16, 148, W, H), "Cabin from above: seated, boarding and missing passengers", 0)
    picture(b, p, "Card passengers headline", (40, 80, 900, 64), "Bookings that leave late against people who board", 0)
    slicer(b, p, "departures", (964, 92, 440, 32), "Departures", "Departure", "JFK 17:45", count=4, size=10, radius=3)
    sync(p, "Departure")
    picture(b, p, "Card every wait", (20, 584, 600, 300), "Late passengers who board for every wait", 0)
    wait_slicer(b, p, 20 + X0, 584 + 222)
    picture(b, p, "Card next flight", (628, 584, 392, 300), "People of the next flight and parts of the cost", 0)
    n.table("inbound", (1040, 624, 372, 180), [(col("Connections", "Inbound"), "Flight", 100, {"left": True}), (m("Connecting passengers"), "People", 66), (m("Short"), "Min short", 80), (m("Connection outcome"), "Outcome", 90, {"color": "Color outcome"})], (m("Short"), "Ascending"), "Late passengers, minutes short and outcome for each inbound flight")
    return p


MEASURES["Short"] = ("MAXX ( Connections, Connections[Minutes short] )", "0")
