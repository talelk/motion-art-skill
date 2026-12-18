"""Rapport Banque de Tunisie : chaque image dans chaque état, les phrases, les totaux publiés et la mise en page. Lancé par test_bt.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # ajoute sample/ au chemin

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sample/bt"))
import data
import report
import system
from pages import CARDS, COLORS, NAMES as TITLES, pages

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
YEAR = [{("Comptes", "Année"): {y}} for y in data.YEARS]
REGION = [{}] + [{("Agences", "Région"): {r}} for r in data.REGIONS]
VIEW = [{("Postes", "Vue"): {v}} for v in ("Dépôts", "Crédits", "Paiements")]
CHOICE = [{("Marge", "Variation"): {m}, ("Frais", "Variation"): {f}} for m in (-10, -5, 0, 5, 10) for f in (0, 3, 6, 9, 12)]
STATES = {"Card synthese": YEAR, "Card chiffres": YEAR, "Card reseau": REGION, "Card croissance": VIEW, "Card simulateur": CHOICE,
          "Card tendance": [{("Postes", "Vue"): {v}, ("Postes", "Poste"): {p}} for v, p in {r[:2] for r in data.TABLES["Postes"][1]}]}
PAGES = pages(report.base, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
TOKENS = system.TOKENS["Light"]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]


def luminance(c):
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))))


class Data(unittest.TestCase):
    """Les chiffres recopiés doivent redonner les totaux publiés, à l'arrondi près."""

    def test_accounts_add_up(self):
        a = data.ACCOUNTS
        for i, y in enumerate(data.YEARS):
            v = {k: x[i] for k, x in a.items()}
            self.assertAlmostEqual(v["PNB"], v["Marge"] + v["Commissions"] + v["Commercial"] + v["Titres"], delta=2, msg=y)
            self.assertAlmostEqual(v["PNB"] + v["Autres produits"] + v["Gains ordinaires"] + v["Extraordinaire"], sum(v[k] for k in ("Personnel", "Exploitation", "Amortissements", "Provisions", "Impots", "Resultat")), delta=2, msg=y)
            for name, parts in (("Dépôts", data.DEPOSITS), ("Crédits", data.LOANS)):
                self.assertAlmostEqual(data.TOTALS[name][i], sum(p[i] for p in parts.values()), delta=2, msg=(name, y))

    def test_published_ratios(self):
        for y, share in zip(data.YEARS, (35.5, 34.2, 32.1, 32.3, 33.1)):
            self.assertAlmostEqual(100 * ENGINE.run("[Coefficient exploitation]", {("Comptes", "Année"): {y}}), share, delta=.06)

    def test_branches(self):
        self.assertEqual(len(data.branches()), 127)
        self.assertEqual(len({r[0] for r in data.branches()}), 127)
        self.assertEqual(ENGINE.run("[Points]", REGION[1]), 54)


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                with self.subTest(name=name, flt=flt):
                    root = draw(name, flt)
                    text = ET.tostring(root, encoding="unicode")
                    self.assertNotRegex(re.sub(r"base64,[^\"']+", "", text), r"NaN|nan\b|None|\binf\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", text)), set(TOKENS))
                    for e in root.iter():  # une animation CSS de transform remplacerait l'attribut
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "turn", "sweep"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        for side in ("width", "height", "stroke-width"):
                            self.assertGreaterEqual(float(str(e.get(side, 0)).rstrip("%")), 0)
                        if e.tag == NS + "circle":
                            self.assertTrue(-60 <= float(e.get("cx", 0)) <= 1500 and -60 <= float(e.get("cy", 0)) <= 600, e.attrib)

    def test_pictures_stay_short(self):
        """Sous 32 767 caractères, plafond courant d'une valeur texte."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))

    def test_colors_are_tokens(self):
        for name, flt in itertools.product(COLORS, [{}, *YEAR, *REGION, *VIEW, *CHOICE]):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("blue", "surface"), ("red-strong", "surface"), ("on-blue", "blue"), ("on-blue", "deep"), ("white", "tray"), ("white", "blue"), ("ink", "yellow"), ("yellow", "blue"), ("on-blue", "tray")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))


class Story(unittest.TestCase):
    def test_river(self):
        """Une seule échelle : à gauche le PNB exact, à droite le PNB plus les autres produits."""
        for flt in YEAR:
            flows = [e for e in draw("Card synthese", flt).iter(NS + "path") if e.get("class") == "draw"]
            into = sum(float(e.get("stroke-width")) for e in flows if e.get("d").startswith("M262"))
            out = sum(float(e.get("stroke-width")) for e in flows if not e.get("d").startswith("M262"))
            other = sum(float(e.get("stroke-width")) for e in flows if e.get("d").startswith("M658"))
            self.assertAlmostEqual(into, .42 * ENGINE.run("[PNB]", flt), delta=.05)
            self.assertAlmostEqual(out - other, into + other, delta=.1)
            self.assertAlmostEqual(other, .42 * ENGINE.run("[Autres gains]", flt), delta=.01)

    def test_headlines(self):
        self.assertIn("36 restent en résultat.", words(draw("Card synthese", YEAR[-1])))
        self.assertIn("43 % dans le Grand Tunis.", words(draw("Card reseau", {})))
        self.assertIn("50 % en quatre ans.", words(draw("Card croissance", VIEW[0])))

    def test_simulator(self):
        rate = 113653 / (113653 + 190265)
        for flt in CHOICE:
            m, f = (next(iter(flt[k])) for k in (("Marge", "Variation"), ("Frais", "Variation")))
            want = 190.265 + (293.553 * m / 100 - 166.367 * f / 100) * (1 - rate)
            self.assertAlmostEqual(ENGINE.run("[Résultat simulé]", flt), want, places=6)
            shown = f"{want:.1f}".replace(".", ",")
            self.assertTrue(any(w.startswith(shown) for w in words(draw("Card simulateur", flt))), (flt, shown))
        self.assertAlmostEqual(ENGINE.run("[Résultat simulé]", {("Marge", "Variation"): {0}, ("Frais", "Variation"): {0}}), 190.265)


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

    def test_no_custom_visual(self):
        """Un locataire bancaire bloque souvent les visuels non certifiés."""
        self.assertLessEqual({v["visual"]["visualType"] for p in PAGES for v in p.visuals}, {"image", "pageNavigator", "advancedSlicerVisual", "tableEx", "columnChart"})


if __name__ == "__main__":
    unittest.main()
