"""Page 3. One aircraft followed from city to city. Across: the clock. Up: the distance from its base. The ribbon is the time lost, and each stop cuts it."""
from jet import DEFS, profile
from layout import GROUND, PX, X0, clock
from poster import H, M, W, card, cloud, foot, header, house, num, palm, pill, sea
from system import I, N, S, T, after, each, role, svg, tone, when, words

FIELD, COST, FLEET = (0, 72, W, 576), (40, 664, 508, 220), (564, 664, 836, 220)
hours = range(6, 24, 2)
_stars = "".join(f"<circle cx='{x}' cy='{y}' r='{r}'/>" for x, y, r in ((1120, 150, 1.2), (1168, 96, 1.6), (1216, 210, 1.2), (1262, 130, 1.1), (1330, 250, 1.6), (1392, 170, 1.2), (1410, 92, 1.5), (1300, 330, 1.2), (1200, 300, 1.4), (1380, 380, 1.3), (1090, 230, 1), (1150, 400, 1)))
_stop = lambda minute, color: f"<stop offset='{(clock(minute)) / W:.3f}' style='stop-color:{role(color)}'/>"
GROUND_CARD = svg(W, H, f"""<defs>{cloud()}<linearGradient id='day'>{_stop(290, 'dawn-1')}{_stop(500, 'morning')}{_stop(740, 'noon')}{_stop(930, 'morning')}{_stop(1110, 'dusk')}{_stop(1290, 'dark-sky')}</linearGradient><radialGradient id='dawn'><stop offset='0' style='stop-color:{role('dawn-2')}'/><stop offset='.35' style='stop-color:{role('dawn-2')};stop-opacity:.75'/><stop offset='1' style='stop-color:{role('dawn-2')};stop-opacity:0'/></radialGradient><radialGradient id='late'><stop offset='0' style='stop-color:{role('late')}'/><stop offset='.35' style='stop-color:{role('late')};stop-opacity:.8'/><stop offset='1' style='stop-color:{role('late')};stop-opacity:0'/></radialGradient></defs><rect width='{W}' height='{H}' fill='url(#day)'/><ellipse cx='{clock(410)}' cy='600' rx='330' ry='420' fill='url(#dawn)'/><ellipse cx='{clock(1040)}' cy='600' rx='370' ry='440' fill='url(#late)'/>
<path d='M0 210Q360 180 720 210T1440 210V{H}H0Z' style='fill:{role('white')}' opacity='.06'/><path d='M0 330Q360 360 720 330T1440 330V{H}H0Z' style='fill:{role('white')}' opacity='.07'/><path d='M0 440Q360 412 720 440T1440 440V{H}H0Z' style='fill:{role('white')}' opacity='.08'/>
<g class='breathe'><circle cx='{clock(720)}' cy='250' r='118' style='fill:{role('yellow')}' opacity='.16'/><circle cx='{clock(720)}' cy='250' r='92' style='fill:{role('yellow')}' opacity='.2'/></g><circle cx='{clock(720)}' cy='250' r='66' style='fill:{role('yellow')}'/>
<g style='fill:{role('white')}' opacity='.8'>{_stars}</g><circle cx='1352' cy='128' r='30' style='fill:#F4EBCF'/><circle cx='1364' cy='120' r='25' style='fill:{role('dark-sky')}'/>
<g opacity='.9'>{"".join(f"<g class='sway' style='--go:{g}px'><use href='#cl' transform='translate({x} {y}) scale({s})'/></g>" for x, y, s, g in ((690, 470, .9, 24), (200, 300, .7, -18), (940, 300, .8, 20)))}</g>
{sea(596, H, ((420, 640, 90), (620, 622, 130), (800, 648, 70), (980, 626, 110), (1180, 640, 120)))}<path d='M0 566Q120 546 260 562T560 588T760 600V604H0Z' style='fill:{role('sand-2')}'/><path d='M0 572Q120 554 260 568T560 592T720 604L0 620Z' style='fill:{role('sand')}'/><path d='M880 604Q1080 572 1240 578T1440 560V620H880Z' style='fill:{role('hill-2')}'/><path d='M960 606Q1140 586 1440 578V622H960Z' style='fill:{role('hill')}'/>
{house(-6, 568, 30, 18)}{house(27, 564, 28, 20, 'dome')}{house(8, 584, 30, 18)}{palm(1424, 580, .7)}
{"".join(f"<path d='M{clock(h * 60):.0f} 612V620' style='stroke:{role('white')}' stroke-width='1.5' opacity='.8'/>" + words(round(clock(h * 60)), 636, f"{h}:00", "small", "white", True, "middle") for h in hours)}{header()}{foot('Sample day, invented. A stop needs 45 minutes at least: minutes planned above that win time back. Late: over 15 minutes.')}""")

# The path -------------------------------------------------------------------------------------------------------------------
_x = lambda minute: f"( {X0} + {PX} * ( {minute} - 300 ) )"
_lost = "MAX ( 0, __d - Steps[Won] )"
_next = "MAX ( 0, __d - Steps[Next won] )"
_mine = "FILTER ( ALL ( Steps ), Steps[Aircraft] = __line )"


def curve(start, end, y1, y2, move=True):
    """Climb or descent, level at both ends."""
    half = f"( {start} + {end} ) / 2"
    return f"{'M' + N(start) + ' ' + N(y1) if move else ''}C{N(half)} {N(y1)} {N(half)} {N(y2)} {N(end)} {N(y2)}"


_p1, _p2, _a1, _a2 = _x("Steps[Leaves]"), _x("Steps[Lands]"), _x(f"( Steps[Leaves] + {_lost} )"), _x(f"( Steps[Lands] + {_lost} )")
_n1 = _x(f"( Steps[Next leaves] + {_next} )")
_wait = "0.15 + 0.22 * Steps[Number]"
_ribbon = (f"<g class='fade' style='{after(_wait + ' + 0.25')}'><path d='{curve(_p1, _p2, 'Steps[Y from]', 'Steps[Y to]')}H{N(_a2)}{curve(_a2, _a1, 'Steps[Y to]', 'Steps[Y from]', False)}Z' style='fill:{tone(f'{_lost} > 15', 'coral', 'ribbon')}' opacity='.82'/></g>")
_lines = (f"<path d='{curve(_p1, _p2, 'Steps[Y from]', 'Steps[Y to]')}' style='fill:none;stroke:{role('white')}' stroke-width='1.8' stroke-dasharray='2 6' stroke-linecap='round'/>"
          f"<path class='draw' pathLength='100' stroke-dasharray='100' d='{curve(_a1, _a2, 'Steps[Y from]', 'Steps[Y to]')}' style='fill:none;stroke:{role('white')};{after(_wait)}' stroke-width='4' stroke-linecap='round'/>")
_call = (f"<g class='pop' style='{after(_wait + ' + 0.2')}'><rect x='{N(f'{_a2} - 5')}' y='{N('Steps[Y to] - 5')}' width='{N(f'{_n1} - {_a2} + 10')}' height='10' rx='5' style='fill:{role('white')};stroke:{role('navy')}' stroke-width='2'/></g>"
         + f"<g class='up' style='{after(_wait + ' + 0.35')}' stroke-width='3.5' stroke-linejoin='round'>"
         + f"<text x='{N(f'( {_a2} + {_n1} ) / 2')}' y='{N('IF ( Steps[Away] = 1, Steps[Y to] - 32, Steps[Y to] + 24 )')}' class='lead b m' style='paint-order:stroke;stroke:{role('navy')};fill:{role('white')}'>{T('Steps[Call]')}</text>"
         + f"<text x='{N(f'( {_a2} + {_n1} ) / 2')}' y='{N('IF ( Steps[Away] = 1, Steps[Y to] - 15, Steps[Y to] + 24 )')}' class='small b m' style='paint-order:stroke;stroke:{role('navy')};fill:{role('yellow')}'>"
         + S('IF ( Steps[Away] = 0, "", IF ( ' + f'{_lost} > {_next}' + ', FORMAT ( ' + f'{_lost} - {_next}' + ', "0" ) & " min won back", FORMAT ( Steps[Next leaves] - Steps[Lands], "0" ) & " min stop" ) )') + "</text></g>")
_start = each("FILTER ( ALL ( Steps ), Steps[Aircraft] = __line && Steps[Number] = 1 )", f"<circle cx='{N(_a1)}' cy='{GROUND}' r='7' style='fill:{role('white')};stroke:{role('navy')}' stroke-width='2.5'/><text x='{N(_a1)}' y='{GROUND + 24}' class='lead b m' stroke-width='3.5' stroke-linejoin='round' style='paint-order:stroke;stroke:{role('navy')};fill:{role('white')}'>{T('__home')}</text>"
              + when("__d > 0", pill(f"( {_p1} - 34 )", GROUND - 46, '__d & " min lost"', dot="coral")))
_jet = each("FILTER ( ALL ( Steps ), Steps[Aircraft] = __line && Steps[Number] = __where )", f"<g transform='translate({N(f'MIN ( 1306, ( {_a1} + {_a2} ) / 2 )')} {N('( Steps[Y from] + Steps[Y to] ) / 2')})'><g class='from' style='--x:-160px;--y:{N('IF ( Steps[Away] = 1, 60, -60 )')}px;animation-delay:.9s'><g transform='rotate({N('IF ( Steps[Away] = 1, -11, 8 )')}) scale(-.66 .66) translate(-190 0)'>{profile(False)}</g></g></g>")
FLIGHT = svg(W, FIELD[3], f"""<defs>{DEFS}</defs><g class='up'>{words(M, 34, T('__answer'), 'head', 'white')}</g><g class='up' style='animation-delay:.12s'>{words(M, 60, T('__second'), 'lead', 'white')}</g>
<g transform='translate(1040 16)'><path d='M0 0H26' style='stroke:{role('white')}' stroke-width='1.8' stroke-dasharray='2 5' stroke-linecap='round'/>{words(34, 4, 'plan', 'small', 'white')}<path d='M76 0H102' style='stroke:{role('white')}' stroke-width='4' stroke-linecap='round'/>{words(110, 4, 'the day', 'small', 'white')}<path d='M0 20H26' style='stroke:{role('ribbon')}' stroke-width='9'/>{words(34, 24, 'up to 15 min', 'small', 'white')}<path d='M116 20H142' style='stroke:{role('coral')}' stroke-width='9'/>{words(150, 24, 'late', 'small', 'white')}</g>
<g transform='translate(0 -{FIELD[1]})'>{each(_mine, when(f'{_lost} > 0', _ribbon))}{each(_mine, _lines)}{each(_mine, _call)}{_start}{_jet}</g>""",
             """VAR __d = [Selected delay] VAR __line = SELECTEDVALUE ( Legs[Line], "Aircraft 1" ) VAR __home = CALCULATE ( MINX ( Legs, Legs[Base] ), ALL ( Legs ), Legs[Line] = __line ) VAR __mine = FILTER ( ALL ( Steps ), Steps[Aircraft] = __line ) VAR __n = COUNTROWS ( __mine )
VAR __ok = MINX ( FILTER ( __mine, __d - Steps[Won] <= 15 ), Steps[Number] ) VAR __where = IF ( ISBLANK ( __ok ), __n, __ok ) VAR __latehere = COUNTROWS ( FILTER ( __mine, __d - Steps[Won] > 15 ) ) + 0
VAR __fleet = CALCULATE ( [Late flights], ALL ( Legs ) ) VAR __people = CALCULATE ( [Passengers late], ALL ( Legs ) ) VAR __all = COUNTROWS ( ALL ( Legs ) ) VAR __end = MINX ( FILTER ( __mine, Steps[Last] = 1 ), MAX ( 0, __d - Steps[Won] ) )
VAR __answer = IF ( __d = 0, __line & " leaves on time and stays on time.", IF ( __d <= 15, __line & " loses 15 minutes: no flight counts as late.", "Lose " & __d & " minutes at dawn: " & IF ( ISBLANK ( __ok ), __line & " never recovers.", __line & " is on time again at flight " & __ok & "." ) ) )
VAR __second = IF ( __d = 0, "Choose a delay below and watch the ribbon open between the plan and the day.", IF ( __end = 0, "The stops win everything back before the last landing. ", "The last landing is still " & __end & " minutes late. " ) & "In the fleet, " & __fleet & " of " & __all & " flights run late, with """ + '" & ' + num("__people") + ' & " passengers." ) ')

# What each delay costs: one sign is one late flight ---------------------------------------------------------------------------
_col = "Delay[Minutes] / 15"
_sign = "<path id='j' d='M-11 0C-11-1.4-9-1.6-7-1.6H-2.5L2.5-9H4.8L2.4-1.6H6.6L8.8-4.4H10.4L9.4 0L10.4 4.4H8.8L6.6 1.6H2.4L4.8 9H2.5L-2.5 1.6H-7C-9 1.6-11 1.4-11 0Z' transform='rotate(90) scale(.6)'/>"
_kind = S(f'IF ( [Value] > [@late], "{role("line")}", IF ( Delay[Minutes] = __d, "{role("red")}", "{role("subtle")}" ) )')
_signs = each("GENERATESERIES ( 1, 28, 1 )", f"<use href='#j' x='{N(f'50 + 68 * {_col} - 22.5 + 15 * MOD ( [Value] - 1, 4 )')}' y='{N('150 - 13 * INT ( ( [Value] - 1 ) / 4 )')}' style='fill:{_kind}'/>")
COST_CARD = card(COST[2], COST[3], f"""{words(20, 30, 'What a late first departure costs', 'title')}{words(488, 30, 'one sign: one late flight of 28', 'small', 'muted', anchor='end')}
{each('ADDCOLUMNS ( ALL ( Delay[Minutes] ), "@late", CALCULATE ( [Late flights], ALL ( Legs ) ) )', f"<g class='up' style='{after(f'0.05 * {_col}')}'>" + _signs + words(N(f'50 + 68 * {_col}'), 60, I('[@late]'), 'title', tone('Delay[Minutes] = __d', 'red-strong', 'ink'), anchor='middle') + "</g>")}
<rect x='12' y='164' width='484' height='44' rx='8' style='fill:{role('night-raised')}'/>""", "VAR __d = [Selected delay] ", defs=_sign)
DELAY_TILES = (COST[0] + 16, COST[1] + 168, 476, 36)

# The six aircraft under the same delay: the plan in pale, the day in colour ------------------------------------------------------
_mini = lambda minute: f"( 132 + 0.4 * ( {minute} - 360 ) )"
_rowy = "( 46 + 28 * ( Legs[Line order] - 1 ) )"
_lineof = "( 46 + 28 * ( CALCULATE ( MINX ( Legs, Legs[Line order] ) ) - 1 ) )"
_loss = "MAX ( 0, __d - Legs[Recovered] )"
_bar = (f"<rect x='{N(_mini('Legs[Departs]'))}' y='{N(f'{_rowy} + 6')}' width='{N('0.4 * Legs[Minutes]')}' height='16' rx='3' style='fill:{role('pale')};stroke:{role('line')}'/>"
        f"<g class='from' style='--x:{N(f'0 - 0.4 * {_loss}')}px;{after('0.3 + 0.06 * Legs[Leg]')}'><rect x='{N(_mini(f'( Legs[Departs] + {_loss} )'))}' y='{N(f'{_rowy} + 9')}' width='{N('0.4 * Legs[Minutes]')}' height='10' rx='3' style='fill:{tone(f'{_loss} > 15', 'red', 'sky')}' opacity='{S('IF ( Legs[Line] = __line, "1", "0.45" )')}'/></g>")
FLEET_CARD = card(FLEET[2], FLEET[3], f"""{words(20, 30, 'The same morning for six aircraft', 'title')}{words(600, 30, 'Late flights', 'small', 'muted', anchor='end')}{words(706, 30, 'Passengers late', 'small', 'muted', anchor='end')}{words(816, 30, 'On time again', 'small', 'muted', anchor='end')}
<rect x='12' y='42' width='108' height='170' rx='8' style='fill:{role('night-raised')}'/>{"".join(f"<path d='M{132 + .4 * (h * 60 - 360):.0f} 44V210' style='stroke:{role('line')}' stroke-dasharray='1 4'/>" for h in range(8, 24, 2))}
{each('ALL ( Legs )', _bar)}{each('ALL ( Legs[Line] )', f"<text x='600' y='{N(f'{_lineof} + 19')}' class='body e b'>{I('[Late flights]')} of {I('[Planned flights]')}</text><text x='706' y='{N(f'{_lineof} + 19')}' class='body e'>{I('[Passengers late]')}</text><text x='816' y='{N(f'{_lineof} + 19')}' class='small e' style='fill:{role('muted')}'>{T('[Back on time]')}</text>")}""",
                  """VAR __d = [Selected delay] VAR __line = SELECTEDVALUE ( Legs[Line], "Aircraft 1" ) """)
LINE_TILES = (FLEET[0] + 16, FLEET[1] + 45, 100, 164)
CARDS = {"Card day": GROUND_CARD, "Card flight": FLIGHT, "Card cost": COST_CARD, "Card fleet": FLEET_CARD}
