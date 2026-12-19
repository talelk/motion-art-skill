"""BNET fibre report: every picture in every state, the sentences, the published totals and the layout. Run by test_bnet.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sample/bnet"))
import data
import report
import system
from pages import CARDS, COLORS, NAMES as TITLES, pages

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
QUARTER = [{("Quarters", "Quarter"): {q}} for q in data.QUARTERS]
YEAR = [{("Speeds", "Year"): {y}} for y in data.SPEEDS]
RATE = [{("Rates", "Rate"): {r}} for r, _ in data.RATES]
STATES = {"Card homes": QUARTER, "Card traffic": QUARTER, "Card speeds": YEAR, "Card installs": RATE}
PAGES = pages(report.base, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
TOKENS = system.TOKENS["Light"]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()).replace("\u2066", "").replace("\u2069", "") for t in root.iter(NS + "text")]


def luminance(c):
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))))


class Data(unittest.TestCase):
    def test_rows_add_up(self):
        for i, q in enumerate(data.QUARTERS):
            self.assertEqual(sum(r[i] for r in data.HOMES), data.HOME_TOTALS[i], q)
            gap = 189 if q == "2025 Q2" else 0  # the regulator's own rows and total disagree there, the page says so
            self.assertEqual(sum(r[i] for r in data.BUSINESS) - data.BUSINESS_TOTALS[i], gap, q)

    def test_published_results(self):
        """Shares as printed by the regulator in the Q2 2026 report, page 13."""
        for o, share in zip(data.OPERATORS, (66.2, 14.8, 11.2, 7.8)):
            self.assertAlmostEqual(100 * ENGINE.run("[Share]", QUARTER[-1] | {("Subscriptions", "Operator"): {o}}), share, delta=.2)
        self.assertAlmostEqual(ENGINE.run("[Lines]", QUARTER[-1]), 186807)

    def test_speed_shares(self):
        for y, row in data.SPEEDS.items():
            self.assertIn(sum(row), (99, 100), y)


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                with self.subTest(name=name, flt=flt):
                    root = draw(name, flt)
                    text = ET.tostring(root, encoding="unicode")
                    self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", text)), set(TOKENS))
                    for e in root.iter():  # a CSS transform animation would replace the attribute
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "turn"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        for side in ("width", "height", "stroke-width"):
                            self.assertGreaterEqual(float(str(e.get(side, 0)).rstrip("%")), 0)

    def test_pictures_stay_short(self):
        """Below 32,767 characters, the usual ceiling of a text value."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))

    def test_default_is_the_latest(self):
        """A cleared slicer must not change the installation page."""
        self.assertEqual(words(draw("Card installs", {})), words(draw("Card installs", RATE[-1])))

    def test_colors_are_tokens(self):
        for name, flt in itertools.product(COLORS, [{}, *QUARTER, *YEAR, *RATE]):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("blue", "surface"), ("coral-strong", "surface"), ("on-blue", "land"), ("on-blue", "deep"), ("white", "tray"), ("white", "land"), ("ink", "lime"), ("lime", "land"), ("on-blue", "tray")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))

    def test_arabic_stays_joined(self):
        self.assertNotIn("letter-spacing", MEASURES["Desk style"])
        self.assertIn("direction:rtl", MEASURES["Desk style"])


class Story(unittest.TestCase):
    def test_houses(self):
        for i, flt in enumerate(QUARTER):
            lit = [e for e in draw("Card homes", flt).iter(NS + "use") if e.get("href") == "#on"]
            self.assertEqual(len(lit), round(100 * data.HOME_TOTALS[i] / data.HOUSEHOLDS))
        self.assertIn("70 اشتراكاً منزلياً", words(draw("Card homes", QUARTER[-1])))

    def test_strands(self):
        for i, flt in enumerate(QUARTER):
            self.assertEqual(len([e for e in draw("Card traffic", flt).iter(NS + "circle") if e.get("class") == "pop"]), int(data.TRAFFIC[i] / data.PB + .5))
        self.assertIn("الحركة أعلى بنسبة 40% من 2024 Q2، والاشتراكات بنسبة 5%.", words(draw("Card traffic", QUARTER[-1])))

    def test_cores(self):
        for flt, row in zip(YEAR, data.SPEEDS.values()):
            drawn = [e.get("d").count("M900") for e in draw("Card speeds", flt).iter(NS + "path") if e.get("class") == "light"]
            self.assertEqual(drawn, [v for v in row if v])
        self.assertIn("86% من المشتركين", words(draw("Card speeds", YEAR[-1])))

    def test_visits(self):
        for flt, (_, rate) in zip(RATE, data.RATES):
            want = data.INSTALLS * (1 - rate)
            self.assertAlmostEqual(ENGINE.run("[Extra visits]", flt), want, places=6)
            root = draw("Card installs", flt)
            self.assertIn(f"الزيارات الإضافية: نحو {want:,.0f}", words(root))
            self.assertEqual(len([e for e in root.iter(NS + "g") if e.get("class") == "pop"]), round(1000 * (1 - rate)))
            ports, cell = next(e for e in root.iter(NS + "rect") if e.get("fill") == "url(#ok)"), next(root.iter(NS + "pattern"))
            self.assertEqual(float(ports.get("width")) / float(cell.get("width")) * float(ports.get("height")) / float(cell.get("height")), 1000)


class Native(unittest.TestCase):
    def test_names_and_fields(self):
        columns = {c for t in report.TABLES.values() for c, _ in t[0]}
        for p in PAGES:
            for item in p.visuals:
                v = item["visual"]
                for part, entries in v.get("objects", {}).items() if v["visualType"] in NAMES else ():
                    known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                    self.assertIsNotNone(known, (v["visualType"], part))
                    for e in entries:
                        self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
        used = set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False)))
        self.assertLessEqual(used, {*MEASURES, *columns})

    def test_layout(self):
        self.assertEqual([p.name for p in PAGES], TITLES)
        for p in PAGES:
            boxes = [(v["visual"]["visualType"], *(v["position"][k] for k in ("x", "y", "width", "height"))) for v in p.visuals]
            for _, x, y, w, h in boxes:
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, x, y, w, h))
            for (_, x, y, w, h), (_, a, b, c, d) in itertools.combinations([b for b in boxes if b[0] in {*NAMES, "advancedSlicerVisual"}], 2):
                self.assertTrue(x + w <= a or a + c <= x or y + h <= b or b + d <= y, (p.name, (x, y), (a, b)))

    def test_only_the_slicer_filters(self):
        """A click on a row or a bar would otherwise blank the headline, or print 100%."""
        for p in PAGES:
            kinds = {v["name"]: v["visual"]["visualType"] for v in p.visuals}
            off = {tuple(i) for i in p.interactions}
            for a, kind in kinds.items():
                if kind in ("tableEx", "columnChart"):
                    self.assertLessEqual({(a, z) for z, to in kinds.items() if z != a and to != "pageNavigator"}, off, p.name)

    def test_percent_keeps_its_side(self):
        """Inside an Arabic sentence a percentage needs an isolate, or its sign jumps to the other side."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                for t in draw(name, flt).iter(NS + "text"):
                    s = "".join(t.itertext())
                    if re.search(r"[\u0600-\u06ff]", s):
                        self.assertNotRegex(re.sub("\u2066[^\u2069]*\u2069", "", s), r"\d%|\d Q\d", s)

    def test_opens_on_the_right(self):
        """Stored in reverse, so the first page has the tab on the right, and the report opens on it."""
        root = ROOT / "sample/BnetFibre/BnetFibre.Report/definition/pages"
        book = json.loads((root / "pages.json").read_text())
        pages = [json.loads((root / i / "page.json").read_text()) for i in book["pageOrder"]]
        names = [p["displayName"] for p in pages if "visibility" not in p]
        self.assertEqual(names, TITLES[::-1])
        self.assertEqual(book["activePageName"], book["pageOrder"][-1])

    def test_no_custom_visual(self):
        self.assertLessEqual({v["visual"]["visualType"] for p in PAGES for v in p.visuals}, {"image", "pageNavigator", "advancedSlicerVisual", "tableEx", "columnChart"})


if __name__ == "__main__":
    unittest.main()
