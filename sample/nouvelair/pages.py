"""Nouvelair concept report: four pages. Each has one blue stage with the answer as its headline, then open content on white.

Import after report.py has put the Nouvelair tokens in place of the desk tokens.
"""
import json
from pathlib import Path

import system
from frame import picture, slicer
from native import Native
from system import I, N, RADIUS, S, T, TOKENS, after, box, each, line, role, svg, tone, when, words

from data import MAP

LOGO = json.loads((Path(__file__).parent / "logo.json").read_text())
W, M, GAP = 1440, 40, 40
NAMES = ["Overview", "Network", "Rotations", "Cabin"]
GOOD, WATCH, DELAY = 0.88, 0.80, "[Selected delay]"
pct = lambda e, f="0%": f'FORMAT ( {e}, "{f}", "en-US" )'
num = lambda e: f'FORMAT ( {e}, "#,0", "en-US" )'

# Motion the desk does not have: a drifting sea and bars that slide from plan to reality.
system.MOTION = system.MOTION.replace("@media(", "@keyframes drift{to{transform:translateX(720px)}}@keyframes slide{from{transform:translateX(var(--from))}}.drift{animation:drift 24s linear infinite}.back{animation:drift 38s linear infinite reverse}.slide{animation:slide 1.1s cubic-bezier(.3,.9,.25,1) both}@media(", 1)


def style():
    sheet = "svg{" + "".join(f"--{k}:{v};" for k, v in TOKENS["Light"].items()) + "}text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.head,.hero{letter-spacing:-.02em}.num,.hero{font-variant-numeric:tabular-nums}"
    sheet += "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in TOKENS["type"].items()) + ".b{font-weight:600}" + system.MOTION
    return f'"<style>{sheet}</style>"'


def color(tests, last):
    out = f'"{TOKENS["Light"][last]}"'
    for test, name in reversed(tests):
        out = f'IF ( {test}, "{TOKENS["Light"][name]}", {out} )'
    return out


COLORS = {"Ui surface": color([], "surface"), "Ui ink": color([], "ink"), "Ui muted": color([], "muted"), "Color line": color([], "blue"),
          "Color on time": color([(f"[On-time rate] >= {GOOD}", "blue"), (f"[On-time rate] >= {WATCH}", "amber-strong")], "red-strong"),
          "Color growth": color([("[Passenger growth] < 0", "red-strong")], "ink"),
          "Color late": color([("[Late flights] = 0", "muted")], "red-strong"),
          "Color row bar": color([("[Seat occupancy] < 0.75", "yellow")], "blue"),
          "Color leg bar": color([("[Passengers late] = MAXX ( ALL ( Legs[Leg] ), [Passengers late] )", "red")], "blue")}


# Shared parts ---------------------------------------------------------------
def mark(x, y, size=1.0, word="white", wave="white", sun="yellow"):
    """The airline's logo, from the paths on its website."""
    return f"<g transform='translate({x} {y}) scale({size})'>" + "".join(f"<path d='{p['d']}' transform='translate({p['move'][0]} {p['move'][1]})' style='fill:{role({'sun': sun, 'wave': wave, 'word': word}[p['part']])}'/>" for p in LOGO["paths"]) + "</g>"


def sea(y, high):
    """The two waves of the logo close the stage. The last one is the white of the page. It is a picture of its own, so it keeps drifting when a choice redraws the stage."""
    def wave(top, rise, fill, shift, kind, opacity=1, foot=y + 30):  # the coloured waves stop under the white one, so no seam shows at the foot
        d = f"M{shift - 720} {top}" + "".join(f"q90 {-rise} 180 0 t180 0" for _ in range(7)) + f"V{foot}H{shift - 720}Z"
        return f"<g class='{kind}'><path d='{d}' style='fill:{role(fill)}' opacity='{opacity}'/></g>"
    return wave(y - 26, 30, "sky", -60, "back", .55) + wave(y - 10, 26, "ice", -200, "drift", .9) + wave(y + 6, 22, "white", -330, "back", foot=high + 40)


SKY = f"<linearGradient id='sky' x1='0' y1='0' x2='.35' y2='1'><stop offset='0' style='stop-color:{role('deep')}'/><stop offset='1' style='stop-color:{role('blue')}'/></linearGradient>"


def chrome():
    return mark(M, 22, .95) + words(W - M, 43, "Concept with sample data, November 2026", "small", "on-blue", anchor="end")


def title(y, one, two):
    """The answer, in two lines, both computed."""
    return f"<g class='up'>{words(M - 1, y, T(one), 'head', 'white')}</g><g class='up' style='animation-delay:.12s'>{words(M - 1, y + 44, T(two), 'head', 'white')}</g>"


def stage(high, edge, body, variables="", defs=""):
    return svg(W, high, f"<defs>{SKY}<clipPath id='all'><rect width='{W}' height='{high}'/></clipPath>{defs}</defs><g clip-path='url(#all)'><rect width='{W}' height='{edge + 16}' fill='url(#sky)'/>{body}</g>", variables)


def section(x, y, w, text, note=None):
    """Title of an open block: the short rule under it is the one the airline's site uses."""
    return words(x, y, text, "title", "blue") + box(x, y + 9, 32, 3, "yellow", "mark") + (words(x + w, y, note, "small", "muted", anchor="end") if note else "")


def key(x, y, fill, label, ink="on-blue"):
    return f"<circle cx='{x + 5}' cy='{y - 4}' r='5' style='fill:{role(fill)}'/>" + words(x + 16, y, label, "small", ink)


# Overview -------------------------------------------------------------------
_worst = 'VAR __w = TOPN ( 1, ADDCOLUMNS ( FILTER ( ALL ( Route ), CONTAINSSTRING ( __names, Route[Route] ) ), "@rate", [On-time rate] ), [@rate], ASC, Route[Order], ASC ) VAR __city = MINX ( __w, Route[City] ) VAR __from = MINX ( __w, Route[Base] ) VAR __rate = MINX ( __w, [@rate] ) '
NAMED = 'VAR __names = CONCATENATEX ( VALUES ( Route[Route] ), Route[Route], " " ) '
HERO = stage(616, 566, f"""<circle cx='985' cy='312' r='420' fill='url(#halo)'/>
<g style='stroke:{role('coast')};fill:none' stroke-linecap='round' stroke-width='2' opacity='.55'>{"".join(f"<path class='flow' pathLength='100' stroke-dasharray='{a} {100 - a}' d='M{x} {y}h{w}' style='animation-duration:{t}s'/>" for x, y, w, a, t in ((560, 130, 880, 9, 6.5), (520, 226, 920, 6, 5.2), (600, 440, 840, 10, 7.4)))}</g><g class='pop'><circle cx='985' cy='312' r='196' style='fill:{role('yellow')}'/></g>
{chrome()}{title(176, f'{pct("[On-time rate]")} & " of flights left on time."', '__city & " needs help first."')}
<g class='up' style='animation-delay:.24s'>{words(M, 258, T(f'"From " & __from & ", only " & {pct("__rate")} & " of " & __city & " flights were on time."'), "lead", "on-blue")}</g>
<g class='up' style='animation-delay:.34s'><text x='{M - 2}' y='368' class='hero' style='fill:{role('yellow')}'>{I("[Flights]")}</text>{words(M, 394, "flights in the month", "body", "on-blue")}<text x='{M + 188}' y='368' class='hero' style='fill:{role('white')}'>{I("COUNTROWS ( ALL ( Route ) )")}</text>{words(M + 190, 394, "routes in this sample", "body", "on-blue")}</g>""",
    NAMED + _worst, f"<radialGradient id='halo'><stop offset='.4' style='stop-color:{role('sky')};stop-opacity:.75'/><stop offset='1' style='stop-color:{role('sky')};stop-opacity:0'/></radialGradient>")

DAYS = "ALL ( 'Calendar'[Date] )"


def spark(x, y, w, h, measure, hue, id):
    """Daily line with a soft area. Scaled from its lowest to its highest day."""
    px, py = f"{x} + {w} * ( DAY ( 'Calendar'[Date] ) - 1 ) / 29", f"{y + h} - {h} * DIVIDE ( {measure} - __lo{id}, __hi{id} - __lo{id}, 0.5 )"
    pts = each(DAYS, f"{S(chr(73) + chr(70) + " ( DAY ( 'Calendar'[Date] ) = 1, " + chr(34) + "M" + chr(34) + ", " + chr(34) + "L" + chr(34) + " )")}{N(px)} {N(py)}", "'Calendar'[Date]")
    return (f"VAR __lo{id} = MINX ( {DAYS}, {measure} ) VAR __hi{id} = MAXX ( {DAYS}, {measure} ) VAR __end{id} = {y + h} - {h} * DIVIDE ( CALCULATE ( {measure}, 'Calendar'[Date] = __last ) - __lo{id}, __hi{id} - __lo{id}, 0.5 ) ",
            f"<g class='fade' style='animation-delay:.7s'><path d='{pts}L{x + w} {y + h + 8}L{x} {y + h + 8}Z' style='fill:{role(hue)}' opacity='.1'/></g><path class='draw' d='{pts}' pathLength='100' stroke-dasharray='100' style='fill:none;stroke:{role(hue)}' stroke-width='2.5' stroke-linejoin='round' stroke-linecap='round'/>"
            f"<circle class='pop' cx='{x + w}' cy='{N(f'__end{id}')}' r='4.5' style='fill:{role('white')};stroke:{role(hue)};animation-delay:1.1s' stroke-width='2.5'/>")


_cw = (W - 2 * M - 3 * GAP) / 4
_cx = [round(M + i * (_cw + GAP)) for i in range(4)]
_v1, _s1 = spark(_cx[0], 144, 300, 78, "[On-time rate]", "blue", 1)
_v2, _s2 = spark(_cx[1], 144, 300, 78, "[Load factor]", "blue", 2)
# Passengers by base, longest bar first by position: Tunis, Monastir, Djerba.
_by = 'SWITCH ( Route[Base], "Tunis", 0, "Monastir", 1, 2 )'
_s3 = each("ALL ( Route[Base] )", words(_cx[2], N(f"158 + 32 * {_by}"), T("Route[Base]"), "small", "muted") + f"<rect class='wide' x='{_cx[2] + 64}' y='{N(f'147 + 32 * {_by}')}' width='{N('170 * DIVIDE ( [Passengers], __top )')}' height='14' rx='{RADIUS['bar']}' style='fill:{tone('Route[Base] = ' + chr(34) + 'Tunis' + chr(34), 'blue', 'subtle')};{after(f'0.1 * {_by}')}'/>" + words(_cx[2] + 304, N(f"158 + 32 * {_by}"), I("[Passengers]"), "small", "ink", True, "end"))
_fact = lambda i, name, value, unit, note, hue="ink": section(_cx[i], 22, _cw, name) + f"<text x='{_cx[i] - 1}' y='86' class='hero' style='fill:{role('blue')};font-size:44px'>{value}<tspan class='lead' dx='{0 if unit == "%" else 6}' letter-spacing='0' style='fill:{role('muted')}'>{unit}</tspan></text>" + words(_cx[i], 112, T(note), "body", hue)
_bars = each("ALL ( Delay[Minutes] )", f"<g class='rise' style='{after('0.06 * Delay[Minutes] / 15')}'>" + box(N(f"{_cx[3]} + Delay[Minutes] / 15 * 43"), N("230 - 3 - 84 * DIVIDE ( [Late flights], __all )"), 34, N("3 + 84 * DIVIDE ( [Late flights], __all )"), tone("Delay[Minutes] = 45", "red", "subtle"), "bar") + "</g>" + words(N(f"{_cx[3]} + 17 + Delay[Minutes] / 15 * 43"), 248, I("Delay[Minutes]"), "cap", "muted", anchor="middle"))
FACTS = svg(W, 288, f"""{_fact(0, "On time", I("100 * [On-time rate]"), "%", '"Worst day " & FORMAT ( MINX ( __bad, ' + "'Calendar'[Date]" + ' ), "d mmm", "en-US" ) & ", " & ' + pct("MINX ( __bad, [@r] )") + ' & " on time"')}{_s1}
{_fact(1, "Seats filled", I("100 * [Load factor]"), "%", num("[Passengers]") + ' & " of " & ' + num("[Seats offered]") + ' & " seats"')}{_s2}
{_fact(2, "Passengers", I("[Passengers]"), "", pct("[Passenger growth]", "+0.0%;-0.0%") + ' & " on the same month last year"')}{_s3}
{_fact(3, "After a 45 minute late start", I("CALCULATE ( [Late flights], Delay[Minutes] = 45 )"), T('"of " & __all & " flights run late"'), '"Late flights by minutes lost at dawn"')}{_bars}
{"".join(words(x, 248, "1 Nov", "cap", "muted") + words(x + 300, 248, "30 Nov", "cap", "muted", anchor="end") for x in _cx[:2])}
{"".join(line(x - GAP / 2, 12, x - GAP / 2, 248) for x in _cx[1:])}""",
    f"""VAR __bad = TOPN ( 1, ADDCOLUMNS ( {DAYS}, "@r", [On-time rate] ), [@r], ASC, 'Calendar'[Date], ASC ) VAR __all = COUNTROWS ( ALL ( Legs ) ) VAR __last = MAXX ( {DAYS}, 'Calendar'[Date] ) VAR __top = MAXX ( ALL ( Route[Base] ), [Passengers] ) """ + _v1 + _v2)


# Network --------------------------------------------------------------------
ON = "CONTAINSSTRING ( __names, Route[Route] )"
HUE = S(f'IF ( [On-time rate] >= {GOOD}, "{role("ice")}", IF ( [On-time rate] >= {WATCH}, "{role("yellow")}", "{role("coral")}" ) )')
_arc = f"M{N('Route[Base x]')} {N('Route[Base y]')}Q{N('Route[Bend x]')} {N('Route[Bend y]')} {N('Route[City x]')} {N('Route[City y]')}"
_road = f"#r{N('Route[Order]')}"  # each route is drawn once and used by its glow, its line and its planes
_late = "0.05 * Route[Order]"
PLANE = "<path id='plane' transform='scale(.82)' d='M9 0 C9 -1 7.5 -1.3 6 -1.3 H2.2 L-2.4 -7.6 H-4.2 L-2 -1.3 H-5.4 L-7.2 -3.6 H-8.6 L-7.6 0 L-8.6 3.6 H-7.2 L-5.4 1.3 H-2 L-4.2 7.6 H-2.4 L2.2 1.3 H6 C7.5 1.3 9 1 9 0 Z'/>"
_time = N("3 + Route[Distance] / 42")


def _fly(begin, home=False):
    way = "keyPoints='1;0' keyTimes='0;1' calcMode='linear' rotate='auto-reverse'" if home else "rotate='auto'"
    return (f"<g opacity='0'><use href='#plane'/><animateMotion dur='{_time}s' begin='{N(begin)}s' repeatCount='indefinite' {way}><mpath href='{_road}'/></animateMotion>"
            f"<animate attributeName='opacity' values='0;1;1;0' keyTimes='0;.12;.88;1' dur='{_time}s' begin='{N(begin)}s' repeatCount='indefinite'/></g>")


WORLD = svg(W, 600, f"""<defs>{SKY}<path id='land' d='{MAP['land']}'/><linearGradient id='top' x2='0' y2='1'><stop offset='.35' style='stop-color:{role('deep')}'/><stop offset='1' style='stop-color:{role('deep')};stop-opacity:0'/></linearGradient><linearGradient id='fade'><stop offset='.22' style='stop-color:{role('deep')}'/><stop offset='.46' style='stop-color:{role('deep')};stop-opacity:0'/></linearGradient></defs><clipPath id='wet'><rect width='{W}' height='572'/></clipPath><g clip-path='url(#wet)'><rect width='{W}' height='600' fill='url(#sky)'/>
<g transform='scale(.5)' style='stroke-linejoin:round'><use href='#land' style='fill:none;stroke:{role('coast')}' stroke-width='16' opacity='.1'/><use href='#land' style='fill:none;stroke:{role('coast')}' stroke-width='7' opacity='.16'/><use href='#land' style='fill:{role('land')};stroke:{role('coast')}' stroke-width='1.6'/>
<path d='{MAP['borders']}' style='fill:none;stroke:{role('coast')}' stroke-width='1.2' opacity='.5'/><path d='{MAP['countries']['Tunis']}' style='fill:{role('sky')};stroke:{role('ice')}' stroke-width='2.4'/></g><rect width='{W}' height='600' fill='url(#fade)' opacity='.9'/><rect width='{W}' height='130' fill='url(#top)' opacity='.85'/></g>""")
ROUTES = svg(W, 600, f"""<defs>{PLANE}{each("ALL ( Route )", f"<path id='{_road[1:]}' d='{_arc}' pathLength='100'/>")}</defs>
<g style='fill:none;stroke-linecap:round'>{each("ALL ( Route )", when(ON, f"<use class='fade' href='{_road}' style='stroke:{HUE};{after('0.8 + ' + _late)}' stroke-width='{N('5 + 1.6 * __daily')}' opacity='.16'/>") + f"<use class='{when(ON, 'draw')}' href='{_road}' stroke-dasharray='100' style='stroke:{when(ON, HUE, role('coast'))};{after(_late)}' stroke-width='{when(ON, N('1.1 + 0.6 * __daily'), '1')}' opacity='{when(ON, '1', '.35')}'/>".replace("__daily", "[Flights] / 30"), f"IF ( {ON}, 10000, 0 ) - 1000 * [On-time rate]").replace("__daily", "[Flights] / 30")}</g>
<g stroke-width='3' stroke-linejoin='round' style='stroke:{role('deep')};stroke-opacity:.75;paint-order:stroke'>{each("ALL ( Route )", when("Route[Named] = 1", f"<circle class='pop' cx='{N('Route[City x]')}' cy='{N('Route[City y]')}' r='4' style='fill:{role('white')};stroke:none;{after('0.4 + ' + _late)}'/><text x='{N('Route[Label x]')}' y='{N('Route[Label y]')}' class='body b' text-anchor='{S('Route[Anchor]')}' style='fill:{role('white')}'>{T('Route[City]')}</text>"), "Route[Order]")}</g>
{each("ALL ( Route )", when("Route[Route] = __worst", f"<circle class='ping' cx='{N('Route[City x]')}' cy='{N('Route[City y]')}' r='13' style='fill:none;stroke:{role('coral')}' stroke-width='2.5'/><circle cx='{N('Route[City x]')}' cy='{N('Route[City y]')}' r='6.5' style='fill:{role('coral')};stroke:{role('white')}' stroke-width='2'/>"))}
<g style='fill:{role('white')}'>{each("ALL ( Route )", when(ON, _fly("1.2 + 0.43 * Route[Order]") + when("[Flights] > 30", _fly("2.4 + 0.57 * Route[Order]", True))))}</g>
{"".join(f"<g transform='translate({MAP['at'][b][0]} {MAP['at'][b][1]})'><circle class='ping' r='10' style='fill:none;stroke:{role('yellow')};animation-delay:{i * .6:.1f}s' stroke-width='1.5'/><circle r='7' style='fill:{role('yellow')};stroke:{role('deep')}' stroke-width='2'/></g>" + words(MAP['at'][b][0] + 15, MAP['at'][b][1] + {'Tunis': 13, 'Monastir': 11, 'Djerba': 5}[b], b, "body", "yellow", True) for i, b in enumerate(("Tunis", "Monastir", "Djerba")))}
{chrome()}{title(150, '__line1', '__line2')}<g class='up' style='animation-delay:.24s'>{words(M, 230, T('__line3'), "lead", "on-blue")}</g>
{words(M, 290, "Departures from", "small", "on-blue")}{box(M, 300, 324, 44, "tray", "tile")}
<g class='up' style='animation-delay:.34s'><text x='{M - 2}' y='430' class='hero' style='fill:{role('white')}'>{I("100 * [On-time rate]")}<tspan class='num'>%</tspan></text>{words(M + 138, 412, "on time", "body", "on-blue")}{words(M + 138, 430, T(num('[Flights]') + ' & " flights"'), "body", "on-blue")}</g>
{key(M, 478, "ice", "88% or more")}{key(M + 116, 478, "yellow", "80 to 88%")}{key(M + 216, 478, "coral", "under 80%")}""",
    NAMED + _worst + 'VAR __worst = MINX ( __w, Route[Route] ) VAR __base = SELECTEDVALUE ( Route[Base], "" ) VAR __n = COUNTROWS ( VALUES ( Route[Route] ) ) '
    f'VAR __good = COUNTROWS ( FILTER ( VALUES ( Route[Route] ), [On-time rate] >= {GOOD} ) ) + 0 VAR __line1 = __city & " is the route" VAR __line2 = "to fix" & IF ( __base = "", " first.", " from " & __base & "." ) '
    f'VAR __line3 = IF ( __base = "", "From " & __from & ", ", "Only " ) & {pct("__rate")} & " on time. " & __good & " of " & __n & " routes are on target."')
NET = svg(W, 300, section(M, 22, 900, "Every route, most late first", T('__n & IF ( __base = "", " routes from three bases", " routes from " & __base )')) + section(M + 940, 22, 420, "On time by day", T('"worst " & FORMAT ( MINX ( __bad, ' + "'Calendar'[Date]" + ' ), "d mmm", "en-US" ) & ", " & ' + pct("MINX ( __bad, [@r] )"))) + line(M + 920, 12, M + 920, 276),
          f"""VAR __base = SELECTEDVALUE ( Route[Base], "" ) VAR __n = COUNTROWS ( VALUES ( Route[Route] ) ) VAR __bad = TOPN ( 1, ADDCOLUMNS ( {DAYS}, "@r", [On-time rate] ), [@r], ASC, 'Calendar'[Date], ASC ) """)
CW, CH = 208, 16
_rate, _day = "DIVIDE ( Daily[Flights on time], Daily[Flights flown], 0 )", "DAY ( Daily[Date] )"
STRIP = svg(CW, CH, each("Daily", f"<rect class='rise' x='{N(f'6.9 * ( {_day} - 1 ) + 1')}' y='1' width='5.4' height='14' rx='{RADIUS['mark']}' style='fill:" + S(f'IF ( {_rate} >= 1, "{role("ice")}", IF ( {_rate} >= 0.5, "{role("yellow")}", "{role("red")}" ) )') + f";{after(f'0.015 * {_day}')}'/>", "Daily[Date]"), test="NOT ISBLANK ( [Flights] )")


# Rotations ------------------------------------------------------------------
X0, PX, Y0, ROW = 168, 1.1, 256, 43  # minute 300 sits at X0
_at = f"{X0} + {PX} * ( Legs[Departs] - 300 )"
_wide = f"{PX} * Legs[Minutes]"
_lost = "MAX ( 0, __d - Legs[Recovered] )"
_y = f"{Y0} + {ROW} * ( Legs[Line order] - 1 )"
_hue = S(f'IF ( {_lost} > 45, "{role("coral")}", IF ( {_lost} > 15, "{role("yellow")}", "{role("ice")}" ) )')
_plan = when(f"{_lost} > 0", f"<rect x='{N(_at)}' y='{N(_y)}' width='{N(_wide)}' height='26' rx='{RADIUS['control']}' style='fill:none;stroke:{role('coast')}' stroke-dasharray='3 3'/>")
_leg = (f"<g class='slide' style='--from:{N(f'0 - {PX} * {_lost}')}px;{after('0.05 * Legs[Line order] + 0.12 * Legs[Leg]')}'><rect x='{N(f'{_at} + {PX} * {_lost}')}' y='{N(_y)}' width='{N(_wide)}' height='26' rx='{RADIUS['control']}' style='fill:{_hue}'/>"
        f"<text x='{N(f'{_at} + {PX} * {_lost} + {_wide} / 2')}' y='{N(f'{_y} + 17.5')}' class='small b' text-anchor='middle' style='fill:{role('ink')}'>{T('Legs[From]')}<tspan dx='9'>{T('Legs[To]')}</tspan></text></g>")
_hours = "".join(line(X0 + PX * (h * 60 - 300), Y0 - 14, X0 + PX * (h * 60 - 300), Y0 + 6 * ROW - 8, "land") + words(X0 + PX * (h * 60 - 300), Y0 - 22, f"{h}:00", "cap", "on-blue", anchor="middle") for h in range(6, 24, 2))
DAY = stage(604, 566, f"""{chrome()}{title(142, '__line1', '__line2')}
{words(932, 124, "First departure late by, minutes", "small", "on-blue")}{box(932, 134, 468, 44, "tray", "tile")}
{_hours}{each("ALL ( Legs[Line order] )", words(M, N(f"{Y0 + 12} + {ROW} * ( Legs[Line order] - 1 )"), "Aircraft " + I("Legs[Line order]"), "body", "white", True) + words(M, N(f"{Y0 + 27} + {ROW} * ( Legs[Line order] - 1 )"), T("MINX ( FILTER ( ALL ( Legs ), Legs[Line order] = __o ), Legs[Base] )").replace("__o", "EARLIER_O"), "cap", "on-blue"))}
{each("ALL ( Legs )", _plan)}{each("ALL ( Legs )", _leg)}
{key(932, 204, "ice", "on time")}{key(1010, 204, "yellow", "16 to 45 min late")}{key(1140, 204, "coral", "over 45 min late")}<rect x='1270' y='193.5' width='22' height='12' rx='3' style='fill:none;stroke:{role('ice')}' stroke-dasharray='3 3'/>{words(1300, 204, "planned", "small", "on-blue")}""",
    f'VAR __d = {DELAY} VAR __late = [Late flights] VAR __all = COUNTROWS ( ALL ( Legs ) ) VAR __line1 = IF ( __d = 0, "Every aircraft leaves on time.", "Lose " & __d & " minutes at dawn," ) '
    f'VAR __line2 = IF ( __d = 0, "Pick a delay to see it spread.", IF ( __late = 0, "and the day still runs on time.", "and " & __late & " of " & __all & " flights run late." ) )')
# The base name of a line is read in the row context of the line, so no variable from outside is needed.
DAY = DAY.replace('MINX ( FILTER ( ALL ( Legs ), Legs[Line order] = EARLIER_O ), Legs[Base] )', '[Line base]')
ROT = svg(W, 300, section(M, 22, 420, "Passengers late by flight of the day", T(num("[Passengers late]") + ' & " in total"')) + section(M + 460, 22, 470, "When each aircraft recovers") + section(M + 970, 22, 390, "What each delay costs", "late flights")
          + line(M + 440, 12, M + 440, 276) + line(M + 950, 12, M + 950, 276)
          + each("ALL ( Delay[Minutes] )", f"<g class='rise' style='{after('0.05 * Delay[Minutes] / 15')}'>" + box(N("1010 + Delay[Minutes] / 15 * 56"), N("240 - 2 - 160 * DIVIDE ( [Late flights], __all )"), 44, N("2 + 160 * DIVIDE ( [Late flights], __all )"), tone("Delay[Minutes] = __d", "red", "ice"), "bar") + "</g>"
                 + words(N("1032 + Delay[Minutes] / 15 * 56"), N("230 - 160 * DIVIDE ( [Late flights], __all )"), I("[Late flights]"), "body", tone("Delay[Minutes] = __d", "red-strong", "ink"), True, "middle") + words(N("1032 + Delay[Minutes] / 15 * 56"), 258, I("Delay[Minutes]"), "small", "muted", anchor="middle"))
          + words(1200, 276, "minutes lost at the first departure", "cap", "muted", anchor="middle"), f"VAR __d = {DELAY} VAR __all = COUNTROWS ( ALL ( Legs ) ) ")


# Cabin ----------------------------------------------------------------------
CABIN = stage(604, 566, f"""{chrome()}{title(142, '__line1', '__line2')}
{box(M, 212, 324, 44, "tray", "tile")}
{key(M, 506, "coral", "sold under 60% of days")}{key(M + 178, 506, "yellow", "60 to 75%")}{key(M + 280, 506, "ice", "75 to 85%")}{key(M + 382, 506, "sky", "85% or more")}{words(W - M, 506, "Drag to turn, click a seat to filter", "small", "on-blue", anchor="end")}""",
    'VAR __w = TOPN ( 1, ADDCOLUMNS ( ALL ( Seats[Position] ), "@o", [Seat occupancy], "@gap", [Revenue gap] ), [@o], ASC ) VAR __gap = MINX ( __w, [@gap] ) VAR __one = SELECTEDVALUE ( Seats[Position], "" ) '
    f'VAR __line1 = IF ( __one = "", MINX ( __w, Seats[Position] ), __one ) & " seats sell " & {pct("IF ( __one = " + chr(34) * 2 + ", MINX ( __w, [@o] ), [Seat occupancy] )")} & " of their days," '
    f'VAR __money = IF ( __one = "", __gap, [Revenue gap] ) VAR __line2 = "TND " & {num("ABS ( __money )")} & IF ( __money < 0, " under", " over" ) & " target."')
CHAIR = "M20 0 H68 Q78 0 79 10 L83 84 Q88 86 88 94 V122 Q88 132 78 132 H74 V142 Q74 148 68 148 H20 Q14 148 14 142 V132 H10 Q0 132 0 122 V94 Q0 86 5 84 L9 10 Q10 0 20 0 Z"
_level = "( 148 * [Seat occupancy] )"
SEAT = svg(W, 300, "<defs><clipPath id='chair'><path d='" + CHAIR + "'/></clipPath></defs>" + section(M, 22, 420, "Where you sit decides it", "share of days sold") + section(M + 460, 22, 500, "Share sold by row, front to back", "target 80%") + section(M + 1000, 22, 360, "Hardest seats to sell")
           + line(M + 440, 12, M + 440, 276) + line(M + 980, 12, M + 980, 276)
           + each("ALL ( Seats[Position] )", f"<g transform='translate({N('SWITCH ( Seats[Position], ' + chr(34) + 'Window' + chr(34) + ', 56, ' + chr(34) + 'Middle' + chr(34) + ', 196, 336 )')} 62)' opacity='{S('IF ( CONTAINSSTRING ( __places, Seats[Position] ), ' + chr(34) + '1' + chr(34) + ', ' + chr(34) + '.3' + chr(34) + ' )')}'><g clip-path='url(#chair)'><rect width='88' height='148' style='fill:{role('pale')}'/>"
                  f"<rect class='rise' y='{N('148 - ' + _level)}' width='88' height='{N(_level)}' style='fill:{tone('[Seat occupancy] < 0.75', 'yellow', 'blue')}'/><path d='M12 92 H76' style='fill:none;stroke:{role('white')}' stroke-width='3' opacity='.7'/></g><path d='{CHAIR}' style='fill:none;stroke:{role('line')}'/>"
                  f"<text x='44' y='124' class='num' text-anchor='middle' style='font-size:26px;fill:{tone('[Seat occupancy] < 0.75', 'ink', 'white')}'>{I('100 * [Seat occupancy]')}%</text>" + words(44, 176, T("Seats[Position]"), "lead", "ink", True, "middle") + words(44, 195, I("[Weak seats]") + " of " + I("[Seat count]") + " weak", "small", "muted", anchor="middle") + "</g>")
           + words(M, 276, "A weak seat sells under 60% of its days.", "cap", "muted"),
           'VAR __places = CONCATENATEX ( VALUES ( Seats[Position] ), Seats[Position], " " ) ')

SEA = svg(W, 100, sea(50, 100))
CARDS = {"Card sea": SEA, "Card overview": HERO, "Card facts": FACTS, "Card world": WORLD, "Card routes": ROUTES, "Card network titles": NET, "Card days cell": STRIP, "Card day": DAY, "Card rotation costs": ROT, "Card cabin": CABIN, "Card seats": SEAT}

# The aircraft wears the airline's colours. The paint reaches the packaged visual as a setting, so the visual itself stays neutral.
_art = lambda parts, colors, frame, at: {"box": frame, "paths": [{"d": p["d"], "color": colors[p["part"]], "move": p["move"]} for p in LOGO["paths"] if p["part"] in parts], "at": at}
LIVERY = {"accent": "#0A2550", "white": True, "tail": _art(("sun", "wave"), {"sun": "#F6CB2D", "wave": "#1272BE"}, [-1, -1, 60, 35], [22.1, 4.5, 4.7]), "side": _art(("word",), {"word": "#1B4FA3"}, [53, 8, 139, 25], [-21.8, -.55, 19.4])}
PALETTE = {"teal": "#1E86D6", "soft": "#A9D2F2", "amber": "#FECA3A", "red": "#F0563F", "quiet": "#D5E1EE", "ink": "#0A2550", "plate": "#FFFFFF", "muted": "#566982", "edge": "#DCE5F0", "wire": "#C9DDF3"}


def page(b, name, grid):
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["surface"]
    return p


def waves(b, p, edge):
    picture(b, p, "Card sea", (0, edge - 50, W, 100), "", 0)


def chrome_tabs(b, p):
    """Native page tabs on the stage. The chosen one is a white tab with blue text, as on the airline's booking panel."""
    n = Native(b, p)
    n.tabs((500, 20, 440, 36), len(NAMES))
    o, lit = p.visuals[-1]["visual"]["objects"], b.lit
    o["shape"][0]["properties"]["rectangleRoundedCurve"] = lit("14L")
    for part in o["fill"] + o["text"]:
        if part.get("selector", {}).get("id") == "selected":
            part["properties"].update({"fillColor": n.fixed("white")} if "fillColor" in part["properties"] else {"fontColor": n.fixed("blue")})
    return n


def open_table(b, p):
    """Restyle the last table: no band, a thin rule under each row."""
    o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
    o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("muted"), backColor=n.fixed("surface"))
    o["grid"][0]["properties"].update(gridHorizontal=b.lit("true"), gridHorizontalColor=n.fixed("line"), gridHorizontalWeight=b.lit("1D"))


def aircraft(b, p, key, at, guid, view, alt):
    m = b.measure
    roles = {"Seat": b.projection("Column", "Seats", "Seat", True), "Share": m("Seat occupancy"), "Revenue": m("Seat revenue"), "Everything": m("Cabin plan")}
    text = lambda o: b.lit("'" + json.dumps(o, separators=(",", ":")) + "'")
    p.add(key, at, {"visualType": guid, "query": {"queryState": {r: {"projections": [x]} for r, x in roles.items()}}, "objects": {"look": [{"properties": {"view": b.lit(f"'{view}'"), "palette": text(PALETTE), "livery": text(LIVERY)}}]}, "visualContainerObjects": Native(b, p).bare(alt)})


def pages(b, grid, guids):
    guid = guids["cabin"]
    col, m, out = lambda t, c: b.projection("Column", t, c), b.measure, []
    p = page(b, "Overview", grid)
    picture(b, p, "Card overview", (0, 0, W, 616), "Share of flights that left on time and the city to fix first", 0)
    waves(b, p, 566)
    aircraft(b, p, "aircraft", (400, 76, 1040, 486), guid, "flight", "Airbus A320 in Nouvelair colours")
    chrome_tabs(b, p)
    picture(b, p, "Card facts", (0, 612, W, 288), "Punctuality, seats filled, passengers and the effect of a late first flight", 0)
    out.append(p)

    p = page(b, "Network", grid)
    picture(b, p, "Card world", (0, 0, W, 600), "Map of Europe and the western Mediterranean", 0)
    picture(b, p, "Card routes", (0, 0, W, 600), "Punctuality of each route from Tunis, Monastir and Djerba", 0)
    waves(b, p, 556)
    n = chrome_tabs(b, p)
    slicer(b, p, "base", (M + 5, 305, 314, 34), "Route", "Base", count=3, size=10, radius=RADIUS["control"])
    picture(b, p, "Card network titles", (0, 600, W, 300), "Titles of the table and the chart", 0)
    n.table("routes", (M - 8, 644, 908, 240), [(col("Route", "City"), "To", 110, {"left": True}), (col("Route", "Base"), "From", 90, {"left": True}), (m("On-time rate"), "On time", 76, {"color": "Color on time"}), (m("Card days cell"), "30 days, 1 to 30 November", 224, {"left": True}),
             (m("Flights"), "Flights", 66), (m("Passengers"), "Passengers", 92), (m("Passenger growth"), "On last year", 96, {"color": "Color growth"}), (m("Load factor"), "Seats filled", 92)], (m("On-time rate"), "Ascending"), "Punctuality and passengers for each route", image=(CW, CH))
    open_table(b, p)
    n.chart("ontime", (M + 940, 644, 420, 236), "lineChart", col("Calendar", "Date"), m("On-time rate"), "Color line", "On-time rate for each day with the 88% target", line=(GOOD, "Target 88%"), span=(0, 1))
    out.append(p)

    p = page(b, "Rotations", grid)
    picture(b, p, "Card day", (0, 0, W, 604), "Planned and expected time of every flight of six aircraft", 0)
    waves(b, p, 566)
    n = chrome_tabs(b, p)
    slicer(b, p, "delay", (937, 139, 458, 34), "Delay", "Minutes", 45, count=7, size=10, radius=RADIUS["control"])
    picture(b, p, "Card rotation costs", (0, 600, W, 300), "Late flights for each length of delay", 0)
    n.chart("legs", (M, 644, 420, 236), "columnChart", col("Legs", "Leg"), m("Passengers late"), "Color leg bar", "Passengers on late flights, by flight of the day", axis="Categorical")
    n.table("lines", (M + 452, 644, 486, 236), [(col("Legs", "Line"), "Aircraft", 84, {"left": True}), (col("Legs", "Base"), "Base", 80, {"left": True}), (m("Planned flights"), "Flights", 58), (m("Late flights"), "Late", 50, {"color": "Color late"}), (m("Passengers late"), "Passengers late", 110), (m("Back on time"), "Back on time", 118)], (m("Late flights"), "Descending"), "Late flights and recovery for each aircraft")
    open_table(b, p)
    out.append(p)

    p = page(b, "Cabin", grid)
    picture(b, p, "Card cabin", (0, 0, W, 604), "Seat position that sells worst", 0)
    waves(b, p, 566)
    aircraft(b, p, "cabin", (0, 70, W, 452), guid, "cabin", "Open cabin with each of the 180 seats coloured by its share of days sold")
    n = chrome_tabs(b, p)
    slicer(b, p, "position", (M + 5, 217, 314, 34), "Seats", "Position", count=3, size=10, radius=RADIUS["control"])
    picture(b, p, "Card seats", (0, 600, W, 300), "Share of days sold for window, middle and aisle seats", 0)
    n.chart("rows", (M + 460, 644, 500, 236), "columnChart", col("Seats", "Row"), m("Seat occupancy"), "Color row bar", "Share of days sold for each row with the 80% target", line=(0.8, "Target 80%"), span=(0, 1), axis="Categorical")
    n.table("hardest", (M + 992, 644, 376, 236), [(col("Seats", "Seat"), "Seat", 60, {"left": True}), (col("Seats", "Position"), "Position", 90, {"left": True}), (m("Seat occupancy"), "Sold", 70), (m("Bar sold"), " ", 130, {"bar": "yellow", "left": True})], (m("Seat occupancy"), "Ascending"), "Seats with the lowest share of days sold")
    open_table(b, p)
    out.append(p)
    return out
