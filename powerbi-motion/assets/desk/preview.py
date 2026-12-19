"""Draw a generated report in a browser: every panel is the SVG its DAX measure returns, computed by the simulator.

Native tables, charts, slicers and page tabs are stand-ins drawn by natives.py from the same JSON. It is a preview, not Power BI.
Run through a report: python3 report.py preview [font folder]. The font folder holds Selawik (OFL), Microsoft's metric match for Segoe UI.

Three steps: Book reads the project and computes every state of every page, budget() counts what it costs, document() fills preview.html.
"""
import base64
import html as H
import itertools
import json
import re
from pathlib import Path
from urllib.parse import unquote

import daxsim
from natives import Draw, value
from rules import PAGE_VISUALS, PICTURE_GOAL, TEXT_LIMIT

SKILL, TOUR, SHELL = Path(__file__).resolve().parents[2], Path(__file__).with_name("tour.html"), Path(__file__).with_name("preview.html")
NOTE = "Browser preview. Native tables, charts and buttons are stand-ins. Not opened in Power BI Desktop."
THEMES, MARK = ("Light", "Dark"), "@STYLE@"  # MARK stands for the style element, which every picture repeats
FONTS = (("selawk", 400), ("selawksb", 600), ("selawkb", 700))


def tour(steps_file):
    """Film script from a JSON file: duration, cursor colour and steps [second, page, [choice], label of the control the pointer clicks]."""
    s = json.loads(Path(steps_file).read_text(encoding="utf-8"))
    return TOUR.read_text(encoding="utf-8").replace("/*STEPS*/[]", json.dumps(s["steps"], ensure_ascii=False)).replace("/*DURATION*/0", str(s["duration"])).replace("/*CURSOR*/", s["cursor"])


def in_theme(name):
    return {("Theme", "Theme"): {name}}


def settings(visual, clean=lambda v: v):
    """Objects of a custom visual as an HTML attribute."""
    return H.escape(json.dumps({part: {n: clean(value(x)) for n, x in e[0]["properties"].items()} for part, e in visual["objects"].items()}), quote=True)


class Store:
    """Keeps each distinct item once and returns its number."""

    def __init__(self):
        self.items, self.index = [], {}

    def keep(self, item):
        k = json.dumps(item)
        if k not in self.index:
            self.index[k] = len(self.items)
            self.items.append(item)
        return self.index[k]


class Book:
    """The generated project with the picture of every visual in every state."""

    def __init__(self, b, project, locale, packed, by_page):
        self.root = project / f"{project.name}.Report/definition/pages"
        self.by_page, self.longest = by_page, {}
        measures, rows = {k: v for ms in b.MEASURES.values() for k, v in ms.items()}, daxsim.tables(b)
        functions = daxsim.parse_functions((SKILL / "assets/dax/functions.tmdl").read_text(encoding="utf-8"))
        self.run = daxsim.Engine(functions, {k: dax for k, (dax, _) in measures.items()} | {"UI Theme": '"x"'}, rows).run
        self.draw = Draw(self.run, lambda v, f: daxsim.fmt(v, f, locale), rows, {k: f for k, (_, f) in measures.items()})
        self.style = {t: self.run("[Desk style]", in_theme(t)) for t in THEMES}
        self.packed = {}
        for key, source in (packed or {}).items():
            pkg = json.loads(Path(source).read_text(encoding="utf-8"))
            self.packed[pkg["visual"]["guid"]] = (key, pkg["content"])
        index = self.read("pages.json")
        self.start, self.order = index["activePageName"], [self.read(f"{i}/page.json") for i in index["pageOrder"]]
        self.pages = [self.page(i) for i in self.order]

    def read(self, path):
        return json.loads((self.root / path).read_text(encoding="utf-8"))

    def visuals(self, info):
        return sorted((json.loads(f.read_text(encoding="utf-8")) for f in (self.root / info["name"]).glob("visuals/*/visual.json")), key=lambda v: v["position"]["z"])

    def page(self, info):
        """Frame of the page, its slicers, and for each combination of choices the number of the drawing in each place."""
        out, parts, slicers, scenes = [], [], [], []
        for x in self.visuals(info):
            v, p = x["visual"], x["position"]
            kind, box = v["visualType"], f"left:{p['x']}px;top:{p['y']}px;width:{p['width']}px;height:{p['height']}px"
            if kind == "pageNavigator":
                css, inner = self.draw.tabs(v, [o["displayName"] for o in self.order])
                out.append(f"<div class='v slicer tabs' style='{box};{css}'>{inner}</div>")
            elif kind == "advancedSlicerVisual":
                css, field, options, start = self.draw.slicer(v)
                buttons = "".join(f"<button>{i}</button>" for i in options)
                if field[0] == "Theme":
                    out.append(f"<div class='v slicer theme' style='{box};{css}'>{buttons}</div>")
                    continue
                out.append(f"<div class='v slicer' style='{box};{css}' data-slicer={len(slicers)}>{buttons}</div>")
                slicers.append({"name": x["name"], "key": field, "options": options, "start": start})
            elif kind in self.packed and "Scene" in v["query"]["queryState"]:  # one text measure drives the visual, and the pages share one scene
                out.append(f"<div class=v style='{box}' data-scene={len(scenes)} data-kind='{self.packed[kind][0]}' data-objects='{settings(v)}'></div>")
                scenes.append(v["query"]["queryState"]["Scene"]["projections"][0]["field"]["Measure"]["Property"])
            elif kind in self.packed:
                key = self.packed[kind][0]
                out.append(f"<div class=v style='{box}' data-custom='{key}' data-id='{info['displayName'] if self.by_page else key}' data-objects='{settings(v, lambda t: t.replace(chr(39) * 2, chr(39)))}'></div>")
            else:
                alt = H.escape(value(v["visualContainerObjects"]["general"][0]["properties"]["altText"]), quote=True)
                out.append(f"<div class='v {'native' if kind != 'image' else ''}' style='{box}' data-part={len(parts)} role=img aria-label='{alt}'></div>")
                parts.append((x["name"], v, p))
        states, store = self.states(info, parts, slicers, scenes)
        return {"id": info["name"], "name": info["displayName"], "html": "".join(out), "slicers": [{"key": list(s["key"]), "options": s["options"], "start": s["start"]} for s in slicers], "states": states, "art": store.items}

    def states(self, info, parts, slicers, scenes):
        states, store, done = {}, Store(), {}
        apart = {(i["source"], i["target"]) for i in info.get("visualInteractions", [])}

        def art(uri):
            return store.keep(unquote(uri.split(",", 1)[1]).replace(self.style["Light"], MARK).replace(self.style["Dark"], MARK))

        def drawing(v, p, flt):
            if v["visualType"] == "image":
                name = v["objects"]["image"][0]["properties"]["sourceField"]["expr"]["Measure"]["Property"]
                uri = self.run(f"[{name}]", flt)
                self.longest[name] = max(self.longest.get(name, 0), len(uri))
                return art(uri)
            return store.keep([getattr(self.draw, v["visualType"])(v, p["width"], p["height"], flt | in_theme(t), art) for t in THEMES])

        for combo in itertools.product(*[s["options"] + ([] if s["start"] is not None else [None]) for s in slicers]):
            chosen, items = [(s, c) for s, c in zip(slicers, combo, strict=True) if c is not None], []
            for i, (name, v, p) in enumerate(parts):
                flt = {s["key"]: {c} for s, c in chosen if (s["name"], name) not in apart}
                k = (i, str(flt))
                if k not in done:
                    done[k] = drawing(v, p, flt)
                items.append(done[k])
            items += [store.keep(self.run(f"[{name}]", {s["key"]: {c} for s, c in chosen})) for name in scenes]
            states[json.dumps(combo, separators=(",", ":"), ensure_ascii=False)] = items
        return states, store


def budget(book):
    """One line per page: what Power BI has to query and draw."""
    yield "Page | visuals | pictures | redrawn by a choice | heaviest page state, characters"
    for info, p in zip(book.order, book.pages, strict=True):
        kinds = [x["visual"]["visualType"] for x in book.visuals(info)]
        places = list(zip(*p["states"].values(), strict=True))
        size = max(sum(len(p["art"][k]) for k in set(s) if isinstance(p["art"][k], str)) for s in p["states"].values())
        yield f"{info['displayName']} | {len(kinds)} | {kinds.count('image')} | {sum(len(set(c)) > 1 for c in places)} of {len(places)} | {size}" + (f" | LOOK: more than {PAGE_VISUALS} visuals" if len(kinds) > PAGE_VISUALS else "")


def font_faces(folder):
    """Embedded fonts. Without them the page uses the Segoe UI of the machine."""
    if not folder or not (Path(folder) / f"{FONTS[0][0]}.ttf").exists():
        return ""
    data = lambda f: base64.b64encode((Path(folder) / f"{f}.ttf").read_bytes()).decode()
    return "".join(f"@font-face{{font-family:Selawik;font-weight:{w};src:url(data:font/ttf;base64,{data(f)})}}" for f, w in FONTS)


def document(book, title, locale, note, fonts, film, custom):
    js = lambda o: json.dumps(o).replace("<", "\\u003c")
    first, contents = book.order[0], [c for _, c in book.packed.values()]
    parts = {
        "LANG": locale[:2], "TITLE": H.escape(title, quote=False), "FONTS": fonts, "NOTE": note, "MARK": MARK, "WIDTH": str(first["width"]), "HEIGHT": str(first["height"]),
        "BACKGROUND": value(first["objects"]["background"][0]["properties"]["color"]["solid"]["color"]),
        "SECTIONS": "".join(f'<section class=page data-page={p["id"]}>{p["html"]}</section>' for p in book.pages),
        "VISUAL_CSS": "".join(c["css"] for c in contents), "VISUAL_JS": "".join(f"<script>{c['js'].replace('</script', '<' + chr(92) + '/script')}</script>" for c in contents),
        "PAGES": js([{k: p[k] for k in ("id", "name", "slicers", "states", "art")} for p in book.pages]), "DATA": js(custom or {}),
        "GUID": js({key: guid for guid, (key, _) in book.packed.items()}), "STYLE": js([book.style[t] for t in THEMES]), "FILM": js(film), "START": js(book.start)}
    return re.sub(r"%%(\w+)%%", lambda m: parts[m[1]], SHELL.read_text(encoding="utf-8").rstrip("\n"))  # one pass, so text inside a part is never read as a place


def render(b, project, out, title, locale="en-US", note=NOTE, font_folder=None, tour=None, packed=None, custom=None, by_page=True):
    """b: the model. project: the PBIP folder. tour: the script that tour() returns, or None.
    packed: {key: packaged .pbiviz.json}. custom: rows for each custom visual. by_page: one object per page instead of one for all."""
    book, fonts = Book(b, Path(project), locale, packed, by_page), font_faces(font_folder)
    print(*budget(book), sep="\n")
    if not fonts:
        print("NOTE | no Selawik font embedded. Without Segoe UI on this machine, texts look wider than in Power BI and the state check reports cuts that are not there")
    Path(out).write_text(document(book, title, locale, note, fonts, bool(tour), custom) + (tour or ""), encoding="utf-8")
    name, size = max(book.longest.items(), key=lambda x: x[1], default=("", 0))
    print(f"Wrote {out} | longest picture {size} characters, {name}" + (f" | LOOK: the goal is {PICTURE_GOAL}" if size > PICTURE_GOAL else ""))
    for k, (n, total) in sorted(book.draw.hidden.items()):
        if n:
            print(f"NOTE | table {k!r} never shows {n} of its {total} rows: their measures are blank")
    if size > TEXT_LIMIT:
        raise SystemExit(f"{name} passes {TEXT_LIMIT} characters. Repeat shapes with <use> or split the picture")
