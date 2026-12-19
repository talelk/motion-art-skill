"""Browser stand-ins for native visuals: tables, column and line charts, page tabs and button slicers.

Everything comes from the generated visual.json: fields, sort, widths, colours, data bars, axis range and reference line. They show the layout, not how Power BI draws it.
"""
import datetime as dt
import html as H
import re

from generator import date_format

lit = lambda e: e["expr"]["Literal"]["Value"]
value = lambda e: lit(e).strip("'")
number = lambda e: float(re.sub(r"[DL]$", "", value(e)))
pt = lambda e: f"{number(e) * 4 / 3:.1f}px"


def prop(v, part, name, where=None, kind="objects", default=None):
    """Last value of a property, matched on its selector id or column."""
    found = [x["properties"][name] for x in v.get(kind, {}).get(part, []) if name in x["properties"] and where == (x.get("selector") or {}).get("id", (x.get("selector") or {}).get("metadata"))]
    return found[-1] if found else default


class Draw:
    def __init__(self, run, fmt, tables, formats):
        self.run, self.fmt, self.tables, self.formats = run, fmt, tables, formats
        self.asked, self.shown = {}, {}  # rows each table was asked for and rows it showed, over every state

    @property
    def hidden(self):
        """Table description: (rows never shown, rows). Power BI drops a row when all its measures are blank."""
        return {k: (len(v - self.shown[k]), len(v)) for k, v in self.asked.items()}

    def color(self, c, flt):
        e = c["solid"]["color"]["expr"]
        return e["Literal"]["Value"].strip("'") if "Literal" in e else self.run(f"[{e['Measure']['Property']}]", flt)

    def column(self, p):
        c = p["field"].get("Column")
        return c and (c["Expression"]["SourceRef"]["Entity"], c["Property"])

    def rows(self, projections, flt):
        """One row per combination of the group columns, as a table visual would ask for."""
        groups = [c for p in projections if (c := self.column(p))]
        seen = {}
        for r in self.tables[groups[0][0]]:
            if all(r.get(k) in allowed for k, allowed in flt.items() if k in r):
                seen.setdefault(tuple(r[g] for g in groups), None)
        out = []
        for combo in seen:
            here = flt | {g: {x} for g, x in zip(groups, combo, strict=True)}
            cells = [(combo[groups.index(self.column(p))] if self.column(p) else self.run(f"[{p['field']['Measure']['Property']}]", here)) for p in projections]
            figures = [c for p, c in zip(projections, cells, strict=True) if not self.column(p)]
            if not figures or any(c is not None for c in figures):  # a list without any measure keeps every row
                out.append((here, cells))
        return out

    def show(self, p, x):
        if isinstance(x, (dt.date, dt.datetime)):
            return self.fmt(x, date_format(self.column(p)[1]))
        f = None if self.column(p) else self.formats.get(p["field"]["Measure"]["Property"])
        return "" if x is None else self.fmt(x, f) if f else str(x)

    def tableEx(self, v, w, h, flt, art):
        """HTML table. `art` stores a cell picture and returns its number."""
        ps = v["query"]["queryState"]["Values"]["projections"]
        rows, sort = self.rows(ps, flt), v["query"]["sortDefinition"]["sort"][0]
        keys = [self.column(p) for p in ps if self.column(p)]
        name, pick = value(v["visualContainerObjects"]["general"][0]["properties"]["altText"]), lambda r: tuple(r[k] for k in keys)
        self.asked.setdefault(name, set()).update(pick(r) for r in self.tables[keys[0][0]] if all(k in r for k in keys))
        self.shown.setdefault(name, set()).update(tuple(next(iter(here[k])) for k in keys) for here, _ in rows)
        at = next(i for i, p in enumerate(ps) if p["field"] == sort["field"])
        rows.sort(key=lambda r: r[1][at], reverse=sort["direction"] == "Descending")
        widths = [number(prop(v, "columnWidth", "value", p["queryRef"])) for p in ps]
        band = f"background:{self.color(prop(v, 'columnHeaders', 'backColor'), flt)};color:{self.color(prop(v, 'columnHeaders', 'fontColor'), flt)}"
        side = lambda p: "left" if value(prop(v, "columnFormatting", "alignment", p["queryRef"])) == "Left" else "right"
        pad, size = number(prop(v, "grid", "rowPadding")), prop(v, "grid", "imageHeight")
        rule = f";border-bottom:1px solid {self.color(prop(v, 'grid', 'gridHorizontalColor'), flt)}" if value(prop(v, "grid", "gridHorizontal")) == "true" else ""
        tops = {p["queryRef"]: max((abs(r[1][i]) for r in rows), default=1) for i, p in enumerate(ps) if prop(v, "columnFormatting", "dataBars", p["queryRef"])}
        out = f"<table style='font-size:{pt(prop(v, 'values', 'fontSize'))}'><colgroup>" + "".join(f"<col style='width:{100 * x / sum(widths):.2f}%'>" for x in widths) + f"</colgroup><thead><tr style='{band};font-size:{pt(prop(v, 'columnHeaders', 'fontSize'))}'>" + "".join(f"<th style='text-align:{side(p)}{rule}'>{H.escape(p['displayName'])}</th>" for p in ps) + "</tr></thead><tbody>"
        for here, cells in rows[:40]:
            out += f"<tr data-row='{H.escape(str(cells[0]), quote=True)}'>"
            for p, x in zip(ps, cells, strict=True):
                ref = p["queryRef"]
                look = f"padding:{pad + 1}px 8px;text-align:{side(p)};color:{self.color(prop(v, 'values', 'fontColor', ref), here)};background-color:{self.color(prop(v, 'values', 'backColor', ref), here)}{rule}"
                if isinstance(x, str) and x.startswith("data:image"):
                    out += f"<td style='{look}'><span class=cell data-art={art(x)} style='width:{number(prop(v, 'grid', 'imageWidth')):.0f}px;height:{number(size):.0f}px'></span></td>"
                    continue
                if ref in tops:
                    bar = prop(v, "columnFormatting", "dataBars", ref)
                    look += f";background-image:linear-gradient({(c := self.color(bar['positiveColor'], here))},{c});background-repeat:no-repeat;background-origin:content-box;{'background-position:right;' if value(bar['reverseDirection']) == 'true' else ''}background-size:{100 * abs(x or 0) / (tops[ref] or 1):.1f}% 100%"
                    x = None if value(bar["hideText"]) == "true" else x
                out += f"<td style='{look}'>{H.escape(self.show(p, x))}</td>"
            out += "</tr>"
        out += "</tbody>"
        if value(prop(v, "total", "totals")) == "true":
            out += f"<tfoot><tr style='{band}'>" + "".join(f"<td style='padding:{pad + 1}px 8px;text-align:{side(p)}'>" + ("Total" if i == 0 else "" if self.column(p) or (isinstance(t := self.run(f"[{p['field']['Measure']['Property']}]", flt), str)) else H.escape(self.show(p, t))) + "</td>" for i, p in enumerate(ps)) + "</tr></tfoot>"
        return out + "</table>"

    def chart(self, v, w, h, flt, art):
        q, line = v["query"]["queryState"], v["visualType"] == "lineChart"
        x, y = q["Category"]["projections"][0], q["Y"]["projections"][0]
        rows = sorted(self.rows([x, y], flt), key=lambda r: r[1][0])
        if not rows:
            return ""
        label = self.color(prop(v, "categoryAxis", "labelColor"), flt)
        grid, faint = self.color(prop(v, "valueAxis", "gridlineColor"), flt), 1 - number(prop(v, "valueAxis", "gridlineTransparency")) / 100
        size = pt(prop(v, "categoryAxis", "fontSize"))
        low, end = number(prop(v, "valueAxis", "start")), prop(v, "valueAxis", "end")
        top = max(r[1][1] for r in rows) or low + 4
        step = next(s * 10 ** k for k in range(-3, 9) for s in (1, 2, 2.5, 5) if (top - low) / (s * 10 ** k) <= 4)
        if end:
            top = number(end); step = (top - low) / 4
        else:
            top = low + step * -(-(top - low) // step)
        left, right, foot = (50, 18, h - 20) if low < 0 else (46 if top >= 10000 else 40, 6, h - 20)  # room for the minus sign and the fifth digit
        py, n = (lambda a: foot - (foot - 6) * (a - low) / (top - low)), len(rows)
        pitch = (w - left - right) / n
        px = lambda i: left + pitch * (i + .5)
        f = self.formats[y["field"]["Measure"]["Property"]]
        out = f"<svg width='{w}' height='{h}' style='font:{size} \"Segoe UI\",Selawik,sans-serif;fill:{label}'>"
        a = low
        while a <= top + 1e-9:
            out += f"<line x1='{left}' x2='{w}' y1='{py(a):.1f}' y2='{py(a):.1f}' stroke='{grid}' stroke-opacity='{faint:.2f}'/><text x='{left - 8}' y='{py(a) + 4:.1f}' text-anchor='end'>{self.fmt(a, f.replace('.0', '')) if a or '%' in f else 0}</text>"
            a += step
        every = max(1, -(-n * 44 // (w - left)))
        out += "".join(f"<text x='{min(px(i), w - 3.2 * len(str(self.show(x, r[1][0])))):.1f}' y='{h - 2}' text-anchor='middle'>{self.show(x, r[1][0])}</text>" for i, r in enumerate(rows) if i % every == 0)
        if line:
            c, pts = self.color(v["objects"]["lineStyles"][-1]["properties"]["strokeColor"], flt), " ".join(f"{px(i):.1f},{py(r[1][1]):.1f}" for i, r in enumerate(rows))
            out += f"<polygon points='{px(0):.1f},{foot} {pts} {px(n - 1):.1f},{foot}' fill='{c}' fill-opacity='.18'/><polyline points='{pts}' fill='none' stroke='{c}' stroke-width='{number(prop(v, 'lineStyles', 'strokeWidth'))}' stroke-linejoin='round'/>"
        else:
            gap = number(prop(v, "categoryAxis", "innerPadding")) / 100
            base = py(max(low, 0))
            for i, r in enumerate(rows):
                fill = v["objects"]["dataPoint"][0]["properties"]["fill"]
                out += f"<rect class=grow x='{px(i) - pitch * (1 - gap) / 2:.1f}' y='{min(py(r[1][1]), base):.1f}' width='{pitch * (1 - gap):.1f}' height='{abs(base - py(r[1][1])):.1f}' fill='{self.color(fill, r[0])}'/>"
        at = prop(v, "y1AxisReferenceLine", "value", "1")
        if at:
            out += f"<line x1='{left}' x2='{w}' y1='{py(number(at)):.1f}' y2='{py(number(at)):.1f}' stroke='{self.color(prop(v, 'y1AxisReferenceLine', 'lineColor', '1'), flt)}' stroke-dasharray='5 4' stroke-width='1.5'/>"
        return out + "</svg>"

    columnChart = lineChart = chart

    def tabs(self, v, names):
        c = lambda part, name, state: self.color(prop(v, part, name, state), {})
        clear = prop(v, 'fill', 'transparency', 'selected')
        left = prop(v, 'text', 'leftMargin', 'default')
        css = f"--on:{'transparent' if clear and number(clear) == 100 else c('fill', 'fillColor', 'selected')};{f'--al:left;--pl:{number(left):.0f}px;' if left else ''}--t:{c('text', 'fontColor', 'default')};--ot:{c('text', 'fontColor', 'selected')};--hv:{c('fill', 'fillColor', 'hover')};--r:{100 * number(prop(v, 'shape', 'rectangleRoundedCurve', 'default')) / 50 * .18:.0f}px;gap:{number(prop(v, 'layout', 'cellPadding'))}px;grid-template-columns:repeat({number(prop(v, 'layout', 'columnCount')):.0f},1fr);font-size:{pt(prop(v, 'text', 'fontSize', 'default'))}"
        return css, "".join(f"<button data-go='{H.escape(n, quote=True)}'>{H.escape(n)}</button>" for n in names)

    def slicer(self, v):
        o, s = v["objects"], "selection:selected"
        c = lambda part, name, state: self.color(prop(v, part, name, state), {})
        css = f"--on:{c('fillCustom', 'fillColor', s)};--t:{c('value', 'fontColor', 'default')};--ot:{c('value', 'fontColor', s)};--hv:#ffffff1c;--r:{number(prop(v, 'shapeCustomRectangle', 'rectangleRoundedCurve', 'default'))}px;gap:{number(prop(v, 'layout', 'cellPadding'))}px;grid-template-columns:repeat({number(prop(v, 'layout', 'columnCount')):.0f},1fr);font-size:{pt(prop(v, 'value', 'fontSize', 'default'))}"
        entity, column = self.column(v["query"]["queryState"]["Values"]["projections"][0])
        options = sorted({r[(entity, column)] for r in self.tables[entity]})
        chosen = o.get("general")
        start = chosen and chosen[0]["properties"]["filter"]["filter"]["Where"][0]["Condition"]["In"]["Values"][0][0]["Literal"]["Value"]
        start = start and (start.strip("'") if start[0] == "'" else int(start.rstrip("L")))
        return css, (entity, column), options, start
