"""Magasin Général report: published figures that must reconcile, every panel in every state, native visuals and geometry. Started by test_mg.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sample/mg"))
import data
import report
import system

from pages import CARDS, COLORS, LOGO, NAMES as TITLES, pages

NS, NB = "{http://www.w3.org/2000/svg}", "\u00a0"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
YEARS = [{}] + [{("Trimestre", "Année"): {str(y)}} for y in range(2021, 2027)]
BOOKS = [{}] + [{("Choix", "Exercice ticket"): {y}} for y in data.NET]
PARK = [{}] + [{("Parc", "Année parc"): {p[0]}} for p in data.PARK]
ENDS = [{}] + [{("Dette", "Fin"): {y}} for y in data.DEBT]
DAYS = [{}] + [{("Jours", "Jours perdus"): {d}} for d in data.LOST]
STATES = {"Card ventes": YEARS, "Card ticket": BOOKS, "Card magasins": PARK, "Card dettes": ENDS, "Card dettes bas": DAYS}
PAGES = pages(report.base, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
TOKENS = system.TOKENS["Light"]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
half = lambda v, places: f"{int(v * 10 ** places + .5 + 1e-7) / 10 ** places:.{places}f}".replace(".", ",")  # half rounds up, as in DAX
chosen = lambda flt, default: next(iter(next(iter(flt.values())))) if flt else default


def luminance(c):
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))))


class Sources(unittest.TestCase):
    def test_quarters_add_up_to_the_published_years(self):
        for y, cost in (("2021", 780524), ("2022", 768755), ("2023", 825993), ("2024", 879506), ("2025", 975362)):
            rows = [v for q, v in data.QUARTERS.items() if q.startswith(y)]
            self.assertAlmostEqual(sum(v[0] for v in rows), data.SALES[y], delta=1)
            self.assertAlmostEqual(sum(v[1] for v in rows), cost, delta=260 if y == "2025" else 16)
        for y in ("2025", "2026"):
            self.assertAlmostEqual(sum(v[0] for q, v in data.QUARTERS.items() if q.startswith(y) and q[-1] != "4"), data.NINE[y], delta=5)

    def test_accounts_balance(self):
        """Every named line, added by hand, gives the published result to the dinar or two."""
        for y, a in data.ACCOUNTS.items():
            self.assertAlmostEqual(data.posts(y)[3], data.rest(y), delta=2)
            self.assertAlmostEqual(a["ventes"] / 1000, data.SALES[y], delta=1)
        for y in data.NET:
            self.assertAlmostEqual(data.amount(y, "", "net", 1), data.NET[y], delta=1)
            self.assertAlmostEqual(sum(data.posts(y)) + data.ACCOUNTS.get(y, data.NOTICE_2025)["net"], data.SALES[y] * 1000, delta=1000)

    def test_stores_follow_the_moves(self):
        count = 104  # fin 2020
        for year, stores, *_ in data.PARK:
            count += sum(1 if m[1] == "Ouverture" else -1 for m in data.MOVES if m[0] == year)
            self.assertEqual(count, stores, year)

    def test_every_quarter_names_its_document(self):
        for r in data.TABLES["Trimestre"][1]:
            self.assertEqual(r[8], "calculé" if r[0] == "2025 T4" else "publié")
            self.assertRegex(r[9], r"^Avis CMF T\d 20\d\d$")


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                with self.subTest(name=name, flt=flt):
                    root = draw(name, flt)
                    text = ET.tostring(root, encoding="unicode")
                    self.assertNotRegex(text, r"\b(NaN|nan|None|inf)\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", text)), {*TOKENS})
                    for e in root.iter():  # a CSS transform animation would replace the attribute
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "print", "scan"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        self.assertFalse(e.tag == NS + "use" and e.get("class") and (e.get("x") or e.get("y")), "an animated <use> placed by x and y flies in from afar")
                        for side in ("width", "height"):
                            self.assertGreaterEqual(float(e.get(side, 0)), 0)

    def test_pictures_stay_short(self):
        """Below 32,767 characters, a common ceiling for one text value."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))

    def test_colors_are_tokens(self):
        rows = [{}, *[{("Trimestre", "Trimestre"): {q}} for q in data.QUARTERS], *[{("Ligne", "Ligne"): {l[0]}} for l in data.LINES], *[{("Exercice", "Exercice"): {y}} for y in data.SALES]]
        for name, flt in itertools.product(COLORS, rows):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("ink", "tray"), ("ink", "shelf"), ("muted", "paper"), ("ink", "yellow"), ("white", "red"), ("white", "red-strong"), ("white", "green-strong"), ("green-strong", "surface"), ("red-strong", "surface"), *[("ink", "aisle-" + c) for c in ("blue", "yellow", "green", "orange")]]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))


class Story(unittest.TestCase):
    def test_one_product_per_ten_million(self):
        for flt in YEARS:
            root, y = draw("Card ventes", flt), chosen(flt, "2025")
            rows = [float(e.get("width")) / 15 for e in root.iter(NS + "rect") if (e.get("fill") or "").startswith("url(")]
            self.assertEqual([round(a + b) for a, b in zip(rows[::2], rows[1::2])], [int(v[0] / 10000 + .5) for v in data.QUARTERS.values()])
            full = sum(g.get("opacity") == "1" for g in root.iter(NS + "g")) // 2
            self.assertEqual(full, sum(q.startswith(y) for q in data.QUARTERS) if flt else len(data.QUARTERS))
            total = sum(v[0] for q, v in data.QUARTERS.items() if q.startswith(y))
            before = data.NINE["2025"] if y == "2026" else data.SALES[str(int(y) - 1)]
            text = words(root)
            self.assertIn(half(total / 1000, 1), text[0].replace("1" + NB, "1"))
            self.assertTrue(text[1].startswith(half(abs(100 * total / before - 100), 1) + NB + "%"), text[1])

    def test_one_bar_per_dinar(self):
        for flt in BOOKS:
            y = chosen(flt, "2024")
            root, p, sales = draw("Card ticket", flt), data.posts(y), data.SALES[y] * 1000
            kept = 100 - 100 * sum(p) / sales
            bars = [re.search(r"--([\w-]+)", e.get("style"))[1] for e in root.iter(NS + "rect") if "rise" in (e.get("class") or "")]
            self.assertEqual(len(bars), 106)
            for post, role in zip(p, data.ROLES):
                self.assertLess(abs(bars.count(role) + (bars.count("red") if role == "stone" else 0) - 100 * post / sales), 1.01, (y, role))
            self.assertLess(abs(bars.count("red") - max(0, -kept)), 1, y)
            text = words(root)
            self.assertIn(("perd " if kept < 0 else "garde ") + half(abs(kept), 2), text[1])
            self.assertIn("Il manque" if kept < 0 else "Il reste", text)
            self.assertIn(half(100 - kept, 2), text)

    def test_the_street(self):
        for flt in PARK:
            y = chosen(flt, "2025")
            _, stores, staff, wages, days, sales = next(p for p in data.PARK if p[0] == y)
            root = draw("Card magasins", flt)
            uses = [e.get("href") for e in root.iter(NS + "use")]
            self.assertEqual(sum(u != "#man" for u in uses), stores)
            self.assertEqual(uses.count("#man"), int(staff / stores + .5))
            text = " ".join(words(root)).replace(NB, "")
            self.assertIn(f"{int(sales * 1000 / stores / days + .5)} dinars par jour", text)
            self.assertIn(half(100 * wages / sales, 2) + "DT", text)

    def test_the_scale(self):
        for flt in ENDS:
            d = data.DEBT[chosen(flt, "2025")]
            banks, suppliers = d["emprunts"] + d["concours"], d["fournisseurs"]
            root = draw("Card dettes", flt)
            uses = [e.get("href") for e in root.iter(NS + "use")]
            self.assertEqual((uses.count("#sac"), uses.count("#cag")), (int(banks / 10000 + .5), int(suppliers / 10000 + .5)))
            self.assertIn(half(banks / 1000, 1), words(root))
            self.assertIn(half(suppliers / 1000, 1), words(root))
            tilt = float(next(e.get("transform") for e in root.iter(NS + "g") if (e.get("transform") or "").endswith(" 720 176)"))[7:].split()[0])
            self.assertEqual(tilt > 0, suppliers > banks)

    def test_scenario(self):
        rate = data.CHARGES / ((46174 + 128651 + 26206 + 101529) / 2)
        for flt in DAYS:
            cash = chosen(flt, 10) * data.COST * data.TTC / 360
            text = words(draw("Card dettes bas", flt))
            self.assertIn(half(cash / 1000, 1) + NB + "millions", text)
            self.assertTrue(any(w.startswith(half(cash * rate / 1000, 1) + NB + "million") for w in text), text)
            self.assertTrue(any(f"{100 * cash * rate / data.NET['2025']:.0f}{NB}%" in w for w in text), text)
            self.assertTrue(any("hypothèse" in w for w in text))
        self.assertTrue(any("représente 144, le stock 46" in w for w in text))
        self.assertEqual(round(data.DEBT["2025"]["fournisseurs"] / (data.COST * data.TTC / 360)), 144)

    def test_report_says_it_is_not_official(self):
        for name in (c for c in CARDS if c.endswith(" bas")):
            self.assertTrue(any(w.startswith("Rapport non officiel, d'après les publications") and ("Source" in w or "États financiers" in w) for w in words(draw(name, {}))), name)
        for name in (c for c in CARDS if c.startswith("Card tete")):
            self.assertLessEqual(set(LOGO["paths"].values()), {e.get("d") for e in draw(name, {}).iter(NS + "path")})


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


if __name__ == "__main__":
    unittest.main()
