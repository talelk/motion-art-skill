"""The frame every page shares: rail with page buttons and theme switch, header with the computed answer, native slicers."""
from system import I, N, PAD, RADIUS, S, T, TOKENS, box, each, icon, line, role, star, svg, text, tone, when, words, panel

NAMES = {"Wait": "ticket", "Network": "route", "Cabin": "armchair", "System": "palette"}
TILE = {"Tile on": ("ink", "ink"), "Tile on text": ("on-ink", "on-ink"), "Tile text": ("muted", "muted")}


def swatch(name):
    return f'IF ( SELECTEDVALUE ( Theme[Theme], "Light" ) = "Dark", "{TOKENS["Dark"][name]}", "{TOKENS["Light"][name]}" )'


def rail(current):
    body = f"<rect x='12' y='12' width='40' height='40' rx='{RADIUS['tile']}' style='fill:{role('ink')}'/><polygon points='{star(32, 32, 13)}' style='fill:none;stroke:{role('amber')}' stroke-width='2' stroke-linejoin='round'/><polygon points='{star(32, 32, 5.5)}' style='fill:{role('on-ink')}'/>"
    for i, (name, mark) in enumerate(NAMES.items()):
        y, here = 84 + i * 64, name == current
        body += (box(6, y, 52, 52, "teal-tint", "tile") if here else "") + icon(mark, 22, y + 9, 20, "teal-strong" if here else "muted") + words(32, y + 44, name, "cap", "teal-strong" if here else "muted", here, "middle")
    body += box(6, 776, 52, 86, "sunken", "tile")
    return panel(64, 868, None, None, body)


def head(title, question, test, line1, line2, variables):
    """Title and question on the left. On the right the conclusion, computed from the model."""
    w = 1328
    body = words(0, 20, title, "head") + words(0, 42, question, "body", "muted")
    body += (f"<rect x='{w - 432}' y='0' width='432' height='48' rx='24' filter='url(#lift)' style='fill:{role('surface')}'/><rect x='{w - 431.5}' y='.5' width='431' height='47' rx='23.5' style='fill:none;stroke:{role('edge')}'/>"
             f"<circle cx='{w - 408}' cy='24' r='16' style='fill:{tone(test, 'teal-tint', 'amber-tint')}'/><path d='{S(f'IF ( {test}, "M{w - 414.5} 24.5 l4.5 4.5 l8.5 -9.5", "M{w - 408} 16.5 v9 M{w - 408} 31 v.2" )')}' style='fill:none;stroke:{tone(test, 'teal-strong', 'amber-strong')}' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/>")
    body += words(w - 380, 20, T(line1), "title") + words(w - 380, 37.5, T(line2), "small", "muted")
    defs = "<defs><filter id='lift' x='-5%' y='-30%' width='110%' height='190%'><feDropShadow dx='0' dy='4' stdDeviation='5' style='flood-color:var(--shade);flood-opacity:var(--shade-opacity)'/></filter></defs>"
    return svg(w, 48, defs + body, variables, 16)


BACKDROP = svg(1440, 900, f"""<defs><radialGradient id='g' cx='.46' cy='.3' r='.75'><stop offset='0' style='stop-color:{role('glow')}'/><stop offset='1' style='stop-color:{role('canvas')}'/></radialGradient></defs><rect width='1440' height='900' style='fill:{role('canvas')}'/><rect width='1440' height='900' fill='url(#g)' opacity='.85'/>""")

CARDS = {"Card backdrop": BACKDROP, **{f"Card rail {n.lower()}": rail(n) for n in NAMES}}


def track(x, y, w, h, night=False):
    return box(x, y, w, h, "night-sunken" if night else "sunken", h / 2)


def page_id(b, name):
    return b.hashlib.sha1(f"page {name}".encode()).hexdigest()[:20]


def picture(b, page, name, at, alt, bleed=16):
    x, y, w, h = at
    card = b.json.loads((b.SKILL / "assets/card.visual.json").read_text())["visual"]
    card["objects"]["image"][0]["properties"]["sourceField"] = {"expr": b.measure(name)["field"]}
    card["visualContainerObjects"]["general"] = [{"properties": {"altText": b.lit("'" + alt.replace("'", "''") + "'")}}]
    return page.add(name, (x - bleed, y - bleed, w + 2 * bleed, h + 2 * bleed), card)


def slicer(b, page, key, at, entity, column, value=None, count=3, rows=1, size=10, radius=None, night=False, gap=2):
    """Native button slicer. Structure copied from a report saved by Power BI. Colours follow the theme through measures."""
    lit, (x, y, w, h) = b.lit, at
    solid = lambda c: {"solid": {"color": c}}
    fixed = lambda name: lit(f"'{TOKENS['Light'][name]}'")
    dynamic = lambda m: {"expr": b.measure(m)["field"]}
    on, on_text, plain = (fixed("n-amber"), fixed("ink"), fixed("night-ink")) if night else (dynamic("Tile on"), dynamic("Tile on text"), dynamic("Tile text"))
    every = lambda state: {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "id": state, "hierarchyMatching": 1}
    default, chosen = "default", "selection:selected"
    font = "'" + "''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"
    const = value is not None and {"Literal": {"Value": f"'{value}'" if isinstance(value, str) else f"{value}L"}}
    objects = {
        **({} if value is None else {"general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "s", "Entity": entity, "Type": 0}], "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": column}}], "Values": [[const]]}}}]}}}}]}),
        "selection": [{"properties": {"singleSelect": lit("true"), "strictSingleSelect": lit("false" if value is None else "true")}}],
        "layout": [{"properties": {"rowCount": lit(f"{rows}L"), "columnCount": lit(f"{count}L"), "cellPadding": lit(f"{gap}L")}}],
        "shapeCustomRectangle": [{"properties": {"tileShape": lit("'rectangleRoundedByPixel'"), "rectangleRoundedCurve": lit(f"{radius or h // 2}L")}, "selector": {"id": default}}],
        "fillCustom": [{"properties": {"transparency": lit("100D")}, "selector": {"id": default}}, {"properties": {"fillColor": solid(on)}, "selector": every(chosen)}, {"properties": {"transparency": lit("0D")}, "selector": {"id": chosen}}],
        "outline": [{"properties": {"show": lit("false")}, "selector": {"id": default}}], "accentBar": [{"properties": {"show": lit("false")}, "selector": {"id": default}}],
        "value": [{"properties": {"fontSize": lit(f"{size}D"), "fontFamily": lit(font), "horizontalAlignment": lit("'center'")}, "selector": {"id": default}},
                  {"properties": {"fontColor": solid(plain)}, "selector": every(default)}, {"properties": {"fontColor": solid(on_text)}, "selector": every(chosen)}],
        "label": [{"properties": {"show": lit("false")}, "selector": {"id": default}}]}
    hide = [{"properties": {"show": lit("false")}}]
    visual = {"visualType": "advancedSlicerVisual", "query": {"queryState": {"Values": {"projections": [b.projection("Column", entity, column)]}}}, "objects": objects,
              "visualContainerObjects": {"title": hide, "background": hide, "border": hide, "padding": [{"properties": {k: lit("0D") for k in ("top", "bottom", "left", "right")}}]}}
    if entity == "Theme":
        visual["syncGroup"] = {"groupName": "Theme", "fieldChanges": True, "filterChanges": True}
    return page.add(key, at, visual)


def start(b, name, grid, answer, alt):
    """Backdrop, rail, header, page buttons and theme switch."""
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    lit = b.lit
    p.background = TOKENS["Light"]["canvas"]
    picture(b, p, "Card backdrop", (0, 0, 1440, 900), "Page background", 0)
    picture(b, p, f"Card rail {name.lower()}", (16, 16, 64, 868), "Page navigation")
    picture(b, p, answer, (96, 16, 1328, 48), alt)
    hide = [{"properties": {"show": lit("false")}}]
    for i, other in enumerate(NAMES):
        p.add(f"go {other}", (22, 100 + i * 64, 52, 52), {  # invisible button over the icon drawn by the rail
            "visualType": "actionButton", "objects": {"icon": hide, "outline": hide, "fill": hide, "text": hide},
            "visualContainerObjects": {"background": hide, "border": hide, "visualLink": [{"properties": {"show": lit("true"), "type": lit("'PageNavigation'"), "navigationSection": lit(f"'{page_id(b, other)}'")}}],
                                       "general": [{"properties": {"altText": lit(f"'Go to {other}'")}}]}})
    slicer(b, p, "theme", (24, 794, 48, 82), "Theme", "Theme", "Light", count=1, rows=2, size=9, radius=RADIUS["control"])
    return p
