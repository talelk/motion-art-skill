"""Native Power BI visuals in the desk style: page tabs, slicers, tables, column and line charts.

Structure follows reports saved by Power BI, and tests/native_names.json checks every object and property name.
An SVG plate behind each visual carries the title, so it follows the light and dark switch. Cell text, cell fill, marks and axis
labels take their colour from measures. Power BI offers no measure for table headers and grid lines, so those use one colour that works on both themes.
"""
from system import TOKENS

SEMIBOLD = "'" + "''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"
REGULAR = "'" + "''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
ROW = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}
FIXED = TOKENS["Light"]


def pick(tests, last):
    """DAX colour for the active theme. tests is [(dax test, role)], last is the role when none holds."""
    def chain(theme):
        out = f'"{TOKENS[theme][last]}"'
        for test, role in reversed(tests):
            out = f'IF ( {test}, "{TOKENS[theme][role]}", {out} )'
        return out
    return f'IF ( SELECTEDVALUE ( Theme[Theme], "Light" ) = "Dark", {chain("Dark")}, {chain("Light")} )'


COLORS = {"Ui surface": pick([], "surface"), "Ui ink": pick([], "ink"), "Ui muted": pick([], "muted"), "Color line": pick([], "teal"),
          "Color on time": pick([("[On-time rate] >= 0.85", "teal-strong"), ("[On-time rate] >= 0.8", "amber-strong")], "red-strong"),
          "Color delay cost": pick([("[Delay cost] > [Delay budget]", "red-strong")], "ink"),
          "Color growth": pick([("[Passenger growth] < 0", "red-strong")], "teal-strong"),
          "Color seat share": pick([("[Seat occupancy] < 0.6", "red-strong"), ("[Seat occupancy] < 0.75", "amber-strong")], "ink"),
          "Color row bar": pick([("[Seat occupancy] < 0.75", "amber")], "teal"),
          "Color missed bar": pick([("[Missed connections] = MAXX ( ALL ( 'Calendar'[Date] ), [Missed connections] )", "red")], "teal"),
          "Color revenue gap": pick([("[Revenue gap] < 0", "red-strong")], "teal-strong"),
          "Color outcome": pick([('[Connection outcome] = "Misses"', "red-strong")], "teal-strong")}


class Native:
    """Adds native visuals to a page. `b` is the report generator module."""

    def __init__(self, b, page):
        self.b, self.page, self.lit = b, page, b.lit

    def bound(self, name):
        return {"solid": {"color": {"expr": self.b.measure(name)["field"]}}}

    def fixed(self, role):
        return {"solid": {"color": self.lit(f"'{FIXED[role]}'")}}

    def bare(self, alt):
        """No title, plate or padding of its own: the SVG plate behind supplies them."""
        off = [{"properties": {"show": self.lit("false")}}]
        return {"title": off, "background": off, "border": off, "padding": [{"properties": {k: self.lit("0D") for k in ("top", "bottom", "left", "right")}}],
                "general": [{"properties": {"altText": self.lit("'" + alt.replace("'", "''") + "'")}}]}

    def tabs(self, at, count):
        """Native page navigator. New pages join by themselves."""
        lit, state = self.lit, lambda id, **p: {"properties": p, "selector": {"id": id}}
        show = [{"properties": {"show": lit("true")}}]
        self.page.add("tabs", at, {"visualType": "pageNavigator", "objects": {
            "layout": [{"properties": {"orientation": lit("0D"), "rowCount": lit("1L"), "columnCount": lit(f"{count}L"), "cellPadding": lit("4L")}}],
            "shape": [state("default", tileShape=lit("'rectangleRounded'"), rectangleRoundedCurve=lit("50L"))],
            "fill": [*show, state("default", transparency=lit("100D")), state("hover", fillColor=self.fixed("night-line"), transparency=lit("0D")), state("selected", fillColor=self.fixed("n-amber"), transparency=lit("0D"))],
            "outline": [{"properties": {"show": lit("false")}}],
            "text": [state("default", fontColor=self.fixed("night-muted"), fontFamily=lit(SEMIBOLD), fontSize=lit("10D"), horizontalAlignment=lit("'center'")), state("hover", fontColor=self.fixed("night-ink")), state("selected", fontColor=self.fixed("ink"))]},
            "visualContainerObjects": self.bare("Page tabs")})

    def table(self, key, at, columns, sort, alt, image=None, total=False):
        """columns: (projection, label, width, options). Options: color (measure for the text), bar (fixed role, shows only the data bar), left."""
        lit = self.lit
        band = {"fontColor": self.fixed("night-ink"), "backColor": self.fixed("night-raised"), "fontFamily": lit(SEMIBOLD), "fontSize": lit("9D")}
        objects = {"stylePreset": [{"properties": {"name": lit("'None'")}}],
                   "grid": [{"properties": {"gridVertical": lit("false"), "gridHorizontal": lit("false"), "rowPadding": lit("4D"), **({"imageHeight": lit(f"{image[1]}D"), "imageWidth": lit(f"{image[0]}D")} if image else {})}}],
                   "columnHeaders": [{"properties": {**band, "autoSizeColumnWidth": lit("false"), "columnAdjustment": lit("'growToFit'")}}],
                   "values": [{"properties": {"fontFamily": lit(REGULAR), "fontSize": lit("10D")}}],
                   "total": [{"properties": {"totals": lit("true"), **band, "fontSize": lit("10D")} if total else {"totals": lit("false")}}],
                   "columnWidth": [], "columnFormatting": []}
        shown = []
        for p, label, width, *rest in columns:
            o, here = rest[0] if rest else {}, {"metadata": p["queryRef"]}
            shown.append({**p, "displayName": label})
            objects["columnWidth"].append({"properties": {"value": lit(f"{width}D")}, "selector": here})
            objects["values"].append({"properties": {"fontColor": self.bound(o.get("color", "Ui ink")), "backColor": self.bound("Ui surface")}, "selector": {**ROW, **here}})
            look = {"alignment": lit("'Left'" if o.get("left") else "'Right'")}
            if "bar" in o:
                look["dataBars"] = {"positiveColor": self.fixed(o["bar"]), "negativeColor": self.fixed(o["bar"]), "axisColor": self.fixed("subtle"), "reverseDirection": lit("false"), "hideText": lit("true")}  # bars are solid, so the number stands in the column before
            objects["columnFormatting"].append({"properties": look, "selector": here})
        return self.page.add(key, at, {"visualType": "tableEx", "query": {"queryState": {"Values": {"projections": shown}}, "sortDefinition": {"sort": [{"field": sort[0]["field"], "direction": sort[1]}]}},
                                       "objects": objects, "visualContainerObjects": self.bare(alt)})

    def chart(self, key, at, kind, category, value, color, alt, line=None, span=(0, None), axis=None):
        """kind is columnChart or lineChart. color is a measure. line is (value, name)."""
        lit, one = self.lit, lambda **p: [{"properties": p}]
        look = {"show": lit("true"), "fontFamily": lit(REGULAR), "fontSize": lit("9D"), "labelColor": self.bound("Ui muted"), "showAxisTitle": lit("false")}
        objects = {"legend": one(show=lit("false")), "labels": one(show=lit("false")), "categoryAxis": one(**look, **({"axisType": lit(f"'{axis}'")} if axis else {})),
                   "valueAxis": one(**look, gridlineShow=lit("true"), gridlineColor=self.fixed("subtle"), gridlineTransparency=lit("70D"), start=lit(f"{span[0]}D"), **({"end": lit(f"{span[1]}D")} if span[1] else {}))}
        if kind == "columnChart":
            objects["categoryAxis"][0]["properties"]["innerPadding"] = lit("24L")
            objects["dataPoint"] = [{"properties": {"fill": self.bound(color)}, "selector": ROW}]
        else:
            # segmentGradient lets a line take its colour from a measure. Without it the default colour below applies.
            objects["lineStyles"] = [*one(strokeWidth=lit("2D"), areaShow=lit("true"), segmentGradient=lit("true")), {"properties": {"strokeColor": self.bound(color)}, "selector": ROW}]
            objects["dataPoint"] = one(defaultColor=self.fixed("teal"))
        if line:
            objects["y1AxisReferenceLine"] = [{"properties": {"show": lit("true"), "displayName": lit(f"'{line[1]}'"), "value": lit(f"{line[0]}D"), "lineColor": self.fixed("subtle"), "style": lit("'dashed'"), "transparency": lit("0D")}, "selector": {"id": "1"}}]
        return self.page.add(key, at, {"visualType": kind, "query": {"queryState": {"Category": {"projections": [{**category, "active": True}]}, "Y": {"projections": [value]}}, "sortDefinition": {"sort": [{"field": category["field"], "direction": "Ascending"}]}},
                                       "objects": objects, "visualContainerObjects": self.bare(alt)})
