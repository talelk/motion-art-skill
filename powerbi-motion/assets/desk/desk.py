"""Connections desk, page 1: should this flight wait? Panels are templates built from system.py."""
from frame import picture, slicer, start, track, head
from system import BLEED, I, N, PAD, RADIUS, S, T, box, chip, dot_defs, dots, each, icon, key, line, panel, role, style, text, tone, when, words

MIN = '" min"'
BASE = ("VAR __h = [Selected hold] VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __missed = COALESCE ( [Missed at hold], 0 ) VAR __made = __all - __missed "
        "VAR __onboard = COALESCE ( SUM ( Departures[Onboard] ), 0 ) VAR __next = COALESCE ( SUM ( Departures[Downstream passengers] ), 0 ) VAR __buffer = MINX ( Departures, Departures[Buffer minutes] ) VAR __late = MAX ( 0, __h - __buffer ) ")

ANSWER = head("Wait or go", "Should this flight wait for its late connections?", "__h = __best", "__line1", "__line2",
    'VAR __h = [Selected hold] VAR __best = [Lowest-cost hold] VAR __save = [Cost without hold] - [Disruption cost] '
    'VAR __line1 = IF ( __h = __best, IF ( __h = 0, "Leave on time", "Wait " & __h & " minutes" ), "Better: " & IF ( __best = 0, "leave on time", "wait " & __best & " minutes" ) ) '
    'VAR __line2 = IF ( __h = __best, IF ( __h = 0, "Every wait costs more than leaving now", "Lowest cost, " & FORMAT ( __save, "#,0", "en-US" ) & " MAD less than leaving on time" ), FORMAT ( [Disruption cost] - [Lowest cost], "#,0", "en-US" ) & " MAD cheaper than " & IF ( __h = 0, "leaving on time", "a " & __h & " minute wait" ) )')

# Stage for the aircraft. The packaged visual is transparent and sits on top.
STAGE = panel(920, 552, None, None, f"""<rect x='1' y='1' width='918' height='550' rx='{RADIUS['panel']}' fill='url(#grid)'/><rect x='1' y='1' width='918' height='550' rx='{RADIUS['panel']}' fill='url(#light)'/>
{track(PAD, 16, 520, 40)}{words(900, 33, T('__seats & " people booked"'), "title", anchor="end")}{words(900, 50, T('__all & " still on their way at departure time"'), "small", "muted", anchor="end")}
{box(PAD, 504, 398, 32, "surface", "pill")}{key(36, 524, "teal", "Already seated")}{key(146, 524, "amber", "Late connection")}{key(268, 524, "red", "Misses it or leaves late")}
{words(900, 524, "One figure is one passenger", "small", "muted", anchor="end")}""",
    'VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __seats = COALESCE ( SUM ( Departures[Onboard] ), 0 )',
    defs=f"<pattern id='grid' width='24' height='24' patternUnits='userSpaceOnUse'><circle cx='12' cy='12' r='1' style='fill:{role('line')}'/></pattern><radialGradient id='light' cx='.5' cy='.5' r='.52'><stop offset='.35' style='stop-color:{role('surface')}'/><stop offset='1' style='stop-color:{role('surface')};stop-opacity:0'/></radialGradient>")

# Decision. The button slicer is the axis of the columns: nine tiles on a pitch of 39.
TOP, FOOT, PITCH = 218, 384, 39
_x = f"{PAD + 5} + Hold[Minutes] / 5 * {PITCH}"
_px = lambda m: f"{FOOT - TOP} * DIVIDE ( {m}, __max, 0 )"
_t, _w = _px("[Rebooking cost]"), _px("[Holding cost]")
_column = (when("Hold[Minutes] = __h", box(N(f"{_x} - 4"), TOP - 30, 36, FOOT - TOP + 38, "night-raised", "control"))
    + box(N(_x), N(f"{FOOT} - {_w}"), 28, N(_w), tone("Hold[Minutes] = __h", "n-teal", "n-teal-dim"), "bar")
    + box(N(_x), N(f"{FOOT} - {_w} - {_t} - IF ( [Holding cost] > 0, 2, 0 )"), 28, N(_t), tone("Hold[Minutes] = __h", "n-red", "n-red-dim"), "bar")
    + when("Hold[Minutes] = __best", box(N(f"{_x} - 4"), N(f"{FOOT} - 26 - {_w} - {_t}"), 36, 18, "n-amber", "pill") + f"<text x='{N(f'{_x} + 14')}' y='{N(f'{FOOT} - 13 - {_w} - {_t}')}' class='cap b' text-anchor='middle' style='fill:{role('shade')}'>Best</text>"))
_rows = lambda y, color, label, m: box(PAD, y - 9, 10, 10, color, "mark") + words(PAD + 18, y, label, "body", "night-muted") + words(316, y, I(m), "body", "night-ink", True, "end") + words(372, y, I(f"100 * DIVIDE ( {m}, __cost, 0 )") + "%", "body", "night-muted", anchor="end")
DECISION = panel(392, 552, T('IF ( __h = 0, "Cost of leaving on time", "Cost of a " & __h & " minute wait" )'), "wallet", f"""
<text x='{PAD - 2}' y='106' class='hero' style='fill:{role('night-ink')}'>{I("__cost")}<tspan dx='8' class='title' style='fill:{role('night-muted')}' letter-spacing='0'>MAD</tspan></text>
{words(PAD, 132, T("__vs"), "body", tone("__change > 0", "n-red", "n-teal"), True)}
{key(PAD, 166, "n-red", "New tickets", "night-muted")}{key(120, 166, "n-teal", "Waiting and delay", "night-muted")}
{line(PAD, N("__y0"), 372, N("__y0"), "night-line")}{line(PAD, FOOT, 372, FOOT, "night-line")}
{each("ALL ( Hold[Minutes] )", _column, "Hold[Minutes]")}
{line(PAD, N("__y0"), 372, N("__y0"), "night-ink", 1, "2 4")}{box(328, N("__y0 - 18"), 44, 16, "night", "mark")}{words(368, N("__y0 - 6"), "On time", "cap", "night-ink", anchor="end")}
{words(196, 440, "Minutes of wait", "cap", "night-muted", anchor="middle")}{line(PAD, 456, 372, 456, "night-line")}
{_rows(482, "n-red", "New tickets", "__tickets")}{_rows(508, "n-teal", "Waiting and delay", "__wait")}{words(PAD, 535, T("__advice"), "small", "night-muted")}""",
    f'VAR __h = [Selected hold] VAR __cost = COALESCE ( [Disruption cost], 0 ) VAR __tickets = COALESCE ( [Rebooking cost], 0 ) VAR __wait = COALESCE ( [Holding cost], 0 ) VAR __zero = COALESCE ( [Cost without hold], 0 ) VAR __best = [Lowest-cost hold] '
    f'VAR __change = __cost - __zero VAR __max = MAXX ( ALL ( Hold[Minutes] ), [Disruption cost] ) VAR __y0 = {FOOT} - {FOOT - TOP} * DIVIDE ( __zero, __max, 0 ) '
    'VAR __vs = IF ( __h = 0, "The reference for every wait", FORMAT ( ABS ( __change ), "#,0", "en-US" ) & " MAD " & IF ( __change > 0, "more", "less" ) & " than leaving on time" ) '
    'VAR __cheaper = COUNTROWS ( FILTER ( ALL ( Hold[Minutes] ), [Disruption cost] < __zero ) ) '
    'VAR __advice = IF ( __cheaper = 0, "No wait beats leaving on time.", __cheaper & " of the 8 possible waits cost less than leaving on time." )', night=True)

PERSON = "<g id='p'><circle cx='5.5' cy='4' r='3.6'/><path d='M0 20.5 V13.5 A5.5 5 0 0 1 11 13.5 V20.5 A1 1 0 0 1 10 21.5 H1 A1 1 0 0 1 0 20.5 Z'/></g>"
BOARD = panel(304, 236, "Late passengers who board", "ticket", f"""
<text x='{PAD - 2}' y='102' class='hero'>{I("__made")}<tspan dx='8' class='title' letter-spacing='0' style='fill:{role('muted')}'>of {I("__all")}</tspan></text>
{chip(284, 78, '__share & "%"', tone("__missed = 0", "teal-tint", "amber-tint"), tone("__missed = 0", "teal-strong", "amber-strong"))}
{each("GENERATESERIES ( 1, __all, 1 )", f"<use href='#p' transform='translate({N('20 + MOD ( [Value] - 1, __cols ) * 264 / __cols')} {N('118 + INT ( ( [Value] - 1 ) / __cols ) * 25 * __size')}) scale({N('__size')})' style='fill:{tone('[Value] <= __made', 'amber', 'red')}'/>")}
{line(PAD, 198, 284, 198)}{words(PAD, 220, T("__note"), "body", "muted")}{words(284, 220, when("__missed > 0", I("__tickets") + " MAD"), "body", bold=True, anchor="end")}""",
    BASE + 'VAR __cols = IF ( __all <= 8, 8, IF ( __all <= 26, 13, 13 ) ) VAR __size = IF ( __all <= 8, 2.2, IF ( __all <= 26, 1.35, 1 ) ) VAR __share = ROUND ( 100 * DIVIDE ( __made, __all, 0 ), 0 ) VAR __tickets = COALESCE ( [Rebooking cost], 0 ) '
    'VAR __note = IF ( __missed = 0, "Nobody needs a new ticket", __missed & IF ( __missed = 1, " needs a new ticket", " need a new ticket" ) )', defs=PERSON, accent="amber")

_group = lambda y, name, n, minutes, hot, soft, test: words(PAD, N(y), name, "small", bold=True) + words(324, N(y), T(f'{n} & " people, " & IF ( {minutes} > 0, {minutes} & " min late", "on time" )'), "small", "muted", anchor="end") + when(test, dots(n, PAD, f"{y} + 8", hot, 304, "__p"), dots(n, PAD, f"{y} + 8", soft, 304, "__p"))
WAITING = panel(344, 236, "People who leave late instead", "clock", f"""
<text x='{PAD}' y='84' class='num'>{I("__delayed")}<tspan dx='8' class='body' letter-spacing='0' style='fill:{role('muted')}'>{T("__per")}</tspan></text>
{_group("108", "This flight", "__onboard", "__h", "teal", "subtle", "__h > 0")}
{when("__next > 0", _group("__y2", "Next flight", "__next", "__late", "red", "subtle", "__late > 0"), words(PAD, N("__y2"), "Next flight", "small", bold=True) + words(324, N("__y2"), "none affected tonight", "small", "muted", anchor="end"))}""",
    BASE + 'VAR __delayed = COALESCE ( [Passengers delayed], 0 ) VAR __per = IF ( __h = 0, "nobody waits", IF ( __made = 0, "wait, nobody boards", "wait, " & FORMAT ( DIVIDE ( __delayed, __made ), "0", "en-US" ) & " for each one who boards" ) ) '
    'VAR __p = IF ( __next = 0, 9.2, 6 ) VAR __y2 = 108 + 8 + ( INT ( ( __onboard - 1 ) / INT ( 304 / __p ) ) + 1 ) * __p + 22', defs=dot_defs("teal", "red", "subtle"))

_ax = "64 + 6.2 * "
_ry = "( 74 + __step * ( Connections[Order] - 0.5 ) )"
_hit = "Connections[Minutes short] <= __h"
INBOUND = panel(336, 236, "Minutes short, by inbound", "plane-landing", f"""
{box(64, 66, N("6.2 * __h"), 140, "amber-tint", "bar")}{each("GENERATESERIES ( 0, 40, 10 )", line(N(_ax + "[Value]"), 66, N(_ax + "[Value]"), 206, "line") + words(N(_ax + "[Value]"), 224, I("[Value]"), "cap", "muted", anchor="middle"))}
{each("Connections", words(PAD, N(_ry + " + 4.5"), T('SUBSTITUTE ( Connections[Inbound], "From ", "" )'), "body", bold=True) + box(64, N(_ry + " - 2"), N("6.2 * Connections[Minutes short]"), 4, tone(_hit, "amber", "red"), "mark")
      + f"<circle cx='{N(_ax + 'Connections[Minutes short]')}' cy='{N(_ry)}' r='11' style='fill:{tone(_hit, 'amber', 'red')};stroke:{role('surface')}' stroke-width='2'/><text x='{N(_ax + 'Connections[Minutes short]')}' y='{N(_ry + ' + 4')}' class='small b' text-anchor='middle' style='fill:{tone(_hit, 'shade', 'surface')}'>{I('Connections[Connecting passengers]')}</text>", "Connections[Minutes short]")}
{line(N(_ax + "__h"), 66, N(_ax + "__h"), 206, "ink", 2)}<circle cx='{N(_ax + "__h")}' cy='66' r='4' style='fill:{role("ink")}'/>""",
    "VAR __h = [Selected hold] VAR __step = MIN ( 40, 128 / COUNTROWS ( Connections ) )", note=T('IF ( __h = 0, "no wait", "wait " & __h & " min" )'), accent="amber")

_ty = "( 21 + 42 * Departures[Order] )"
TONIGHT = panel(296, 236, "Best wait tonight", "moon-star", each("ALL ( Departures )",
    when("Departures[Departure] = __one", box(8, N(f"{_ty} - 5"), 280, 41, "sunken", "tile"))
    + words(PAD, N(f"{_ty} + 13"), T("Departures[Departure]"), "body", bold=True) + words(PAD, N(f"{_ty} + 29"), T('IF ( [Lowest-cost hold] = 0, "Leave on time", "Wait " & [Lowest-cost hold] & " minutes" )'), "small", "muted")
    + box(128, N(f"{_ty} + 13"), 72, 6, "line", "mark") + box(128, N(f"{_ty} + 13"), N("1.8 * [Lowest-cost hold]"), 6, "amber", "mark")
    + words(276, N(f"{_ty} + 20.5"), I("[Cost without hold] - [Lowest cost]"), "body", tone("[Cost without hold] > [Lowest cost]", "ink", "muted"), True, "end"), "Departures[Order]"),
    'VAR __one = SELECTEDVALUE ( Departures[Departure], "" )', note="MAD saved")

CARDS = {"Card answer": ANSWER, "Card stage": STAGE, "Card decision": DECISION, "Card boarding": BOARD, "Card left waiting": WAITING, "Card inbound": INBOUND, "Card tonight": TONIGHT}


def wait_page(b, grid, guid):
    p = start(b, "Wait", grid, "Card answer", "Recommended wait for the selected departure")
    picture(b, p, "Card stage", (96, 80, 920, 552), "Stage with the legend for the aircraft model")
    deck = {r: {"projections": [b.projection("Column", "Connections", c, True)]} for r, c in (("Inbound", "Inbound"), ("Departure", "Departure"))}
    deck.update({r: {"projections": [b.measure(m)]} for r, m in {**b.DECK_ROLES, "Dark": "Deck dark"}.items()})
    off = [{"properties": {"show": b.lit("false")}}]
    p.add("aircraft", (104, 136, 904, 452), {"visualType": guid, "query": {"queryState": deck}, "objects": {"look": [{"properties": {"style": b.lit("'model'")}}]},
                                             "visualContainerObjects": {"background": off, "title": off, "border": off}})
    picture(b, p, "Card decision", (1032, 80, 392, 552), "Cost of every wait from 0 to 40 minutes")
    picture(b, p, "Card boarding", (96, 648, 304, 236), "Late connecting passengers who board at the selected wait")
    picture(b, p, "Card left waiting", (416, 648, 344, 236), "Passengers delayed by the selected wait")
    picture(b, p, "Card inbound", (776, 648, 336, 236), "Minutes short for each inbound flight")
    picture(b, p, "Card tonight", (1128, 648, 296, 236), "Lowest-cost wait and saving for each departure")
    slicer(b, p, "departures", (120, 100, 512, 32), "Departures", "Departure", "JFK 17:45", count=4, size=10)
    slicer(b, p, "wait", (1032 + PAD + 1, 80 + 392, 9 * PITCH - 1, 32), "Hold", "Minutes", 25, count=9, size=10, radius=RADIUS["control"], night=True, gap=3)
    return p
