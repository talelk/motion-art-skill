"""Warda concept report: every panel in every state, its sentences, its native visuals and its geometry. Started by test_warda.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sample/warda"))
import data
import report
import system

from pages import CARDS, COLORS, LOGO, NAMES as TITLES, SHAPES, pages

NS, NB = "{http://www.w3.org/2000/svg}", "\u00a0"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
MARKET = [{}] + [{("Debouche", "Marché"): {m}} for m in ("Export", "Tunisie")]
FAMILY = [{}] + [{("Produit", "Famille"): {f}} for f in data.FAMILIES]
SHELF = [{}] + [{("Rayon", "Famille"): {f}} for f in data.FAMILIES]
EXTRA = [{}] + [{("Renfort", "Renfort"): {o}} for o in data.OPTIONS]
STATES = {"Card ventes": MARKET, "Card gamme": FAMILY, "Card gamme bas": FAMILY, "Card carte": SHELF, "Card plan": EXTRA, "Card plan bas": EXTRA, "Card mois": [{("Produit", "Produit"): {p}} for p in data.PRODUCTS]}
PAGES = pages(report.base, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
TOKENS = system.TOKENS["Light"]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
number = lambda v: f"{int(v + .5 + 1e-7):,}".replace(",", NB)  # half rounds up, as in DAX


def luminance(c):
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))))


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                with self.subTest(name=name, flt=flt):
                    root = draw(name, flt)
                    text = ET.tostring(root, encoding="unicode")
                    self.assertNotRegex(text, r"NaN|nan|None|\binf\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", text)), {*TOKENS, "from"})
                    for e in root.iter():  # a CSS transform animation would replace the attribute
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "sway"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        for side in ("width", "height"):
                            self.assertGreaterEqual(float(e.get(side, 0)), 0)

    def test_pictures_stay_short(self):
        """Below 32,767 characters, a common ceiling for one text value."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))

    def test_colors_are_tokens(self):
        rows = [{}, *EXTRA, *FAMILY, *SHELF, *[{("Mois", "Mois"): {m}} for m in data.MONTHS], *[{("Semaine", "Semaine"): {w}} for w in data.WEEKS]]
        for name, flt in itertools.product(COLORS, rows):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("red", "surface"), ("red-strong", "surface"), ("green", "surface"), ("white", "red"), ("white", "deep"), ("white", "tray"), ("on-red", "red"), ("on-red", "deep"), ("light", "deep"), ("ink", "gold"), ("red", "white")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))


class Story(unittest.TestCase):
    SALES = [dict(zip((c[0] for c in data.TABLES["Ventes"][0]), r)) for r in data.TABLES["Ventes"][1]]

    def test_one_hundred_strands(self):
        """Each strand is 1 % of the tonnage, so the bright ones follow the share of the market."""
        total = sum(r["Tonnage"] for r in self.SALES)
        for flt in MARKET:
            market = next(iter(flt.values())) if flt else {"Export", "Tunisie"}
            sold = sum(r["Tonnage"] for r in self.SALES if data.MARKETS[r["Débouché"]][0] in market)
            root = draw("Card ventes", flt)
            strands = [e for e in root.iter(NS + "path") if e.get("class") == "draw"]
            self.assertEqual(len(strands), 100)
            self.assertAlmostEqual(sum(e.get("opacity") == "1" for e in strands), 100 * sold / total, delta=3)
            self.assertTrue(words(root)[1].startswith(number(sold) + " tonnes"), words(root)[:3])

    def test_family_figures_follow_the_market(self):
        for flt in MARKET:
            market = next(iter(flt.values())) if flt else {"Export", "Tunisie"}
            text = words(draw("Card ventes", flt))
            for family in data.FAMILIES:
                sold = sum(r["Tonnage"] for r in self.SALES if data.PRODUCTS[r["Produit"]][0] == family and data.MARKETS[r["Débouché"]][0] in market)
                self.assertEqual(text[text.index(family) + 1], f"{number(sold)}{NB}t")

    def test_range_names_best_and_worst(self):
        for flt in FAMILY:
            family = next(iter(flt.values())) if flt else set(data.FAMILIES)
            growth = {}
            for p in (k for k, v in data.PRODUCTS.items() if v[0] in family):
                rows = [r for r in self.SALES if r["Produit"] == p]
                growth[p] = sum(r["Tonnage"] for r in rows) / sum(r["Tonnage an dernier"] for r in rows)
            text = words(draw("Card gamme", flt))
            self.assertTrue(text[1].startswith(max(growth, key=growth.get) + " : "), text[:3])
            if len(growth) > 1:
                self.assertTrue(text[2].startswith(min(growth, key=growth.get) + " : "), text[:3])

    def test_shapes(self):
        self.assertEqual({v[1] for v in data.PRODUCTS.values()}, set(SHAPES))
        self.assertEqual(len(list(draw("Card gamme", {}).iter(NS + "use"))), 16)

    def test_map(self):
        for flt in SHELF:
            family = next(iter(flt.values())) if flt else set(data.FAMILIES)
            seen = {}
            for place, f, visits, full in data.TABLES["Rayon"][1]:
                if f in family:
                    a = seen.setdefault(place, [0, 0]); a[0] += full; a[1] += visits  # noqa: E702
            rate = {k: a / b for k, (a, b) in seen.items()}
            self.assertEqual(len(rate), 24)
            root = draw("Card carte", flt)
            fills = [e.get("style") for e in root.iter(NS + "path") if e.get("class") == "fade"]
            self.assertEqual(len(fills), 24)
            low = sum(v < .7 for v in rate.values())
            self.assertEqual(sum("--wine" in f for f in fills), low)
            text = " ".join(words(root))
            self.assertIn(f"À {min(rate, key=rate.get)}, ", text)
            self.assertIn(f"{low} gouvernorat" if low else "Aucune zone", text)

    def test_cheapest_plan(self):
        cost = {}
        for o in data.OPTIONS:
            rows = [r for r in data.plan() if r[0] == o]
            cost[o] = sum(r[6] * data.LOST + r[4] * data.OVERTIME + r[5] * data.STORAGE for r in rows) / 1000
            self.assertAlmostEqual(ENGINE.run("[Coût total]", {("Renfort", "Renfort"): {o}}), cost[o], places=6)
        best = min(cost, key=cost.get)
        for flt in EXTRA:
            o = next(iter(flt[("Renfort", "Renfort")])) if flt else 0
            text = words(draw("Card plan", flt))
            self.assertIn("C'est le choix le moins cher." if o == best else f"Le moins cher : produire {best}{NB}% de plus.", text)
            missing = sum(r[6] for r in data.plan() if r[0] == o)
            self.assertTrue(any((number(missing) + NB + "t." if missing else "rien ne manque") in w for w in text), text[:4])

    def test_concept_is_labelled(self):
        for name in ("Card ventes", "Card gamme", "Card carte", "Card plan"):
            self.assertIn("Concept avec données fictives", words(draw(name, {})))


class Native(unittest.TestCase):
    def test_properties_and_colors(self):
        literals = set()
        for v in (x["visual"] for p in PAGES for x in p.visuals if x["visual"]["visualType"] in {*NAMES, "advancedSlicerVisual"}):
            for part, entries in v["objects"].items():
                known = NAMES.get(v["visualType"], {}).get(part, NAMES["container"].get(part))
                if v["visualType"] in NAMES:
                    self.assertIsNotNone(known, (v["visualType"], part))
                    for e in entries:
                        self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
            literals |= set(re.findall(r"#[0-9A-Fa-f]{6}", json.dumps(v["objects"])))
        self.assertLessEqual(literals, set(TOKENS.values()))

    def test_fields_exist(self):
        used = set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False)))
        columns = {c[0] for t in report.TABLES.values() for c in t[0]}
        self.assertLessEqual(used, {*MEASURES, *columns})

    def test_dates_have_a_format(self):
        """Power BI shows the format of the model, so a raw yyyy-mm-dd would appear on the axes."""
        for table, column, form in (("Mois", "Mois", "mmm"), ("Semaine", "Semaine", "d mmm")):
            text = (Path(report.__file__).parents[1] / f"WardaDesk/WardaDesk.SemanticModel/definition/tables/{table}.tmdl").read_text()
            self.assertIn(f"\tcolumn {column}\n\t\tdataType: dateTime\n\t\tformatString: {form}\n", text)

    def test_names_differ(self):
        for table, ms in report.MEASURES.items():
            self.assertFalse({m.casefold() for m in ms} & {c[0].casefold() for c in report.TABLES[table][0]}, table)

    def test_layout(self):
        self.assertEqual([p.name for p in PAGES], TITLES)
        for p in PAGES:
            boxes = [(v["visual"]["visualType"], *(v["position"][k] for k in ("x", "y", "width", "height"))) for v in p.visuals]
            for _, x, y, w, h in boxes:
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, x, y, w, h))
            for (_, x, y, w, h), (_, a, b, c, d) in itertools.combinations([b for b in boxes if b[0] in {*NAMES, "advancedSlicerVisual"}], 2):
                self.assertTrue(x + w <= a or a + c <= x or y + h <= b or b + d <= y, (p.name, (x, y), (a, b)))

    def test_logo(self):
        self.assertLessEqual({LOGO["word"], LOGO["rose"]}, {e.get("d") for e in draw("Card logo", {}).iter(NS + "path")})


if __name__ == "__main__":
    unittest.main()
