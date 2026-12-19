"""Page 1. The aircraft carries the month: lit windows are seats sold, clouds around it are late flights, thirty cabin windows are the thirty days."""
from jet import DEFS, FIRST, PITCH, profile, winglet
from poster import GOOD, H, M, W, WATCH, bands, card, cloud, foot, header, house, palm, pct, pill, sea, status, sun
from system import I, N, S, T, after, each, role, svg, tone, words

AT = (36, 396, 3.2, 3.66)  # left, axis, tilt in degrees, scale of the aircraft
HERO, STRIP, PEOPLE = (0, 72, W, 592), (40, 664, 1032, 220), (1088, 664, 312, 220)
COS, SIN = .99844, .05582
WX, STEP = 22, 33.0  # first cabin window in the strip, distance between two

# The sky, the sea and the coast: no choice redraws them.
_coast = (f"<path d='M0 548C60 520 120 512 180 530C250 552 300 596 372 610C420 620 470 640 520 664L760 900H0Z' style='fill:{role('hill')}'/><path d='M0 596C70 574 130 580 190 600C260 622 330 640 400 664L560 900H0Z' style='fill:{role('hill-2')}'/>"
          + house(60, 560, 34, 26, "dome") + house(98, 566, 30, 20) + house(20, 578, 40, 24) + house(132, 574, 40, 30, "dome") + house(70, 592, 36, 24) + house(112, 600, 32, 20) + house(176, 598, 34, 24) + house(150, 620, 40, 24, "dome") + house(212, 622, 34, 20)
          + house(26, 616, 40, 24) + house(84, 626, 38, 24) + palm(262, 634, .9) + palm(282, 642, .7) + palm(10, 582, .8))
FRAME = svg(W, H, bands(((250, "air-2"), (350, "air-3"), (440, "air-4"), (508, "air-5"), (556, "air-6")), H) + sun(980, 292, 148)
            + sea(600, H, ((560, 626, 90), (700, 642, 140), (900, 622, 110), (1090, 646, 90), (1240, 628, 130), (860, 652, 60))) + _coast
            + f"<g class='sway' style='--go:-30px'><path d='M820 600l9 -26v26zM831 600v-34l18 34zM812 603h44l-7 8h-30z' style='fill:{role('wall')}'/></g>")

# Clouds and the two large figures stand behind the aircraft.
SKY_VARS = ("VAR __day = SELECTEDVALUE ( Days[Day], 0 ) VAR __days = COUNTROWS ( VALUES ( Days[Day] ) ) VAR __f = [Flights] VAR __lateall = ROUND ( __f * ( 1 - [On-time rate] ), 0 ) VAR __clouds = ROUND ( __lateall / __days, 0 ) VAR __share = DIVIDE ( __lateall, __f ) ")
CLOUDS = svg(W, H, f"<defs>{cloud('cl', tone('__share > 0.2', 'storm', 'cloud'), tone('__share > 0.2', 'storm-2', 'cloud-2'))}</defs><rect width='{W}' height='{H}' style='fill:{role('veil')}' opacity='{N('MIN ( 0.72, MAX ( 0, __share - 0.16 ) * 2.4 )')}'/><g>"
             + each("FILTER ( ALL ( Clouds ), Clouds[Cloud] <= __clouds )", f"<g class='from' style='--x:{N('90 * Clouds[Way] / ABS ( Clouds[Way] )')}px;{after('0.2 + 0.05 * Clouds[Cloud]')}'><g class='sway' style='--go:{N('Clouds[Way]')}px;animation-delay:-{N('Clouds[Cloud]')}s'><use href='#cl' transform='{S('Clouds[Place]')}'/></g></g>")
             + "</g>", SKY_VARS)

JET = svg(W, H, f"<defs>{DEFS}<radialGradient id='s'><stop offset='.1' style='stop-color:#04214A;stop-opacity:.34'/><stop offset='1' style='stop-color:#04214A;stop-opacity:0'/></radialGradient></defs>{header()}{foot('One window on the fuselage: a row of six seats. One cloud: one late flight. Target: 88% on time. Unofficial, logo of Nouvelair.')}"
          f"<g class='arrive'><ellipse cx='700' cy='618' rx='470' ry='17' fill='url(#s)'/><g transform='translate({AT[0]} {AT[1]}) rotate({AT[2]}) scale({AT[3]})'>{profile()}</g></g>")

_wait = "IF ( __day = 0, 1.5, 0.05 )"
_px = lambda row: f"( {AT[0]} + {AT[3]} * ( {COS} * ( {FIRST} + {PITCH} * ( {row} - 1 ) ) + {SIN} * 6 ) )"
_py = lambda row, y=-6: f"( {AT[1] - HERO[1]} + {AT[3]} * ( {SIN} * ( {FIRST} + {PITCH} * ( {row} - 1 ) ) + {COS} * {y} ) )"
# A row of windows: open and lit when its six seats are sold, half closed for the row that is partly sold.
_open = "MIN ( 1, MAX ( 0, __sold / 6 - [Value] + 1 ) )"
_wx = N(f"{FIRST - 1.6} + {PITCH} * ( [Value] - 1 )")
WINDOWS = (f"<g transform='translate({AT[0]} {AT[1] - HERO[1]}) rotate({AT[2]}) scale({AT[3]})'>"
           + each("GENERATESERIES ( 1, 30, 1 )", f"<g class='open' style='{after('__w + 0.03 * [Value]')}'><rect x='{_wx}' y='-8.4' width='3.2' height='4.6' rx='1' style='fill:{role('cloud-2')}'/><rect x='{_wx}' y='{N(f'-8.4 + 4.6 * ( 1 - {_open} )')}' width='3.2' height='{N(f'4.6 * {_open}')}' rx='1' style='fill:{role('pane-on')}'/></g>")
           + f"<g class='open' style='{after('__w + 0.1')}'>{winglet()}</g></g>")
_big = lambda x, value, label, wait: (f"<g class='up' style='animation-delay:{wait}s'><text x='{x}' y='196' class='huge' style='fill:{role('on-air')}'>{value}<tspan style='font-size:76px' dx='6' dy='-58'>%</tspan></text></g>"
                                      f"<g class='up' style='animation-delay:{wait + .1:.1f}s'>{words(x + 8, 224, label, 'lead', 'on-air', True)}</g>")
MONTH = svg(W, HERO[3], f"""{WINDOWS}
<g class='up'>{words(M, 34, T('__answer'), 'head', 'on-air')}</g>{_big(M - 8, I('100 * [On-time rate]'), T('"of flights left on time" & __more1'), .1)}{_big(M + 372, I('100 * [Load factor]'), T('"of seats were filled" & __more2'), .25)}
<g class='from' style='--y:8px;{after(_wait + ' + 0.9')}'><path d='M{N(_px('__last'))} {N(_py('__last', -9))}V{N(_py('__last') + ' - 92')}' style='fill:none;stroke:{role('navy-2')}' stroke-width='1.5'/><circle cx='{N(_px('__last'))}' cy='{N(_py('__last', -9))}' r='4' style='fill:{role('navy')};stroke:{role('lane')}' stroke-width='2'/>{pill(_px('__last'), _py('__last') + ' - 124', '__seatpill', dot='pane-on')}</g>
<g class='from' style='--y:8px;{after(_wait + ' + 1.1')}'><path d='M1150 478V506' style='stroke:{role('navy')}' stroke-width='1.5'/><circle cx='1150' cy='478' r='4' style='fill:{role('navy')};stroke:{role('lane')}' stroke-width='2'/>{pill(1150, 506, '__cloudpill', True, dot='cloud')}</g>""",
            SKY_VARS + f"""VAR __rate = [On-time rate] VAR __w = {_wait} VAR __sold = ROUND ( 180 * [Load factor], 0 ) VAR __last = ROUND ( __sold / 6 + 0.49, 0 )
VAR __all = CALCULATE ( [On-time rate], ALL ( Days ) ) VAR __full = CALCULATE ( [Load factor], ALL ( Days ) ) VAR __pts = ROUND ( 100 * __rate, 0 ) - ROUND ( 100 * __all, 0 ) VAR __seatpts = ROUND ( 100 * [Load factor], 0 ) - ROUND ( 100 * __full, 0 )
VAR __worst = TOPN ( 1, ADDCOLUMNS ( ALL ( Days[Day] ), "@r", [On-time rate] ), [@r], ASC, Days[Day], ASC ) VAR __wd = MINX ( __worst, Days[Day] ) VAR __wr = MINX ( __worst, [@r] )
VAR __target = COUNTROWS ( FILTER ( ALL ( Days[Day] ), ROUND ( [On-time rate], 2 ) >= {GOOD} ) ) + 0
VAR __more1 = IF ( __day = 0, "", ", " & IF ( __pts = 0, "as in the month", ABS ( __pts ) & IF ( ABS ( __pts ) = 1, " point ", " points " ) & IF ( __pts < 0, "below", "above" ) & " the month" ) )
VAR __more2 = IF ( __day = 0, "", ", " & IF ( __seatpts = 0, "as in the month", ABS ( __seatpts ) & IF ( ABS ( __seatpts ) = 1, " point ", " points " ) & IF ( __seatpts < 0, "below", "above" ) & " the month" ) )
VAR __answer = IF ( __day = 0, "" & __target & " of " & __days & " days on target. " & __wd & " November fell to " & {pct('__wr')} & ".", __day & " November: " & IF ( __day = __wd, "the worst day of the month.", IF ( ROUND ( __rate, 2 ) >= {GOOD}, "a day on target.", IF ( ROUND ( __rate, 2 ) >= {WATCH}, "a little short of the 88% target.", "a day of delays." ) ) ) )
VAR __seatpill = __sold & " of 180 seats sold" & IF ( __day = 0, ", average flight", ", average of the day" ) VAR __cloudpill = __clouds & IF ( __clouds = 1, " late flight of ", " late flights of " ) & ROUND ( __f / __days, 0 ) & IF ( __day = 0, ", average day", " that day" ) """)


# Thirty days through thirty cabin windows ------------------------------------------------------------------------------
_x = f"( {WX} + {STEP} * ( Days[Day] - 1 ) )"
_tint = S(status("[On-time rate]", "sky", "amber", "red"))
_view = (f"<g transform='translate({N(_x)} 62)' opacity='{S('IF ( __day = 0 || Days[Day] = __day, "1", "0.42" )')}'><rect x='-2' y='-2' width='30' height='80' rx='15' style='fill:{role('line')}'/><g clip-path='url(#port)'><rect width='26' height='76' style='fill:{_tint}'/><path d='M0 52Q7 46 13 52T26 52V76H0Z' style='fill:{role('deep')}' opacity='.34'/>"
         f"<rect class='blind' width='26' height='{N('76 * ( 1 - [Load factor] )')}' style='fill:{role('hull-1')};{after('0.02 * Days[Day]')}'/><rect class='blind' y='{N('76 * ( 1 - [Load factor] ) - 2')}' width='26' height='2' style='fill:{role('hull-4')};{after('0.02 * Days[Day]')}'/></g>"
         f"<text x='13' y='68' class='cap b m' style='fill:{role('white')}'>{I('100 * [On-time rate]')}</text></g>")
_legend = lambda x, color, text: f"<circle cx='{x}' cy='22' r='5' style='fill:{role(color)}'/>" + words(x + 10, 26, text, "small", "muted")
DAYS = card(STRIP[2], STRIP[3], f"""{words(22, 32, 'Thirty days, seen from the cabin', 'title')}{words(22, 50, 'Number: % of flights on time. Blind down: seats not sold.', 'small', 'muted')}
{_legend(700, 'sky', '88% or more')}{_legend(800, 'amber', '80 to 88%')}{_legend(892, 'red', 'under 80%')}
{each('ALL ( Days[Day] )', _view)}<rect x='14' y='152' width='1004' height='52' rx='8' style='fill:{role('tray')}'/>""", "VAR __day = SELECTEDVALUE ( Days[Day], 0 ) ", defs="<clipPath id='port'><rect width='26' height='76' rx='13'/></clipPath>")
DAY_TILES = (STRIP[0] + 18, STRIP[1] + 156, 996, 44)

# Passengers of each base: a longer aircraft, with one window for each 5,000 passengers.
_by = 'SWITCH ( Route[Base], "Tunis", 0, "Monastir", 1, 2 )'
_long = "( 12.4 * [Passengers] / __unit )"
_jet = (f"<g transform='translate(92 {N(f'106 + 35 * {_by}')})'><g class='from' style='--x:60px;{after(f'0.3 + 0.12 * {_by}')}'><path d='M0 3Q4-9 18-9H{N(f'18 + {_long}')}l7 -12h7l-1 13Q{N(f'30 + {_long}')} 2 {N(f'12 + {_long}')} 7H12Q2 7 0 3Z' style='fill:{role('blue')}'/><rect x='14' y='-5' width='{N(_long)}' height='7' fill='url(#win)'/></g></g>")
PEOPLE_CARD = card(PEOPLE[2], PEOPLE[3], f"""<text x='19' y='48' class='num' style='font-size:38px'>{I('[Passengers]')}</text>{words(20, 70, T('"passengers, " & FORMAT ( [Passenger growth], "+0.0%;-0.0%", "en-US" ) & " on last year"'), 'small', 'muted')}
{each('ALL ( Route[Base] )', words(20, N(f'102 + 35 * {_by}'), T('Route[Base]'), 'small', 'ink', True) + words(20, N(f'116 + 35 * {_by}'), I('[Passengers]'), 'cap', 'muted') + _jet)}
{words(20, 206, T('"One window: " & ' + 'FORMAT ( __unit, "#,0", "en-US" )' + ' & " passengers"'), 'cap', 'muted')}""", "VAR __unit = IF ( [Flights] > 100, 10000, 400 ) ",
                   defs=f"<pattern id='win' width='12.4' height='8' patternUnits='userSpaceOnUse' patternTransform='translate(14 -5)'><rect x='3' y='1' width='6' height='5.500' rx='2' style='fill:{role('surface')}'/></pattern>".replace(".500", ".5"))

CARDS = {"Card sky": FRAME, "Card clouds": CLOUDS, "Card jet": JET, "Card month": MONTH, "Card days": DAYS, "Card people": PEOPLE_CARD}
