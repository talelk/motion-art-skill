"""Page 3, Cost. The budget is a length of flaps: one flap is ten thousand dirhams, and every flap past the limit is red."""
from flaps import DIGITS, column_css, defs, digits, lab, row, strip
from frame import picture, slicer
from hall import case, field, ground, lamps, plate, start
from month import LIT, NUM
from native import pick
from system import N, S, T, role, svg, text, tone, words

COUNTER, BUDGET = (24, 148, 736, 190), (784, 148, 632, 190)
LINES = (24, 357, 1392, 320)
RUNNING, GOAL, LIST = (24, 694, 356, 192), (398, 694, 470, 192), (886, 694, 530, 192)
LABEL_X = 1170  # figures at the right of the lines
UNIT, FLAP = 10000, 9.3  # dirhams in one flap, distance between two flaps
X0, Y0, STEP, SLOTS = 150, 404, 43, 108
GOALS = [("85%", .85), ("90%", .9), ("95%", .95), ("As flown", .0)]
# A number of seven figures, in groups of three
MILLION = [0, 28, 50, 72, 100, 122, 144]
BIG, SMALL = 4, 2.3
SHARE_X = 448  # place of the share on the budget board

# Ground -------------------------------------------------------------------------------
_bx, _by, _bw, _bh = COUNTER
_cx, _cy, _cw, _ch = BUDGET
_slot = f"<pattern id='on' x='{X0}' width='{FLAP}' height='32' patternUnits='userSpaceOnUse'><rect width='8' height='32' rx='1.2' style='fill:{role('flap')}'/><path d='M1 0h6l1 1v14.4H0V1z' style='fill:{role('flap-hi')}'/><path d='M0 16H9' style='stroke:{role('pit')}' stroke-width='1.3'/></pattern>"
_place = lambda i: Y0 + STEP * i
_scale = "".join(words(X0 + FLAP * n, Y0 - 12, f"{n * UNIT:,}" if n else "0", "cap", "quiet", anchor="middle" if n else "start") + f"<path d='M{X0 + FLAP * n - .6:g} {Y0 - 8}v5' style='stroke:{role('quiet')}'/>" for n in range(0, 81, 20))
GROUND = ground(case(*COUNTER, rods=(44, 740)) + lab(_bx + 40, _by + 34, "Cost of delay, MAD", "night-muted") + field(MILLION, _by + 43, BIG, _bx + 40).replace("<g ", "<g opacity='.8' ", 1)
                + case(*BUDGET, rods=(804, 1396)) + lab(_cx + 32, _cy + 38, "Budget, MAD", "night-muted") + lab(_cx + SHARE_X, _cy + 38, "Used, %", "night-muted") + field(MILLION[:3], _cy + 52, SMALL, _cx + SHARE_X) + field(MILLION, _cy + 52, SMALL, _cx + 32)
                + case(*LINES) + lab(44, Y0 - 12, "Route", "night-muted") + _scale + words(LABEL_X, Y0 - 12, "Thousand MAD", "cap", "quiet") + words(X0 + FLAP * 104, Y0 - 12, "MAD, one flap is 10,000", "cap", "quiet", anchor="end")
                + "".join(f"<g transform='translate(0 {_place(i)})'><rect x='{X0}' width='{FLAP * SLOTS}' height='32' fill='url(#on)'/><rect x='44' y='-2' width='96' height='36' rx='3' style='fill:{role('flap')}'/><path d='M46 -1.5h92' stroke='#fff' stroke-opacity='.2'/></g>" for i in range(6))
                + plate(*RUNNING, "Running total", "red: past the running budget") + plate(*GOAL, "If every route reached") + plate(*LIST, "As flown, route by route", "thousand MAD") + f"<rect x='{GOAL[0] + 184}' y='{GOAL[1] + 12}' width='272' height='34' rx='4' style='fill:{role('pit')}'/>", 260, _slot)

# Figures of the scenario ---------------------------------------------------------------
# Late flights over the goal are taken out at the route's own cost of one late flight, rounded to a thousand.
MEASURES = {
    "Punctuality goal": ("SELECTEDVALUE ( Goal[Share], 0 )", "0%"),
    "Delay cost at goal": ("VAR __g = SELECTEDVALUE ( Goal[Share], 0 ) RETURN SUMX ( VALUES ( Route[Route] ), VAR __f = [Flights] VAR __c = [Delay cost] VAR __l = __f * ( 1 - [On-time rate] ) VAR __may = __f * ( 1 - __g ) RETURN IF ( __l > __may, ROUND ( __c * DIVIDE ( __may, __l ) / 1000, 0 ) * 1000, __c ) )", "#,0"),
    "Budget gap": ("[Delay cost] - [Delay budget]", "#,0"),
    "Cost, thousand": ("[Delay cost] / 1000", "#,0"), "Budget, thousand": ("[Delay budget] / 1000", "#,0"), "Gap, thousand": ("[Budget gap] / 1000", "+#,0;-#,0;0"),
}
PICKED = ("VAR __r = SELECTEDVALUE ( Route[Route] ) VAR __one = NOT ( ISBLANK ( __r ) ) VAR __name = IF ( __one, SELECTEDVALUE ( Route[Name] ), \"The network\" ) VAR __goal = [Punctuality goal] "
          "VAR __cost = [Delay cost] VAR __then = [Delay cost at goal] VAR __budget = [Delay budget] VAR __gap = __then - __budget VAR __late = [Flights] - SUM ( Operations[Flights on time] ) ")
MAD = lambda e: f'FORMAT ( {e}, "#,0", "en-US" ) & " MAD"'
_over = "VAR __t = FILTER ( ADDCOLUMNS ( ALL ( Route ), \"@gap\", [Delay cost] - [Delay budget] ), [@gap] > 0 ) VAR __names = CONCATENATEX ( __t, Route[Name], \" and \", Route[Line], ASC ) VAR __past = SUMX ( __t, [@gap] ) VAR __many = COUNTROWS ( __t ) "
HEAD = svg(900, 78, f"<g class='up'>{words(0, 30, T('__a'), 'head')}</g><g class='up' style='animation-delay:.12s'>{words(1, 57, T('__b'), 'lead', 'muted')}</g>", PICKED + _over
           + f'VAR __a = IF ( __goal > 0, "At " & FORMAT ( __goal, "0%" ) & " on time, " & IF ( __one, __name, "the network" ) & IF ( __then = __cost, " costs the same", " saves " & {MAD("__cost - __then")} ), IF ( __one, __name & ": " & {MAD("ABS ( __gap )")} & IF ( __gap > 0, " over", " under" ) & " its delay budget", "Delay cost " & {MAD("ABS ( __gap )")} & IF ( __gap > 0, " more", " less" ) & " than planned" ) ) '
           + 'VAR __b = IF ( __goal > 0, IF ( __then = __cost, "It already flies at that rate or better.", "Computed at each route\'s own cost of one late flight." ), '
           + f'IF ( __one, __late & " late flights at " & {MAD("DIVIDE ( __cost, __late )")} & " each on average, against a budget of " & {MAD("__budget")} & ".", __names & " alone went " & {MAD("__past")} & " over. The other five routes stayed " & {MAD("__past - __gap")} & " under." ) )')

# The counter ------------------------------------------------------------------------------
COUNTER_CARD = svg(_bw, _bh, defs(DIGITS, strip("R1", MILLION, "3805172") + strip("R2", MILLION, "7164093")) + column_css(MILLION, .14)
    + f"<g transform='translate(40 43) scale({BIG})' style='--r:.5s;color:{tone('__gap > 0', 'red', 'letter')}'>{row('__p', 7, 1, '__q')}</g>",
    PICKED + f"VAR __all = CALCULATE ( [Delay cost], ALL ( Route ) ) VAR __p = {digits('__then', 7)} VAR __q = IF ( __goal > 0, {digits('__cost', 7)}, IF ( __one, {digits('__all', 7)}, \"_|_|_|_|_|_|_\" ) ) ")
BUDGET_CARD = svg(_cw, _ch, defs(DIGITS, strip("R1", MILLION, "3805172") + strip("R2", MILLION, "7164093")) + column_css(MILLION, .08)
    + f"<g transform='translate(32 52) scale({SMALL})' style='--r:.5s;color:{role('letter')}'>{row('__p', 7, 1)}</g>"
    + f"<g transform='translate({SHARE_X} 52) scale({SMALL})' style='--r:1s;color:{tone('__gap > 0', 'red', 'letter')}'>{row('__s', 3, 1, roll="")}</g>"
    + words(32, 152, T(f'IF ( __gap = 0, "Exactly on budget", {MAD("ABS ( __gap )")} & IF ( __gap > 0, " over budget", " under budget" ) ) & IF ( __goal > 0, " at " & FORMAT ( __goal, "0%" ) & " on time", "" )'), "title", "letter")
    + f"<rect x='32' y='162' width='568' height='6' rx='1' style='fill:{role('flap')}'/><g class='wide'><rect x='32' y='162' width='{N('MIN ( 568, 380 * __then / __budget )')}' height='6' rx='1' style='fill:{tone('__gap > 0', 'red', 'letter')}'/></g><path d='M412 157v15' style='stroke:{role('letter')}' stroke-width='2'/>" + words(420, 154, "budget", "cap", "night-muted"),
    PICKED + f"VAR __share = ROUND ( 100 * DIVIDE ( __then, __budget ), 0 ) VAR __s = {digits('__share', 3)} VAR __p = {digits('__budget', 7)} ")

# The lines ------------------------------------------------------------------------------------
_quiet = "__one && Route[Route] <> __r"
_half = lambda id, hue, extra="": f"<g id='{id}'><rect width='8' height='32' rx='1.2' style='fill:{role(hue)}'/><path d='M1 0h6l1 1v14.4H0V1z' fill='#fff' opacity='.3'/><path d='M0 16H9' style='stroke:{role('pit')}' stroke-width='1.3'/>{extra}</g>"
_each = lambda id, first, last: S(f"CONCATENATEX ( GENERATESERIES ( {first}, {last}, 1 ), " + text(f"<use href='#{id}' x='{N(f'{FLAP} * [Value] - {FLAP}')}' class='q' style='--d:{N('0.2 + __i / 10 + [Value] / 90')}s'/>") + ', "" )')
_line = (f"<g transform='translate({X0 - LINES[0]} {N(f'{Y0 - LINES[1]} + {STEP} * __i')})'><g opacity='{LIT(_quiet, .25, 1)}'>{_each('a', 1, 'MIN ( __n, __lim )')}{_each('r', '__lim + 1', '__n')}{_each('h', '__n + 1', '__was')}"
         f"<path d='M{N(f'{FLAP / UNIT:.6f} * __g - 0.65')} -5V37' style='stroke:{role('letter')}' stroke-width='2.5'/><path d='M{N(f'{FLAP / UNIT:.6f} * __g - 0.65')} -2l-5 -5h10z' style='fill:{role('letter')}'/></g>"
         f"{words(LABEL_X - X0, 14, T(NUM('__c / 1000')), 'title', S(f'IF ( __c > __g, {chr(34)}{role('red')}{chr(34)}, {chr(34)}{role('letter')}{chr(34)} )'))}"
         f"{words(LABEL_X - X0, 30, T(f'{chr(34)}budget {chr(34)} & {NUM('__g / 1000')} & {chr(34)}, {chr(34)} & {NUM('ABS ( __c - __g ) / 1000')} & IF ( __c > __g, {chr(34)} over{chr(34)}, {chr(34)} under{chr(34)} )'), 'small', 'night-muted')}</g>")
LINES_CARD = svg(LINES[2], LINES[3], f"<defs>{_half('a', 'letter')}{_half('r', 'red').replace("opacity='.3'", "opacity='.14'")}<g id='h'><rect x='.6' y='.6' width='6.8' height='30.8' rx='1.2' style='fill:{role('pit')};stroke:{role('letter')}' stroke-dasharray='2 1.6' opacity='.8'/></g></defs>"
    + S(f"CONCATENATEX ( ALL ( Route ), VAR __i = Route[Line] VAR __c = [Delay cost at goal] VAR __g = [Delay budget] VAR __n = ROUND ( __c / {UNIT}, 0 ) VAR __was = ROUND ( [Delay cost] / {UNIT}, 0 ) VAR __lim = INT ( __g / {UNIT} ) RETURN {text(_line)}, \"\", Route[Line], ASC )"), PICKED)

LAMPS_CARD = lamps(22, 264, 11, 2, STEP, 6, "[Delay cost at goal] > [Delay budget]", "red", _quiet, PICKED)

# The plates ---------------------------------------------------------------------------------------
_rx, _ry, _rw, _rh = RUNNING
_day = (f"<g transform='translate({N('31.2 * MOD ( __v - 1, 10 )')} {N('29 * INT ( ( __v - 1 ) / 10 )')})'><g class='q' style='--d:{N('0.2 + 0.04 * __v')}s'><rect width='28' height='25' rx='2' style='fill:{S(f'IF ( [@sum] > 0, {chr(34)}{role('red')}{chr(34)}, {chr(34)}{role('flap')}{chr(34)} )')}'/><path d='M0 12.5H3M25 12.5H28' style='stroke:{role('pit')}' stroke-width='1.5'/>{words(14, 17, T('FORMAT ( __v, "0" )'), 'small', 'letter', True, 'middle')}</g></g>")
RUNNING_CARD = svg(_rw, _rh, f"<g transform='translate(22 48)'>{S(f'CONCATENATEX ( __sums, VAR __v = [Value] RETURN {text(_day)}, {chr(34)}{chr(34)} )')}</g>{words(22, 160, T('__say'), 'body', 'ink', True)}",
    "VAR __r = SELECTEDVALUE ( Route[Route] ) VAR __one = NOT ( ISBLANK ( __r ) ) VAR __name = IF ( __one, SELECTEDVALUE ( Route[Name] ), \"The network\" ) VAR __ops = FILTER ( ALL ( Operations ), NOT ( __one ) || Operations[Route] = __r ) "
    "VAR __sums = ADDCOLUMNS ( GENERATESERIES ( 1, 30, 1 ), \"@sum\", VAR __w = [Value] RETURN SUMX ( FILTER ( __ops, DAY ( Operations[Date] ) <= __w ), Operations[Delay cost MAD] - Operations[Delay budget MAD] ) ) "
    "VAR __red = COALESCE ( COUNTROWS ( FILTER ( __sums, [@sum] > 0 ) ), 0 ) VAR __last = MAXX ( FILTER ( __sums, [@sum] > 0 ), [Value] ) "
    'VAR __say = __name & IF ( __red = 0, ": never over", IF ( __red = 30, ": over every day", ": over on " & __red & IF ( __red = 1, " day", " days" ) & IF ( __last = 30, ", to the end", ", back under on the " & ( __last + 1 ) & IF ( __last = 20 || __last = 30, "st", IF ( __last = 21, "nd", IF ( __last = 22, "rd", IF ( __last = 1, "nd", "th" ) ) ) ) ) ) ) ')
_gx, _gy, _gw, _gh = GOAL
GOAL_CARD = svg(_gw, _gh, words(22, 86, T(f'IF ( __goal = 0, {MAD("__cost")}, {MAD("__then")} )'), "num") + words(22, 108, T('IF ( __goal = 0, "as flown, choose a goal above", "instead of " & ' + NUM("__cost") + ' & " as flown" )'), "small", "muted")
    + f"<path d='M22 124H448' style='stroke:{role('line')}'/>" + words(22, 146, T('IF ( __goal = 0, "85% is the line of the Month page.", IF ( __then = __cost, "No late flight to take out.", IF ( __shown = __late, "Less than one late flight to take out, computed.", "Late flights fall from " & __late & " to " & IF ( ABS ( __left - __shown ) > 0.001, "about ", "" ) & __shown & ", " & IF ( __one, "computed.", "computed route by route." ) ) ) )'), "small")
    + words(22, 165, "The cost of reaching the goal is not in the data.", "small", "muted"),
    PICKED + "VAR __left = SUMX ( VALUES ( Route[Route] ), MIN ( [Flights] * ( 1 - [On-time rate] ), [Flights] * ( 1 - __goal ) ) ) VAR __shown = ROUND ( __left + 0.000001, 0 ) ")  # a flight is whole: rounded here only, halves up, the cost is not computed from it

CARDS = {"Card hall cost": GROUND, "Card cost headline": HEAD, "Card counter": COUNTER_CARD, "Card budget": BUDGET_CARD, "Card lines": LINES_CARD, "Card cost lamps": LAMPS_CARD, "Card running": RUNNING_CARD, "Card goal": GOAL_CARD}
COLORS = {"Color gap": pick([("[Budget gap] > 0", "over")], "ink")}
TABLES = {"Goal": ([("Goal", "string"), ("Share", "double")], GOALS)}


def page(b, grid):
    p, n = start(b, "Cost", grid, "Card hall cost")
    put = lambda name, at, alt: picture(b, p, name, at, alt, 0)
    put("Card cost headline", (66, 72, 900, 78), "Cost of delay against its budget, as flown or at the chosen goal")
    put("Card counter", COUNTER, "Cost of delay in dirhams")
    put("Card budget", BUDGET, "Budget in dirhams and share of it used")
    put("Card lines", LINES, "Cost of each route, one flap for 10,000 dirhams, red past its budget")
    put("Card cost lamps", (1366, Y0 - 4, 22, 264), "Two lamps blink beside a route past its budget")
    put("Card running", RUNNING, "Days on which the running total was past the running budget")
    put("Card goal", GOAL, "Cost of delay if every route reached the chosen share of flights on time")
    routes = slicer(b, p, "route", (44, Y0 - 2, 96, 5 * STEP + 36), "Route", "Route", None, count=1, rows=6, size=10, radius=3, gap=7)
    slicer(b, p, "goal", (GOAL[0] + 188, GOAL[1] + 15, 264, 28), "Goal", "Goal", "As flown", count=4, size=9, radius=3)
    x, y, w, h = LIST
    col, m = lambda t, c: b.projection("Column", t, c), b.measure
    table = n.table("routes", (x + 14, y + 42, w - 28, h - 50), [(col("Route", "Name"), "Route", 110, {"left": True}), (m("On-time rate"), "On time", 80), (m("Cost, thousand"), "Cost", 80), (m("Budget, thousand"), "Budget", 80), (m("Gap, thousand"), "Gap", 80, {"color": "Color gap"})],
            (m("Gap, thousand"), "Descending"), "Share on time, cost, budget and gap of each route, as flown")
    o = p.visuals[-1]["visual"]["objects"]
    o["columnHeaders"][0]["properties"].update(backColor=n.fixed("flap"), fontColor=n.fixed("letter"), fontSize=b.lit("8D"))
    o["grid"][0]["properties"]["rowPadding"] = b.lit("0D")
    o["values"][0]["properties"]["fontSize"] = b.lit("8D")
    p.interactions.append((routes, table))
    return p
