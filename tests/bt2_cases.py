"""Banque de Tunisie, version 2 : chaque image dans chaque état, les quantités dessinées, les phrases et la mise en page. Lancé par test_bt2.py."""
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
sys.path[:0] = [str(ROOT / "sample/bt2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # ajoute sample/bt au chemin

import billet
import data
import epreuve
import liasses
import planche
import rosace
import system

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
YEARS = [{}, *({("Comptes", "Année"): {y}} for y in data.YEARS)]
REGIONS = [{}, *({("Agences", "Région"): {r}} for r in data.REGIONS)]
STACKS = [{("Postes", "Vue"): {v}, ("Depart", "Depuis"): {y}} for v in liasses.VIEWS for y in data.YEARS[:-1]]
TRIALS = [{("Marge", "Variation"): {m}, ("Frais", "Variation"): {f}} for m in (-10, -5, 0, 5, 10) for f in (0, 3, 6, 9, 12)]
STATES = {**dict.fromkeys(billet.CARDS, YEARS), **dict.fromkeys(rosace.CARDS, REGIONS), **dict.fromkeys(liasses.CARDS, STACKS), **dict.fromkeys(epreuve.CARDS, [{}, *TRIALS]), "Card fond": [{}]}
PAGES = planche.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(words(draw(name, flt)))
amount = lambda text: float(re.sub(r"[^\d,.+-]", "", text).replace(",", "."))
tenth = lambda x: f"{x:.1f}".replace(".", ",")
whole = lambda k: int(k / 1000 + .5)  # comme Power BI, pas au pair le plus proche
run = lambda dax, flt: ENGINE.run(dax, flt)


class Panels(unittest.TestCase):
    def test_every_state(self):
        self.assertEqual(set(STATES), set(planche.CARDS))
        for name, states in STATES.items():
            for flt in states:
                if name == "Card tendance":
                    flt = {**flt, ("Postes", "Poste"): {next(iter(liasses.VIEWS[next(iter(flt["Postes", "Vue"]))]))}}
                with self.subTest(name=name, flt=flt):
                    self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 28000)
                    text = ET.tostring(draw(name, flt), encoding="unicode")
                    self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b")
                    for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                        self.assertGreaterEqual(float(side), 0)

    def test_both_themes(self):
        """Une couleur absente d'un thème est dessinée en noir. L'encre verte est invisible de jour."""
        light, dark = system.TOKENS["Light"], system.TOKENS["Dark"]
        self.assertEqual(set(light), set(dark))
        for name in planche.CARDS:
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", planche.CARDS[name])), set(light), name)
        self.assertTrue(light["uv"].endswith("00") and len(light["uv"]) == 9 and len(dark["uv"]) == 7)
        for name, (theme, key) in itertools.product(planche.COLORS, zip(system.THEMES, ("Light", "Dark"), strict=True)):
            self.assertIn(ENGINE.run(f"[{name}]", {("Theme", "Theme"): {theme}}), system.TOKENS[key].values())


class Note(unittest.TestCase):
    def test_cuts(self):
        """Chaque morceau a la largeur de sa part. Les parts valent 100 dinars et les autres produits."""
        for i, y in enumerate(data.YEARS):
            flt, acc = {("Comptes", "Année"): {y}}, {k: v[i] for k, v in data.ACCOUNTS.items()}
            root = draw("Card billet", flt)
            wide = [float(c[0].get("width")) / billet.U for c in root.iter(NS + "clipPath")]
            net = 100 / acc["PNB"]
            want = [acc["Resultat"], acc["Personnel"], acc["Impots"], acc["Exploitation"] + acc["Amortissements"], acc["Provisions"], max(0, -acc["Gains ordinaires"]) + max(0, -acc["Extraordinaire"])]
            for w, x in zip(wide, want, strict=False):
                self.assertAlmostEqual(w, x * net, delta=.01, msg=y)
            self.assertEqual(len(wide), 6 if want[-1] else 5)
            self.assertAlmostEqual(sum(wide), 100 + net * (acc["Autres produits"] + max(0, acc["Gains ordinaires"])), delta=.05, msg=y)
            text = said("Card billet", flt)
            self.assertIn(f"{tenth(acc['Resultat'] * net)} restent en résultat.", text)
            self.assertIn(f"Exercice {y}", text)
            self.assertEqual("aucune année publiée" in text, i == 0)

    def test_original(self):
        """Le billet est une maquette, et le dit."""
        self.assertIn("MAQUETTE SANS VALEUR", said("Card billet", {}))
        self.assertIn("non officielle", said("Card fond", {}))

    def test_change_matches_print(self):
        for i, y in enumerate(data.YEARS[1:], 1):
            flt = {("Comptes", "Année"): {y}}
            text = said("Card coefficient", flt)
            now, before = (round(100 * run("[Coefficient exploitation]", {("Comptes", "Année"): {data.YEARS[k]}}) + 1e-9, 1) for k in (i, i - 1))
            self.assertIn(f"{now - before:+.1f}".replace(".", ","), text)


class Network(unittest.TestCase):
    def test_petals(self):
        """Un pétale, une pointe, un fil et un point par agence."""
        rows = {r[0]: r for r in rosace.LOBES[1]}
        for region in data.REGIONS:
            mine = [b for b in rosace.BRANCHES if b[2] == region]
            r = rows[region]
            self.assertEqual([r[2], r[3].count("M"), r[4].count("M"), r[7].count("M"), r[8].count("M")], [len(mine)] * 5)
            tips = sorted((float(x) ** 2 + float(y) ** 2) ** .5 for x, y in re.findall(r"M(-?\d+) (-?\d+)h0", r[4]))
            for t, b in zip(tips, sorted(b[7] for b in mine), strict=True):
                self.assertAlmostEqual(t, rosace.reach(b), delta=1.1)
        self.assertEqual(sum(r[2] for r in rows.values()), 127)

    def test_choice(self):
        seen = set()
        for flt in REGIONS:
            text = said("Card rosace", flt)
            region = next(iter(flt.values()), {None}).copy().pop()
            mine = [b for b in rosace.BRANCHES if region in (None, b[2])]
            self.assertIn(f"{len(mine)} points de contact,", text)
            towns = len({b[1] for b in mine})
            self.assertIn(f"{towns} gouvernorat", text)
            lit = [g for g in draw("Card rosace", flt).iter(NS + "g") if g.get("opacity") == "0.26" or g.get("opacity") == ".26"]
            self.assertEqual(len(lit), 10 if region else 0)
            seen.add(text)
        self.assertEqual(len(seen), 7)


class Bundles(unittest.TestCase):
    def test_heights(self):
        """La pile a la hauteur du total publié, et les tiroirs la hauteur du gain."""
        for flt in STACKS:
            (view,), (since,) = flt["Postes", "Vue"], flt["Depart", "Depuis"]
            posts, unit, i = liasses.VIEWS[view], liasses.unit(view), data.YEARS.index(since)
            rows = [r for r in liasses.PILES[1] if r[0] == view]
            for k, y in enumerate(data.YEARS):
                self.assertAlmostEqual(sum(r[5] for r in rows if r[3] == y) / liasses.B * unit, sum(v[k] for v in posts.values()) / 1000, delta=.5)
            root = draw("Card liasses", flt)
            gains = sorted(float(r.get("height")) / liasses.B * unit for r in root.iter(NS + "rect") if r.get("fill") == "url(#gl)")
            want = sorted((v[-1] - v[i]) / 1000 for v in posts.values() if whole(v[-1]) > whole(v[i]))
            self.assertEqual(len(gains), len(want), flt)
            for a, b in zip(gains, want, strict=True):
                self.assertAlmostEqual(a, b, delta=.6, msg=flt)
            total = [sum(v[k] for v in posts.values()) for k in (i, -1)]
            text = " ".join(words(root))
            self.assertIn(f"ont pris{100 * (total[1] / total[0] - 1):.0f} % depuis {since}.", text)
            self.assertIn(f"1 liasse = {unit} millions", text)
            shown = re.sub(r"\s", "", text)
            for name, v in posts.items():
                a, b = whole(v[i]), whole(v[-1])
                self.assertIn(f"{re.sub(chr(32), '', name)}{b}{b - a:+d}", shown, flt)


class Sheet(unittest.TestCase):
    def test_scale(self):
        """Le billet agrandi a la largeur du plus petit des deux résultats. La bande est l'écart."""
        for flt in TRIALS:
            root, r, r0 = draw("Card planche", flt), run("[Résultat affiché]", flt), 190.3
            gap = run("[Écart affiché]", flt)
            clips = {c.get("id"): float(c[0].get("width")) / epreuve.Z for c in root.iter(NS + "clipPath")}
            self.assertAlmostEqual(clips["k"], min(r, r0), delta=.02)
            self.assertEqual("l" in clips, gap < 0)
            if gap < 0:
                self.assertAlmostEqual(clips["l"], -gap, delta=.02)
            self.assertEqual(sum(u.get("href") == "#s" for u in root.iter(NS + "use")), 25)
            text = " ".join(words(root))
            self.assertIn("reste à son niveau." if gap == 0 else f"{'gagne' if gap > 0 else 'perd'} {tenth(abs(gap))} MDT.", text)
            self.assertAlmostEqual(gap, r - r0, places=6)
            (m,), (f,) = flt["Marge", "Variation"], flt["Frais", "Variation"]
            self.assertIn("La marge doit gagner" if f else "marge gagnée." if m > 0 else "marge perdue." if m else "tel que publié.", text)
            self.assertAlmostEqual(r, run("[Résultat simulé]", flt), delta=.15)

    def test_account_adds_up(self):
        """Écart imprimé = simulé imprimé moins 2025 imprimé, ligne par ligne, et les causes font le résultat."""
        for flt in TRIALS:
            line = lambda n, m, flt=flt: run(f"[{m}]", {**flt, ("Lignes", "N"): {n}})
            for n in range(1, 7):
                base, now, gap = (round(line(n, m) + 1e-9, 1) for m in ("Ligne 2025", "Ligne affichée", "Ligne écart affiché"))
                self.assertAlmostEqual(now - base, gap, places=6, msg=(flt, n))
                self.assertAlmostEqual(now, line(n, "Ligne simulée"), delta=.15)
            g = [line(n, "Ligne écart affiché") for n in range(1, 7)]
            self.assertAlmostEqual(g[0] - g[2] - g[4], g[5], places=6)


class Project(unittest.TestCase):
    def test_names(self):
        columns = {c for t in report.TABLES.values() for c, _ in t[0]}
        for v in (x["visual"] for p in PAGES for x in p.visuals):
            for part, entries in v.get("objects", {}).items() if v["visualType"] in NAMES else ():
                known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                self.assertIsNotNone(known, (v["visualType"], part))
                for e in entries:
                    self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
        used = set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals], ensure_ascii=False)))
        self.assertLessEqual(used, {*MEASURES, *columns})

    def test_layout(self):
        for p in PAGES:
            for v in p.visuals:
                x, y, w, h = (v["position"][k] for k in ("x", "y", "width", "height"))
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, v["name"]))
            self.assertLessEqual(len(p.visuals), 14, p.name)

    def test_native(self):
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx"})
        self.assertFalse((ROOT / "sample/BanqueTunisieV2/BanqueTunisieV2.Report/CustomVisuals").exists())

    def test_design(self):
        found = [f for f in check_design.inspect(ROOT / "sample/BanqueTunisieV2", [ROOT / "sample/BanqueTunisie"]) if f.level != "HINT" or "layout" in f.words]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
