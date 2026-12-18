"""Run: python3 -m unittest discover -s tests. Add KR_PREVIEW=/new/file.html to write a visual contact sheet."""
import html
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "sample"), str(ROOT / "powerbi-motion/scripts")]
import build  # noqa: E402
import check_pbip  # noqa: E402
from daxsim import Engine, parse_functions  # noqa: E402

FUNCTIONS = parse_functions((ROOT / "powerbi-motion/assets/dax/functions.tmdl").read_text())
LIGHT = "#FFFFFF|#102B44|#53667B|#D9E3EC|#BF1239|#00776C|#95510A|#B1201F|16|900|Segoe UI|en-US"
DARK = "#10283C|#F6FAFC|#B6CBDD|#2E495C|#FF899F|#58D9BE|#FFBB62|#FF9A87|16|0|Segoe UI|fr-FR"
GOOD, WARN, BAD = "#00776C", "#95510A", "#B1201F"
NS = "{http://www.w3.org/2000/svg}"
SHEET = []


def facts():
    region = {r[0]: r[1] for r in build.ROUTES}
    for r in build.facts():
        row = {("Operations", c): v for (c, _), v in zip(build.COLUMNS, r)}
        yield {**row, ("Calendar", "Date"): r[0], ("Route", "Route"): r[1], ("Route", "Region"): region[r[1]]}


def svg(uri):
    head = "data:image/svg+xml;utf8,"
    assert uri.startswith(head) and "#" not in uri
    SHEET.append(uri)
    return ET.fromstring(unquote(uri[len(head):]))


def texts(root):
    return [t.text or "" for t in root.iter(NS + "text")]


class Cards(unittest.TestCase):
    def card(self, dax, theme=LIGHT):
        return svg(Engine(FUNCTIONS).run(dax.replace("THEME", f'"{theme}"')))

    def test_progress(self):
        bar = self.card('KR.Progress("Progress", 0.865, "bar", "note", THEME)')
        self.assertEqual(texts(bar), ["Progress", "86.5%", "note"])
        self.assertAlmostEqual(float(bar.findall(NS + "rect")[2].get("width")), 232 * 0.865, places=2)
        ring = self.card('KR.Progress("Avancement", 1.2, "ring", "", THEME)', DARK)
        self.assertEqual(texts(ring)[1], "120,0%")
        self.assertEqual(ring.findall(f".//{NS}circle")[1].get("stroke-dashoffset"), "0.00")
        self.assertFalse(list(ring.iter(NS + "animate")), "duration 0 must be static")
        self.assertEqual(texts(self.card('KR.Progress("Empty", BLANK(), "ring", "", THEME)'))[1], "—")
        self.assertEqual(texts(self.card('KR.Progress("Zero", 0, "bar", "", THEME)'))[1], "0.0%")

    def test_variance(self):
        for a, b, high, text, color in [(110, 100, "TRUE()", "▲ +10.0%", GOOD), (90, 100, "TRUE()", "▼ -10.0%", BAD),
                                        (90, 100, "FALSE()", "▼ -10.0%", GOOD), (100, 100, "TRUE()", "● 0.0%", "#53667B"),
                                        (5, 0, "TRUE()", "—", "#53667B"), (5, "BLANK()", "TRUE()", "—", "#53667B")]:
            t = self.card(f'KR.KpiVariance("Passengers", {a}, {b}, "#,0", {high}, "vs LY", THEME)').findall(NS + "text")[2]
            self.assertEqual((t.text, t.get("fill")), (text, color))

    def test_status_both_directions(self):
        for v, warn, bad, word, color in [(0.9, .85, .8, "On track", GOOD), (0.85, .85, .8, "Watch", WARN), (0.7, .85, .8, "Act", BAD),
                                          (3, 5, 10, "On track", GOOD), (5, 5, 10, "Watch", WARN), (12, 5, 10, "Act", BAD),
                                          ("BLANK()", 5, 10, "No data", "#53667B")]:
            t = self.card(f'KR.Status("S", {v}, {warn}, {bad}, "0.0", "On track|Watch|Act|No data", "", THEME)').findall(NS + "text")[2]
            self.assertEqual((t.text, t.get("fill")), (word, color))

    def test_target(self):
        for a, b, color in [(120, 100, BAD), (80, 100, GOOD), (80, "BLANK()", "#BF1239")]:
            r = self.card(f'KR.TargetBar("Cost", {a}, {b}, "#,0", FALSE(), "", THEME)').findall(NS + "rect")
            self.assertEqual(r[2].get("fill"), color)
            self.assertEqual(len(r), 3 if b == "BLANK()" else 4)
            if len(r) == 4:  # the bar end passes the tick centre only when the target is exceeded
                self.assertEqual(16 + float(r[2].get("width")) > float(r[3].get("x")) + 1.5, a > b)
        self.card('KR.TargetBar("Empty", BLANK(), BLANK(), "#,0", TRUE(), "", THEME)')

    def test_escaping(self):
        self.assertEqual(texts(self.card('KR.Progress("R&D <b> \'x\' 50%", 0.5, "bar", "#1 & more", THEME)')),
                         ["R&D <b> 'x' 50%", "50.0%", "#1 & more"])


class Sample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = list(facts())
        cls.engine = Engine(FUNCTIONS, {**{k: v[0] for k, v in build.MEASURES.items()}, "UI Theme": f'"{LIGHT}"'}, cls.facts)

    def test_cards_follow_filters(self):
        seen = set()
        for flt in ({}, {("Route", "Route"): {"CMN-CDG"}}, {("Route", "Route"): {"CMN-DXB"}}):
            rows = [r for r in self.facts if all(r[k] in v for k, v in flt.items())]
            total = lambda c: sum(r[("Operations", c)] for r in rows)
            expect = {"Card load factor": f"{total('Passengers carried') / total('Seats'):.1%}",
                      "Card passengers": f"{total('Passengers carried'):,}",
                      "Card punctuality": f"{total('Flights on time') / total('Flights operated'):.1%}",
                      "Card missed connections": f"{total('Connections missed'):,}",
                      "Card delay cost": f"{total('Delay cost MAD'):,}"}
            for name, value in expect.items():
                root = svg(self.engine.run(f"[{name}]", flt))
                self.assertEqual(texts(root)[1], value, name)
                seen.add(ET.tostring(root))
        self.assertEqual(len(seen), 15, "every selection must redraw every card")

    def test_sparkline_geometry(self):
        root = svg(self.engine.run("[Card missed connections]"))
        points = [tuple(map(float, p.split(","))) for p in root.find(NS + "polyline").get("points").split()]
        self.assertEqual(len(points), build.DAYS)
        self.assertEqual((points[0][0], points[-1][0]), (16, 244))
        self.assertEqual((min(y for _, y in points), max(y for _, y in points)), (80, 102))
        self.assertEqual(float(root.find(NS + "circle").get("cy")), points[-1][1])
        day = {("Calendar", "Date"): {build.START}}
        self.assertEqual(root.tag, svg(self.engine.run("[Card missed connections]", day)).tag)

    def test_readme_query(self):
        checks = re.findall(r'"OK", (.+) \),?\n', (ROOT / "README.md").read_text())
        self.assertEqual(len(checks), 7)
        for dax in checks:
            self.assertIs(self.engine.run(dax), True, dax)

    def test_empty_selection(self):
        for name in build.MEASURES:
            if name.startswith("Card "):
                self.assertEqual(texts(svg(self.engine.run(f"[{name}]", {("Route", "Route"): {"none"}})))[1], "—", name)


class Packaging(unittest.TestCase):
    def test_level_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "s"
            shutil.copytree(build.OUT, root)
            with redirect_stdout(io.StringIO()):
                check_pbip.check(root)
            db = root / "OpsSample.SemanticModel/definition/database.tmdl"
            db.write_text(db.read_text().replace("1702", "1701"))
            with self.assertRaisesRegex(ValueError, "1702"), redirect_stdout(io.StringIO()):
                check_pbip.check(root)
            (db.parent / "functions.tmdl").unlink()
            with redirect_stdout(io.StringIO()):
                check_pbip.check(root)

    def test_generators(self):
        scripts = ROOT / "powerbi-motion/scripts"
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(3):
                out = Path(tmp) / str(i)
                subprocess.run(["node", scripts / "design.cjs", scripts.parent / "assets/design/brands.json", out, str(i)], check=True, capture_output=True)
                dax = (out / "UI.dax").read_text()
                defs = dict(re.findall(r"(?m)^(UI [\w ]+?) = (.+)$", dax))
                engine = Engine(FUNCTIONS, {**{k: v for k, v in defs.items() if k != "UI Mode"}, "UI Mode": '"Dark"', "Completion": "0.4"})
                self.assertEqual(texts(svg(engine.run("[UI Progress]")))[1], "40.0%")
                self.assertTrue((out / "KR-functions.tmdl").read_text().startswith("createOrReplace\n\n\t///"))
            lab = Path(tmp) / "lab.html"
            subprocess.run(["node", scripts / "build_lab.cjs", lab], check=True, capture_output=True)
            self.assertNotIn("/*FUNCTIONS*/", lab.read_text())


def tearDownModule():
    if os.environ.get("KR_PREVIEW"):
        cells = "".join(f'<img width="264" height="136" src="{html.escape(re.sub("<animate [^>]*>", "", u))}">' for u in dict.fromkeys(SHEET))  # final frames
        Path(os.environ["KR_PREVIEW"]).write_text(f'<meta charset="utf-8"><body style="margin:12px;background:#EEF2F6;display:flex;flex-wrap:wrap;gap:12px">{cells}')


if __name__ == "__main__":
    unittest.main()
