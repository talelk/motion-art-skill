"""Generate the synthetic operations sample as an editable PBIP. Run: python3 sample/build.py"""
import datetime as dt
import hashlib
import json
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "powerbi-motion"
OUT = HERE / "OpsSample"
NAME = "OpsSample"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
ROUTES = [("CMN-CDG", "Europe", 6, 180), ("CMN-JFK", "Americas", 2, 302), ("CMN-DKR", "Africa", 3, 174),
          ("CMN-MAD", "Europe", 4, 174), ("CMN-RAK", "Domestic", 5, 70), ("CMN-DXB", "Middle East", 1, 302)]
START, DAYS = dt.date(2026, 11, 1), 30

# name: (DAX, format string or None, is image)
MEASURES = {
    "Flights": ("SUM ( Operations[Flights operated] )", "#,0"),
    "Passengers": ("SUM ( Operations[Passengers carried] )", "#,0"),
    "Passengers LY": ("SUM ( Operations[Passengers last year] )", "#,0"),
    "Load factor": ("DIVIDE ( [Passengers], SUM ( Operations[Seats] ) )", "0.0%"),
    "On-time rate": ("DIVIDE ( SUM ( Operations[Flights on time] ), [Flights] )", "0.0%"),
    "Missed connections": ("SUM ( Operations[Connections missed] )", "#,0"),
    "Delay cost": ("SUM ( Operations[Delay cost MAD] )", "#,0"),
    "Delay budget": ("SUM ( Operations[Delay budget MAD] )", "#,0"),
    "Card load factor": ('KR.Progress ( "Load factor", [Load factor], "ring", "Passengers / seats", [UI Theme] )', None),
    "Card passengers": ('KR.KpiVariance ( "Passengers", [Passengers], [Passengers LY], "#,0", TRUE (), "vs same days last year", [UI Theme] )', None),
    "Card punctuality": ('KR.Status ( "On-time rate", [On-time rate], 0.85, 0.80, "0.0%", "On track|Watch|Action needed|No data", "Watch at 85%, act at 80%", [UI Theme] )', None),
    "Card missed connections": ("KR.Sparkline ( \"Missed connections\", [Missed connections], 'Calendar'[Date], [Missed connections], \"#,0\", \"Daily trend, scaled min to max\", [UI Theme] )", None),
    "Card delay cost": ('KR.TargetBar ( "Delay cost (MAD)", [Delay cost], [Delay budget], "#,0", FALSE (), "Tick marks the budget", [UI Theme] )', None),
}
COLUMNS = [("Date", "dateTime"), ("Route", "string"), ("Flights operated", "int64"), ("Flights on time", "int64"),
           ("Seats", "int64"), ("Passengers carried", "int64"), ("Passengers last year", "int64"),
           ("Connections missed", "int64"), ("Delay cost MAD", "int64"), ("Delay budget MAD", "int64")]
M_TYPES = {"dateTime": "date", "string": "text", "int64": "Int64.Type"}


def facts():
    rng, rows = random.Random(2026), []
    for d in range(DAYS):
        day = START + dt.timedelta(d)
        storm = 0.25 if 11 <= d <= 14 else 0
        for route, _, flights, seats in ROUTES:
            late = sum(rng.random() < 0.11 + storm + (0.06 if route == "CMN-CDG" else 0) for _ in range(flights))
            cap = flights * seats
            pax = round(cap * min(0.99, rng.gauss(0.81, 0.05)))
            rows.append((day, route, flights, flights - late, cap, pax, round(pax * rng.gauss(0.95, 0.04)),
                         sum(rng.randint(2, 14) for _ in range(late)), late * rng.randint(14, 34) * 1000, flights * 4200))
    return rows


def literal(v):
    if isinstance(v, dt.date):
        return f"#date({v.year}, {v.month}, {v.day})"
    return json.dumps(v)


def tmdl_table(name, columns, rows, measures=""):
    q = lambda n: f"'{n}'" if not n.isalnum() else n
    out = [f"table {q(name)}", ""]
    out += [measures] if measures else []
    for c, t in columns:
        out += [f"\tcolumn {q(c)}", f"\t\tdataType: {t}"]
        if t == "dateTime":
            out.append("\t\tformatString: yyyy-mm-dd")
        if t == "int64":
            out.append("\t\tisHidden")
        out += ["\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}", ""]
    types = ", ".join(f'#"{c}" = {M_TYPES[t]}' for c, t in columns)
    body = ",\n".join("\t\t\t\t\t{" + ", ".join(map(literal, r)) + "}" for r in rows)
    out += [f"\tpartition {q(name)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
            f"\t\t\t\t\tSource = #table(type table [{types}], {{", body, "\t\t\t\t\t})", "\t\t\t\tin", "\t\t\t\t\tSource", ""]
    return "\n".join(out)


def measures_tmdl(theme):
    out = []
    items = dict(MEASURES)
    items["UI Theme"] = (json.dumps(theme), None)
    for name, (dax, fmt) in items.items():
        out.append(f"\tmeasure '{name}' = {dax}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        if name.startswith("Card "):
            out.append("\t\tdataCategory: ImageUrl")
        if name == "UI Theme":
            out.append("\t\tisHidden")
        out.append("")
    return "\n".join(out)


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def field(kind, entity, prop):
    return {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def projection(kind, entity, prop, active=False):
    p = {"field": field(kind, entity, prop), "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}
    return {**p, "active": True} if active else p


def title(text):
    return {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{text}'")}}]}


def visuals(grid):
    m, gap, inner = grid["margin"], grid["gap"], grid["width"] - 2 * grid["margin"]
    M = lambda n: projection("Measure", "Operations", n)
    out = []

    def add(key, box, visual):
        z = 1000 * (len(out) + 1)
        x, y, w, h = box
        out.append({"$schema": SCHEMA + "item/report/definition/visualContainer/2.9.0/schema.json",
                    "name": hashlib.sha1(key.encode()).hexdigest()[:20],
                    "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
                    "visual": {**visual, "drillFilterOtherVisuals": True}})

    run = lambda t, size, weight: {"textRuns": [{"value": t, "textStyle": {"fontSize": size, "fontWeight": weight}}]}
    add("title", (m, 20, 780, 72), {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            run("Are we flying full, on time and within the delay budget?", "18pt", "bold"),
            run("November 2026. Synthetic data for demonstration.", "11pt", "normal")]}}]},
        "visualContainerObjects": {"background": [{"properties": {"show": lit("false")}}]}})
    slicer = lambda entity, prop, mode: {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [projection("Column", entity, prop, True)]}}},
        "objects": {"data": [{"properties": {"mode": lit(f"'{mode}'")}}]}}
    add("route", (m + 792, 20, 240, 72), slicer("Route", "Route", "Dropdown"))
    add("date", (m + 1044, 20, inner - 1044, 72), slicer("Calendar", "Date", "Between"))

    # Reuse the skill's own image binding so the sample also tests that asset.
    card = json.loads((SKILL / "assets/card.visual.json").read_text())["visual"]
    w = (inner - 4 * gap) // 5
    for i, name in enumerate(n for n in MEASURES if n.startswith("Card ")):
        v = json.loads(json.dumps(card))
        v["objects"]["image"][0]["properties"]["sourceField"] = {"expr": field("Measure", "Operations", name)}
        v["visualContainerObjects"]["general"] = [{"properties": {"altText": lit(f"'{name[5:].capitalize()}. The same values are in the route table.'")}}]
        add(name, (m + i * (w + gap), 104, w, 136), v)

    left = (inner - gap) // 2
    add("trend", (m, 252, left, 612), {
        "visualType": "lineChart",
        "query": {"queryState": {"Category": {"projections": [projection("Column", "Calendar", "Date", True)]},
                                 "Y": {"projections": [M("On-time rate")]}}},
        "visualContainerObjects": title("On-time rate by day")})
    add("table", (m + left + gap, 252, inner - left - gap, 612), {
        "visualType": "tableEx",
        "query": {"queryState": {"Values": {"projections": [projection("Column", "Route", "Route")] + [M(n) for n in (
            "Flights", "Passengers", "Load factor", "On-time rate", "Missed connections", "Delay cost", "Delay budget")]}}},
        "visualContainerObjects": title("Route detail")})
    return out


def main():
    with tempfile.TemporaryDirectory() as tmp:
        pack = Path(tmp) / "pack"
        subprocess.run(["node", SKILL / "scripts/design.cjs", SKILL / "assets/design/brands.json", pack, "0"], check=True, stdout=subprocess.DEVNULL)
        tokens, grid, light = (json.loads((pack / f).read_text()) for f in ("tokens.json", "grid.json", "Light.theme.json"))
        functions = (pack / "functions.tmdl").read_text()
    c = tokens["Light"]
    theme = "|".join([c[k] for k in ("Card", "Ink", "Muted", "Line", "Accent", "Good", "Warning", "Bad")]
                     + [str(tokens["grid"]["radius"]), str(tokens["duration"]), tokens["font"], "en-US"])
    if OUT.exists():
        shutil.rmtree(OUT)

    def write(path, data):
        p = OUT / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data if isinstance(data, str) else json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    report, model, d = f"{NAME}.Report/", f"{NAME}.SemanticModel/", "item/report/definition/"
    write(f"{NAME}.pbip", {"$schema": SCHEMA + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                           "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
    write(report + "definition.pbir", {"$schema": SCHEMA + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                                       "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
    write(report + "definition/version.json", {"$schema": SCHEMA + d + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    theme_file = "AtlasLight.json"
    write(report + "definition/report.json", {
        "$schema": SCHEMA + d + "report/3.0.0/schema.json",
        "themeCollection": {"customTheme": {"name": theme_file, "type": "RegisteredResources",
                                            "reportVersionAtImport": {"visual": "2.9.0", "report": "3.0.0", "page": "2.0.0"}}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": theme_file, "path": theme_file, "type": "CustomTheme"}]}]})
    write(report + "StaticResources/RegisteredResources/" + theme_file, light)
    page = "0f4c1a7be2d94c53a861"
    write(report + "definition/pages/pages.json", {"$schema": SCHEMA + d + "pagesMetadata/1.0.0/schema.json", "pageOrder": [page], "activePageName": page})
    write(report + f"definition/pages/{page}/page.json", {
        "$schema": SCHEMA + d + "page/2.0.0/schema.json", "name": page, "displayName": "Operations",
        "displayOption": "FitToPage", "height": grid["height"], "width": grid["width"]})
    for v in visuals(grid):
        write(report + f"definition/pages/{page}/visuals/{v['name']}/visual.json", v)

    write(model + "definition.pbism", {"$schema": SCHEMA + "item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
    write(model + "definition/database.tmdl", "database\n\tcompatibilityLevel: 1702\n")
    write(model + "definition/model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\n"
          "annotation __PBI_TimeIntelligenceEnabled = 0\n\nref table Operations\nref table Route\nref table Calendar\n")
    write(model + "definition/functions.tmdl", functions)
    write(model + "definition/relationships.tmdl",
          "relationship operations_route\n\tfromColumn: Operations.Route\n\ttoColumn: Route.Route\n\n"
          "relationship operations_calendar\n\tfromColumn: Operations.Date\n\ttoColumn: Calendar.Date\n")
    write(model + "definition/tables/Operations.tmdl", tmdl_table("Operations", COLUMNS, facts(), measures_tmdl(theme)))
    write(model + "definition/tables/Route.tmdl", tmdl_table("Route", [("Route", "string"), ("Region", "string")], [r[:2] for r in ROUTES]))
    write(model + "definition/tables/Calendar.tmdl", tmdl_table("Calendar", [("Date", "dateTime")], [(START + dt.timedelta(i),) for i in range(DAYS)]))
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
