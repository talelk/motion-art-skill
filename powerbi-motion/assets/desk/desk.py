"""Measures and page for the Connections desk edition: one SVG panel per image visual, all numbers from the model.

{{n: expr}} writes a coordinate, {{i: expr}} a whole number with separators, {{t: expr}} escaped text, {{s: expr}} raw SVG.
"""
import math
import re

INK, TEAL, AMBER, RED, MUTED, LINE, GROUND, PALE = "#12343F", "#1B7683", "#F09A1A", "#D8392B", "#526C75", "#D5DFE2", "#E8EEEF", "#B9CDD3"
TAG = re.compile(r"\{\{(\w): (.*?)\}\}", re.S)
WRAP = {"n": "KR.Svg.Num ( 0 + ( {} ) )", "i": 'FORMAT ( 0 + ( {} ), "#,0", "en-US" )', "t": "KR.Svg.Text ( {} )", "s": "{}"}


def text(template):
    """Turn a template into a DAX text expression."""
    out, at = [], 0
    for m in TAG.finditer(template):
        out += [f'"{template[at:m.start()]}"'] if m.start() > at else []
        out.append(WRAP[m[1]].format(m[2].strip()))
        at = m.end()
    out += [f'"{template[at:]}"'] if at < len(template) else []
    return " & ".join(out)


def each(table, template, order=None):
    template = template.replace("\n", "")
    return f'CONCATENATEX ( {table}, {text(template)}, ""{f", {order}, ASC" if order else ""} )'


def grow(attribute, start, end, ms=700):
    return f"<animate attributeName='{attribute}' from='{start}' to='{end}' dur='{ms}ms' calcMode='spline' keyTimes='0;1' keySplines='.2 .7 .2 1' fill='freeze'/>"


def panel(w, h, body, variables="", plate="#FFFFFF", ink=INK, radius=14):
    back = f"<rect width='{w}' height='{h}' rx='{radius}' fill='{plate}'/>" if plate else ""
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' font-family='Segoe UI,Arial,sans-serif' fill='{ink}'>{back}" + body.replace("\n", "") + "</svg>")
    return f'{variables} VAR __svg = {text(svg)} RETURN "data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( __svg, "%", "%25" ), "#", "%23" )'.strip()


def t(x, y, s, size=13, color=None, weight=None, anchor=None):
    return f"<text x='{x}' y='{y}' font-size='{size}'" + (f" fill='{color}'" if color else "") + (f" font-weight='{weight}'" if weight else "") + (f" text-anchor='{anchor}'" if anchor else "") + f">{s}</text>"


def star(cx, cy, r):
    """Eight-pointed star, the motif on the aircraft tail."""
    return " ".join(f"{cx + (r if i % 2 == 0 else r * .765) * math.sin(math.pi * i / 8):.2f},{cy - (r if i % 2 == 0 else r * .765) * math.cos(math.pi * i / 8):.2f}" for i in range(16))


BASE = ("VAR __h = [Selected hold] VAR __all = COALESCE ( [Connecting passengers], 0 ) VAR __missed = COALESCE ( [Missed at hold], 0 ) VAR __made = __all - __missed "
        "VAR __onboard = COALESCE ( SUM ( Departures[Onboard] ), 0 ) VAR __next = COALESCE ( SUM ( Departures[Downstream passengers] ), 0 ) VAR __buffer = MINX ( Departures, Departures[Buffer minutes] ) VAR __late = MAX ( 0, __h - __buffer )")

def brand(question):
    return panel(430, 56, f"""
<rect width='52' height='52' rx='13' y='2' fill='{INK}'/><polygon points='{star(26, 28, 17)}' fill='none' stroke='{AMBER}' stroke-width='2.2' stroke-linejoin='round'/><polygon points='{star(26, 28, 7.5)}' fill='#fff'/>
{t(66, 26, "Connections desk", 23, weight=700)}{t(66, 48, question, 14, MUTED)}""", plate=None)


ANSWER = panel(470, 56, f"""
<rect width='470' height='56' rx='28' fill='#fff'/><circle cx='28' cy='28' r='14' fill='{{{{s: IF ( __h = __best, "{TEAL}", "{AMBER}" )}}}}'/>
<path d='{{{{s: IF ( __h = __best, "M21.5 28.5 L26.5 33.5 L35 23.5", "M28 20.5 V30 M28 35 V35.2" )}}}}' fill='none' stroke='#fff' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/>
{t(54, 25, "{{t: __line1}}", 15.5, weight=700)}{t(54, 43, "{{t: __line2}}", 13, MUTED)}""",
    'VAR __h = [Selected hold] VAR __best = [Lowest-cost hold] VAR __save = [Cost without hold] - [Disruption cost] VAR __bestSave = [Cost without hold] - [Lowest cost] '
    'VAR __line1 = IF ( __h = __best, IF ( __h = 0, "Leave on time", "Wait " & __h & " minutes" ), "Better: " & IF ( __best = 0, "leave on time", "wait " & __best & " minutes" ) ) '
    'VAR __line2 = IF ( __h = __best, IF ( __h = 0, "No wait costs less than leaving now", "Lowest cost, saves " & FORMAT ( __save, "#,0", "en-US" ) & " MAD over leaving on time" ), "Would cost " & FORMAT ( [Disruption cost] - [Lowest cost], "#,0", "en-US" ) & " MAD less than " & IF ( __h = 0, "leaving on time", "a wait of " & __h & " minutes" ) )')

PERSON = "<g id='p'><circle cx='5.5' cy='4' r='3.7'/><path d='M0 21 V13.5 A5.5 5 0 0 1 11 13.5 V21 Z'/></g>"
BOARD = panel(296, 236, f"""<defs>{PERSON}</defs>
{t(20, 32, "Late connections who board", 14.5, weight=600)}
<text x='18' y='92' font-size='58' font-weight='700' letter-spacing='-1.5'>{{{{i: __made}}}}<tspan dx='8' font-size='19' font-weight='400' letter-spacing='0' fill='{MUTED}'>of {{{{i: __all}}}} people</tspan></text>
{{{{s: {each("GENERATESERIES ( 1, __all, 1 )", f"<use href='#p' x='{{{{n: 20 + MOD ( [Value] - 1, 13 ) * 19.8}}}}' y='{{{{n: 112 + INT ( ( [Value] - 1 ) / 13 ) * 28}}}}' fill='{{{{s: IF ( [Value] <= __made, &quot;{AMBER}&quot;, &quot;{RED}&quot; )}}}}'/>")}}}}}
{t(20, 217, "{{t: __note}}", 13, MUTED)}""".replace("&quot;", '"'),
    BASE + ' VAR __note = IF ( __missed = 0, "Everyone makes the flight", IF ( __missed = __all, "Nobody makes it without a wait", __missed & " need a new ticket" ) )')


def dots(n, y, color, cols=32, pitch=8.1):
    """n dots as two pattern-filled blocks, so 500 people cost two rectangles."""
    full = f"INT ( {n} / {cols} )"
    return (f"<g transform='translate(20 {{{{n: {y}}}}})' fill='url(#{color})'><rect width='{cols * pitch:.1f}' height='{{{{n: {full} * {pitch}}}}}'/>"
            f"<rect y='{{{{n: {full} * {pitch}}}}}' width='{{{{n: MOD ( {n}, {cols} ) * {pitch}}}}}' height='{pitch}'/></g>")


def pattern(name, color, opacity=1):
    return f"<pattern id='{name}' width='8.1' height='8.1' patternUnits='userSpaceOnUse'><circle cx='3.4' cy='3.4' r='2.75' fill='{color}' opacity='{opacity}'/></pattern>"


WAIT = panel(296, 316, f"""<defs>{pattern("a", TEAL)}{pattern("b", RED)}{pattern("c", PALE)}</defs>
{t(20, 32, "People who leave late instead", 14.5, weight=600)}
<text x='18' y='82' font-size='42' font-weight='700' letter-spacing='-1'>{{{{i: __delayed}}}}<tspan dx='8' font-size='13.5' font-weight='400' letter-spacing='0' fill='{MUTED}'>{{{{t: __per}}}}</tspan></text>
{t(20, 112, "{{i: __onboard}} on this flight{{t: __thisNote}}", 13, weight=600)}
{{{{s: IF ( __h > 0, {text(dots("__onboard", "122", "a"))}, {text(dots("__onboard", "122", "c"))} )}}}}
{{{{s: IF ( __next > 0, {text(t(20, "{{n: __y + 20}}", "{{i: __next}} on the next flight{{t: __nextNote}}", 13, weight=600))} & IF ( __late > 0, {text(dots("__next", "__y + 30", "b"))}, {text(dots("__next", "__y + 30", "c"))} ) )}}}}""",
    BASE + ' VAR __delayed = COALESCE ( [Passengers delayed], 0 ) VAR __per = IF ( __made = 0, "no wait, no delay", FORMAT ( DIVIDE ( __delayed, __made ), "0", "en-US" ) & " for each who boards" ) '
    'VAR __thisNote = IF ( __h > 0, ", " & __h & " min late", ", on time" ) VAR __nextNote = IF ( __late > 0, ", " & __late & " min late", ", on time" ) VAR __y = 122 + ( INT ( ( __onboard - 1 ) / 32 ) + 1 ) * 8.1')

# Decision panel. The button slicer sits under the columns and is their axis: nine columns of 30 units from x = 16.
TOP, FOOT = 190, 388
DECIDE = panel(304, 572, f"""
<text x='20' y='33' font-size='14.5' font-weight='600' fill='#fff'>{{{{t: IF ( __h = 0, "Cost of leaving on time", "Cost of a " & __h & " minute wait" )}}}}</text>
<text x='18' y='88' font-size='50' font-weight='700' letter-spacing='-1.4' fill='#fff'>{{{{i: __cost}}}}<tspan dx='7' font-size='17' font-weight='400' letter-spacing='0' fill='#A9C2C9'>MAD</tspan></text>
<text x='20' y='116' font-size='14.5' font-weight='600' fill='{{{{s: IF ( __change > 0, "#FF9B8C", "#FFC164" )}}}}'>{{{{t: __vs}}}}</text>
<rect x='20' y='140' width='10' height='10' rx='2' fill='#FF8371'/>{t(35, 149, "New tickets", 12.5, "#C9DADF")}<rect x='122' y='140' width='10' height='10' rx='2' fill='#5FB7C3'/>{t(137, 149, "Waiting and delay", 12.5, "#C9DADF")}
{{{{s: {each("ALL ( Hold[Minutes] )", "{{s: __COLUMN__}}", "Hold[Minutes]")}}}}}
<line x1='16' x2='288' y1='{{{{n: __y0}}}}' y2='{{{{n: __y0}}}}' stroke='#fff' stroke-opacity='.75' stroke-width='1.2' stroke-dasharray='3 4'/>
<text x='288' y='{{{{n: __y0 - 7}}}}' text-anchor='end' font-size='12' fill='#DCE8EB'>{{{{t: "Leaving on time"}}}}</text>
{t(20, 462, "New tickets", 13.5, "#C9DADF")}<text x='284' y='462' text-anchor='end' font-size='15' font-weight='600' fill='#fff'>{{{{i: __tickets}}}}</text>
<rect x='20' y='470' width='264' height='5' rx='2.5' fill='#244D59'/><rect x='20' y='470' width='{{{{n: 264 * DIVIDE ( __tickets, __max, 0 )}}}}' height='5' rx='2.5' fill='#FF8371'/>
{t(20, 502, "Waiting and delay", 13.5, "#C9DADF")}<text x='284' y='502' text-anchor='end' font-size='15' font-weight='600' fill='#fff'>{{{{i: __wait}}}}</text>
<rect x='20' y='510' width='264' height='5' rx='2.5' fill='#244D59'/><rect x='20' y='510' width='{{{{n: 264 * DIVIDE ( __wait, __max, 0 )}}}}' height='5' rx='2.5' fill='#5FB7C3'/>
<circle cx='25' cy='543' r='4.5' fill='#FFC164'/>{t(36, 548, "{{t: __advice}}", 13, "#C9DADF")}""",
    f'VAR __h = [Selected hold] VAR __cost = COALESCE ( [Disruption cost], 0 ) VAR __tickets = COALESCE ( [Rebooking cost], 0 ) VAR __wait = COALESCE ( [Holding cost], 0 ) VAR __zero = COALESCE ( [Cost without hold], 0 ) VAR __best = [Lowest-cost hold] '
    f'VAR __change = __cost - __zero VAR __max = MAXX ( ALL ( Hold[Minutes] ), [Disruption cost] ) VAR __y0 = {FOOT} - {FOOT - TOP} * DIVIDE ( __zero, __max, 0 ) '
    'VAR __vs = IF ( __h = 0, "The reference for every wait", FORMAT ( ABS ( __change ), "#,0", "en-US" ) & " MAD " & IF ( __change > 0, "more", "less" ) & " than on time" ) '
    'VAR __advice = IF ( __h = __best, "Lowest cost of all nine choices.", "Lowest cost: " & IF ( __best = 0, "leave on time", "wait " & __best & " minutes" ) & "." )', plate=INK, radius=18)
_scale = f"{FOOT - TOP} * DIVIDE ( {{}}, __max, 0 )"
_tick, _hold = _scale.format("[Rebooking cost]"), _scale.format("[Holding cost]")
_x = "16 + Hold[Minutes] / 5 * 30.4"
DECIDE = DECIDE.replace("__COLUMN__", text(
    f"<g opacity='{{{{s: IF ( Hold[Minutes] = __h, \"1\", \".42\" )}}}}'>"
    f"<rect x='{{{{n: {_x}}}}}' y='{{{{n: {FOOT} - {_hold}}}}}' width='27' height='{{{{n: {_hold}}}}}' fill='#5FB7C3'/>"
    f"<rect x='{{{{n: {_x}}}}}' y='{{{{n: {FOOT} - 2 - {_hold} - {_tick}}}}}' width='27' height='{{{{n: {_tick}}}}}' fill='#FF8371'/></g>"
    f"{{{{s: IF ( Hold[Minutes] = __best, {text(f'''<circle cx='{{{{n: {_x} + 13.5}}}}' cy='{{{{n: {FOOT} - 12 - {_hold} - {_tick}}}}}' r='4.5' fill='#FFC164'/>''')} )}}}}"))

# Bottom row: each inbound against the wait, the delay passed on, and tonight's other decisions.
INBOUND = panel(536, 196, f"""
{t(20, 30, "Minutes each inbound flight is short", 14.5, weight=600)}
{{{{s: {each("GENERATESERIES ( 0, 40, 10 )", "<line x1='{{n: 118 + 8.6 * [Value]}}' x2='{{n: 118 + 8.6 * [Value]}}' y1='46' y2='166' stroke='" + LINE + "'/><text x='{{n: 118 + 8.6 * [Value]}}' y='184' text-anchor='middle' font-size='12' fill='" + MUTED + "'>{{i: [Value]}}</text>")}}}}}
<rect x='118' y='46' width='{{{{n: 8.6 * __h}}}}' height='120' fill='{AMBER}' opacity='.13'>{grow("width", 0, "{{n: 8.6 * __h}}")}</rect>
{{{{s: {each("Connections", "{{s: __ROW__}}", "Connections[Minutes short]")}}}}}
<line x1='{{{{n: 118 + 8.6 * __h}}}}' x2='{{{{n: 118 + 8.6 * __h}}}}' y1='40' y2='166' stroke='{INK}' stroke-width='2'/>
<text x='516' y='30' text-anchor='end' font-size='13' fill='{MUTED}'>{{{{t: IF ( __h = 0, "No wait", "Wait of " & __h & " min" )}}}}</text>
<text x='516' y='184' text-anchor='end' font-size='12' fill='{MUTED}'>minutes</text>""", "VAR __h = [Selected hold]")
_color = f"IF ( Connections[Minutes short] <= __h, \"{AMBER}\", \"{RED}\" )"
_ry = "( 46 + 24 * Connections[Order] - 12 )"
INBOUND = INBOUND.replace("__ROW__", text(
    f"<text x='20' y='{{{{n: {_ry} + 4.5}}}}' font-size='13' font-weight='600'>{{{{t: Connections[Inbound]}}}}</text><rect x='118' y='{{{{n: {_ry} - 3}}}}' width='{{{{n: 8.6 * Connections[Minutes short]}}}}' height='6' rx='3' fill='{{{{s: {_color}}}}}'/>"
    f"<circle cx='{{{{n: 118 + 8.6 * Connections[Minutes short]}}}}' cy='{{{{n: {_ry}}}}}' r='10.5' fill='{{{{s: {_color}}}}}' stroke='#fff' stroke-width='2'/><text x='{{{{n: 118 + 8.6 * Connections[Minutes short]}}}}' y='{{{{n: {_ry} + 4.2}}}}' text-anchor='middle' font-size='12' font-weight='700' fill='{{{{s: IF ( Connections[Minutes short] <= __h, \"{INK}\", \"#FFFFFF\" )}}}}'>{{{{i: Connections[Connecting passengers]}}}}</text>"))

# Area = people x minutes. Both blocks share one scale.
PASSED = panel(400, 196, f"""
{t(20, 30, "Delay this wait creates", 14.5, weight=600)}<text x='380' y='30' text-anchor='end' font-size='13' fill='{MUTED}'>{{{{i: __onboard * __h + __next * __late}}}} passenger minutes</text>
<line x1='20' x2='380' y1='150' y2='150' stroke='{INK}' stroke-width='1.5'/>
<rect x='20' y='{{{{n: 150 - 2.4 * __h}}}}' width='{{{{n: __k * __onboard}}}}' height='{{{{n: 2.4 * __h}}}}' fill='{TEAL}'/>
<rect x='{{{{n: 24 + __k * __onboard}}}}' y='{{{{n: 150 - 2.4 * __late}}}}' width='{{{{n: __k * __next}}}}' height='{{{{n: 2.4 * __late}}}}' fill='{RED}'/>
{{{{s: IF ( __late > 0, "", IF ( __next > 0, {text("<text x='{{n: 24 + __k * ( __onboard + __next / 2 )}}' y='138' text-anchor='middle' font-size='13' font-weight='600' fill='" + MUTED + "'>no delay</text>")} ) )}}}}
<text x='{{{{n: 20 + __k * __onboard / 2}}}}' y='{{{{n: IF ( __h >= 10, 150 - 1.2 * __h + 5, 142 - 2.4 * __h )}}}}' text-anchor='middle' font-size='14' font-weight='700' fill='{{{{s: IF ( __h >= 10, "#FFFFFF", "{INK}" )}}}}'>{{{{t: IF ( __h = 0, "on time", __h & " min" )}}}}</text>
{{{{s: IF ( __late > 0, {text("<text x='{{n: 24 + __k * ( __onboard + __next / 2 )}}' y='{{n: 142 - 2.4 * __late}}' text-anchor='middle' font-size='14' font-weight='700' fill='" + INK + "'>{{i: __late}} min</text>")} )}}}}
<text x='20' y='168' font-size='13'>This flight</text><text x='20' y='184' font-size='12' fill='{MUTED}'>{{{{i: __onboard}}}} people</text>
{{{{s: IF ( __next > 0, {text("<text x='{{n: 24 + __k * __onboard}}' y='168' font-size='13'>Next flight</text><text x='{{n: 24 + __k * __onboard}}' y='184' font-size='12' fill='" + MUTED + "'>{{i: __next}} people, {{i: __buffer}} min absorbed</text>")} )}}}}""",
    BASE + " VAR __k = DIVIDE ( 356, __onboard + __next, 0 )")

# Lists every decision of the evening and marks the chosen departure.
_ty = "( 30 + 34 * Departures[Order] )"
TONIGHT = panel(432, 196, f"""
{t(20, 30, "Best wait for tonight's departures".replace("'", "&#39;"), 14.5, weight=600)}<text x='412' y='30' text-anchor='end' font-size='13' fill='{MUTED}'>MAD saved</text>
{{{{s: {each("ALL ( Departures )", "<rect x='8' y='{{n: " + _ty + " - 18}}' width='416' height='31' rx='8' fill='{{s: IF ( Departures[Departure] = __one, __soft, __white )}}'/><line x1='20' x2='412' y1='{{n: " + _ty + " - 20}}' y2='{{n: " + _ty + " - 20}}' stroke='" + LINE + "'/><text x='20' y='{{n: " + _ty + " + 3}}' font-size='14' font-weight='700'>{{t: Departures[Departure]}}</text><rect x='120' y='{{n: " + _ty + " - 7}}' width='{{n: 3 * [Lowest-cost hold]}}' height='10' rx='5' fill='" + AMBER + "'/><circle cx='120' cy='{{n: " + _ty + " - 2}}' r='3' fill='" + INK + "'/><text x='{{n: 130 + 3 * [Lowest-cost hold]}}' y='{{n: " + _ty + " + 3}}' font-size='13'>{{t: IF ( [Lowest-cost hold] = 0, __onTime, [Lowest-cost hold] & __min )}}</text><text x='412' y='{{n: " + _ty + " + 3}}' text-anchor='end' font-size='15' font-weight='700'>{{i: [Cost without hold] - [Lowest cost]}}</text>")}}}}}""",
    f'VAR __onTime = "Leave on time" VAR __min = " min" VAR __soft = "{GROUND}" VAR __white = "#FFFFFF" VAR __one = SELECTEDVALUE ( Departures[Departure], "" )')

CARDS = {"Card question wait": brand("Should this flight wait for its late connections?"), "Card question network": brand("Are we on time and within the delay budget?"), "Card question cabin": brand("Which seats do we fail to sell?"),
         "Card answer": ANSWER, "Card boarding": BOARD, "Card left waiting": WAIT, "Card decision": DECIDE, "Card inbound": INBOUND, "Card delay created": PASSED, "Card tonight": TONIGHT}
PILLS = {"fill": "#FFFFFF", "on": INK, "text": INK, "onText": "#FFFFFF", "size": 11, "radius": 21, "gap": 8}


def slicer(b, page, key, box, entity, column, value, look, count=9):
    """Native button slicer. Structure copied from a report saved by Power BI."""
    lit = b.lit
    solid = lambda c: {"solid": {"color": lit(f"'{c}'")}}
    default, chosen = {"id": "default"}, {"id": "selection:selected"}
    font = "'" + "''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"
    const = value is not None and {"Literal": {"Value": f"'{value}'" if isinstance(value, str) else f"{value}L"}}
    objects = {
        **({} if value is None else {"general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "s", "Entity": entity, "Type": 0}], "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": column}}], "Values": [[const]]}}}]}}}}]}),
        "selection": [{"properties": {"singleSelect": lit("true"), "strictSingleSelect": lit("false" if value is None else "true")}}],
        "layout": [{"properties": {"rowCount": lit("1L"), "columnCount": lit(f"{count}L"), "cellPadding": lit(f"{look['gap']}L")}}],
        "shapeCustomRectangle": [{"properties": {"tileShape": lit("'rectangleRoundedByPixel'"), "rectangleRoundedCurve": lit(f"{look['radius']}L")}, "selector": default}],
        "fillCustom": [{"properties": {"fillColor": solid(look["fill"]), "transparency": lit("0D")}, "selector": default}, {"properties": {"fillColor": solid(look["on"]), "transparency": lit("0D")}, "selector": chosen}],
        "outline": [{"properties": {"show": lit("false")}, "selector": default}], "accentBar": [{"properties": {"show": lit("false")}, "selector": default}],
        "value": [{"properties": {"fontColor": solid(look["text"]), "fontSize": lit(f"{look['size']}D"), "fontFamily": lit(font), "horizontalAlignment": lit("'center'")}, "selector": default},
                  {"properties": {"fontColor": solid(look["onText"]), "bold": lit("true")}, "selector": chosen}],
        "label": [{"properties": {"show": lit("false")}, "selector": default}]}
    hide = lambda: [{"properties": {"show": lit("false")}}]
    return page.add(key, box, {"visualType": "advancedSlicerVisual", "query": {"queryState": {"Values": {"projections": [b.projection("Column", entity, column)]}}},
                               "objects": objects, "visualContainerObjects": {"title": hide(), "background": hide(), "border": hide(), "padding": [{"properties": {k: lit("0D") for k in ("top", "bottom", "left", "right")}}]}})


def picture(b, page, name, box, alt):
    card = b.json.loads((b.SKILL / "assets/card.visual.json").read_text())["visual"]
    card["objects"]["image"][0]["properties"]["sourceField"] = {"expr": b.measure(name)["field"]}
    card["visualContainerObjects"]["general"] = [{"properties": {"altText": b.lit("'" + alt.replace("'", "''") + "'")}}]
    return page.add(name, box, card)


NAMES = ["Wait or go", "Network", "Cabin"]


def page_id(b, name):
    return b.hashlib.sha1(f"page {name}".encode()).hexdigest()[:20]


def blank(b, name, grid, question, answer, alt):
    """Shared frame: brand and question, page buttons, computed answer."""
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = GROUND
    picture(b, p, f"Card question {name.split()[0].lower()}", (24, 20, 430, 56), question)
    picture(b, p, answer, (946, 20, 470, 56), alt)
    lit = b.lit
    solid = lambda c: {"solid": {"color": lit(f"'{c}'")}}
    default, hide = {"id": "default"}, [{"properties": {"show": lit("false")}}]
    for i, other in enumerate(NAMES):
        here = other == name
        p.add(f"go {other}", (486 + i * 140, 28, 132, 40), {
            "visualType": "actionButton",
            "objects": {"icon": hide, "outline": hide, "shape": [{"properties": {"tileShape": lit("'rectangleRounded'"), "roundEdge": lit("20L")}}],
                        "fill": [{"properties": {"show": lit("true")}}, {"properties": {"fillColor": solid(PALE if here else GROUND), "transparency": lit("0D")}, "selector": default}],
                        "text": [{"properties": {"show": lit("true")}}, {"properties": {"text": lit(f"'{other}'"), "fontColor": solid(INK), "fontSize": lit("11D"), "bold": lit("true" if here else "false")}, "selector": default}]},
            "visualContainerObjects": {"visualLink": [{"properties": {"show": lit("true"), "type": lit("'PageNavigation'"), "navigationSection": lit(f"'{page_id(b, other)}'")}}],
                                       "general": [{"properties": {"altText": lit(f"'Go to {other}'")}}]}})
    return p


def decision_page(b, grid, guid):
    p = blank(b, "Wait or go", grid, "Should this flight wait for its late connections?", "Card answer", "Recommended wait for the selected departure")
    deck = {r: {"projections": [b.projection("Column", "Connections", c, True)]} for r, c in (("Inbound", "Inbound"), ("Departure", "Departure"))}
    deck.update({r: {"projections": [b.measure(m)]} for r, m in b.DECK_ROLES.items()})
    off = [{"properties": {"show": b.lit("false")}}]
    p.add("aircraft", (296, 122, 840, 570), {"visualType": guid, "query": {"queryState": deck}, "objects": {"look": [{"properties": {"style": b.lit("'model'")}}]},
                                             "visualContainerObjects": {"background": off, "title": off, "border": off}})
    picture(b, p, "Card boarding", (24, 92, 296, 236), "Late connecting passengers who board at the selected wait")
    picture(b, p, "Card left waiting", (24, 340, 296, 316), "Passengers delayed by the selected wait")
    picture(b, p, "Card decision", (1112, 92, 304, 572), "Cost of every wait from 0 to 40 minutes")
    picture(b, p, "Card inbound", (24, 680, 536, 196), "Minutes short for each inbound flight")
    picture(b, p, "Card delay created", (572, 680, 400, 196), "Passenger minutes of delay on this flight and the next")
    picture(b, p, "Card tonight", (984, 680, 432, 196), "Lowest-cost wait and saving for each departure")
    slicer(b, p, "departures", (346, 92, 740, 42), "Departures", "Departure", "JFK 17:45", PILLS, count=4)
    slicer(b, p, "wait", (1126, 484, 276, 32), "Hold", "Minutes", 25, {"fill": "#244D59", "on": AMBER, "text": "#FFFFFF", "onText": INK, "size": 10, "radius": 7, "gap": 3})
    return p
