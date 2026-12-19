"""Page 2, Cost. The same dial, seen from close: what one wait saves and what it costs.

Cost | question: what does the chosen minute cost, and what does it save | object: the cost dial, close enough to read its blades
     | one mark: the length of a blade is MAD, the dashed ring is the cost of leaving on time | a choice moves: the needle, the lit blade, both tubes, every sentence
     | native figures: table of the nine waits
"""
from apron import MAX
from night import COST, H, MAD, NUM, ONE, PARTS, START, STEEL, TURN, W, choose_flight, choose_wait, f, fade, overhead, polar, quiet, screen, screw, start, ticks, well
from system import N, S, T, after, each, role, svg, when, words

CX, CY, R = 488, 560, 426
BASE, LONG = 152, 176
DIAL = (28, 104, 920, 692)  # where the moving part of the dial stands
TUBE, FOOT, TALL = (64, 220), 466, 250  # x of the two tubes, their foot and height, inside the verdict picture
VERDICT = (968, 64, 456, 500)


def dash():
    """The panel under a lamp, and the dial without its figures."""
    grain = "".join(f"<path d='M0 {y}H{W}' stroke='#fff' stroke-width='1' opacity='{.012 if y % 8 else .02}'/>" for y in range(60, 900, 4))
    ring = (f"<circle cx='{CX + 6}' cy='{CY + 16}' r='{R + 12}' fill='#020409' opacity='.5'/><circle cx='{CX}' cy='{CY}' r='{R}' fill='url(#rim)'/><circle cx='{CX}' cy='{CY}' r='{R - 5}' fill='none' stroke='#8EA3BF' stroke-width='1' opacity='.5'/><circle cx='{CX}' cy='{CY}' r='{R - 16}' fill='#0A0F16'/>"
            f"<circle cx='{CX}' cy='{CY}' r='{R - 24}' fill='url(#face)' stroke='url(#rim2)' stroke-width='4'/>")
    glass = f"<path d='M{f(CX + polar(396, -64)[0])} {f(CY + polar(396, -64)[1])}A396 396 0 0 1 {f(CX + polar(396, 30)[0])} {f(CY + polar(396, 30)[1])}Q{CX - 40} {CY - 250} {f(CX + polar(396, -64)[0])} {f(CY + polar(396, -64)[1])}Z' fill='url(#gla)' opacity='.45'/>"
    return svg(W, H, f"<defs>{STEEL}<radialGradient id='lampe' gradientUnits='userSpaceOnUse' cx='{CX}' cy='40' r='980'><stop offset='0' stop-color='#33425A'/><stop offset='.45' stop-color='#1A2431'/><stop offset='1' stop-color='#0A0E15'/></radialGradient>{fade('head', ((0, '#05080E'), (1, '#0B1018')))}</defs>"
        f"<rect width='{W}' height='{H}' fill='url(#lampe)'/>{grain}<path d='M956 56V900' stroke='#05080D' stroke-width='2'/><path d='M958 56V900' stroke='#3B4C64' stroke-width='1' opacity='.6'/>"
        f"{ring}{ticks(CX, CY, 398, 26, 18, 11)}{glass}"
        + "".join(screw(a, b, (a * 3 + b) % 180) for a, b in ((44, 80), (932, 80), (44, 784), (932, 784), (980, 80), (1412, 80)))
        + f"<rect width='{W}' height='56' fill='url(#head)'/><path d='M0 56.5H{W}' stroke='#4C6184' opacity='.7'/>{overhead()}"
        # a piece of the glareshield passes in front of the dial and holds the two choices
        f"<path d='M0 812Q240 800 488 800T956 812V900H0Z' fill='#05080D' opacity='.6' transform='translate(0 -5)'/><path d='M0 812Q240 800 488 800T956 812V900H0Z' fill='url(#pan)'/><path d='M0 812Q240 800 488 800T956 812' fill='none' stroke='#8195B4' stroke-width='1.4' opacity='.8'/>"
        f"{words(26, 832, 'Departure', 'small', 'muted')}{words(440, 832, 'Wait, minutes', 'small', 'muted')}{well(22, 840, 396, 44)}{well(436, 840, 392, 44)}{screen(968, 576, 456, 312)}")


MEASURES = {
    # The parts of v1's holding cost, with the same inputs
    "Crew and aircraft cost": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, __h * Departures[Hold MAD per minute] )", "#,0"),
    "This flight delay cost": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, __h * Departures[Onboard] * Departures[Delay MAD per passenger minute] )", "#,0"),
    "Next flight cost": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, MAX ( 0, __h - Departures[Buffer minutes] ) * Departures[Downstream passengers] * Departures[Delay MAD per passenger minute] )", "#,0"),
    "New tickets": ("COALESCE ( [Rebooking cost], 0 )", "#,0"),
    "Tickets avoided": ("CALCULATE ( [Rebooking cost], Hold[Minutes] = 0 ) - [Rebooking cost]", "#,0"),
}
LAYERS = (("[Crew and aircraft cost]", "steel-3"), ("[This flight delay cost]", "steel-2"), ("[Next flight cost]", "steel"), ("[Rebooking cost]", "amber"))
_a = f"( {START} + {TURN} * Hold[Minutes] )"
_l = lambda m: f"{LONG} * DIVIDE ( CALCULATE ( {m}, Departures[Departure] = __d ), __max, 0 )"


def blades():
    """One blade for each wait, its four costs from the hub outwards."""
    out, foot = "", f"-{BASE}"
    for m, hue in LAYERS:
        foot = f"{foot} - {_l(m)}"
        out += f"<rect x='-27' y='{N(foot)}' width='54' height='{N(_l(m))}' style='fill:{role(hue)}'/>"
    lit = "( Hold[Minutes] = __h )"
    shade = f"<rect x='-27' y='{N(f'-{BASE} - ' + _l('[Disruption cost]'))}' width='27' height='{N(_l('[Disruption cost]'))}' fill='#FFFFFF' opacity='.12'/>"
    return f"<g transform='rotate({N(_a)})' opacity='{S(f'IF ( {lit}, {chr(34)}1{chr(34)}, {chr(34)}.66{chr(34)} )')}'><g class='rise' style='{after('0.04 * Hold[Minutes] / 5')}'>{out}{shade}</g></g>"


_x, _y = CX - DIAL[0], CY - DIAL[1]
_deg = f"( {START} + {TURN} * __h )"
NEEDLE = (f"<g class='swing' style='transform:rotate({N(_deg)}deg)'><path d='M-2.5 -{BASE - 14}L-1.2 -334H1.2L2.5 -{BASE - 14}Z' fill='#FFFFFF' stroke='#05080D'/></g>"
          f"<g transform='rotate({N(_deg)})'><rect x='-31' y='{N('-1 * __tip - 4')}' width='62' height='{N(f'8 + __tip - {BASE}')}' rx='3' class='light' style='fill:none;stroke:{role('cyan')};animation-delay:.8s' stroke-width='2'/><g transform='translate(0 -350) rotate({N('-1 * ' + _deg)})'><rect x='-24' y='-18' width='48' height='36' rx='5' style='fill:{role('cyan')}'/></g></g>")
NUMERALS = each("ALL ( Hold[Minutes] )", f"<text transform='rotate({N(_a)}) translate(0 -350) rotate({N('-1 * ' + _a)})' y='8' text-anchor='middle' font-size='22'{when('Hold[Minutes] = __h', f" class='b' style='fill:{role('black')}'")}>{T('"" & Hold[Minutes]')}</text>", "Hold[Minutes]")
FIGURE = svg(DIAL[2], DIAL[3], f"""<defs>{STEEL}</defs><g transform='translate({_x} {_y})'>{each("ALL ( Hold[Minutes] )", blades(), "Hold[Minutes]")}
<g style='fill:none;stroke:#080D15' stroke-width='2.5'>{each("GENERATESERIES ( 1, INT ( __max / __slat ), 1 )", f"<circle r='{N(f'{BASE} + {LONG} * [Value] * __slat / __max')}'/>")}</g>
<circle r='{N(f'{BASE} + {LONG} * DIVIDE ( __zero, __max, 0 )')}' class='fade' style='fill:none;stroke:{role('ink')};animation-delay:.5s' stroke-width='1.5' stroke-dasharray='7 6' opacity='.75'/>
<g style='transform:rotate({N(f'{START} + {TURN} * __best')}deg)'><path d='M-18 -400h8v30h-8zM18 -400h-8v30h8z' style='fill:{role('magenta')}'/></g>{NEEDLE}{NUMERALS}{words(76, -278, "Minutes of wait", "small", "muted", anchor="middle")}
<circle r='{BASE - 8}' fill='url(#rim)'/><circle r='{BASE - 14}' fill='#070B12'/><circle r='{BASE - 22}' fill='url(#face)'/>
{words(0, -58, T('IF ( __h = 0, "Leaving on time costs", "Waiting " & __h & " min costs" )'), "lead", "cyan", anchor="middle")}<text y='16' text-anchor='middle' font-size='68' class='thin' letter-spacing='-2'>{T(NUM("__cost"))}</text>{words(0, 46, "MAD", "lead", "muted", anchor="middle")}
{words(0, 80, T(f'IF ( __h = 0, IF ( __best = 0, "the cheapest choice", __best & " min is cheaper" ), IF ( __cost <= __zero, {NUM("__zero - __cost")} & " saved", {NUM("__cost - __zero")} & " lost" ) )'), "title", S('IF ( __h = 0, "var(--steel)", IF ( __cost <= __zero, "var(--green)", "var(--amber)" ) )'), anchor="middle")}
<g transform='translate(0 178)'><rect x='-120' y='-20' width='240' height='52' rx='4' fill='#070B12'/>{words(0, 24, T('"One slat is " & ' + NUM("__slat") + ' & " MAD"'), "small", "muted", anchor="middle")}<path d='M-112 -4h34' style='stroke:{role('ink')}' stroke-width='1.5' stroke-dasharray='7 6'/>{words(-68, 0, T('"Leaving on time: " & ' + NUM("__zero")), "body")}</g></g>""", ONE + COST + MAX + f"VAR __tip = {BASE} + {LONG} * DIVIDE ( __cost, __max, 0 ) VAR __slat = IF ( __max > 60000, 10000, 5000 )")


# The balance ---------------------------------------------------------------------
def tube(i, value, hue, name):
    """A vertical strip instrument: its scale in steps of 20,000 MAD, a lit column, a pointer with the value."""
    x = TUBE[i]
    px = f"{TALL} * DIVIDE ( {value}, __top, 0 )"
    return (f"<rect x='{x - 4}' y='{FOOT - TALL - 4}' width='36' height='{TALL + 8}' rx='5' fill='url(#rim)'/><rect x='{x}' y='{FOOT - TALL}' width='28' height='{TALL}' rx='2' fill='#05080D'/>"
            f"<g class='rise'><rect x='{x}' y='{N(f'{FOOT} - {px}')}' width='28' height='{N(px)}' style='fill:{role(hue)}'/><rect x='{x}' y='{N(f'{FOOT} - {px}')}' width='9' height='{N(px)}' fill='#FFFFFF' opacity='.28'/></g>"
            + f"<g transform='translate({x + 38} {N(f'{FOOT} - {px}')})'><path d='M0 0l8 -6v12z' style='fill:{role(hue)}'/><text x='14' y='7' font-size='20' class='b'>{T(NUM(value))}</text></g>" + words(x - 4, FOOT + 22, name, "small", "muted"))


_part = lambda y, hue, name, value: f"<rect x='344' y='{y - 9}' width='10' height='10' style='fill:{role(hue)}'/>" + words(360, y, name, "small", "muted") + words(360, y + 19, T(NUM(value)), "title")
VERD = svg(VERDICT[2], VERDICT[3], f"""<defs>{STEEL}</defs><g class='up'>{words(16, 64, T("__a"), "head")}</g><g class='up' style='animation-delay:.1s'>{words(16, 102, T("__b"), "head", S('IF ( __h = 0, "var(--ink)", IF ( __net < 0, "var(--amber)", "var(--green)" ) )'))}</g><g class='up' style='animation-delay:.2s'>{words(17, 132, T("__c"), "body", "steel")}{words(17, 152, T("__e"), "body", "steel")}</g>
{"".join(f"<path d='M{TUBE[0] - 14} {FOOT - TALL * k / 4:.0f}h8M{TUBE[1] - 14} {FOOT - TALL * k / 4:.0f}h8' style='stroke:{role('steel-2')}' stroke-width='1.5'/>" for k in range(5))}
{words(TUBE[0] - 18, FOOT - TALL + 4, T('FORMAT ( __top / 1000, "0", "en-US" ) & "k"'), "cap", "muted", anchor="end")}{words(TUBE[0] - 18, FOOT + 4, "0", "cap", "muted", anchor="end")}
{tube(0, "__saved", "green", "New tickets avoided")}{tube(1, "__wait", "steel-2", "Cost of waiting")}
{_part(FOOT - 232, "steel-3", "Crew, aircraft", "__crew")}{_part(FOOT - 170, "steel-2", "This flight", "__seat")}{_part(FOOT - 108, "steel", "Next flight", "__after")}{_part(FOOT - 46, "amber", "New tickets", "__ticket")}{words(440, FOOT - 258, "Parts computed from assumed rates", "cap", "muted", anchor="end")}""",
    ONE + COST + PARTS + 'VAR __first = CALCULATE ( [Rebooking cost], Departures[Departure] = __d, Hold[Minutes] = 0 ) VAR __saved = __first - __ticket VAR __wait = __crew + __seat + __after VAR __net = __saved - __wait '
    'VAR __top = 20000 * INT ( ( MAX ( __first, MAXX ( ALL ( Hold[Minutes] ), CALCULATE ( [Holding cost], Departures[Departure] = __d ) ) ) + 19999 ) / 20000 ) '
    'VAR __a = IF ( __h = 0, "Leaving on time", "A wait of " & __h & " minutes" ) '
    f'VAR __b = IF ( __h = 0, "costs " & {MAD("__cost")} & ".", IF ( __net < 0, "loses ", "saves " ) & {MAD("ABS ( __net )")} & "." ) '
    f'VAR __c = IF ( __h = 0, __d & ": every late passenger needs a new ticket.", __d & ": it avoids " & {MAD("__saved")} & " of new tickets" ) '
    f'VAR __e = IF ( __h = __best, "No other wait is cheaper.", IF ( __h = 0, "", "and costs " & {MAD("__wait")} & ". " ) & IF ( __best = 0, "On time is cheapest.", "Cheapest: " & __best & " min, " & {MAD("__low")} & "." ) )')

CARDS = {"Card dash": dash(), "Card figure": FIGURE, "Card verdict": VERD}


def page(b, grid):
    p, n = start(b, 1, grid, (("Card dash", (0, 0, W, H), "Instrument panel seen from close"), ("Card figure", DIAL, "Dial of the cost of each wait: one blade for each, in four parts, with the chosen and the cheapest one"),
                              ("Card verdict", VERDICT, "What the chosen wait saves and what it costs, on one scale")))
    choose_flight(b, p, 26, 844, 388, 36)
    wait = choose_wait(b, p, 440, 844, 384, 36)
    m = b.measure
    table = n.table("waits", (984, 592, 424, 280), [(b.projection("Column", "Hold", "Minutes"), "Wait, min", 76, {"left": True}), (m("Missed at hold"), "Miss", 56), (m("New tickets"), "New tickets", 96), (m("Holding cost"), "Waiting", 86), (m("Disruption cost"), "Total, MAD", 96, {"color": "Color total"})],
                    (b.projection("Column", "Hold", "Minutes"), "Ascending"), "Cost of each wait: passengers who miss the flight, new tickets, waiting and total")
    p.visuals[-1]["visual"]["objects"]["grid"][0]["properties"]["rowPadding"] = b.lit("3D")
    quiet(p, table)
    p.interactions.append((wait, table))  # the table keeps the nine waits
    return p


COLORS = {"Color total": f'IF ( [Disruption cost] = [Lowest cost], "{"#FF7BE5"}", "{"#F1F5F9"}" )'}
