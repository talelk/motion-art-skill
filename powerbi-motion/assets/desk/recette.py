"""The acceptance page: a hidden page where the Power BI engine checks itself against known answers.

The browser preview computes DAX with a simulator. This page is how a person finds out, in one look at Power BI Desktop, whether the real engine agrees.
A report turns it on by giving CHECKS, figures copied from its documents: [(label, DAX expression, expected number or text), ...].
The page adds one check for each picture, with no choice and with the last choice of every slicer: its length must be the length the simulator found.
"""
import math

import daxsim

TABLE = "Recette"
WORDS = {
    "fr": {"page": "Recette", "sum": "contrôles réussis", "good": "Le moteur de Power BI donne les valeurs attendues.", "bad": "Regarder les lignes KO du tableau.",
           "motion": "Ce point doit se déplacer sans arrêt.", "letters": "Lettres à vérifier : é è ç à œ, R&amp;D, l'été, 12 %", "cols": ("N°", "Contrôle", "Attendu", "Obtenu", "Verdict"),
           "none": "sans choix", "last": "avec choix", "picture": "Image"},
    "en": {"page": "Acceptance", "sum": "checks passed", "good": "The Power BI engine returns the expected values.", "bad": "Look at the KO rows of the table.",
           "motion": "This dot must keep moving.", "letters": "Letters to check: é è ç à œ, R&amp;D, l'été, 12 %", "cols": ("No.", "Check", "Expected", "Result", "Verdict"),
           "none": "no choice", "last": "with choices", "picture": "Picture"}}
SLACK = .0025  # a rounding rule that differs by one digit changes a picture by a few characters, an error changes it by far more
GREEN, RED, INK, MUTED = "#0F7B4F", "#B3261E", "#16202C", "#5A6675"


def words(culture):
    return WORDS["fr" if culture.startswith("fr") else "en"]


def engine(b, functions):
    items = {name: dax for ms in b.MEASURES.values() for name, (dax, _) in ms.items()}
    return daxsim.Engine(daxsim.parse_functions(functions), items | {"UI Theme": '"x"'}, daxsim.tables(b))


def picture_checks(b, pages, run, w):
    """One check for each picture and each of two states, as (label, DAX, expected length, slack)."""
    out, seen = [], set()
    for page in pages:
        visuals = [(v["visual"]["visualType"], v["visual"]) for v in page.visuals]
        names = [v["objects"]["image"][0]["properties"]["sourceField"]["expr"]["Measure"]["Property"] for kind, v in visuals if kind == "image" and "sourceField" in v["objects"]["image"][0]["properties"]]
        fields = [v["query"]["queryState"]["Values"]["projections"][0]["field"]["Column"] for kind, v in visuals if kind == "advancedSlicerVisual"]
        choices = []
        for f in fields:
            table, column = f["Expression"]["SourceRef"]["Entity"], f["Property"]
            at = [c for c, _ in b.TABLES[table][0]].index(column)
            choices.append((table, column, max(r[at] for r in b.TABLES[table][1])))
        for name in names:
            for state, chosen in ((w["none"], []), (w["last"], choices)):
                key = (name, str(chosen))
                if key in seen:
                    continue
                seen.add(key)
                filters = "".join(f", '{t}'[{c}] = " + (f'"{v}"' if isinstance(v, str) else str(v)) for t, c, v in chosen)
                dax = f"LEN ( CALCULATE ( [{name}]{filters} ) )" if filters else f"LEN ( [{name}] )"
                size = run(dax, {})
                if (name, size) in seen:  # a picture that no choice changes needs one check
                    continue
                seen.add((name, size))
                out.append((f"{w['picture']} {name.removeprefix('Card ')}, {state}", dax, size, max(4, math.ceil(size * SLACK))))
    return out


def number(v):
    """A number as DAX and as the page write it. Fixed decimals only: DAX writes 12 with "0.##" as "12."."""
    return f"{v:.4f}" if isinstance(v, float) else str(v)


def shown(v):
    return f"{v:.2f}" if isinstance(v, float) else str(v)


def card(w, rows):
    """The summary. It holds what a person must see with their own eyes: motion, accents and the count."""
    from system import S, T, svg
    style = "<style>text{font-family:'Segoe UI',Selawik,Arial,sans-serif}@keyframes go{to{transform:translateX(220px)}}.go{animation:go 2.4s ease-in-out infinite alternate}</style>"
    body = (f"{style}<rect width='1360' height='108' rx='10' style='fill:#F3F6F9'/>"
            f"<circle cx='54' cy='54' r='26' style='fill:{S(f'IF ( __ok = {rows}, {chr(34)}{GREEN}{chr(34)}, {chr(34)}{RED}{chr(34)} )')}'/>"
            f"<path d='{S(f'IF ( __ok = {rows}, {chr(34)}M42 55l8 8l16 -17{chr(34)}, {chr(34)}M44 44l20 20M64 44l-20 20{chr(34)} )')}' fill='none' stroke='#FFFFFF' stroke-width='4' stroke-linecap='round' stroke-linejoin='round'/>"
            f"<text x='98' y='50' style='font-size:24px;font-weight:600;fill:{INK}'>{T(f'__ok & {chr(34)} / {rows} {w["sum"]}{chr(34)}')}</text>"
            f"<text x='98' y='76' style='font-size:14px;fill:{MUTED}'>{T(f'IF ( __ok = {rows}, {chr(34)}{w["good"]}{chr(34)}, {chr(34)}{w["bad"]}{chr(34)} )')}</text>"
            f"<text x='760' y='42' style='font-size:14px;fill:{INK}'>{w['letters']}</text><text x='760' y='76' style='font-size:14px;fill:{INK}'>{w['motion']}</text>"
            f"<path d='M1080 71h220' stroke='#C9D3DC' stroke-width='3'/><circle class='go' cx='1080' cy='71' r='8' style='fill:{GREEN}'/>")
    # [Desk style] belongs to the report. This picture brings its own, so it shows even when the report's style is at fault.
    return svg(1360, 108, body, f"VAR __ok = COUNTROWS ( FILTER ( ALL ( '{TABLE}' ), [Recette verdict] = \"OK\" ) ) + 0").replace('[Desk style] & ', "")


def attach(b, pages, grid, functions, culture):
    """Add the table, its measures and the hidden page. Returns the pages with the new one at the end."""
    from frame import picture
    from kit import blank
    from native import Native
    w, run = words(culture), engine(b, functions).run
    checks = [(label, dax, want, *(rest or [0 if isinstance(want, str) else max(abs(want) * 1e-6, .0005)])) for label, dax, want, *rest in b.CHECKS] + picture_checks(b, pages, run, w)
    if wrong := [f"{label}: expected {want}, the simulator gives {got}" for label, dax, want, slack in checks if not agrees(got := run(dax, {}), want, slack)]:
        raise SystemExit("\n".join(wrong))
    switch = lambda each, last: f"SWITCH ( SELECTEDVALUE ( '{TABLE}'[N] ), " + ", ".join(f"{i}, {each(c)}" for i, c in enumerate(checks, 1)) + f", {last} )"
    text = lambda c: f'"" & {c[1]}' if isinstance(c[2], str) else f'FORMAT ( {c[1]}, "{"0.00" if isinstance(c[2], float) else "0"}", "en-US" )'
    verdict = lambda c: f"IF ( {c[1]} = \"{c[2]}\", \"OK\", \"KO\" )" if isinstance(c[2], str) else f'IF ( ABS ( {c[1]} - {number(c[2])} ) <= {number(c[3])}, "OK", "KO" )'
    b.TABLES = {**b.TABLES, TABLE: ([("N", "int64"), ("Controle", "string"), ("Attendu", "string")], [(i, c[0], shown(c[2])) for i, c in enumerate(checks, 1)])}
    b.MEASURES = {**b.MEASURES, TABLE: {
        "Recette obtenu": (switch(text, '""'), None), "Recette verdict": (switch(verdict, "BLANK ()"), None),
        "Recette couleur": (f'IF ( [Recette verdict] = "OK", "{GREEN}", "{RED}" )', None), "Recette noir": (f'"{INK}"', None), "Recette blanc": ('"#FFFFFF"', None),
        "Card recette": (card(w, len(checks)), None)}}
    again = engine(b, functions).run
    if failed := [c[0] for i, c in enumerate(checks, 1) if again("[Recette verdict]", {(TABLE, "N"): {i}}) != "OK"]:
        raise SystemExit(f"The acceptance page contradicts itself on {failed}")
    b.VISIBLE_NUMBERS = {*b.VISIBLE_NUMBERS, (TABLE, "N")}
    if getattr(b, "SOURCES", None) is not None:
        b.TABLE_SOURCES = {**b.TABLE_SOURCES, TABLE: "computed"}
    p = blank(b, w["page"], grid)
    p.background, p.hidden = "#FFFFFF", True
    picture(b, p, "Card recette", (40, 28, 1360, 108), w["page"], 0)
    column, measure = lambda c: b.projection("Column", TABLE, c), lambda m: b.measure(m)
    rows = [(column("N"), w["cols"][0], 60, {"color": "Recette noir"}), (column("Controle"), w["cols"][1], 620, {"left": True, "color": "Recette noir"}), (column("Attendu"), w["cols"][2], 220, {"color": "Recette noir"}),
            (measure("Recette obtenu"), w["cols"][3], 220, {"color": "Recette noir"}), (measure("Recette verdict"), w["cols"][4], 140, {"color": "Recette couleur"})]
    Native(b, p).table("recette", (40, 152, 1360, 720), rows, (measure("Recette verdict"), "Ascending"), w["page"])
    plain(b, p.visuals[-1]["visual"]["objects"])
    return [*pages, p]


def plain(b, o):
    """The same sober table in every report, whatever its colours."""
    solid = lambda c: {"solid": {"color": b.lit(f"'{c}'")}}
    o["columnHeaders"][0]["properties"].update(fontColor=solid(MUTED), backColor=solid("#FFFFFF"))
    for v in o["values"]:
        if "backColor" in v["properties"]:
            v["properties"]["backColor"] = {"solid": {"color": {"expr": b.measure("Recette blanc")["field"]}}}


def agrees(got, want, slack):
    return got == want if isinstance(want, str) else got is not None and abs(got - want) <= slack
