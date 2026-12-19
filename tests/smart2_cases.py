"""SMART, planches techniques : chaque image dans chaque état et chaque thème, les quantités dessinées, les phrases, les visuels natifs. Lancé par test_smart2.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # ajoute sample/ au chemin

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "sample/smart2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # ajoute sample/smart au chemin

import baies
import coulisse
import data
import eclate
import gamme
import planches
import system
from planches import CARDS, COLORS

NS, NB = "{http://www.w3.org/2000/svg}", "\u00a0"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
PIECES = [None, *range(1, 8)]
MARGE = [{("Choix", "Exercice choisi"): {y}} | ({("Pieces", "Pièce"): {k}} if k else {}) for y in data.ACCOUNTS for k in PIECES]
YEARS = [{}, *({("Trimestre", "Année"): {str(y)}} for y in range(2021, 2027))]
RANGE = [{("Gamme", "Année gamme"): {y}} | ({("Appareils", "Appareil"): {n}} if n else {}) for y in data.MIX for n in (None, *gamme.NAMES)]
DAYS = [{("Jours", "Jours"): {d}} for d in data.DAYS]
EVERY = [{}, *MARGE, *YEARS[1:], *RANGE, *DAYS]
PAGES = planches.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(words(draw(name, flt))).replace(NB, " ")
half = lambda v, places: f"{int(v * 10 ** places + .5 + 1e-7) / 10 ** places:.{places}f}".replace(".", ",")
shown = lambda v: round(v / 1000 + 1e-9, 1)  # le chiffre imprimé en millions
get = lambda flt, column: next((next(iter(v)) for k, v in flt.items() if k[1] == column), None)


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name, flt in itertools.product(CARDS, EVERY):
            with self.subTest(name=name, flt=flt):
                text = ET.tostring(draw(name, flt), encoding="unicode")
                self.assertNotRegex(text, r"NaN|\bnan\b|None|\binf\b")
                self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", text)), set(system.TOKENS["Light"]))
                for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                    self.assertGreaterEqual(float(side), 0)

    def test_both_themes(self):
        self.assertEqual(set(system.TOKENS["Light"]), set(system.TOKENS["Dark"]))
        for name, (theme, key) in itertools.product(COLORS, zip(system.THEMES, ("Light", "Dark"), strict=True)):
            self.assertIn(ENGINE.run(f"[{name}]", {("Theme", "Theme"): {theme}}), system.TOKENS[key].values())

    def test_text_is_readable(self):
        for theme in ("Light", "Dark"):
            t = system.TOKENS[theme]
            for a, b in [("ink", "paper"), ("muted", "paper"), ("ink", "surface"), ("muted", "surface"), ("red-ink", "surface"), ("red-ink", "paper"), ("lime-ink", "surface"), ("lime-ink", "paper"), ("blue-ink", "surface"), ("q-ink", "q1"), ("q-ink", "q2"), ("white", "q3"), ("white", "q4"), ("chip-ink", "chip")]:
                self.assertGreaterEqual(check_design.contrast(t[a], t[b]), 4.5, (theme, a, b))

    def test_pictures_stay_short(self):
        for name, flt in itertools.product(CARDS, EVERY):
            self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 28000, (name, flt))

    def test_marks_keep_their_place(self):
        """Une animation CSS remplace l'attribut transform du même élément."""
        for name in CARDS:
            for e in draw(name, {}).iter():
                self.assertFalse({"rise", "wide", "pop", "up", "ping", "out", "pick"} & set((e.get("class") or "").split()) and e.get("transform"), (name, e.attrib))


class Marge(unittest.TestCase):
    def test_one_blade_per_dinar(self):
        """Le nombre de lames et l'épaisseur de chaque pièce valent son montant sur 100 dinars."""
        for flt in MARGE:
            p = data.posts(get(flt, "Exercice choisi"))
            share = [100 * v / sum(p) for v in p][::-1]
            root = draw("Card éclaté", flt)
            stacks = [g for g in root.iter(NS + "g") if len(g) and all(u.tag == NS + "use" and u.get("href") == "#s" for u in g)]
            self.assertEqual(len(stacks), 7)
            for k, g in zip(range(7, 0, -1), stacks, strict=True):  # la plus éloignée d'abord
                self.assertEqual(len(g), int(share[k - 1]) + 1, (flt, k))
                self.assertAlmostEqual(float(g[0].get("x")) / (eclate.AX * eclate.K), share[k - 1], delta=.01)
            self.assertAlmostEqual(sum(float(g[0].get("x")) for g in stacks) / (eclate.AX * eclate.K), 100, delta=.02)
            printed = [half(s, 2) for s in share]
            for v in printed:
                self.assertIn(v, words(root))

    def test_sentences(self):
        years = list(data.ACCOUNTS)
        rounded = {y: [int(1e4 * v / sum(data.posts(y)) + .5) for v in data.posts(y)][::-1] for y in years}
        for flt in MARGE:
            y, k = get(flt, "Exercice choisi"), get(flt, "Pièce")
            v = rounded[y][(k or 1) - 1]
            title, detail = said("Card titre marge", flt), said("Card détail", flt)
            self.assertIn(y, title)
            self.assertIn(half(v / 100, 2), title)
            self.assertIn(half(v / 100, 2), detail)
            if not k:
                self.assertIn(half((10000 - rounded[y][6]) / 100, 2), title)
            if y == years[0]:
                self.assertIn("Premier exercice", detail)
            else:
                before = rounded[years[years.index(y) - 1]][(k or 1) - 1]
                self.assertIn(f"{half(abs(v - before) / 100, 2)} dinar", detail)
                self.assertIn("de moins" if v < before else "de plus", detail)

    def test_chosen_piece(self):
        for k in PIECES[1:]:
            root = draw("Card éclaté", {("Pieces", "Pièce"): {k}})
            self.assertEqual(len([g for g in root.iter(NS + "g") if g.get("opacity") == ".3"]), 6)
            self.assertEqual(len([g for g in root.iter(NS + "g") if g.get("class") == "pick"]), 1)


class Ventes(unittest.TestCase):
    def test_drawers(self):
        for flt in YEARS:
            root = draw("Card tiroirs", flt)
            fronts = [r for r in root.iter(NS + "rect") if r.get("style", "").startswith("fill:var(--q")]
            for r, v in zip(fronts, data.QUARTERS.values(), strict=True):
                self.assertAlmostEqual(float(r.get("height")), v[0] / 1000, delta=.01)
            y = get(flt, "Année")
            self.assertEqual(len([g for g in root.iter(NS + "g") if g.get("class") == "out"]), sum(q[:4] == y for q in data.QUARTERS))

    def test_sentences(self):
        self.assertTrue(all(max((v[0], q) for q, v in data.QUARTERS.items() if q[:4] == y)[1].endswith("T4") for y in ("2021", "2022", "2023", "2024", "2025")))
        for flt in YEARS[1:]:
            y = get(flt, "Année")
            total = sum(v[0] for q, v in data.QUARTERS.items() if q[:4] == y)
            before = 83341 + 109501 if y == "2026" else data.SALES[str(int(y) - 1)]
            for name in ("Card titre ventes", "Card année"):
                text = said(name, flt)
                self.assertIn(half(total / 1000, 1), text)
                self.assertIn(half(abs(100 * total / before - 100), 1) + " % de plus", text)
        self.assertIn("285,4 à 444,5", said("Card titre ventes", {}))
        self.assertIn(half(100 * data.SALES["2025"] / data.SALES["2021"] - 100, 1), said("Card titre ventes", {}))

    def test_marks_name_published_facts(self):
        quarters = list(data.QUARTERS)
        self.assertEqual({quarters[r - 1] for r, _, _ in baies.MARKS}, set(data.EVENTS))


class Gamme(unittest.TestCase):
    def test_equal_fronts(self):
        areas = [w * h for w, h in gamme.FRONTS.values()]
        self.assertLess(max(areas) / min(areas), 1.002)

    def test_area_follows_sales(self):
        for flt in RANGE:
            i = data.MIX.index(get(flt, "Année gamme"))
            root = draw("Card appareils", flt)
            scale = {u.get("href"): float(re.search(r"scale\(([\d.]+)\)", u.get("transform"))[1]) for u in root.iter(NS + "use") if u.get("href").startswith("#a")}
            for k, (_, sales) in enumerate(data.SEGMENTS.values()):
                self.assertAlmostEqual((scale[f"#a{k}"] / gamme.ZOOM) ** 2, sales[i] / gamme.NORM, delta=.012)
            ghosts = [u for u in root.iter(NS + "use") if u.get("href").startswith("#v")]
            self.assertEqual(len(ghosts), 2 if get(flt, "Appareil") else 0)

    def test_sentences(self):
        for flt in RANGE:
            y, name = get(flt, "Année gamme"), get(flt, "Appareil")
            i, text = data.MIX.index(y), said("Card titre gamme", flt)
            self.assertIn("Dernier détail publié : 2020", text)
            self.assertIn(f"En {y}", text)
            sales = [v for _, v in data.SEGMENTS.values()]
            if name:
                v = sales[gamme.NAMES.index(name)]
                self.assertIn(half(v[i] / 1000, 1) + " millions", text)
                self.assertIn("Première année" if i == 0 else half(abs(shown(v[i]) - shown(v[i - 1])), 1) + " millions de " + ("moins" if v[i] < v[i - 1] else "plus"), text)
                other = said("Card appareils", flt)
                for j, year in enumerate(data.MIX):
                    self.assertEqual(f"{year} : {half(v[j] / 1000, 1)}" in other, j != i)
            else:
                total = sum(v[i] for v in sales)
                self.assertIn(half(100 * sales[0][i] / total, 1) + " %", text)
                self.assertIn(half(100 * sales[3][i] / total, 1) + " %", text)


class Tresorerie(unittest.TestCase):
    def test_jaws_measure_the_days(self):
        _, stock, clients, bills, supplier, banks, sales, cost, interest = data.CYCLE[1]
        end = int(stock * 360 / cost + .5) + int((clients + bills) * 360 / (sales * 1.1) + .5)
        for flt in DAYS:
            d = get(flt, "Jours")
            root, gap = draw("Card coulisse", flt), end - supplier - d
            block = next(r for r in root.iter(NS + "rect") if r.get("fill") == "url(#h)")
            self.assertAlmostEqual(float(block.get("width")), coulisse.U * gap, delta=.05)
            text = words(root)
            self.assertIn(f"{gap} jours à financer", text)
            self.assertIn(str(gap), text)  # l'écran de l'instrument
            self.assertIn(f"jour {end - d}", text)
            title = said("Card titre cycle", flt)
            freed = d * sales * 1.1 / 360 / 1000
            self.assertIn(half(freed, 1) if d else f"{gap} jours à financer", title)
            self.assertEqual("Hypothèse" in title, d > 0)
            saved = (d or 10) * sales * 1.1 / 360 * interest / ((bills + data.CYCLE[0][3]) / 2)
            gains = said("Card gains", flt)
            self.assertIn(half(saved / 1000, 2) + " million", gains)
            self.assertIn(half(100 * saved / (sales - cost), 1) + " % des ventes", gains)
        self.assertIn("164 jours", said("Card titre cycle", {}))


class Project(unittest.TestCase):
    def test_every_sheet_says_what_it_is(self):
        for i in range(1, 5):
            text = said(f"Card feuille {i}", {})
            for part in ("Rapport non officiel", "hors filiales", f"{i} / 4", "propriété de SMART"):
                self.assertIn(part, text)

    def test_names(self):
        columns = {c for t in report.TABLES.values() for c, _ in t[0]}
        for v in (x["visual"] for p in PAGES for x in p.visuals if x["visual"]["visualType"] in NAMES):
            for part, entries in v.get("objects", {}).items():
                known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                self.assertIsNotNone(known, (v["visualType"], part))
                for e in entries:
                    self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
        used = set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False)))
        self.assertLessEqual(used, {*MEASURES, *columns})

    def test_layout(self):
        self.assertEqual([p.name for p in PAGES], planches.PAGES)
        for p in PAGES:
            for v in p.visuals:
                x, y, w, h = (v["position"][k] for k in ("x", "y", "width", "height"))
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, v["name"]))
            self.assertLessEqual(len(p.visuals), 14, p.name)

    def test_native(self):
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx", "columnChart"})
        self.assertFalse((ROOT / "sample/SmartDeskV2/SmartDeskV2.Report/CustomVisuals").exists())

    def test_checks_survive(self):
        self.assertEqual(report.MODEL.CHECKS, report.v1.base.CHECKS)


if __name__ == "__main__":
    unittest.main()
