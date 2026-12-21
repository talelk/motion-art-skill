"""Write an editable PBIP: report pages, theme, semantic model with inline data, and the KR function library.

A report supplies its tables, measures, relationships and pages in a Model. See assets/starter for a complete small example.
Checks run before anything is written, because Power BI reports these mistakes only when the project is opened.
"""
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import system
from rules import UDF_LEVEL, dax_problems

SKILL = Path(__file__).resolve().parents[2]
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
M_TYPES = {"double": "number", "dateTime": "date", "string": "text", "int64": "Int64.Type"}
DATA_ROLES = ("blue", "yellow", "sky", "red", "subtle", "ice")
q = lambda n: n if n.isalnum() else "'" + n.replace("'", "''") + "'"  # TMDL doubles an apostrophe inside a name


# Values and fields ------------------------------------------------------------
def literal(v):
    """One value in Power Query M. M knows no backslash escape: an accent stays as it is and a quote is doubled."""
    if isinstance(v, dt.date):
        return f"#date({v.year}, {v.month}, {v.day})"
    if isinstance(v, str):
        text = v.replace("#(", "#(#)(").replace('"', '""').replace("\r", "#(cr)").replace("\n", "#(lf)").replace("\t", "#(tab)")
        return f'"{text}"'
    return json.dumps(v)


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def field(kind, entity, prop):
    return {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def projection(kind, entity, prop, active=False):
    p = {"field": field(kind, entity, prop), "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}
    return {**p, "active": True} if active else p


def measure(b, name):
    table = next((t for t, ms in b.MEASURES.items() if name in ms), None)
    if table is None:
        raise SystemExit(f"A page uses the measure {name!r}, and no table holds it")
    return projection("Measure", table, name)


def date_format(column):
    """Format of a date column in the model. The browser preview reads it here too, so both show the same text."""
    return "mmm" if column in ("Mois", "Month") else "d mmm"


class Page:
    """One report page with a question and a caption."""

    def __init__(self, name, grid, question, caption):
        self.name, self.grid = name, grid
        self.id = hashlib.sha1(f"page {name}".encode()).hexdigest()[:20]
        self.m, self.gap = grid["margin"], grid["gap"]
        self.inner = grid["width"] - 2 * self.m
        self.visuals, self.interactions, self.background, self.hidden = [], [], None, False
        self.bookmarks = []  # (name, title, {visual: shown}) : see app.drawer
        run = lambda t, size, weight: {"textRuns": [{"value": t, "textStyle": {"fontSize": size, "fontWeight": weight}}]}
        self.add("title", (self.m, 20, 780, 72), {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [run(question, "18pt", "bold"), run(caption, "11pt", "normal")]}}]},
            "visualContainerObjects": {"background": [{"properties": {"show": lit("false")}}]}})

    def add(self, key, box, visual):
        z = 1000 * (len(self.visuals) + 1)
        x, y, w, h = box
        name = hashlib.sha1(f"{self.name} {key}".encode()).hexdigest()[:20]
        if any(v["name"] == name for v in self.visuals):  # Power BI would keep one of the two, and the other would vanish without a word
            raise SystemExit(f"{self.name}: two visuals use the key {key!r}, give each its own")
        self.visuals.append({"$schema": SCHEMA + "item/report/definition/visualContainer/2.9.0/schema.json", "name": name,
                             "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
                             "visual": {**visual, "drillFilterOtherVisuals": True}})
        return name

    def files(self):
        page = {"$schema": SCHEMA + "item/report/definition/page/2.0.0/schema.json", "name": self.id, "displayName": self.name,
                "displayOption": "FitToPage", "height": self.grid["height"], "width": self.grid["width"]}
        if self.interactions:
            page["visualInteractions"] = [{"source": a, "target": b, "type": "NoFilter"} for a, b in self.interactions]
        if self.hidden:
            page["visibility"] = "HiddenInViewMode"
        if self.background:
            page["objects"] = {"background": [{"properties": {"color": {"solid": {"color": lit(f"'{self.background}'")}}, "transparency": lit("0D")}}]}
        yield f"{self.id}/page.json", page
        for v in self.visuals:
            yield f"{self.id}/visuals/{v['name']}/visual.json", v


def bookmark(page, name, title, shown):
    """A bookmark that only shows or hides the visuals it names. It keeps every choice of the reader. Structure from a report published by Microsoft."""
    kinds = {v["name"]: v["visual"]["visualType"] for v in page.visuals}
    state = {n: {"singleVisual": {"visualType": kinds[n], "objects": {}, **({} if on else {"display": {"mode": "hidden"}})}} for n, on in shown.items()}
    return {"$schema": SCHEMA + "item/report/definition/bookmark/2.1.0/schema.json", "displayName": title, "name": name, "options": {"applyOnlyToTargetVisuals": True, "targetVisualNames": list(shown), "suppressData": True},
            "explorationState": {"version": "1.3", "activeSection": page.id, "sections": {page.id: {"visualContainers": state}}}}


# Checks -----------------------------------------------------------------------
def check_model(b):
    """Names used twice, DAX mistakes, tables without a source and totals that do not add up. Stops the build with every problem found."""
    seen, out = set(), []
    for table, ms in b.MEASURES.items():
        if table not in b.TABLES:  # its measures would be left out of the model, and the preview would still draw them
            out.append(f"{table}: holds measures and is not in TABLES, so Power BI would not receive them")
        own = {m.casefold() for m in ms}
        clash = own & {c.casefold() for c, _ in b.TABLES.get(table, ([], []))[0]} | own & seen
        out += [f"{table}: names used twice {sorted(clash)}"] if clash else []
        out += [f"{table}[{m}]: {p}" for m, (dax, _) in ms.items() for p in dax_problems(dax)]
        seen |= own
    for table, (columns, rows) in b.TABLES.items():
        out += [f"{table}: a row does not have {len(columns)} values"] if any(len(r) != len(columns) for r in rows) else []
    out += [f"NOTES: no measure named {n!r}" for n in (getattr(b, "NOTES", None) or {}) if not any(n in ms for ms in b.MEASURES.values())]
    sources = getattr(b, "SOURCES", None)
    if sources is not None:
        used = getattr(b, "TABLE_SOURCES", {})
        for table in b.TABLES:
            keys = used.get(table)
            if not keys:
                out.append(f"{table}: no entry in TABLE_SOURCES. Use a document, or 'sample', 'computed' or 'layout'")
            else:
                out += [f"{table}: unknown source {k!r}" for k in ([keys] if isinstance(keys, str) else keys) if k not in sources and k not in ("sample", "computed", "layout")]
        for name, parts, total, slack in getattr(b, "TOTALS", []):
            if abs(sum(parts) - total) > slack + 1e-9:
                out.append(f"{name}: the parts give {sum(parts):g}, the published total is {total:g}")
    if out:
        raise SystemExit("\n".join(out))


def register(b):
    """SOURCES.md: where each table comes from, and which document won when two disagree."""
    out = ["# Sources", "", "| Key | Document | Page | Dated | Read on | Link |", "| --- | --- | --- | --- | --- | --- |"]
    out += ["| " + " | ".join([k, *(str(s.get(f, "")) for f in ("title", "page", "dated", "read", "url"))]) + " |" for k, s in b.SOURCES.items()]
    out += ["", "| Table | Source |", "| --- | --- |"]
    out += [f"| {t} | {k if isinstance(k, str) else ', '.join(k)} |" for t, k in b.TABLE_SOURCES.items()]
    if getattr(b, "CONFLICTS", []):
        out += ["", "| Figure | Kept | From | Set aside | From | Why |", "| --- | --- | --- | --- | --- | --- |"]
        out += ["| " + " | ".join(map(str, c)) + " |" for c in b.CONFLICTS]
    return "\n".join(out) + "\n"


# Model ------------------------------------------------------------------------
def tmdl_table(b, name, columns, rows, measures=""):
    out = [f"table {q(name)}", ""]
    out += [measures] if measures else []
    for c, t in columns:
        out += [f"\tcolumn {q(c)}", f"\t\tdataType: {t}"]
        if t == "dateTime":
            out.append(f"\t\tformatString: {date_format(c)}")
        if t in ("int64", "double") and (name, c) not in b.VISIBLE_NUMBERS or c == "Shape":
            out.append("\t\tisHidden")
        out += ["\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}", ""]
    types = ", ".join(f'#"{c}" = {M_TYPES[t]}' for c, t in columns)
    body = ",\n".join("\t\t\t\t\t{" + ", ".join(map(literal, r)) + "}" for r in rows)
    out += [f"\tpartition {q(name)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
            f"\t\t\t\t\tSource = #table(type table [{types}], {{", body, "\t\t\t\t\t})", "\t\t\t\tin", "\t\t\t\t\tSource", ""]
    return "\n".join(out)


def measures_tmdl(items, notes=None):
    """notes: measure name -> sentence shown in the Data pane. A report that gives notes also gets its pictures and colours sorted into folders."""
    out = []
    for name, (dax, fmt) in items.items():
        if notes and name in notes:
            out.append(f"\t/// {notes[name]}")
        # TMDL reads a line of a formula only when it is deeper than the measure's own properties.
        dax = dax.strip().replace("\n", "\n\t\t\t")
        out.append("\tmeasure '" + name.replace("'", "''") + f"' = {dax}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        if name.startswith("Card "):
            out.append("\t\tdataCategory: ImageUrl")
        if notes:
            kind = {"Card": "Pictures", "Color": "Colours", "Ui": "Colours", "Desk": "Pictures"}.get(name.split(" ")[0])
            out += [f"\t\tdisplayFolder: {kind}"] if kind else []
        if name == "UI Theme":
            out.append("\t\tisHidden")
        out.append("")
    return "\n".join(out)


def compile_tokens(mode="Light", radius="3"):
    """Run the design compiler. Returns its tokens, page grid, Power BI theme and DAX functions."""
    with tempfile.TemporaryDirectory() as tmp:
        pack = Path(tmp) / "pack"
        subprocess.run(["node", SKILL / "scripts/design.cjs", SKILL / "assets/design/brands.json", pack, radius], check=True, stdout=subprocess.DEVNULL)
        return (*(json.loads((pack / f).read_text()) for f in ("tokens.json", "grid.json", f"{mode}.theme.json")), (pack / "functions.tmdl").read_text())


def theme_text(tokens, mode="Light"):
    """Style argument of the KR.* card functions."""
    c = tokens[mode]
    return "|".join([c[k] for k in ("Card", "Ink", "Muted", "Line", "Accent", "Good", "Warning", "Bad")]
                    + [str(tokens["grid"]["radius"]), str(tokens["duration"]), tokens["font"], "en-US", "ltr"])


def own_look(look, name, data=DATA_ROLES):
    """Native visuals fall back to the theme, so it carries the report's own colours."""
    own = system.TOKENS["Light"]
    return look | {"name": name, "dataColors": [own[k] for k in data], "foreground": own["ink"], "background": own["surface"], "tableAccent": own["blue"]}


def report_files(name, pages, look, theme_file, packages, resources):
    """(path, content) of the .Report folder, apart from the custom visuals."""
    definition = "item/report/definition/"
    yield "definition.pbir", {"$schema": SCHEMA + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{name}.SemanticModel"}}}
    yield "definition/version.json", {"$schema": SCHEMA + definition + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"}
    yield "definition/report.json", {
        "$schema": SCHEMA + definition + "report/3.0.0/schema.json",
        "themeCollection": {"customTheme": {"name": theme_file, "type": "RegisteredResources",
                                            "reportVersionAtImport": {"visual": "2.9.0", "report": "3.0.0", "page": "2.0.0"}}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": theme_file, "path": theme_file, "type": "CustomTheme"}, *({"name": f, "path": f, "type": kind} for f, (kind, _) in resources.items())]}, *packages]}
    yield "StaticResources/RegisteredResources/" + theme_file, look
    for file, (_, text) in resources.items():
        yield "StaticResources/RegisteredResources/" + file, text
    marks = [(p, *m) for p in pages for m in p.bookmarks]
    for p, mark, title, shown in marks:
        yield f"definition/bookmarks/{mark}.bookmark.json", bookmark(p, mark, title, shown)
    if marks:
        yield "definition/bookmarks/bookmarks.json", {"$schema": SCHEMA + definition + "bookmarksMetadata/1.0.0/schema.json", "items": [{"name": m[1]} for m in marks]}
    yield "definition/pages/pages.json", {"$schema": SCHEMA + definition + "pagesMetadata/1.0.0/schema.json", "pageOrder": [p.id for p in pages], "activePageName": pages[0].id}
    for p in pages:
        for path, data in p.files():
            yield "definition/pages/" + path, data


def custom_visual(source):
    """GUID, resource package and files of one packaged .pbiviz.json."""
    text = source.read_text(encoding="utf-8")
    plugin, file = json.loads(text), source.name
    guid = plugin["visual"]["guid"]
    manifest = {"version": plugin["visual"]["version"], "author": plugin["author"], "visual": plugin["visual"],
                "resources": [{"resourceId": "rId0", "sourceType": 5, "file": f"resources/{file}"}], "metadata": {"pbivizjson": {"resourceId": "rId0"}}}
    return guid, {"name": guid, "type": "CustomVisual", "items": [{"name": file, "path": file, "type": "CustomVisualMetadata"}]}, {
        f"CustomVisuals/{guid}/package.json": manifest, f"CustomVisuals/{guid}/resources/{file}": text}


def model_files(b, functions, culture="en-US", tables=None, extra=None):
    """(path, content) of the .SemanticModel folder."""
    used, extra = {t: v for t, v in b.TABLES.items() if tables is None or t in tables}, extra or {}
    yield "definition.pbism", {"$schema": SCHEMA + "item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}}
    yield "definition/database.tmdl", f"database\n\tcompatibilityLevel: {UDF_LEVEL}\n"
    yield "definition/model.tmdl", (f"model Model\n\tculture: {culture}\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: {culture}\n\n"
                                    "annotation __PBI_TimeIntelligenceEnabled = 0\n\n" + "".join(f"ref table {q(t)}\n" for t in used))
    yield "definition/functions.tmdl", functions
    if b.RELATIONSHIPS:  # an empty file is not a valid definition
        yield "definition/relationships.tmdl", "\n".join(
            f"relationship {x.lower()}_{y.lower()}\n\tfromColumn: {q(x)}.{q(k)}\n\ttoColumn: {q(y)}.{q(k)}\n" for x, y, k in b.RELATIONSHIPS)
    for table, (columns, rows) in used.items():
        items = {**b.MEASURES.get(table, {}), **extra.get(table, {})}
        yield f"definition/tables/{table}.tmdl", tmdl_table(b, table, columns, rows, measures_tmdl(items, getattr(b, "NOTES", None)))


def refuse_foreign(target):
    """Only an older build of the same report, or an empty folder, may be replaced."""
    if target.exists() and any(target.iterdir()) and not (target / f"{target.name}.pbip").exists():
        raise SystemExit(f"{target} exists and is not a build of this report")


def write_project(b, target, pages, look, theme_file, functions, culture="en-US", visuals=None, resources=None, tables=None, extra=None):
    """Write the PBIP folder, once every check has passed and every file is ready. An older build of the same report is replaced.

    pages: function (GUID of each custom visual) that returns the pages. visuals: {key: packaged .pbiviz.json}.
    resources: {file name: (kind, text or bytes)}, such as {"site.jpg": ("Image", photo)}. tables: names to keep. extra: {table: more measures}.
    """
    check_model(b)
    target, name = Path(target), Path(target).name
    refuse_foreign(target)
    packed = {key: custom_visual(source) for key, source in (visuals or {}).items()}
    files = {f"{name}.pbip": {"$schema": SCHEMA + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                              "artifacts": [{"report": {"path": f"{name}.Report"}}], "settings": {"enableAutoRecovery": True}}}
    for _, _, own in packed.values():
        files |= {f"{name}.Report/{path}": data for path, data in own.items()}
    built = pages({key: guid for key, (guid, _, _) in packed.items()})
    if getattr(b, "CHECKS", None):
        import recette  # needs kit and native, which read the colours of the report
        built = recette.attach(b, built, {"width": 1440, "height": 900, "margin": 40, "gap": 16}, functions, culture)
        check_model(b)
    files |= {f"{name}.Report/{path}": data for path, data in report_files(name, built, look, theme_file, [p for _, p, _ in packed.values()], resources or {})}
    files |= {f"{name}.SemanticModel/{path}": data for path, data in model_files(b, functions, culture, tables, extra)}
    if getattr(b, "SOURCES", None) is not None:
        files["SOURCES.md"] = register(b)
    if target.exists():
        shutil.rmtree(target)
    for path, data in files.items():
        p = target / path
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            p.write_bytes(data)
            continue
        p.write_text(data if isinstance(data, str) else json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {target}")


class Model:
    """The report as the page functions see it. They receive it as `b`."""
    json, SKILL, Page = json, SKILL, Page
    lit, field, projection = staticmethod(lit), staticmethod(field), staticmethod(projection)

    def __init__(self, tables, measures, relationships=(), visible=(), sources=None, table_sources=None, totals=(), conflicts=(), notes=None, checks=()):
        self.TABLES, self.MEASURES, self.RELATIONSHIPS, self.VISIBLE_NUMBERS = tables, measures, relationships, set(visible)
        self.SOURCES, self.TABLE_SOURCES, self.TOTALS, self.CONFLICTS = sources, table_sources or {}, totals, conflicts
        self.CHECKS = checks  # figures from the documents, for the acceptance page: see recette.py
        self.NOTES = notes  # {measure: sentence for the Data pane}

    def measure(self, name):
        return measure(self, name)

    def build(self, target, pages, culture="en-US", data=DATA_ROLES, visuals=None, resources=None):
        """pages: function (b, grid, guids). Returns the folder."""
        _, grid, look, functions = compile_tokens()
        name = Path(target).name
        write_project(self, target, lambda guids: pages(self, grid, guids), own_look(look, name, data), f"{name}Light.json", functions, culture, visuals, resources)
        return Path(target)
