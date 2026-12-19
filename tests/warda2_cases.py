"""Warda, version 2 : chaque image dans chaque état, les quantités dessinées, les phrases et la mise en page. Lancé par test_warda2.py."""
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
sys.path[:0] = [str(ROOT / "sample/warda2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # ajoute sample/warda au chemin

import data
import ecrans
import p_gamme
import p_ramadan
import p_regions
import p_ventes
import system

NS = "{http://www.w3.org/2000/svg}"
CARDS, COLORS = ecrans.CARDS, ecrans.COLORS
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
MARKET = [{}, *({("Debouche", "Assiette"): {v}} for v in p_ventes.LABEL.values())]
FAMILY = [{}, *({("Produit", "Famille"): {f}} for f in data.FAMILIES)]
PRODUCT = [{("Produit", "Produit"): {p}} for p in data.PRODUCTS]
AREA = [{}, *({("Gouvernorat", "Région"): {r}} for r in ("Centre", "Nord", "Sud"))]
SHELF = [{**a, **s} for a in AREA for s in [{}, *({("Rayon", "Étagère"): {f"{i}. {f}"}} for i, f in enumerate(p_regions.SHELF, 1))]]
PLAN = [{}, *({("Renfort", "Renfort"): {o}} for o in data.OPTIONS)]
BY_PAGE = {"Ventes": MARKET, "Gamme": [*FAMILY, *PRODUCT], "Régions": SHELF, "Ramadan": PLAN}
PAGES = ecrans.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


def shown(page):
    return re.findall(r'"Property": "(Card [^"]+)"', json.dumps([v["visual"] for v in page.visuals], ensure_ascii=False))


EVERY = [(name, flt) for p in PAGES for name in dict.fromkeys(shown(p)) for flt in BY_PAGE[p.name]]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


texts = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(texts(draw(name, flt))).replace("\u00a0", " ")
number = lambda t: int(re.sub(r"[^\d]", "", t))
value = lambda measure, flt: ENGINE.run(f"[{measure}]", flt)
spaced = lambda v: f"{int(v + .5):,}".replace(",", " ")


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name, flt in EVERY:
            with self.subTest(name=name, flt=flt):
                text = ET.tostring(draw(name, flt), encoding="unicode")
                self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b")
                for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                    self.assertGreaterEqual(float(side), 0)

    def test_pictures_stay_short(self):
        longest = max((len(ENGINE.run(f"[{name}]", flt)), name) for name, flt in EVERY)
        self.assertLess(longest[0], 28000, longest)

    def test_roles(self):
        for name in CARDS:
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", CARDS[name])), set(system.TOKENS["Light"]), name)
        for name, flt in itertools.product(COLORS, [{}, *PLAN, *FAMILY]):
            self.assertIn(ENGINE.run(f"[{name}]", flt), system.TOKENS["Light"].values())

    def test_shared_names(self):
        """Une référence vers un dessin absent laisse un trou."""
        for name, flt in EVERY:
            text = ET.tostring(draw(name, flt), encoding="unicode")
            ids = re.findall(r' id="([^"]+)"', text)
            self.assertEqual(len(ids), len(set(ids)), name)
            self.assertLessEqual(set(re.findall(r'(?:href="#|url\(#)([^")]+)', text)), set(ids), (name, flt))


class Scale(unittest.TestCase):
    """Chaque objet vaut l'unité écrite à côté de lui."""

    def test_strands(self):
        total = value("Tonnes", {})
        for flt in MARKET:
            paths = [p.get("d") or "" for p in draw("Card brins", flt).iter(NS + "path") if re.fullmatch(r"s\d", p.get("id") or "")]
            lit = sum(d.count("M") for d in paths)
            self.assertAlmostEqual(lit, 100 * value("Tonnes", flt) / total, delta=1.01, msg=flt)
        self.assertEqual(sum(d.count("M") for d in [p.get("d") for p in draw("Card brins", {}).iter(NS + "path") if re.fullmatch(r"s\d", p.get("id") or "")]), 100)

    def test_buttons_follow_the_strands(self):
        """Power BI trie les boutons : l'ordre alphabétique doit être celui des brins et des étagères."""
        rows = {r[3]: r[4] for r in p_ventes.DEBOUCHE[1]}
        self.assertEqual([rows[k] for k in sorted(rows)], list(range(6)))
        rows = {r[4]: r[5] for r in p_regions.RAYON[1]}
        self.assertEqual([rows[k] for k in sorted(rows)], list(range(7)))

    def test_months(self):
        for flt in MARKET:
            root = draw("Card carnet", flt)
            tall = [float(r.get("height")) for r in root.iter(NS + "rect") if r.get("fill") == "url(#br)"]
            months = [value("Tonnes", {**flt, ("Mois", "Mois"): {m}}) for m in data.MONTHS]
            self.assertEqual(len(tall), 12)
            for a, b in zip(tall, months, strict=True):
                self.assertAlmostEqual(a, 104 * b / max(months), delta=.1)

    def test_lengths(self):
        root = draw("Card filière", {})
        found = {(float(r.get("width")), round(float(r.get("height")), 1)) for r in root.iter(NS + "rect") if (r.get("fill") or "").startswith("url(#f-")}
        for p, (_, form, *_) in data.PRODUCTS.items():
            t = value("Tonnes", {("Produit", "Produit"): {p}})
            self.assertTrue(any(w == p_gamme.WIDTH[form] and abs(h - p_gamme.LONG * t / p_gamme.MOST) < .11 for w, h in found), p)

    def test_plate(self):
        for flt in [*FAMILY, *PRODUCT]:
            names = [p for p, v in data.PRODUCTS.items() if v[0] in flt.get(("Produit", "Famille"), {v[0]}) and p in flt.get(("Produit", "Produit"), {p})]
            growth = {p: value("Croissance", {("Produit", "Produit"): {p}}) for p in names}
            best = max(growth, key=growth.get)
            root = draw("Card assiette", flt)
            served = sum(u.get("href") == "#pc" for u in root.iter(NS + "use"))
            hollow = sum(c.get("stroke-dasharray") == "4 4" for c in root.iter(NS + "circle"))
            self.assertEqual(served, int(100 * (1 + growth[best]) + .5), flt)
            self.assertEqual(hollow, max(0, 100 - served), flt)
            text = said("Card assiette", flt)
            self.assertIn(best, text)
            self.assertIn(f"{served} cette année", text)
            self.assertIn(("−" if growth[best] < 0 else "+") + f"{abs(100 * growth[best]):.1f}".replace(".", ",") + " %", text)

    def test_shelf(self):
        for flt in SHELF:
            packs = [float(r.get("width")) / p_regions.PW for r in draw("Card gondole", flt).iter(NS + "rect") if r.get("fill") == "url(#pq)"]
            area = {k: v for k, v in flt.items() if k[0] == "Gouvernorat"}
            for n, f in zip(packs, p_regions.SHELF, strict=True):
                self.assertAlmostEqual(n, 20 * value("Présence", {**area, ("Rayon", "Famille"): {f}}), delta=.51, msg=(flt, f))

    def test_map(self):
        for flt in SHELF:
            fills = [re.fullmatch(r"url\(#m(\d)\)", u.get("fill") or "") for u in draw("Card semoule", flt).iter(NS + "use")]
            levels = [int(m[1]) for m in fills if m]
            family = {k: v for k, v in flt.items() if k[0] == "Rayon"}
            for level, row in zip(levels, sorted(p_regions.GOUVERNORAT[1], key=lambda r: r[5]), strict=True):
                p = value("Présence", {**family, ("Gouvernorat", "Gouvernorat"): {row[0]}})
                self.assertEqual(level, next(k for k, (v, *_) in enumerate(p_regions.LEVELS) if p >= v), (flt, row[0]))

    def test_packs(self):
        """La surface des paquets et des emplacements vides vaut exactement le tonnage."""
        for flt in PLAN[1:]:
            option, = flt["Renfort", "Renfort"]
            rows = [r for r in data.plan() if r[0] == option]
            root = draw("Card piles", flt)
            for fill, at in (("pk", 5), ("vi", 6)):
                area = [sum(float(r.get("width")) * float(r.get("height")) for r in g.iter(NS + "rect")) for g in root.iter(NS + "g") if g.get("fill") == f"url(#{fill})"]
                wanted = [r[at] for r in rows if r[at]]
                self.assertEqual(len(area), len(wanted), flt)
                for a, v in zip(area, wanted, strict=True):
                    self.assertAlmostEqual(a / (p_ramadan.PW * p_ramadan.PH) * 100, v, delta=4, msg=(flt, fill))

    def test_weeks_of_the_table(self):
        """Sept semaines, toutes celles où il manque des tonnes, avec les chiffres du plan."""
        for flt in PLAN[1:]:
            option, = flt["Renfort", "Renfort"]
            rows = [r for r in data.plan() if r[0] == option]
            kept = [r for r in rows if value("Demande autour du ramadan", {**flt, ("Semaine", "Semaine"): {r[1]}}) is not None]
            self.assertEqual(kept, rows[p_ramadan.FIRST:])
            self.assertEqual(sum(r[6] for r in kept), sum(r[6] for r in rows))
            for r in kept:
                self.assertEqual([value(f"{m} autour du ramadan", {**flt, ("Semaine", "Semaine"): {r[1]}}) for m in ("Demande", "Production", "Stock", "Manque")], [r[2], r[3], r[5], r[6]])

    def test_demand(self):
        points = re.findall(r"(?:M| )(\d+) ([\d.]+)(?=C|$)", p_ramadan.DEM)
        self.assertEqual([round(2500 + (408 - float(y)) * 9) for _, y in points], [round(2500 + round(200 * (v - 2500) / 1800, 1) * 9) for v in data.DEMAND])


class Story(unittest.TestCase):
    def test_sales(self):
        for flt in MARKET:
            text = said("Card dit ventes", flt)
            self.assertIn(spaced(value("Tonnes", flt)), text)
            if flt:
                self.assertIn(f"{100 * value('Tonnes', flt) / value('Tonnes', {}):.0f} % de tout le tonnage", text)
                self.assertNotIn("douze mois", text)
        self.assertIn("42 % partent à l'export", said("Card dit ventes", {}))

    def test_regions(self):
        for flt in SHELF:
            area = flt.get(("Gouvernorat", "Région"), {"Nord", "Centre", "Sud"})
            family = {k: v for k, v in flt.items() if k[0] == "Rayon"}
            share = {g: value("Présence", {**family, ("Gouvernorat", "Gouvernorat"): {g}}) for g, v in data.PLACES.items() if v[0] in area}
            low, text = sum(p < .7 for p in share.values()), said("Card étiquettes", flt)
            self.assertIn(f"{low} gouvernorat" if low else "Aucun gouvernorat", text)
            worst = re.search(r"Le moins servi : (.+?), (\d+) %", text)
            self.assertAlmostEqual(share[worst[1]], min(share.values()), places=6, msg=flt)
            self.assertEqual(f"{100 * value('Présence', flt):.0f} %" in text, True, flt)
            if len(area) == 1:
                for g in share:
                    self.assertIn(g, text)

    def test_plan(self):
        costs = {o: value("Coût total", {("Renfort", "Renfort"): {o}}) for o in data.OPTIONS}
        best = min(costs, key=costs.get)
        for flt in PLAN[1:]:
            option, = flt["Renfort", "Renfort"]
            text = said("Card coût", flt)
            self.assertIn(spaced(sum(r[6] for r in data.plan() if r[0] == option)) + " tonne", text)
            self.assertEqual("C'est le choix le moins cher" in text, option == best)
            self.assertIn(spaced(costs[best]) + " kTND", text)
            self.assertEqual("sans renfort" in text, option == 0)

    def test_labels(self):
        ground = {p.name: " ".join(said(c, {}) for c in dict.fromkeys(shown(p)) if c != "Card mois") for p in PAGES}
        for page, text in ground.items():
            self.assertIn("données fictives", text, page)
            self.assertIn("Logo et nom : Pâtes Warda, groupe Rose Blanche.", text, page)
        self.assertIn("geoBoundaries, OpenStreetMap (ODbL)", ground["Régions"])
        self.assertIn("warda.tn et rose-blanche.com", ground["Ventes"])


class Project(unittest.TestCase):
    def test_names(self):
        columns = {c for t in report.TABLES.values() for c, _ in t[0]}
        for v in (x["visual"] for p in PAGES for x in p.visuals):
            for part, entries in v.get("objects", {}).items() if v["visualType"] in NAMES else ():
                known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                self.assertIsNotNone(known, (v["visualType"], part))
                for e in entries:
                    self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
        self.assertLessEqual(set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False))), {*MEASURES, *columns})

    def test_layout(self):
        for p in PAGES:
            for v in p.visuals:
                x, y, w, h = (v["position"][k] for k in ("x", "y", "width", "height"))
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, v["name"]))
            self.assertLessEqual(len(p.visuals), 14, p.name)

    def test_table_rows_leave_the_pictures(self):
        """Une ligne de tableau filtrerait le grand chiffre sans que la phrase le dise. Seule la page Gamme sait y répondre."""
        for p in PAGES:
            kinds = {v["name"]: v["visual"]["visualType"] for v in p.visuals}
            wanted = {(t, i) for t in kinds for i in kinds if kinds[t] == "tableEx" and kinds[i] == "image"}
            self.assertEqual(set(p.interactions), set() if p.name == "Gamme" else wanted, p.name)

    def test_native(self):
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx"})
        self.assertFalse((ROOT / "sample/WardaDeskV2/WardaDeskV2.Report/CustomVisuals").exists())

    def test_written_project(self):
        found = check_design.inspect(ROOT / "sample/WardaDeskV2", [ROOT / "sample/WardaDesk"])
        self.assertEqual([f for f in found if f.level != "HINT" or "layout" in f.words], [])


if __name__ == "__main__":
    unittest.main()
