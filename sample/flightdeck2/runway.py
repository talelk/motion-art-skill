"""Page 3, Next flight. The same aircraft leaves again tonight: its runway lights are the bookings on that flight.

Next flight | question: what happens to the next flight of this aircraft | object: the runway ahead, seen from the same seat
            | one mark: a light is one booking on the next flight, ten lights in a row | a choice moves: the colour of the lights, both tapes, every sentence
            | native figures: table of the four departures
"""
import kit
from night import (H, HULL, NEXT, OF, NUM, ONE, STEEL, W, Camera, choose_flight, choose_wait, f, fade, glow, jet, overhead, quiet, screen, screw, stars, start, well)
from system import N, T, after, each, role, svg, tone, when, words
from apron import lights, mast, place

CAM = Camera(600, 262, 378, 10)
HALFWAY = 3.1  # half width of the runway, in ground units
STEP = .95  # distance between two rows of lights
ROAD = (0, 56, 1440, 608)
TAPE = (132, 968, 250, 360)  # x of the two tapes, top, height: 9 pixels for one minute
PX = 9


def field():
    cam, hor = CAM, CAM.hor
    e = HALFWAY
    road = cam.path([(-e - .5, -5), (-e - .5, 130), (e + .5, 130), (e + .5, -5)])
    edges = "".join(cam.path([(s * e, -5), (s * e, 130), (s * (e - .12), 130), (s * (e - .12), -5)]) for s in (-1, 1))
    dashes = "".join(cam.path([(-.07, z), (-.07, z + 2.2), (.07, z + 2.2), (.07, z)]) for z in range(2, 70, 4))
    keys = "".join(cam.path([(s * x, -3.2), (s * x, -1.1), (s * (x + .22), -1.1), (s * (x + .22), -3.2)]) for s in (-1, 1) for x in (.45, .9, 1.35, 1.8, 2.25, 2.65))
    streaks = "".join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' fill='{c}' opacity='{o}'/>" for x, y, rx, ry, c, o in ((300, 190, 460, 8, "#0B1B40", .5), (980, 206, 420, 6, "#0B1B40", .5), (640, 228, 560, 4, "#F3B184", .35), (1160, 240, 300, 3, "#F7C09A", .4), (140, 236, 260, 3, "#F7C09A", .3)))
    flash = "".join(f"<g transform='translate({f(cam.at(0, 46 - 4 * i)[0])} {f(cam.at(0, 46 - 4 * i)[1])})'><circle class='run' r='{f(cam.down(46 - 4 * i) / 9)}' fill='url(#dot)' style='animation-delay:{.09 * (11 - i):.2f}s'/></g>" for i in range(12))
    blue = [(s * 9, z) for s in (-1, 1) for z in range(0, 120, 5)] + [(x, 60) for x in range(-60, 61, 5) if abs(x) > 5]
    white = [(s * (e + .28), z) for s in (-1, 1) for z in range(-2, 128, 3)]
    return svg(W, 700, f"<defs>{fade('sky', ((0, '#050A1A'), (.4, '#0D2048'), (.72, '#234A80'), (.9, '#7288AE'), (1, '#E9A876')))}{HULL}{fade('ground', ((0, '#43536F'), (.06, '#1F2F4A'), (.3, '#111C2E'), (1, '#070C15')))}{fade('road', ((0, '#4A5A76'), (.12, '#222E42'), (1, '#0C121C')))}"
            f"{glow('flood', '#FFE9C4')}{glow('sun', '#FF9A5A', ((0, .8), (.45, .24), (1, 0)))}{glow('red', '#FF4B3A')}{glow('dot', '#EAF6FF', ((0, 1), (.3, .6), (1, 0)))}<filter id='soft'><feGaussianBlur stdDeviation='3 14'/></filter></defs>"
            f"<rect width='{W}' height='{hor + 2}' fill='url(#sky)'/><ellipse cx='{cam.cx}' cy='{hor}' rx='700' ry='110' fill='url(#sun)'/>{stars(12, 100, 30, 1410, 58, 210)}{streaks}"
            f"<path d='M0 {hor}V{hor - 10}Q200 {hor - 22} 430 {hor - 9}T880 {hor - 8}T1440 {hor - 14}V{hor}Z' fill='#12213C'/><rect y='{hor}' width='{W}' height='{H - hor}' fill='url(#ground)'/><ellipse cx='{cam.cx}' cy='{hor + 2}' rx='620' ry='44' fill='url(#sun)' opacity='.5'/>"
            f"<path d='{road}' fill='url(#road)'/><path d='{cam.path([(-1.3, -5), (-1.3, 130), (1.3, 130), (1.3, -5)])}' fill='#05080D' opacity='.35' filter='url(#soft)'/><path d='{edges}{dashes}{keys}' fill='#DCE5F0' opacity='.55'/>"
            f"<g class='r'>{lights(cam, blue, '#4F8DFF', 2, .9)}{lights(cam, white, '#A9C8F5', 1.5, .8)}</g>{mast(cam, -34, 70)}{mast(cam, -22, 110)}{mast(cam, 40, 88)}{mast(cam, 60, 70)}"
            f"<defs>{jet()}</defs><use href='#jet' transform='{place(cam, -42, 50, 19)}'/><use href='#jet' transform='{place(cam, 46, 58, 19, True)}'/>"
            f"<path d='M1216 {hor}l5 -64h-8l-5 -20h36l-5 20h-8l5 64z' fill='#0B1528'/><path d='M1211 {hor - 79}h30l-2.5 11h-25z' fill='#FFD9A0' opacity='.85'/><g transform='translate(1226 {hor - 90})'><circle class='lamp' r='9' fill='url(#red)'/></g>{flash}"
            f"<g transform='translate({cam.cx + 10} {hor - 22})'><g class='cruise' style='--dx:130px;--dy:-150px'><circle r='12' fill='url(#dot)'/><circle r='1.6' fill='#fff'/></g></g>")


def shield():
    left, right = "M44 62Q44 56 52 56H1044Q1054 56 1056 64L1112 664Q1113 680 1098 680H20Q4 680 6 662Z", "M1112 62Q1111 56 1120 56H1440V680H1186Q1172 680 1170 666Z"
    strip = lambda x: f"<rect x='{x - 8}' y='{TAPE[2] - 34}' width='106' height='{TAPE[3] + 48}' rx='6' fill='#05080D' fill-opacity='.74' stroke='#4C6184' stroke-opacity='.7'/>"
    scale = lambda x: "".join(f"<path d='M{x} {TAPE[2] + TAPE[3] - m * PX}h{16 if m % 10 == 0 else 11 if m % 5 == 0 else 6}' style='stroke:{role('ink' if m % 5 == 0 else 'steel-2')}' stroke-width='{1.8 if m % 5 == 0 else 1}'/>" + (words(x + 22, TAPE[2] + TAPE[3] - m * PX + 4.5, m, "body") if m % 10 == 0 else "") for m in range(41))
    return svg(W, H, f"<defs>{STEEL}{fade('shell', ((0, '#05080E'), (1, '#10161F')))}{fade('leather', ((0, '#222C3A'), (.2, '#10161F'), (1, '#070A10')))}</defs><path fill-rule='evenodd' d='M0 0H{W}V700H0Z{left}{right}' fill='url(#shell)'/><g fill='none' stroke='#4C6184' stroke-width='1.4' opacity='.75'><path d='{left}'/><path d='{right}'/></g>"
        f"<path d='M1072 60L1134 672' stroke='#33445C' stroke-width='2' opacity='.8'/>{screw(1086, 96, 60)}{screw(1138, 636, 20)}<path d='M200 62H520L300 664H40Z' fill='#BFD6FF' opacity='.02'/>"
        f"{strip(TAPE[0])}{strip(TAPE[1])}{scale(TAPE[0])}{scale(TAPE[1])}{words(TAPE[0] + 45, TAPE[2] - 16, 'Wait, min', 'small', 'ink', True, 'middle')}{words(TAPE[1] + 45, TAPE[2] - 16, 'Late, min', 'small', 'ink', True, 'middle')}"
        f"<path d='M0 680Q200 664 600 662T1440 680V900H0Z' fill='url(#leather)'/><path d='M0 680Q200 664 600 662T1440 680' fill='none' stroke='#8195B4' stroke-width='1.4' opacity='.8'/><path d='M0 686Q200 670 600 668T1440 686' fill='none' stroke='#4B5B70' stroke-dasharray='5 4' opacity='.7'/>"
        f"<rect y='740' width='{W}' height='160' fill='url(#pan)'/><path d='M0 740.5H{W}' stroke='#03050A' stroke-width='3'/><path d='M0 743H{W}' stroke='#3A4A60' opacity='.7'/>{overhead()}{well(22, 684, 396, 44)}{well(436, 684, 392, 44)}{"".join(well(x, 684, 176, 44) for x in (860, 1046, 1232))}{screen(16, 752, 404, 136)}{screen(436, 752, 988, 136)}")


ROWS = "GENERATESERIES ( 0, INT ( ( __next + 9 ) / 10 ) - 1, 1 )"
_d = f"( {CAM.k:g} / ( {CAM.z0} + {STEP} * [Value] ) )"  # pixels below the horizon
_n = lambda side: f"MAX ( 0, MIN ( 5, __next - 10 * [Value] - {side} ) )"  # lights in this half row, the left half first
_dots = lambda side, way: when(f"{_n(side)} > 0", f"M{way * 15} 0h{N(f'{way * 12} * ( {_n(side)} - 1 ) + {way * .01:g}')}")
_row = lambda: f"<path d='{_dots(0, -1)}{_dots(5, 1)}' stroke-width='7.5' opacity='.09'/><path d='{_dots(0, -1)}{_dots(5, 1)}' stroke-width='4.8' opacity='.22'/><path d='{_dots(0, -1)}{_dots(5, 1)}' stroke-width='2.6'/>"
LIGHTS = (f"<g class='r' style='fill:none;stroke:{tone('__late > 0', 'amber', 'cream')}' stroke-dasharray='0 12'>"
          + when("__next > 0", each(ROWS, f"<g transform='translate({CAM.cx} {N(f'{CAM.hor - ROAD[1]} + {_d}')}) scale({N(f'{_d} / 100')})'><g class='light' style='{after('0.15 + 0.045 * [Value]')}'>{_row()}</g></g>")) + "</g>")
_end = f"( {CAM.k:g} / ( {CAM.z0} + {STEP} * INT ( ( __next - 1 ) / 10 ) ) )"
PIN = when("__next > 0", f"<g class='light' style='animation-delay:1.4s'><path d='M{N(f'{CAM.cx} + 0.64 * {_end}')} {N(f'{CAM.hor - ROAD[1]} + {_end}')}L716 238' style='stroke:{tone('__late > 0', 'amber', 'cream')}' stroke-width='1.2'/><circle cx='{N(f'{CAM.cx} + 0.64 * {_end}')}' cy='{N(f'{CAM.hor - ROAD[1]} + {_end}')}' r='3' style='fill:{tone('__late > 0', 'amber', 'cream')}'/>"
    f"<rect x='708' y='200' width='196' height='38' rx='5' fill='#060B15' fill-opacity='.86' style='stroke:{tone('__late > 0', 'amber', 'cream')}' stroke-opacity='.6'/>" + words(806, 216, T('__next & " bookings, next flight"'), "body", bold=True, anchor="middle") + words(806, 231, T('IF ( __late > 0, "leaves " & __late & " min late", "leaves on time" )'), "small", tone("__late > 0", "amber", "green"), anchor="middle") + "</g>")
FOOT = TAPE[2] + TAPE[3] - ROAD[1]
BAR = lambda x, y0, y1, hue, w=8, more="": f"<rect x='{x}' y='{N(f'{FOOT} - {PX} * ( {y1} )')}' width='{w}' height='{N(f'{PX} * ( {y1} - {y0} )')}' style='fill:{hue}'{more}/>"
BOX = lambda x, at, dax, hue: f"<g transform='translate({x} {N(f'{FOOT} - {PX} * ( {at} )')})'><g class='light' style='animation-delay:.4s'><path d='M0 0l10 -15h46v30h-46z' style='fill:{role('surface')};stroke:{hue}' stroke-width='1.8'/><text x='33' y='7' text-anchor='middle' font-size='20' class='b' style='fill:{hue}'>{T(dax)}</text></g></g>"
TAPES = (when("__next > 0", BAR(TAPE[0] - 5, "0", "__buffer", role("green"), 5) + BAR(TAPE[0] - 5, "__buffer", "40", role("amber"), 5, " opacity='.85'")
              + f"<g transform='translate({TAPE[0] + 98} {N(f'{FOOT} - {PX} * MIN ( 40, __buffer )')})'><path d='M0 0h14' style='stroke:{role('ink')}' stroke-width='1.5'/><rect x='14' y='-19' width='118' height='38' rx='5' fill='#060B15' fill-opacity='.86' stroke='#8FA3BC' stroke-opacity='.6'/>{words(73, -4, T('__buffer & ' + chr(34) + ' min' + chr(34)), 'body', bold=True, anchor='middle')}{words(73, 11, 'of margin', 'small', 'muted', anchor='middle')}</g>")
         + f"<g class='rise' style='animation-delay:.2s'>{BAR(TAPE[0], '0', '__h', role('cyan'), 12, chr(32) + 'opacity=' + chr(39) + '.35' + chr(39))}</g>" + BOX(TAPE[0] + 42, "__h", '"" & __h', role("cyan"))
         + f"<g class='rise' style='animation-delay:.6s'>{BAR(TAPE[1], '0', '__late', role('amber'), 12, chr(32) + 'opacity=' + chr(39) + '.6' + chr(39))}</g>" + BOX(TAPE[1] + 42, "__late", '"" & __late', tone("__late > 0", "amber", "green")))
LINE1 = 'VAR __lead = IF ( __h = 0, "Leaving on time", "Waiting " & __h & " minutes" ) VAR __line1 = IF ( __next = 0, "Nobody is booked on a later flight of this aircraft.", IF ( __late > 0, __lead & " makes the next flight " & __late & " min late.", __lead & " keeps the next flight on time." ) ) '
LINE2 = 'VAR __line2 = IF ( __next = 0, "Holding " & __d & " delays this flight only.", "After " & __d & ", the same aircraft has " & __next & " bookings for its next flight. " & IF ( __late > 0, "The margin of " & __buffer & " minutes is used up.", IF ( __h = __buffer, "No margin is left.", "It can still absorb " & ( __buffer - __h ) & " more minutes." ) ) ) '
RUNWAY = svg(ROAD[2], ROAD[3], f"""{LIGHTS}{TAPES}{PIN}<g class='up'>{words(84, 52, T("__line1"), "head")}</g><g class='up' style='animation-delay:.12s'>{words(86, 80, T("__line2"), "lead", "steel")}</g>""", ONE + NEXT + LINE1 + LINE2)
BILL = svg(384, 116, f"""{words(12, 26, "Price of that delay", "title")}{words(372, 26, T('IF ( __next = 0, "", "One light, one booking" )'), "small", "muted", anchor="end")}<text x='12' y='68' font-size='36' class='thin' letter-spacing='-.5' style='fill:{tone('__after > 0', 'amber', 'ink')}'>{T(NUM("__after"))}<tspan font-size='16' dx='8' letter-spacing='0' style='fill:{role('muted')}'>MAD</tspan></text>
{words(12, 98, T("__how"), "small", "muted")}""", ONE + NEXT + f"VAR __after = {OF('[Next flight cost]')} VAR __rate = {OF('SUM ( Departures[Delay MAD per passenger minute] )')} "
    'VAR __how = IF ( __next = 0, "Nobody is booked on a later flight", __next & " bookings × " & __late & " min × " & __rate & " MAD a minute, assumed" )')
CARDS = {"Card field": field(), "Card shield": shield(), "Card runway": RUNWAY, "Card bill": BILL}
MEASURES = {"Booked next flight": ("COALESCE ( SUM ( Departures[Downstream passengers] ), 0 )", "#,0"), "Margin": ("SUMX ( Departures, Departures[Buffer minutes] )", "0"),
            "Next late": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, IF ( Departures[Downstream passengers] = 0, 0, MAX ( 0, __h - Departures[Buffer minutes] ) ) )", "0"),
            "Next flight state": ('IF ( [Booked next flight] = 0, "Nobody booked", IF ( [Next late] > 0, "Late", "On time" ) )', None), "Booked this flight": ("SUM ( Departures[Onboard] )", "#,0"),
            "To": ("MINX ( FILTER ( Gates, Gates[Departure] = SELECTEDVALUE ( Departures[Departure] ) ), Gates[City] )", None)}
COLORS = {"Color next": kit.color([("[Booked next flight] = 0", "muted"), ("[Next late] > 0", "amber")], "green")}


def page(b, grid):
    p, n = start(b, 2, grid, (("Card field", (0, 0, W, 700), "The runway at the blue hour, seen from the cockpit"), ("Card shield", (0, 0, W, H), "Windscreen frame, glareshield and two tape instruments"),
                              ("Card runway", ROAD, "Lights of the runway, one for each booking on the next flight, with the chosen wait, the margin and the delay"), ("Card bill", (26, 762, 384, 116), "Cost of the delay of the next flight"), ("Card readout", (860, 682, 552, 48), "Cost of the chosen wait, of leaving on time, and of the cheapest wait")))
    flight = choose_flight(b, p, 26, 688, 388, 36)
    choose_wait(b, p, 440, 688, 384, 36)
    m, left = b.measure, {"left": True}
    table = n.table("four", (450, 764, 960, 112), [(b.projection("Column", "Departures", "Departure"), "Departure", 110, left), (m("To"), "To", 110, left), (m("Booked this flight"), "Booked, this flight", 130), (m("Booked next flight"), "Booked, next flight", 180), (m("Margin"), "Margin, min", 110), (m("Next late"), "Next flight late, min", 160), (m("Next flight state"), "Next flight", 130, {"color": "Color next"})],
                    (b.projection("Column", "Departures", "Departure"), "Ascending"), "The four departures at the chosen wait: bookings, margin and delay of the next flight")
    p.visuals[-1]["visual"]["objects"]["grid"][0]["properties"]["rowPadding"] = b.lit("0D")
    quiet(p, table)
    p.interactions.append((flight, table))  # the table keeps the four departures
    return p

