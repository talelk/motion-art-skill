"""Judge the design of a report built with this skill, on its files: colours, contrast, grid, icons, repeated pictures, layouts that look alike.

A page whose main image never moves is a LOOK: a report of this skill shows something alive on every page.
It finds what a rule can find. Whether a page is beautiful, or answers its question, still needs your eyes on the captures.
--against names other reports, to see whether the new one repeats their composition.
"""
import argparse
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/desk"))
from rules import Finding, measures, show  # noqa: E402

ON = {"surface": ("ink", "muted"), "rail": ("rail-ink", "rail-quiet"), "accent": ("rail-deep",), "accent-soft": ("accent-strong",), "good-soft": ("good",), "bad-soft": ("bad",), "wait-soft": ("wait",)}
SMALL_TEXT = 4.5  # WCAG contrast for text under 24 px
HERO = .2  # share of the page that the main image takes
ALIKE = .7  # share of the page that two layouts cut in the same way
CELL = 20
STATIC = "static page: no large image moves. Let the object of the trade carry the figures and answer the choice, see concept.md"


def contrast(a, b):
    def light(c):
        parts = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(k * (p / 12.92 if p <= .04045 else ((p + .055) / 1.055) ** 2.4) for k, p in zip((.2126, .7152, .0722), parts, strict=True))
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + .05) / (y + .05)


def pictures(project):
    """{measure: DAX} over the whole model."""
    return {name: dax for p in sorted(Path(project).rglob("definition/tables/*.tmdl")) for _, name, dax in measures(p.read_text(encoding="utf-8"))}


def colour_findings(dax):
    """Roles that no theme defines, and pairs of text and background that are hard to read."""
    sheets = [dict(re.findall(r"--([\w-]+):([^;]+);", s)) for s in re.findall(r"svg\{(--[^}]+)\}", dax.get("Desk style", ""))]
    if not sheets:
        return
    own = {k for name, text in dax.items() if name != "Desk style" for k in re.findall(r"--([\w-]+):", text)}  # places of marks that travel
    for name, text in dax.items():
        for k in sorted(set(re.findall(r"var\(--([\w-]+)\)", text)) - own):  # a name completed by DAX has no closing bracket here
            if missing := [i for i, s in enumerate(sheets) if k not in s]:
                yield Finding("LOOK", name, f"colour role {k!r} is not in tokens.json{'' if len(missing) == len(sheets) else ' for one theme'}, so the mark is drawn black")
    for s, (back, texts) in itertools.product(sheets, ON.items()):
        for t in texts:
            if all(re.fullmatch(r"#[0-9A-Fa-f]{6}", s.get(k, "")) for k in (back, t)) and (c := contrast(s[t], s[back])) < SMALL_TEXT:
                yield Finding("HINT", "Desk style", f"{t} {s[t]} on {back} {s[back]} has a contrast of {c:.1f}, small text needs {SMALL_TEXT}")


def moves(text, animated):
    """The picture has motion and draws its marks from the data, or tells them one by one."""
    live = len(re.findall(r"<animate", text)) + sum(c in animated for cs in re.findall(r"class='([^']*)'", text) for c in cs.split())
    return live >= 12 or (live and "CONCATENATEX" in text)


def lives(info, visuals, dax, custom, animated):
    """A visual of a fifth of the page or more moves: a scene, a map or a drawing. A picture that fills the page is a background."""
    area = info["width"] * info["height"]
    for v in visuals:
        p, kind = v["position"], v["visual"]["visualType"]
        share = p["width"] * p["height"] / area
        if share >= HERO and (kind in custom or kind in ("shapeMap", "azureMap", "filledMap", "map") or (kind == "image" and share < .95 and moves(dax.get(measure_of(v), ""), animated))):
            return True
    return False


def read_pages(report):
    root = Path(report) / "definition/pages"
    for i in json.loads((root / "pages.json").read_text(encoding="utf-8"))["pageOrder"]:
        info = json.loads((root / i / "page.json").read_text(encoding="utf-8"))
        if "visibility" not in info:
            yield info, [v for f in sorted((root / i).glob("visuals/*/visual.json")) if not (v := json.loads(f.read_text(encoding="utf-8"))).get("isHidden")]


def measure_of(v):
    try:
        return v["visual"]["objects"]["image"][0]["properties"]["sourceField"]["expr"]["Measure"]["Property"]
    except (KeyError, IndexError):
        return None


def navigates(v):
    """Page tabs, or a button that opens a page."""
    kind = v["visual"]["visualType"]
    link = v["visual"].get("visualContainerObjects", {}).get("visualLink", [{}])[0].get("properties", {})
    return kind == "pageNavigator" or (kind == "actionButton" and "navigationSection" in link)


def lost_pages(report):
    """Pages with no way out, in a report whose other pages have tabs. With no tabs on any page, Power BI shows its own."""
    lost = {info["displayName"]: not any(navigates(v) for v in visuals) for info, visuals in read_pages(report)}
    if not all(lost.values()):
        for title in (t for t, gone in lost.items() if gone):
            yield Finding("LOOK", title, "no page tabs or page button, while other pages have them: the reader cannot leave this page")


def blocks(info, visuals):
    """Edges of the blocks of a page on a coarse grid. A picture that fills the page is a background, and a control is too small to shape it."""
    w, h, edges = info["width"], info["height"], set()
    for v in visuals:
        p = v["position"]
        if not .02 < p["width"] * p["height"] / (w * h) < .6:
            continue
        x0, y0, x1, y1 = (round(k / CELL) for k in (p["x"], p["y"], p["x"] + p["width"], p["y"] + p["height"]))
        edges |= {("v", x, y) for x in (x0, x1) for y in range(y0, y1)} | {("h", x, y) for y in (y0, y1) for x in range(x0, x1)}
    return edges


def likeness(a, b):
    return len(a & b) / len(a | b) if a and b else 0


def page_findings(report, dax):
    """Grid, icons and pictures shown several times."""
    used, shapes = {}, {}
    custom = {p.name for p in (Path(report) / "CustomVisuals").glob("*")}
    animated = set(re.findall(r"\.([\w-]+)\{[^{}]*animation", dax.get("Desk style", "")))
    for info, visuals in read_pages(report):
        title = info["displayName"]
        names = [m for v in visuals if (m := measure_of(v)) and v["position"]["width"] * v["position"]["height"] < .6 * info["width"] * info["height"]]
        for m in set(names):
            used.setdefault(m, []).append(title)
        off = [v["visual"]["visualType"] for v in visuals if any(round(v["position"][k], 2) % 4 for k in ("x", "y"))]
        if len(off) > len(visuals) / 4:
            yield Finding("HINT", title, f"{len(off)} of {len(visuals)} visuals are off the 4 px grid")
        if names and not any("class='i'" in dax.get(m, "") or "class='i " in dax.get(m, "") for m in (*names, *(measure_of(v) for v in visuals))):
            yield Finding("HINT", title, "no icon from the set: an icon beside each title helps the reader find it again")
        shapes[title] = blocks(info, visuals)
        if names and not lives(info, visuals, dax, custom, animated):
            yield Finding("LOOK", title, STATIC)
    for m in sorted(m for m, text in dax.items() if "data-starter" in text):
        yield Finding("LOOK", m, "still the wireframe of the starter: draw the scene of your idea, see concept.md")
    for m, where in used.items():
        if 2 < len(where) < len(shapes):  # on every page, it is the frame of the report
            yield Finding("HINT", m, f"same picture on {len(where)} pages, say it once")
    for (a, x), (b, y) in itertools.combinations(shapes.items(), 2):
        if (k := likeness(x, y)) > ALIKE:
            yield Finding("HINT", f"{a}, {b}", f"same layout at {100 * k:.0f} %, give one page another composition")


def inspect(project, against=()):
    project = Path(project)
    reports, dax = sorted(p for p in project.rglob("*.Report") if (p / "definition/pages/pages.json").exists()), pictures(project)
    found = list(colour_findings(dax))
    for r in reports:
        found += [*page_findings(r, dax), *lost_pages(r)]
        first = blocks(*next(read_pages(r)))
        for other in against:
            for o in sorted(Path(other).rglob("*.Report")):
                if o.resolve() != r.resolve() and (k := likeness(first, blocks(*next(read_pages(o))))) > ALIKE:
                    found.append(Finding("HINT", r.stem, f"opens with the layout of {o.stem} at {100 * k:.0f} %"))
    return found


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path, help="folder that holds the .pbip file")
    parser.add_argument("--against", type=Path, nargs="+", default=(), help="folders of other reports")
    a = parser.parse_args()
    if not any(a.project.rglob("*.Report")):
        sys.exit(f"FAIL | no report in {a.project}")
    findings = inspect(a.project, a.against)
    code = show(findings)
    print(f"{len(findings)} findings")
    sys.exit(code)
