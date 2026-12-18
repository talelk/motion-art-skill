"""Connections desk, page 1: should this flight wait? Panels are templates built from system.py."""
from frame import TOP, head, picture, slicer, start
from native import Native
from system import I, N, PAD, RADIUS, S, T, after, box, chip, dot_defs, dots, each, key, line, panel, plate, role, tone, when, words

MIN = '" min"'
BASE = ("VAR __h = [Selected hold] VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __missed = COALESCE ( [Missed at hold], 0 ) VAR __made = __all - __missed "
        "VAR __onboard = COALESCE ( SUM ( Departures[Onboard] ), 0 ) VAR __next = COALESCE ( SUM ( Departures[Downstream passengers] ), 0 ) VAR __buffer = MINX ( Departures, Departures[Buffer minutes] ) VAR __late = MAX ( 0, __h - __buffer ) ")

ANSWER = head("Wait or go", "Should this flight wait for its late connections?", "__h = __best", "__line1", "__line2",
    'VAR __h = [Selected hold] VAR __best = [Lowest-cost hold] VAR __save = [Cost without hold] - [Disruption cost] '
    'VAR __line1 = IF ( __h = __best, IF ( __h = 0, "Leave on time", "Wait " & __h & " minutes" ), "Better: " & IF ( __best = 0, "leave on time", "wait " & __best & " minutes" ) ) '
    'VAR __line2 = IF ( __h = __best, IF ( __h = 0, "Every wait costs more than leaving now", "Lowest cost, " & FORMAT ( __save, "#,0", "en-US" ) & " MAD less than leaving on time" ), FORMAT ( [Disruption cost] - [Lowest cost], "#,0", "en-US" ) & " MAD cheaper than " & IF ( __h = 0, "leaving on time", "a " & __h & " minute wait" ) )')

# Stage for the aircraft. The packaged visual is transparent and sits on top.
STAGE = panel(1000, 484, None, None, f"""<rect x='1' y='1' width='998' height='482' rx='{RADIUS['panel']}' fill='url(#grid)'/><rect x='1' y='1' width='998' height='482' rx='{RADIUS['panel']}' fill='url(#light)'/>
{box(PAD, 16, 520, 40, "night", "pill")}{words(980, 33, T('__seats & " people booked"'), "title", anchor="end")}{words(980, 50, T('__all & " still on their way at departure time"'), "small", "muted", anchor="end")}
{box(PAD, 436, 398, 32, "surface", "pill")}{key(36, 456, "teal", "Already seated")}{key(146, 456, "amber", "Late connection")}{key(268, 456, "red", "Misses it or leaves late")}
{words(980, 456, "One figure is one passenger", "small", "muted", anchor="end")}""",
    'VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __seats = COALESCE ( SUM ( Departures[Onboard] ), 0 )',
    defs=f"<pattern id='grid' width='24' height='24' patternUnits='userSpaceOnUse'><circle cx='12' cy='12' r='1' style='fill:{role('line')}'/></pattern><radialGradient id='light' cx='.5' cy='.5' r='.52'><stop offset='.35' style='stop-color:{role('surface')}'/><stop offset='1' style='stop-color:{role('surface')};stop-opacity:0'/></radialGradient>")

# Decision. The button slicer is the axis of the columns: nine tiles on a pitch of 39.
HIGH, FOOT, PITCH = 200, 340, 39
_x = f"{PAD + 5} + Hold[Minutes] / 5 * {PITCH}"
_px = lambda m: f"{FOOT - HIGH} * DIVIDE ( {m}, __max, 0 )"
_t, _w = _px("[Rebooking cost]"), _px("[Holding cost]")
_column = (when("Hold[Minutes] = __h", box(N(f"{_x} - 4"), HIGH - 30, 36, FOOT - HIGH + 38, "night-raised", "control"))
    + f"<g class='rise' style='{after('0.05 * Hold[Minutes] / 5')}'>" + box(N(_x), N(f"{FOOT} - {_w}"), 28, N(_w), tone("Hold[Minutes] = __h", "n-teal", "n-teal-dim"), "bar")
    + box(N(_x), N(f"{FOOT} - {_w} - {_t} - IF ( [Holding cost] > 0, 2, 0 )"), 28, N(_t), tone("Hold[Minutes] = __h", "n-red", "n-red-dim"), "bar") + "</g>"
    + when("Hold[Minutes] = __best", "<g class='pop' style='animation-delay:.6s'>" + box(N(f"{_x} - 4"), N(f"{FOOT} - 26 - {_w} - {_t}"), 36, 18, "n-amber", "pill") + f"<text x='{N(f'{_x} + 14')}' y='{N(f'{FOOT} - 13 - {_w} - {_t}')}' class='cap b' text-anchor='middle' style='fill:{role('shade')}'>Best</text></g>"))
_rows = lambda y, color, label, m: box(PAD, y - 9, 10, 10, color, "mark") + words(PAD + 18, y, label, "body", "night-muted") + words(316, y, I(m), "body", "night-ink", True, "end") + words(372, y, I(f"100 * DIVIDE ( {m}, __cost, 0 )") + "%", "body", "night-muted", anchor="end")
DECISION = panel(392, 484, T('IF ( __h = 0, "Cost of leaving on time", "Cost of a " & __h & " minute wait" )'), "wallet", f"""
<text x='{PAD - 2}' y='102' class='hero' style='fill:{role('night-ink')}'>{I("__cost")}<tspan dx='8' class='title' style='fill:{role('night-muted')}' letter-spacing='0'>MAD</tspan></text>
{words(PAD, 126, T("__vs"), "body", tone("__change > 0", "n-red", "n-teal"), True)}
{key(PAD, 152, "n-red", "New tickets", "night-muted")}{key(120, 152, "n-teal", "Waiting and delay", "night-muted")}
{line(PAD, N("__y0"), 372, N("__y0"), "night-line")}{line(PAD, FOOT, 372, FOOT, "night-line")}
{each("ALL ( Hold[Minutes] )", _column, "Hold[Minutes]")}
{line(PAD, N("__y0"), 372, N("__y0"), "night-ink", 1, "2 4")}{box(328, N("__y0 - 18"), 44, 16, "night", "mark")}{words(368, N("__y0 - 6"), "On time", "cap", "night-ink", anchor="end")}
{words(196, 396, "Minutes of wait", "cap", "night-muted", anchor="middle")}
{_rows(424, "n-red", "New tickets", "__tickets")}{_rows(446, "n-teal", "Waiting and delay", "__wait")}{words(PAD, 469, T("__advice"), "small", "night-muted")}""",
    f'VAR __h = [Selected hold] VAR __cost = COALESCE ( [Disruption cost], 0 ) VAR __tickets = COALESCE ( [Rebooking cost], 0 ) VAR __wait = COALESCE ( [Holding cost], 0 ) VAR __zero = COALESCE ( [Cost without hold], 0 ) VAR __best = [Lowest-cost hold] '
    f'VAR __change = __cost - __zero VAR __max = MAXX ( ALL ( Hold[Minutes] ), [Disruption cost] ) VAR __y0 = {FOOT} - {FOOT - HIGH} * DIVIDE ( __zero, __max, 0 ) '
    'VAR __vs = IF ( __h = 0, "The reference for every wait", FORMAT ( ABS ( __change ), "#,0", "en-US" ) & " MAD " & IF ( __change > 0, "more", "less" ) & " than leaving on time" ) '
    'VAR __cheaper = COUNTROWS ( FILTER ( ALL ( Hold[Minutes] ), [Disruption cost] < __zero ) ) '
    'VAR __advice = IF ( __cheaper = 0, "No wait beats leaving on time.", __cheaper & " of the 8 possible waits cost less than leaving on time." )', night=True)

PERSON = "<g id='p'><circle cx='5.5' cy='4' r='3.6'/><path d='M0 20.5 V13.5 A5.5 5 0 0 1 11 13.5 V20.5 A1 1 0 0 1 10 21.5 H1 A1 1 0 0 1 0 20.5 Z'/></g>"
BOARD = panel(304, 232, "Late passengers who board", "ticket", f"""
<text x='{PAD - 2}' y='102' class='hero'>{I("__made")}<tspan dx='8' class='title' letter-spacing='0' style='fill:{role('muted')}'>of {I("__all")}</tspan></text>
{chip(284, 78, '__share & "%"', tone("__missed = 0", "teal-tint", "amber-tint"), tone("__missed = 0", "teal-strong", "amber-strong"))}
{each("GENERATESERIES ( 1, __all, 1 )", f"<g class='pop' style='{after('0.02 * [Value]')}'><use href='#p' transform='translate({N('20 + MOD ( [Value] - 1, __cols ) * 264 / __cols')} {N('118 + INT ( ( [Value] - 1 ) / __cols ) * 25 * __size')}) scale({N('__size')})' style='fill:{tone('[Value] <= __made', 'amber', 'red')}'/></g>")}
{line(PAD, 196, 284, 196)}{words(PAD, 217, T("__note"), "body", "muted")}{words(284, 217, when("__missed > 0", I("__tickets") + " MAD"), "body", bold=True, anchor="end")}""",
    BASE + 'VAR __cols = IF ( __all <= 8, 8, IF ( __all <= 26, 13, 13 ) ) VAR __size = IF ( __all <= 8, 2.2, IF ( __all <= 26, 1.35, 1 ) ) VAR __share = ROUND ( 100 * DIVIDE ( __made, __all, 0 ), 0 ) VAR __tickets = COALESCE ( [Rebooking cost], 0 ) '
    'VAR __note = IF ( __missed = 0, "Nobody needs a new ticket", __missed & IF ( __missed = 1, " needs a new ticket", " need a new ticket" ) )', defs=PERSON, accent="amber")

_group = lambda y, name, n, minutes, hot, soft, test: words(PAD, N(y), name, "small", bold=True) + words(324, N(y), T(f'{n} & " people, " & IF ( {minutes} > 0, {minutes} & " min late", "on time" )'), "small", "muted", anchor="end") + "<g class='fade' style='animation-delay:.2s'>" + when(test, dots(n, PAD, f"{y} + 8", hot, 304, "__p"), dots(n, PAD, f"{y} + 8", soft, 304, "__p")) + "</g>"
WAITING = panel(344, 232, "People who leave late instead", "clock", f"""
<text x='{PAD}' y='84' class='num'>{I("__delayed")}<tspan dx='8' class='body' letter-spacing='0' style='fill:{role('muted')}'>{T("__per")}</tspan></text>
{_group("108", "This flight", "__onboard", "__h", "teal", "subtle", "__h > 0")}
{when("__next > 0", _group("__y2", "Next flight", "__next", "__late", "red", "subtle", "__late > 0"), words(PAD, N("__y2"), "Next flight", "small", bold=True) + words(324, N("__y2"), "none affected tonight", "small", "muted", anchor="end"))}""",
    BASE + 'VAR __delayed = COALESCE ( [Passengers delayed], 0 ) VAR __per = IF ( __h = 0, "nobody waits", IF ( __made = 0, "wait, nobody boards", "wait, " & FORMAT ( DIVIDE ( __delayed, __made ), "0", "en-US" ) & " for each one who boards" ) ) '
    'VAR __p = IF ( __next = 0, 9.2, 6 ) VAR __y2 = 108 + 8 + ( INT ( ( __onboard - 1 ) / INT ( 304 / __p ) ) + 1 ) * __p + 22', defs=dot_defs("teal", "red", "subtle"))

P_INBOUND = plate(372, 232, "Late flights coming in", "plane-landing", accent="amber", note=T('IF ( __h = 0, "no wait", "wait " & __h & " min" )'), variables="VAR __h = [Selected hold]")
P_TONIGHT = plate(340, 232, "Best wait tonight", "moon-star", note="All departures")

CARDS = {"Card answer": ANSWER, "Card stage": STAGE, "Card decision": DECISION, "Card boarding": BOARD, "Card left waiting": WAITING, "Card inbound plate": P_INBOUND, "Card tonight plate": P_TONIGHT}


def wait_page(b, grid, guid):
    p = start(b, "Wait", grid, "Card answer", "Recommended wait for the selected departure")
    n, col, m = Native(b, p), lambda t, c: b.projection("Column", t, c), b.measure
    picture(b, p, "Card stage", (16, TOP, 1000, 484), "Stage with the legend for the aircraft model")
    deck = {r: {"projections": [b.projection("Column", "Connections", c, True)]} for r, c in (("Inbound", "Inbound"), ("Departure", "Departure"))}
    deck.update({r: {"projections": [m(x)]} for r, x in {**b.DECK_ROLES, "Dark": "Deck dark"}.items()})
    p.add("aircraft", (24, TOP + 40, 984, 408), {"visualType": guid, "query": {"queryState": deck}, "objects": {"look": [{"properties": {"style": b.lit("'model'")}}]}, "visualContainerObjects": n.bare("Aircraft with its passengers")})
    picture(b, p, "Card decision", (1032, TOP, 392, 484), "Cost of every wait from 0 to 40 minutes")
    picture(b, p, "Card boarding", (16, 652, 304, 232), "Late connecting passengers who board at the selected wait")
    picture(b, p, "Card left waiting", (336, 652, 344, 232), "Passengers delayed by the selected wait")
    picture(b, p, "Card inbound plate", (696, 652, 372, 232), "Title of the inbound flights table")
    n.table("inbound", (708, 700, 348, 176), [(col("Connections", "Inbound"), "Inbound", 84, {"left": True}), (m("Connecting passengers"), "People", 56), (m("Deck minutes short"), "Min short", 70), (m("Bar short"), " ", 60, {"bar": "amber", "left": True}), (m("Connection outcome"), "Outcome", 78, {"color": "Color outcome"})],
            (m("Deck minutes short"), "Ascending"), "Passengers and minutes short for each inbound flight")
    picture(b, p, "Card tonight plate", (1084, 652, 340, 232), "Title of the table with the best wait of each departure")
    tonight = n.table("tonight", (1096, 700, 316, 176), [(col("Departures", "Departure"), "Departure", 82, {"left": True}), (m("Lowest-cost hold"), "Wait, min", 72), (m("Hold saving"), "Saves, MAD", 86), (m("Bar saving"), " ", 70, {"bar": "teal", "left": True})],
                      (m("Hold saving"), "Descending"), "Lowest-cost wait and saving for each departure")
    p.interactions.append((slicer(b, p, "departures", (40, TOP + 20, 512, 32), "Departures", "Departure", "JFK 17:45", count=4, size=10), tonight))  # the table keeps every departure
    slicer(b, p, "wait", (1032 + PAD + 1, TOP + 348, 9 * PITCH - 1, 32), "Hold", "Minutes", 25, count=9, size=10, radius=RADIUS["control"], gap=3)
    return p
