"""SMART Tunisie report: published figures that must reconcile, every panel in every state, native visuals and geometry. Started by test_smart.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sample/smart"))
import data
import report
import system

from pages import CARDS, COLORS, LOGO, NAMES as TITLES, OBJECTS, SILHOUETTE, pages

NS, NB = "{http://www.w3.org/2000/svg}", "\u00a0"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
YEARS = [{}] + [{("Trimestre", "Année"): {str(y)}} for y in range(2021, 2027)]
BOOKS = [{}] + [{("Choix", "Exercice choisi"): {y}} for y in data.ACCOUNTS]
RANGE = [{}] + [{("Gamme", "Année gamme"): {y}} for y in data.MIX]
DAYS = [{}] + [{("Jours", "Jours"): {d}} for d in data.DAYS]
STATES = {"Card ventes": YEARS, "Card marge": BOOKS, "Card gamme": RANGE, "Card cycle": DAYS, "Card cycle bas": DAYS}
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
    def test_quarters_add_up_to_the_audited_years(self):
        for y in ("2021", "2022", "2023", "2024", "2025"):
            self.assertEqual(sum(v[0] for q, v in data.QUARTERS.items() if q.startswith(y)), data.SALES[y])
        for y, cost in (("2022", 280404), ("2023", 286601), ("2024", 342838), ("2025", 384288)):
            self.assertEqual(sum(v[1] for q, v in data.QUARTERS.items() if q.startswith(y)), cost)
        self.assertAlmostEqual(data.QUARTERS["2026 T1"][0] + data.QUARTERS["2026 T2"][0], 222264, delta=1)

    def test_accounts_balance(self):
        for y, a in data.ACCOUNTS.items():
            self.assertLessEqual(abs(a["ventes"] - sum(data.posts(y))), 2, y)
            self.assertAlmostEqual(a["ventes"] / 1000, data.SALES[y], delta=1)

    def test_range_adds_up_to_the_year(self):
        for k, y in enumerate(data.MIX):
            self.assertEqual(sum(v[1][k] for v in data.SEGMENTS.values()), data.SALES[y])
        self.assertEqual(sum(data.CLIENTS.values()), 100)
        self.assertAlmostEqual(sum(data.REGIONS.values()), 100)

    def test_every_quarter_names_its_document(self):
        for r in data.TABLES["Trimestre"][1]:
            self.assertIn(r[8], ("publié", "calculé"))
            self.assertRegex(r[9], r"^(Avis CMF T\d 20\d\d|Audit 20\d\d)$")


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
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "truck", "tap"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        for side in ("width", "height"):
                            self.assertGreaterEqual(float(e.get(side, 0)), 0)

    def test_pictures_stay_short(self):
        """Below 32,767 characters, a common ceiling for one text value."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))

    def test_colors_are_tokens(self):
        rows = [{}, *[{("Trimestre", "Trimestre"): {q}} for q in data.QUARTERS], *[{("Compte", "Poste"): {p}} for p in data.POSTS]]
        for name, flt in itertools.product(COLORS, rows):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("muted", "hall-2"), ("ink", "hall-2"), ("red-strong", "hall-2"), ("lime-strong", "surface"), ("white", "blue"), ("white", "red-strong"), ("ink", "lime"), ("ink", "tray")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))


class Story(unittest.TestCase):
    def test_one_box_per_million(self):
        for flt in YEARS:
            root, y = draw("Card ventes", flt), chosen(flt, "2025")
            piles = [e for e in root.iter(NS + "rect") if (e.get("fill") or "").startswith("url(") and "c-" in e.get("fill") and "kraft" not in e.get("fill")]
            boxes = [float(a.get("height")) / 11 * 4 + float(b.get("width")) / 11 for a, b in zip(piles[::2], piles[1::2])]
            self.assertEqual([round(b) for b in boxes], [int(v[0] / 1000 + .5) for v in data.QUARTERS.values()])
            self.assertEqual(sum("lime" in p.get("fill") for p in piles) // 2, sum(q.startswith(y) for q in data.QUARTERS) if flt else 0)
            total = sum(v[0] for q, v in data.QUARTERS.items() if q.startswith(y))
            before = 109501 + 83341 if y == "2026" else data.SALES[str(int(y) - 1)]
            text = words(root)
            self.assertTrue(text[0].startswith(half(total / 1000, 1) + " millions"), text[0])
            self.assertTrue(text[1].startswith(half(abs(100 * total / before - 100), 1) + NB + "%"), text[1])

    def test_one_hundred_keys(self):
        for flt in BOOKS:
            y = chosen(flt, "2025")
            root, p = draw("Card marge", flt), data.posts(y)
            keys = [re.search(r"--([\w-]+)", e.get("style"))[1] for e in root.iter(NS + "use")]
            self.assertEqual(len(keys), 100)
            for post, role in zip(p, data.ROLES):
                self.assertLess(abs(keys.count(role) - 100 * post / sum(p)), 1, (y, role))
            self.assertIn(half(100 * p[-1] / sum(p), 2), words(root)[1])

    def test_objects_keep_the_scale(self):
        self.assertEqual(set(OBJECTS), set(SILHOUETTE))
        for flt in RANGE:
            k = data.MIX.index(chosen(flt, "2020"))
            uses = [float(re.search(r"scale\(([\d.]+)\)", e.get("transform"))[1]) for e in draw("Card gamme", flt).iter(NS + "use")]
            for s, (_, v) in zip(uses, data.SEGMENTS.values()):
                self.assertAlmostEqual((s / 2) ** 2, v[k] / 138213, delta=.01)

    def test_days_and_scenario(self):
        _, stock, clients, bills, supplier, banks, sales, cost, interest = data.CYCLE[1]
        for flt in DAYS:
            d = chosen(flt, 0)
            self.assertAlmostEqual(ENGINE.run("[Argent libéré]", flt) or 0, d * sales * 1.1 / 360, places=6)
            end = stock * 360 / cost + (clients + bills) * 360 / (sales * 1.1) - d
            text = words(draw("Card cycle", flt))
            self.assertIn(f"jour {end:.0f}", text)
            self.assertIn(f"{end - supplier:.0f} jours à financer", text)
            self.assertIn("hypothèse", " ".join(text))
            low = words(draw("Card cycle bas", flt))
            saved = (d or 10) * sales * 1.1 / 360 * interest / ((bills + data.CYCLE[0][3]) / 2) / 1000
            self.assertTrue(any(w.startswith(half(saved, 2) + NB + "million") for w in low), low)

    def test_report_says_it_is_not_official(self):
        for name in (c for c in CARDS if c.startswith("Card barre")):
            self.assertIn("Rapport non officiel, d'après les", words(draw(name, {})))
            self.assertIn("data:image/png;base64," + LOGO["png"], [e.get("href") for e in draw(name, {}).iter(NS + "image")])
        for name in (c for c in CARDS if c.endswith(" bas")):
            self.assertTrue(any(w.startswith("Source") for w in words(draw(name, {}))), name)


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
