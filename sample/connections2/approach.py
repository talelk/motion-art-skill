"""Page 1, Wait. The decision is printed as an approach chart.

Idea of the report: the airport chart is the decision, because one distance on it is one minute of wait.
Left out: a board of boarding passes (the decision would be text), a clock face (no place, so no passenger to follow).

Wait | question: should this flight wait, for whom, how long | object: airport diagram, cut-off ring around the gate, cost profile on a ruler
     | one mark: a dot is one passenger, 12 pixels are one minute | a choice moves: the ring, the walkers, the pencil, the strip, every sentence | native figures: table Minima
"""
import field
from frame import picture, slicer  # noqa: F401
from inks import (DOT, LIFT, MAD, MINUTE, NUM, RING, AIRCRAFT, desk, lab, legend, ruler, sheet, start, strip_slicer, strips, wait_slicer)
from system import I, N, S, T, after, box, each, line, role, svg, tone, when, words

PLAN = (320, 72, field.W, field.H)
PITCH, TALL, TOP = 82, 74, 112
BASE = ("VAR __h = [Selected hold] VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __missed = COALESCE ( [Missed at hold], 0 ) VAR __made = __all - __missed VAR __best = [Lowest-cost hold] VAR __cost = COALESCE ( [Disruption cost], 0 ) VAR __zero = COALESCE ( [Cost without hold], 0 ) "
        'VAR __d = SELECTEDVALUE ( Departures[Departure], "JFK 17:45" ) ')

DESK = desk(sheet(320, 72, 1160, 812) + f"<path d='M336 604H1440M1022 604V884' style='stroke:{role('ink')}' stroke-width='1.2'/>" + lab(1040, 630, "Minima, every departure", "ink")
            + legend([(DOT("blue"), "boards", 70), (DOT("magenta"), "misses the flight", 130), (RING, "place at departure time", 170)], 826, 1038) + words(1040, 852, "Distance from the gate = minutes short. One dot, one passenger.", "small", "muted") + words(1040, 870, "Invented airport, schematic. Not for navigation.", "small", "muted") + words(24, 92, "Departures, choose one", "small", "night-muted")
            + f"<g transform='translate(24 456)'><path d='M0 4l5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4 5.750 -4 5.750 4V428H0Z' filter='url(#under)' style='fill:{role('paper')}'/></g>".replace("5.750", "5.75"))

# The answer -------------------------------------------------------------------
HEADLINE = svg(700, 76, f"<g class='up'>{words(0, 34, T('__line1'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(1, 60, T('__line2'), 'lead', 'muted')}</g>", BASE
    + 'VAR __who = " for " & __d VAR __line1 = IF ( __h = 0, "Leave on time with ", "Wait " & __h & " minutes" ) & IF ( __h = 0, __d, __who ) '
    + f'VAR __gap = {MAD("ABS ( __cost - __zero )")} VAR __better = {MAD("__cost - [Lowest cost]")} '
    + 'VAR __line2 = IF ( __h = __best, IF ( __h = 0, "The cheapest choice: every wait costs more.", "The cheapest wait: " & __gap & " less than leaving on time." ), '
    + '__better & " dearer than " & IF ( __best = 0, "leaving on time", "waiting " & __best & " minutes" ) & ", the cheapest choice." )')

# The walk -----------------------------------------------------------------------
made = "Connections[Minutes short] <= __h"
late = "0.06 * Connections[Order]"
_tag = (f"<g transform='translate({N('Connections[Label x]')} {N('Connections[Label y]')})'><g class='up' style='{after('1.1 + ' + late)}'><rect x='-58' y='-17' width='116' height='34' rx='3' style='fill:{role('paper')};stroke:{tone(made, 'blue', 'magenta')}'/>"
        + words(0, -3, T('Connections[Inbound] & ", " & Connections[Connecting passengers]'), "small", bold=True, anchor="middle") + words(0, 11, T(f'IF ( {made}, Connections[Minutes short] & " min short, boards", ( Connections[Minutes short] - __h ) & " min too late" )'), "cap", tone(made, "blue", "magenta"), anchor="middle") + "</g></g>")
_wire = f"<path class='fade' d='M{N('Connections[X]')} {N('Connections[Y]')}L{N('Connections[Label x]')} {N('Connections[Label y]')}' style='stroke:{tone(made, 'blue', 'magenta')};{after('1 + ' + late)}'/>"
_trail = f"<path class='fade' d='{S('Connections[Way in]')}' style='fill:none;stroke:{role('ink')}' stroke-width='1.3' stroke-dasharray='1 4' stroke-linecap='round'/>"
_road = when(made, f"<path class='draw' pathLength='100' stroke-dasharray='100' d='{S('Connections[Way out]')}' style='fill:none;stroke:{role('blue')};{after('1.2 + ' + late)}' stroke-width='2' opacity='.55'/>")
_plane = f"<use href='#jet' class='fade' transform='{S('Connections[Plane]')}' style='fill:{role('ink')};stroke:{role('paper')}' stroke-width='2'/>"
_crowd = (f"<g class='walk dots' style='offset-path:path(&quot;{S('Connections[Way in]')}&quot;);{after(late)}'><path d='{S('Connections[People]')}' style='stroke:{role('paper')}' stroke-width='7.6'/><path d='{S('Connections[People]')}' style='stroke:{tone(made, 'blue', 'magenta')}' stroke-width='5.6'/>"
          + when(made, f"<path d='{S('Connections[People]')}' style='stroke:{role('paper')}' stroke-width='2.8'/>") + "</g>")
_file = when(made, f"<g style='--p:path(&quot;{S('Connections[Way out]')}&quot;)'>" + each("GENERATESERIES ( 1, Connections[Connecting passengers], 1 )", f"<circle class='board' r='3' style='offset-path:var(--p);{after('1.5 + 0.07 * [Value]')}'/>") + "</g>")
_seat = lambda n: f"<circle class='pop' cx='{N(f'-28 - 5.4 * INT ( ( {n} - 1 ) / 3 )')}' cy='{N(f'5.2 * MOD ( {n} - 1, 3 ) - 5.2')}' r='2.2' style='{after(f'2 + 0.03 * {n}')}'/>"
BIG = "M0 0C-1 -5 -8 -8.500 -17 -8.500L-42 -8.500L-74 -55L-83 -57L-81 -52L-70 -18L-69 -8.500L-104 -7L-118 -23L-125 -24L-121 -5L-128 0L-121 5L-125 24L-118 23L-104 7L-69 8.500L-70 18L-81 52L-83 57L-74 55L-42 8.500L-17 8.500C-8 8.500 -1 5 0 0Z".replace(".500", ".5")
# engines, cockpit window and fin of the aircraft that waits
TRIM = f"<path d='M-56 -19h-12v-8h10q3.5 4 2 8ZM-56 19h-12v8h10q3.5 -4 2 -8Z' style='fill:{role('build')};stroke:{role('ink')}' stroke-width='1.4'/><path d='M-5 -3.5q-3 3.500 0 7' style='fill:none;stroke:{role('ink')}' stroke-width='1.6'/><path d='M-104 0H-127' style='stroke:{role('blue')}' stroke-width='3'/>".replace("3.500", "3.5")
_gx, _gy = "__gx", "__gy"
_label = lambda x, y, dax, fill, ink, wide=7.2: f"<g transform='translate({N(x)} {N(y)})'><g class='up' style='animation-delay:.9s'><rect x='{N(f'-9 - {wide / 2} * LEN ( {dax} )')}' y='-11' width='{N(f'18 + {wide} * LEN ( {dax} )')}' height='22' rx='3' style='fill:{role(fill)}'/>{words(0, 4.5, T(dax), 'small', ink, True, 'middle')}</g></g>"
_rings = "".join(f"<circle r='{m * MINUTE}'/>" for m in (10, 20, 30, 40))
_scale = "".join(words(0, -m * MINUTE + 4, m, "cap", "magenta", anchor="middle").replace("<text", "<text stroke-width='4' paint-order='stroke'").replace("style='", f"style='stroke:{role('apron')};") for m in (10, 20, 30, 40))
WALK = svg(field.W, field.H, f"<defs><path id='jet' d='{AIRCRAFT}'/><clipPath id='v'><path d='{field.path([field.at(-700, -236), field.at(700, -236)])}V{field.H}H0Z'/></clipPath><radialGradient id='reach'><stop offset='.1' style='stop-color:{role('blue')};stop-opacity:.05'/><stop offset='1' style='stop-color:{role('blue')};stop-opacity:.2'/></radialGradient></defs>"
    f"<g clip-path='url(#v)'><g transform='translate({N(_gx)} {N(_gy)})'><g style='fill:none;stroke:{role('magenta')}' stroke-width='1' stroke-dasharray='5 4' opacity='.6'>{_rings}</g>"
    + when("__h > 0", f"<g class='grow'><circle r='{N(f'{MINUTE} * __h')}' fill='url(#reach)'/><circle r='{N(f'{MINUTE} * __h')}' style='fill:none;stroke:{role('blue')}' stroke-width='2.4'/><circle r='{N(f'{MINUTE} * __h - 5')}' pathLength='360' style='fill:none;stroke:{role('blue')}' stroke-width='7' stroke-dasharray='.5 4.5'/></g>") + "</g></g>"
    + each("Connections", _trail + _road) + f"<g>{each('Connections', _plane)}</g>"
    + f"<g transform='{S('__nose')}'><g class='fade'><path d='{BIG}' transform='translate(4 5)' opacity='.22'/><path d='{BIG}' style='fill:{role('paper')};stroke:{role('ink')}' stroke-width='1.8' stroke-linejoin='round'/>{TRIM}<g style='fill:{role('blue')}'>{each('GENERATESERIES ( 1, __made, 1 )', _seat('[Value]'))}</g></g></g>"
    + each("Connections", _wire) + f"<g style='fill:{role('blue')}'>{each('Connections', _file)}</g>" + each("Connections", _crowd)
    + f"<g transform='translate({N(_gx)} {N(_gy)})'><circle class='ping' r='9' style='fill:none;stroke:{role('blue')}' stroke-width='2'/><circle r='6' style='fill:{role('yellow-on')};stroke:{role('ink')}' stroke-width='1.6'/></g>"
    + when("__h > 0", _label(f"__gx + __mx * {MINUTE} * __h", f"__gy + __my * {MINUTE} * __h", '__h & " min"', "blue", "paper")) + _label("__nx", "__ny", '"Doors close " & __close', "ink", "paper", 6.3) + each("Connections", _tag),
    BASE + "VAR __mx = SUM ( Departures[Mark x] ) VAR __my = SUM ( Departures[Mark y] ) VAR __nx = SUM ( Departures[Note x] ) VAR __ny = SUM ( Departures[Note y] ) VAR __t = SUM ( Departures[Minute] ) + __h VAR __m = MOD ( __t, 60 ) VAR __close = INT ( __t / 60 ) & \":\" & IF ( __m < 10, \"0\", \"\" ) & __m VAR __gx = SUM ( Departures[Gate x] ) VAR __gy = SUM ( Departures[Gate y] ) VAR __nose = MAXX ( Departures, Departures[Nose] )")

# Who gains, who pays --------------------------------------------------------------
_bar = lambda y, name, n, minutes: words(20, y, name, "body", bold=True) + words(256, y, T(f'{NUM(n)} & " booked"'), "body", "ink", True, "end") + box(20, y + 8, 236, 6, "paper-low", "mark") + f"<g class='wide'>{box(20, y + 8, N(f'236 * DIVIDE ( {minutes}, 40 )'), 6, 'magenta', 'mark')}</g>" + words(20, y + 30, T(f'IF ( {minutes} > 0, {minutes} & " min late", "On time" )'), "small", "muted")
SLIP = svg(276, 428, f"""{lab(20, 34, "They board")}
<text x='17' y='98' class='giant' style='fill:{role('blue')};letter-spacing:-.03em'>{I("__made")}<tspan class='lead' dx='8' letter-spacing='0' style='fill:{role('muted')}'>of {I("__all")} late people</tspan></text>
<g transform='translate(20 120)'>{each("GENERATESERIES ( 1, __all, 1 )", f"<g transform='translate({N('6 + MOD ( [Value] - 1, 19 ) * 12.5')} {N('INT ( ( [Value] - 1 ) / 19 ) * 13')})'><circle class='pop' r='4.4' style='fill:{tone('[Value] <= __made', 'blue', 'magenta')};{after('0.015 * [Value]')}'/></g>")}</g>
{words(20, 164, T("__note"), "body", tone("__missed = 0", "blue", "magenta"), True)}
{line(20, 182, 256, 182, "rule")}
{lab(20, 206, "Bookings that leave late")}
<text x='18' y='246' class='num'>{I("__delayed")}<tspan class='small' dx='8' letter-spacing='0' style='fill:{role('muted')}'>{T("__per")}</tspan></text>
{_bar(276, "This flight", "__onboard", "__h")}
{when("__next > 0", _bar(332, "Its next flight", "__next", "__late"), words(20, 332, "Its next flight", "body", bold=True) + words(20, 352, "Not tonight, nobody else waits", "small", "muted"))}
{words(20, 396, T("__room"), "small", "muted")}""",
    BASE + "VAR __onboard = COALESCE ( SUM ( Departures[Onboard] ), 0 ) VAR __next = COALESCE ( SUM ( Departures[Downstream passengers] ), 0 ) VAR __buffer = MINX ( Departures, Departures[Buffer minutes] ) VAR __late = IF ( __next = 0, 0, MAX ( 0, __h - __buffer ) ) VAR __delayed = COALESCE ( [Passengers delayed], 0 ) "
    + f'VAR __note = IF ( __missed = 0, "Nobody needs a new ticket", __missed & IF ( __missed = 1, " needs", " need" ) & " a new ticket, " & {MAD("[Rebooking cost]")} ) '
    + 'VAR __per = IF ( __h = 0, "nobody waits", IF ( __made = 0, "no latecomer boards", FORMAT ( DIVIDE ( __delayed, __made ), "0", "en-US" ) & " for each one who boards" ) ) '
    + 'VAR __room = IF ( __next = 0, "", "The next flight can absorb " & __buffer & " minutes." )')

# The profile ----------------------------------------------------------------------
X0, FOOT, HIGH = 84, 216, 128  # minute 0, the ground, the highest column
_x = f"{X0} - 30 + {MINUTE} * Hold[Minutes]"
_h = lambda m: f"{HIGH} * DIVIDE ( {m}, __max, 0 )"
_w, _t = _h("[Holding cost]"), _h("[Rebooking cost]")
_on = "Hold[Minutes] = __h"
_column = (f"<g class='rise' style='{after('0.04 * Hold[Minutes] / 5')}' opacity='{S(f'IF ( {_on}, {chr(34)}1{chr(34)}, {chr(34)}.5{chr(34)} )')}'>"
    f"<rect x='{N(_x + ' + 3')}' y='{N(f'{FOOT} - {_w}')}' width='54' height='{N(_w)}' style='fill:{role('blue')}'/><rect x='{N(_x + ' + 3')}' y='{N(f'{FOOT} - {_w} - {_t}')}' width='54' height='{N(_t)}' style='fill:{role('magenta')}'/><rect x='{N(_x + ' + 3')}' y='{N(f'{FOOT} - {_w} - {_t}')}' width='54' height='{N(f'{_w} + {_t}')}' fill='url(#rake)'/></g>"
    + words(N(_x + " + 30"), N(f"{FOOT} - 7 - {_w} - {_t}"), T('FORMAT ( [Disruption cost] / 1000, "#,0.0", "en-US" )'), "small", tone(_on, "ink", "muted"), anchor="middle").replace("<text", "<text stroke-width='5' paint-order='stroke'").replace("style='", f"style='stroke:{role('halo')};")
    + when("Hold[Minutes] = __best", f"<g transform='translate({N(_x + ' + 30')} {N(f'{FOOT} - 33 - {_w} - {_t}')})'><g class='pop' style='animation-delay:.5s'><path d='M0 4L-5 -4H5Z' style='fill:{role('ink')}'/></g></g>" + words(N(_x + " + 30"), N(f"{FOOT} - 41 - {_w} - {_t}"), "cheapest", "cap", "ink", True, "middle")))
PROFILE = svg(686, 280, f"""<defs>{LIFT}<pattern id='rake' width='5' height='5' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><path d='M0 0V5' style='stroke:{role('paper')}' stroke-width='1.6' opacity='.45'/></pattern></defs>
{lab(16, 26, "Profile, cost of each wait in thousand MAD", "ink")}{box(380, 17, 10, 10, "magenta", "mark")}{words(395, 26, "New tickets", "small", "muted")}{box(472, 17, 10, 10, "blue", "mark")}{words(487, 26, "Waiting: crew, people, next flight", "small", "muted")}
{line(X0 - 30, N("__y0"), X0 + 510, N("__y0"), "ink", 1, "2 4")}{words(X0 + 516, N("__y0 + 4"), "On time", "small", "muted")}
{each("ALL ( Hold[Minutes] )", _column, "Hold[Minutes]")}
<g transform='translate({N(f"{X0} + {MINUTE} * __h")} {N("__top - 11")})'><path class='draw' pathLength='100' stroke-dasharray='100' d='M20 -9C8 -16 -22 -14 -27 -2C-31 10 4 15 20 9C34 3 28 -9 6 -12' style='fill:none;stroke:{role('pencil')};animation-delay:.7s' stroke-width='1.6' stroke-linecap='round'/></g>
{when("__next > 0", f"<path d='M{N(f'{X0} + {MINUTE} * __buffer + 30')} {FOOT + 4}V62' style='stroke:{role('ink')}' stroke-width='1.2' stroke-dasharray='6 4'/>" + words(N(f"{X0} + {MINUTE} * __buffer + 36"), 72, T('"After " & __buffer & " min, the next flight leaves late too"'), "small", "ink"))}
{line(X0 - 40, FOOT, X0 + 520, FOOT, "ink", 1.4)}
{ruler(X0, 222, 548)}{words(16, 251, "Wait,", "small", "muted")}{words(16, 266, "min", "small", "muted")}{words(X0 + 526, 251, "1 tick", "small", "muted")}{words(X0 + 526, 266, "= 1 min", "small", "muted")}""",
    f"VAR __h = [Selected hold] VAR __best = [Lowest-cost hold] VAR __max = MAXX ( ALL ( Hold[Minutes] ), [Disruption cost] ) VAR __y0 = {FOOT} - {HIGH} * DIVIDE ( [Cost without hold], __max, 0 ) VAR __top = {FOOT} - {HIGH} * DIVIDE ( [Disruption cost], __max, 0 ) VAR __next = COALESCE ( SUM ( Departures[Downstream passengers] ), 0 ) VAR __buffer = MINX ( Departures, Departures[Buffer minutes] )")

CARDS = {"Card desk wait": DESK, "Card field": field.ground(), "Card headline": HEADLINE, "Card walk": WALK, "Card strips": strips(PITCH, TALL), "Card slip": SLIP, "Card profile": PROFILE}


def page(b, grid):
    p, n = start(b, "Wait", grid, "Card desk wait")
    m, col = b.measure, lambda t, c: b.projection("Column", t, c)
    picture(b, p, "Card field", PLAN, "Schematic airport diagram", 0)
    picture(b, p, "Card walk", PLAN, "Late passengers walking to the gate, and the cut-off ring of the selected wait", 0)
    picture(b, p, "Card headline", (340, 80, 700, 76), "Cost of the selected wait against the cheapest one", 0)
    picture(b, p, "Card slip", (24, 456, 276, 428), "People who board and bookings that leave late", 0)
    picture(b, p, "Card strips", (24, TOP, 304, 4 * PITCH), "Best wait, booked passengers and saving of each departure", 8)
    strip_slicer(b, p, 24, TOP, PITCH, TALL)
    chosen = p.visuals[-1]["name"]
    picture(b, p, "Card profile", (328, 604, 686, 280), "Cost of every wait from 0 to 40 minutes", 0)
    wait_slicer(b, p, 328 + X0, 604 + 222)
    minima = n.table("minima", (1036, 644, 388, 152), [(col("Departures", "Departure"), "Minima", 92, {"left": True}), (m("Lowest-cost hold"), "Wait", 54), (m("Lowest cost"), "Cost, MAD", 86), (m("Cost without hold"), "On time, MAD", 104)],
                     (m("Lowest cost"), "Descending"), "Cheapest wait of each departure, its cost and the cost of leaving on time")
    p.interactions.append((chosen, minima))  # the table keeps every departure
    return p
