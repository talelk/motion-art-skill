"""The frame every page shares: app bar with native page tabs and theme switch, title with the computed answer, native slicers."""
from native import Native
from system import S, T, TOKENS, box, role, star, svg, tone, words, panel

NAMES = ["Wait", "Network", "Cabin", "System"]
W, TOP = 1408, 152  # content width and the y where panels start


def bar():
    """App bar: mark, name, and the tray behind the native page tabs."""
    motif = f"<g transform='translate(34 28)'><g class='turn' style='animation-duration:60s'><polygon points='{star(0, 0, 15)}' style='fill:none;stroke:{role('n-amber')}' stroke-width='2'/></g><polygon points='{star(0, 0, 7)}' style='fill:{role('n-amber')}'/></g>"
    body = motif + words(62, 26, "Connections desk", "title", "night-ink") + words(62, 42, "Casablanca hub, November 2026", "cap", "night-muted")
    return panel(W, 56, None, None, body + box(472, 8, 464, 40, "night-sunken", "pill") + box(1252, 8, 140, 40, "night-sunken", "pill"), night=True)


def head(title, question, test, line1, line2, variables):
    """Title and question on the left. On the right the conclusion, computed from the model."""
    w = W
    body = words(4, 20, title, "head") + words(4, 42, question, "body", "muted")
    body += (f"<g class='up'><rect x='{w - 432}' y='0' width='432' height='48' rx='24' filter='url(#lift)' style='fill:{role('surface')}'/><rect x='{w - 431.5}' y='.5' width='431' height='47' rx='23.5' style='fill:none;stroke:{role('edge')}'/>"
             f"<circle class='pop' cx='{w - 408}' cy='24' r='16' style='fill:{tone(test, 'teal-tint', 'amber-tint')};animation-delay:.25s'/><path class='draw' pathLength='100' stroke-dasharray='100' d='{S(f'IF ( {test}, "M{w - 414.5} 24.5 l4.5 4.5 l8.5 -9.5", "M{w - 408} 16.5 v9 M{w - 408} 31 v.2" )')}' style='fill:none;stroke:{tone(test, 'teal-strong', 'amber-strong')};animation-delay:.35s' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/>")
    body += words(w - 380, 20, T(line1), "title") + words(w - 380, 37.5, T(line2), "small", "muted") + "</g>"
    defs = "<defs><filter id='lift' color-interpolation-filters='sRGB' x='-5%' y='-30%' width='110%' height='190%'><feDropShadow dx='0' dy='4' stdDeviation='5' style='flood-color:var(--shade);flood-opacity:var(--shade-opacity)'/></filter></defs>"
    return svg(w, 48, defs + body, variables, 16)


BACKDROP = svg(1440, 900, f"""<defs><radialGradient id='g' cx='.46' cy='.3' r='.75'><stop offset='0' style='stop-color:{role('glow')}'/><stop offset='1' style='stop-color:{role('canvas')}'/></radialGradient></defs><rect width='1440' height='900' style='fill:{role('canvas')}'/><rect width='1440' height='900' fill='url(#g)' opacity='.85'/>""")

CARDS = {"Card backdrop": BACKDROP, "Card bar": bar()}


def track(x, y, w, h, night=False):
    return box(x, y, w, h, "night-sunken" if night else "sunken", h / 2)


def picture(b, page, name, at, alt, bleed=16):
    x, y, w, h = at
    card = b.json.loads((b.SKILL / "assets/card.visual.json").read_text())["visual"]
    card["objects"]["image"][0]["properties"]["sourceField"] = {"expr": b.measure(name)["field"]}
    card["visualContainerObjects"]["general"] = [{"properties": {"altText": b.lit("'" + alt.replace("'", "''") + "'")}}]
    return page.add(name, (x - bleed, y - bleed, w + 2 * bleed, h + 2 * bleed), card)


def slicer(b, page, key, at, entity, column, value=None, count=3, rows=1, size=10, radius=None, gap=2, colors=("night-ink", "n-amber", "ink"), family=None):
    """Native button slicer. Structure copied from a report saved by Power BI.

    colors: roles of the text, of the chosen button and of its text. The default suits a dark tray: give those of your page.
    family: a font that Windows has, such as "Georgia"."""
    lit, h = b.lit, at[3]
    solid, fixed = lambda c: {"solid": {"color": c}}, lambda name: lit(f"'{TOKENS['Light'][name]}'")
    plain, on, on_text = map(fixed, colors)  # a slicer accepts no theme measure
    every = lambda state: {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "id": state, "hierarchyMatching": 1}
    default, chosen = "default", "selection:selected"
    font = "'" + "''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'" if not family else f"'''{family}'''"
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
    """Backdrop, app bar with native tabs and theme switch, then the page title with its computed answer."""
    p = b.Page(name, grid, "", "")
    p.visuals.clear()
    p.background = TOKENS["Light"]["canvas"]
    picture(b, p, "Card backdrop", (0, 0, 1440, 900), "Page background", 0)
    picture(b, p, "Card bar", (16, 16, W, 56), "Connections desk, Casablanca hub")
    Native(b, p).tabs((16 + 476, 28, 456, 32), len(NAMES))
    slicer(b, p, "theme", (16 + 1256, 28, 132, 32), "Theme", "Theme", "Light", count=2, size=9)
    picture(b, p, answer, (16, 88, W, 48), alt)
    return p
