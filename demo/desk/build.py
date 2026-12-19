"""Draw the generated Connections desk report in a browser. Every panel is the SVG its DAX measure returns, and the 3D objects are the packaged visuals.

Run from the repository root after sample/build.py --deck: python3 demo/desk/build.py output.html [font folder] [film]
The word nouvelair or warda draws that concept report instead. The word film adds window.tour for make_video.cjs and draws each panel in its own frame, so its motion can be stepped.
The drawing is in the skill: powerbi-motion/assets/desk/preview.py. This file only knows the reports of this repository.
The font folder holds Selawik (OFL), Microsoft's metric match for Segoe UI, for machines without Segoe UI.
"""
import json
import sys
from pathlib import Path
sys.path[:0] = ["sample", "tests"]; sys.dont_write_bytecode = True
# folder in sample/, report, title of the page, embedded custom visuals, language, note under the page
NOTE = "Browser preview of the generated report with synthetic data. Native tables, charts and buttons are stand-ins. Not opened in Power BI Desktop."
EDITIONS = {"nouvelair": ("NouvelairDesk", "Nouvelair operations, concept", ("cabin",), "en-US", NOTE),
            "bnet": ("BnetFibre", "ألياف البحرين، تقرير غير رسمي", (), "ar-BH", "معاينة في المتصفح. الجداول والرسوم والأزرار الأصلية مقلّدة. لم يُفتح بعد في Power BI Desktop."),
            "bt": ("BanqueTunisie", "Banque de Tunisie, maquette", (), "fr-FR", "Aperçu dans un navigateur. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop."),
            "keyrus": ("KeyrusDesk", "Keyrus, rapport non officiel", ("keyrus",), "fr-FR", "Aperçu dans un navigateur. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop."),
            "mg": ("MagasinGeneral", "Magasin Général, rapport non officiel", (), "fr-FR", "Aperçu dans un navigateur. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop."),
            "smart": ("SmartDesk", "SMART Tunisie, rapport non officiel", (), "fr-FR", "Aperçu dans un navigateur. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop."),
            "cockpit": ("TaqaCockpit", "TAQA Morocco, édition application, maquette", (), "fr-FR", "Aperçu dans un navigateur. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop."),
            "taqa": ("TaqaMorocco", "TAQA Morocco, maquette", (), "fr-FR", "Aperçu dans un navigateur. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop."),
            "warda": ("WardaDesk", "Warda, concept", (), "fr-FR", "Aperçu du rapport dans un navigateur, données fictives. Tableaux, graphiques et boutons natifs imités. Pas encore ouvert dans Power BI Desktop.")}
# a report can also name itself: sample/<folder>/edition.json holds the same five values
EDITIONS |= {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in Path("sample").glob("*/edition.json")}
OWN = next((k for k in EDITIONS if k in sys.argv), None)
NAME, TITLE, VISUALS, LOCALE, NOTE = EDITIONS.get(OWN, ("ConnectionsDesk", "Connections desk", ("flightdeck", "cabin"), "en-US", NOTE))
if OWN:
    sys.path.insert(0, f"sample/{OWN}")
    import report as build
else:
    import build
import preview  # noqa: E402  the generator puts assets/desk on the path

seats = build.seats() if "cabin" in VISUALS else []
plan = " ".join(f"{r[0]}:{round(100 * r[5] / r[4])}" for _, r in seats)
D = {} if OWN else {d[0]: d for d in build.DEPARTURES}
DATA = {"flightdeck": {} if OWN else {"cols": ["Inbound", "Departure", *build.DECK_ROLES, "Dark"], "rows": [[*c[:4], *D[c[1]][1:7], 0, plan, 0] for c in build.CONNECTIONS]},
        "cabin": {"cols": ["Seat", "Share", "Revenue", "Everything", "Dark"], "rows": [[r[0], r[5] / r[4], r[6], None, 0] for _, r in seats], "keys": [[r[3]] if OWN else [r[1], r[3]] for _, r in seats], "plan": plan}}
DATA |= getattr(build, "PREVIEW_DATA", {})  # rows for an embedded visual of its own
film, here = "film" in sys.argv, Path("demo/desk")
steps = here / f"{OWN}.json"  # a list of steps, or a script of its own in the .html file
script = None if not film else preview.tour(steps) if steps.exists() else (here / f"{OWN or 'tour'}.html").read_text()
preview.render(build, f"sample/{NAME}", sys.argv[1], TITLE, LOCALE, NOTE, sys.argv[2] if len(sys.argv) > 2 else None, script,
               {k: next(Path(f"build/visuals/{k}/dist/resources").glob("*.pbiviz.json")) for k in VISUALS}, DATA, bool(OWN))
