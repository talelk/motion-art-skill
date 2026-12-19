"""Édition application de TAQA : chaque image dans chaque état et chaque thème, les phrases, le tiroir et la mise en page. Lancé par test_cockpit.py."""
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
sys.path[:0] = [str(ROOT / "sample/cockpit"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # ajoute sample/taqa au chemin

import accueil
import centrale
import data
import finances
import projets
import screens
import system
from screens import CARDS, COLORS

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
YEAR = [{}, *({("Comptes", "Année"): {y}} for y in data.YEARS)]
JOB = [{}, *({("Metiers", "Métier"): {m[0]}} for m in data.BUSINESS), {("Metiers", "Métier"): {"Gaz", "Réseau"}}]
PERIOD = [{}, *({("Periodes", "Période"): {p[0]}} for p in data.PERIODS)]
GOAL = [{**p, ("Objectifs", "Objectif"): {g}} for p in PERIOD for g in data.GOALS]
PAIRS = [{}, *({("Depart", "Depuis"): {a}, ("Comptes", "Année"): {b}} for a in data.YEARS[:-1] for b in data.YEARS)]
QUARTER = [{}, *({("Etapes", "Étape"): {name}} for name, _ in data.TABLES["Etapes"][1])]
EVERY = [*YEAR, *QUARTER[1:], *JOB[1:], *GOAL, *PAIRS[1:]]
PAGES = screens.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(words(draw(name, flt)))


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name, flt in itertools.product(CARDS, EVERY):
            with self.subTest(name=name, flt=flt):
                text = ET.tostring(draw(name, flt), encoding="unicode")
                self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b")
                for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                    self.assertGreaterEqual(float(side), 0)

    def test_both_themes(self):
        """Une couleur absente d'un thème est dessinée en noir."""
        self.assertEqual(set(system.TOKENS["Light"]), set(system.TOKENS["Dark"]))
        for name in CARDS:
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", CARDS[name])), set(system.TOKENS["Light"]), name)
        sheets = [ENGINE.run("[Desk style]", {("Theme", "Theme"): {t}}) for t in system.THEMES]
        self.assertNotEqual(*sheets)
        for name, (theme, key) in itertools.product(COLORS, zip(system.THEMES, ("Light", "Dark"), strict=True)):
            self.assertIn(ENGINE.run(f"[{name}]", {("Theme", "Theme"): {theme}}), system.TOKENS[key].values())

    def test_pictures_stay_short(self):
        for name, flt in itertools.product(CARDS, EVERY):
            self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))


class Story(unittest.TestCase):
    def test_figures(self):
        for i, y in enumerate(data.YEARS):
            text = re.sub(r"\s", "", said("Card année", {("Comptes", "Année"): {y}}))
            for k in ("Chiffre affaires", "Part groupe"):
                self.assertIn(str(round(data.ACCOUNTS[k][i] / 1000)), text, (k, y))
            self.assertEqual("1reannée" in text, i == 0)

    def test_filter(self):
        """Le tiroir, le titre, les fiches et le bouton racontent le même choix."""
        of = {b[0]: sum(p[1] == b[0] or p[0] == b[0] for p in data.TABLES["Projets"][1]) for b in data.BUSINESS}
        for name, n in of.items():
            flt = {("Metiers", "Métier"): {name}}
            self.assertIn(str(n), words(draw("Card tiroir", flt)), name)
            self.assertIn(name, said("Card filtre", flt))
        self.assertIn("Tous les métiers", said("Card filtre", {}))
        self.assertNotIn("Tous les métiers", said("Card filtre", JOB[-1]))

    def test_goal_below_result(self):
        """Un objectif déjà atteint ne promet aucune production en plus."""
        for flt in GOAL:
            for gain in re.findall(r"(-[\d\xa0 ,]+) GWh", said("Card levier", flt)):
                self.fail((flt, gain))


def tall(group):
    """Hauteur d'une colonne : la somme de ses blocs, ou le haut de la cuve."""
    tops = [float(e.get("cy")) for e in group.iter(NS + "ellipse")]
    sides = [re.match(r"M0 0l-[\d.]+ -[\d.]+v(-?[\d.]+)", p.get("d")) for p in group.iter(NS + "path") if "fill:" in p.get("style", "")]
    return -min(tops) if tops else -sum(float(m[1]) for m in sides if m)


def standing(root, x, y):
    return [g for g in root.iter(NS + "g") if g.get("transform") in (f"translate({x:.2f} {y:.2f})", f"translate({x:.2f} {y})")]


amount = lambda text: int(re.sub(r"[^\d-]", "", text))


class Scale(unittest.TestCase):
    """Le bloc est l'unité : chaque hauteur et chaque largeur dessinées valent le chiffre publié."""

    def test_site(self):
        columns = accueil.COLUMNS
        for n, (_, mw) in enumerate([t[0::2][:2] for t in data.TECHNOLOGIES], 1):
            self.assertEqual(sum(c[2] for c in columns if c[0] == n), mw)
        for flt in QUARTER:
            root = draw("Card site", flt)
            for _, _, name, size, *_, x, y in accueil.COLONNES[1]:
                found, = standing(root, x, y)
                self.assertAlmostEqual(tall(found), accueil.STEP * size / 100, delta=.1, msg=name)

    def test_stages(self):
        power = sum(r[3] for r in accueil.ETAGES[1] if r[0] < 4)
        self.assertEqual(power, sum(b[3] for b in data.BLOCKS))
        self.assertEqual(sum(r[3] for r in accueil.ETAGES[1] if r[0] == 4) * 100, sum(p[2] for p in data.PROJECTS if p[0] in ("Dessalement", "Transfert d'eau")))

    def test_line(self):
        self.assertEqual(sorted(f[2] for f in projets.FICHES[1]), sorted(p[1] for p in data.PROJECTS))
        for flt in JOB:
            root = draw("Card ligne", flt)
            for row in projets.FICHES[1]:
                found, = standing(root, row[11], projets.BASE + 6)
                self.assertAlmostEqual(tall(found), projets.STEP * row[4] / 100, delta=.1, msg=row[2])

    def test_stops(self):
        """Un étage vaut cinq jours. Une durée non publiée est en pointillé et s'annonce."""
        columns = [c for c, _ in data.TABLES["Arrets"][0]]
        for p in data.PERIODS:
            stops = [dict(zip(columns, r, strict=True)) for r in data.TABLES["Arrets"][1] if p[0] in r]
            root = draw("Card centrale", {("Periodes", "Période"): {p[0]}})
            heights = sorted(round(tall(g) / centrale.DAY) for g in root.iter(NS + "g") if g.get("class") == "rise")
            self.assertEqual(heights, sorted(s["Durée"] or 5 for s in stops), p[0])
            self.assertEqual(words(root).count("non publiée"), sum(not s["Durée"] for s in stops), p[0])
            self.assertEqual("Aucun arrêt publié" in words(root), not stops, p[0])

    def test_cubes(self):
        for flt in GOAL:
            used = [u.get("href") for u in draw("Card levier", flt).iter(NS + "use") if "scale" not in u.get("transform")]
            now = next(p[1] for p in data.PERIODS if p[0] in flt.get(("Periodes", "Période"), {ENGINE.run("[Période choisie]", {})}))
            aim, = flt["Objectifs", "Objectif"]
            self.assertEqual((len(used), used.count("#c1"), used.count("#c2")), (100, round(now), max(0, aim - round(now))), flt)

    def test_money(self):
        """Ce qui entre et ce qui sort font le chiffre d'affaires, et la largeur suit le montant."""
        for i, y in enumerate(data.YEARS):
            root = draw("Card argent", {("Comptes", "Année"): {y}})
            text = words(root)
            names = [f[1] for f in finances.FLOWS] + ["Reste"]
            value = {n: amount(text[text.index(n) + 1]) for n in names}
            sales = data.ACCOUNTS["Chiffre affaires"][i] / 1000
            self.assertAlmostEqual(sum(value[n] for n in names[:3]), sales, delta=2)
            self.assertAlmostEqual(sum(value[n] for n in names[3:]), sales, delta=3)
            tops = [p.get("d") for p in root.iter(NS + "path") if p.get("class") == "l" and "opacity:.12" in p.get("style", "")]
            wide = [float(re.search(r"l-([\d.]+) ", d)[1]) / finances.U * finances.UNIT for d in tops]
            for n, w in zip(names, wide, strict=True):
                self.assertAlmostEqual(w, max(value[n], .04 * finances.UNIT), delta=12, msg=(y, n))

    def test_causes(self):
        for flt in PAIRS[1:]:
            (a,), (b,) = flt["Depart", "Depuis"], flt["Comptes", "Année"]
            text = words(draw("Card causes", flt))
            if a == b:
                self.assertIn("Choisir deux années différentes pour voir les causes.", text)
                continue
            steps = [amount(t) for t in text if re.fullmatch(r"[+-][\d\s]+|0", t)]
            first, last = (data.ACCOUNTS["Exploitation"][data.YEARS.index(y)] / 1000 for y in (a, b))
            self.assertEqual(len(steps), 6)
            self.assertAlmostEqual(first + sum(steps), last, delta=4)


class Choice(unittest.TestCase):
    def test_sales_follow_both_years(self):
        sales = dict(zip(data.YEARS, data.ACCOUNTS["Chiffre affaires"], strict=True))
        for flt in PAIRS[1:]:
            (a,), (b,) = flt["Depart", "Depuis"], flt["Comptes", "Année"]
            text = said("Card cadre comptes", flt)
            if a == b:
                self.assertNotIn("Ventes", text)
            else:
                self.assertIn(f"{100 * (sales[b] / sales[a] - 1):+.1f}".replace(".", ",") + f" % de {a} à {b}", text)

    def test_points_match_the_printed_margins(self):
        for flt in PAIRS[1:]:
            text = said("Card marge", flt).replace(",", ".")
            before, after = map(float, re.findall(r"([\d.]+) %", text)[:2])
            self.assertAlmostEqual(float(re.search(r"([+-]?\d+\.\d) points", text)[1]), after - before, places=6, msg=flt)

    def test_quarter(self):
        """Choisir un quartier le lève, pâlit les trois autres et change la réponse, les étiquettes et les cartes."""
        for n, flt in enumerate(QUARTER):
            light = [(g.get("transform"), g.get("opacity")) for g in draw("Card site", flt).iter(NS + "g") if g.get("transform") in ("translate(0 -14.00)", "translate(0 0.00)") and g.get("opacity")]
            self.assertEqual(len(light), 4)
            self.assertEqual([o for _, o in light].count("1"), 4 if n == 0 else 1)
            self.assertEqual([t for t, _ in light].count("translate(0 -14.00)"), int(n > 0))
            pins = said("Card repères", flt)
            for view, title, *_ in accueil.REPERES[1]:
                if view == n:
                    self.assertIn(title, pins)
        for name in ("Card repères", "Card programme", "Card avancement"):
            self.assertEqual(len({said(name, flt) for flt in QUARTER}), 5, name)

    def test_unpublished_money(self):
        self.assertIn("Montant non publié", said("Card investissements", {("Metiers", "Métier"): {"Hydrogène"}}))

    def test_leader(self):
        for flt in JOB:
            jobs = flt.get(("Metiers", "Métier"), {b[0] for b in data.BUSINESS})
            best = max((p for p in data.PROJECTS if p[0] in jobs), key=lambda p: (p[3], p[2]))
            self.assertIn(best[4], said("Card avance", flt))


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
            self.assertLessEqual(sum(not v.get("isHidden") for v in p.visuals), 14, p.name)

    def test_drawer(self):
        """Les deux signets visent exactement les visuels cachés, et un bouton joue chacun d'eux."""
        page = PAGES[1]
        hidden = {v["name"] for v in page.visuals if v.get("isHidden")}
        self.assertEqual([set(shown) for _, _, shown in page.bookmarks], [hidden, hidden])
        self.assertEqual({frozenset(shown.values()) for _, _, shown in page.bookmarks}, {frozenset({True}), frozenset({False})})
        buttons = json.dumps([v for v in page.visuals if v["visual"]["visualType"] == "actionButton"])
        for name, _, _ in page.bookmarks:
            self.assertIn(name, buttons)

    def test_native(self):
        """Aucun visuel personnalisé, et chaque page garde des boutons natifs."""
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx", "actionButton"})
        self.assertFalse((ROOT / "sample/TaqaCockpit/TaqaCockpit.Report/CustomVisuals").exists())
        for p in PAGES:
            self.assertTrue(any(v["visual"]["visualType"] == "advancedSlicerVisual" for v in p.visuals), p.name)

    def test_written_project(self):
        # Le débord des ombres et les boutons dans leur plateau tombent entre deux points de la grille de 4.
        self.assertEqual([f for f in check_design.inspect(ROOT / "sample/TaqaCockpit", [ROOT / "sample/TaqaMorocco"]) if not f.words.endswith("off the 4 px grid")], [])


if __name__ == "__main__":
    unittest.main()
