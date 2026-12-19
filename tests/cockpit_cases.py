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
import check_assets
import check_design
import report  # ajoute sample/taqa au chemin

import data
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
EVERY = [*YEAR, *JOB[1:], *GOAL, *PAIRS[1:]]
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
            text = re.sub(r"\s", "", said("Card chiffres", {("Comptes", "Année"): {y}}))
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

    def test_no_custom_visual(self):
        self.assertLessEqual({v["visual"]["visualType"] for p in PAGES for v in p.visuals}, {"image", "pageNavigator", "advancedSlicerVisual", "tableEx", "columnChart", "actionButton"})

    def test_written_project(self):
        self.assertEqual(check_design.inspect(ROOT / "sample/TaqaCockpit", [ROOT / "sample/TaqaMorocco"]), [])
        self.assertEqual(check_assets.check(ROOT / "sample/cockpit/photos")[2], [])


if __name__ == "__main__":
    unittest.main()
