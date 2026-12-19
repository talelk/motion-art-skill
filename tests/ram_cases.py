"""Royal Air Maroc, plan 2037 : chaque image dans chaque état, quantités dessinées égales aux chiffres, phrases vraies après chaque choix. Lancé par test_ram.py."""
import itertools
import math
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sample/ram"))
import report  # met les modules partagés sur le chemin

import carte
import data
import montee
import recettes
import rosace

NS = "{http://www.w3.org/2000/svg}"
ENGINE = Engine(FUNCTIONS, {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}, tables(report))
YEARS = [None, 2023, 2026, 2027, 2030, 2037]
LEVERS = list(itertools.product((10, 12, 13, 15), (0, 9, 18, 27)))
year = lambda y: {} if y is None else {("Jalons", "Année"): {y}}
lever = lambda p, r: {("Rythme", "Par année"): {p}, ("Retraits", "737 remplacés"): {r}}
towards = lambda c: {} if c is None else {("Continents", "Continent"): {c}}
since = lambda b: {("Départs", "Départ"): {b}}


def draw(name, filters=None):
    uri = ENGINE.run(f"[{name}]", filters or {})
    assert len(uri) < 32767, (name, len(uri))
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


say = lambda root: " ".join("".join(t.itertext()) for t in root.iter(NS + "text"))
uses = lambda root, ref: [u for u in root.iter(NS + "use") if u.get("href") == ref]


def fleet(p, r, i):
    return 88 + p * i - math.floor(r * i / 10 + .5)


class Ram(unittest.TestCase):
    def test_every_picture_in_every_state(self):
        every = [(n, {}) for n in report.screens.CARDS]
        every += [(n, year(y)) for y in YEARS for n in ("Card rosace", "Card plan titre")]
        every += [(n, lever(*k)) for k in LEVERS for n in ("Card montée", "Card montée titre")]
        every += [(n, towards(c)) for c, _ in data.LINES for n in ("Card réseau routes", "Card réseau titre")]
        every += [(n, since(b[0])) for b in data.BASES for n in ("Card cabine", "Card recettes titre")]
        for name, filters in every:
            with self.subTest(name=name, filters=filters):
                text = ET.tostring(draw(name, filters), encoding="unicode")
                self.assertNotRegex(text, r"NaN|None|\binf\b|\{\{")

    def test_the_rosette_holds_200_aircraft_and_lights_the_chosen_year(self):
        for y, n in ((None, 200), *((j[0], j[1]) for j in data.JALONS)):
            root = draw("Card rosace", year(y))
            self.assertEqual(len(uses(root, "#p")), 200)
            lit = sum(len(uses(g, "#p")) for g in root.iter(NS + "g") if g.get("opacity") == "1.00" and uses(g, "#p") and g.get("style", "").startswith("fill"))
            self.assertEqual(lit, n, y)
        self.assertEqual(sum(g[2] for g in rosace.GROUPS if g[4] in ("old", "red")), data.NOW)

    def test_the_month_band(self):
        self.assertEqual(len(uses(draw("Card rosace fond"), "#t")), data.MONTHS)
        self.assertIn("13 %", say(draw("Card plan titre")))
        self.assertEqual(round(100 * data.ELAPSED / data.MONTHS), 25)
        self.assertEqual(round(100 * (data.NOW - 50) / 150), 13)

    def test_the_title_follows_the_year(self):
        for y, parts in ((None, ("70 avions volent", "130 à trouver")), (2027, ("88 avions visés", "18 de plus", "étape 2026")), (2030, ("130 avions visés", "60 de plus")), (2037, ("200 avions visés", "étape 2030"))):
            text = say(draw("Card plan titre", year(y)))
            for p in parts:
                self.assertIn(p, text)

    def test_one_small_aircraft_for_each_delivery_and_each_replacement(self):
        for p, r in LEVERS:
            groups = [len(uses(g, "#d")) for g in draw("Card montée", lever(p, r)).iter(NS + "g") if g.get("style", "").startswith("fill") and uses(g, "#d")]
            self.assertEqual(sum(groups), 10 * p, (p, r))
            self.assertEqual(sum(groups) - (groups[0]), r, (p, r))

    def test_the_climb_and_its_sentence(self):
        for p, r in LEVERS:
            end, cup = fleet(p, r, 10), fleet(p, r, 3)
            text = say(draw("Card montée titre", lever(p, r)))
            first = next((2027 + i for i in range(1, 11) if fleet(p, r, i) >= 200), None)
            self.assertIn(f"en {first}," if first else f"Il manque {200 - end}", text)
            self.assertIn(f"et {cup} dès 2030" if cup >= 130 else f"{130 - cup} de moins", text)
            plane = next(g for g in draw("Card montée", lever(p, r)).iter(NS + "g") if "rotate" in g.get("transform", ""))
            self.assertAlmostEqual(float(re.search(r"translate\(\S+ ([\d.]+)\)", plane.get("transform"))[1]), montee.Y0 - montee.PX * end, 1)
            self.assertEqual(ENGINE.run("[Avions calculés]", lever(p, r) | {("Annees", "Rang"): {10}}), end)

    def test_lines_and_cities(self):
        self.assertEqual(len(uses(draw("Card réseau titre"), "#g")), 106)
        for c, n in data.LINES:
            text, mine = say(draw("Card réseau titre", towards(c))), [v for v in data.CITIES if v[1] == c]
            self.assertIn(f"{n} lignes", text)
            self.assertIn(f"{sum(v[2] == data.SERVED for v in mine)} ville", text)
            self.assertIn(f"sur {len(mine)} nommées", text)
        self.assertEqual(next(round(data.distance(*v[3:])) for v in data.CITIES if v[0] == "Los Angeles") // 100, 96)
        self.assertEqual(carte.json.loads((carte.HERE / "map.json").read_text())["home"].count("M"), 1, "le Maroc est une seule forme, sans ligne intérieure")

    def test_the_cabin_has_94_tiles_and_the_causes_add_up(self):
        for b in data.BASES:
            self.assertAlmostEqual(b[3] + sum(data.effects(b)), 94, 6)
            groups = [len(uses(g, "#m")) for g in draw("Card cabine", since(b[0])).iter(NS + "g") if uses(g, "#m")]
            self.assertEqual(sum(groups), 94)
            for drawn, value in zip(groups, (b[3], *data.effects(b)), strict=True):
                self.assertLessEqual(abs(drawn - value), 1)
            self.assertIn(f"{round(100 * data.effects(b)[0] / (94 - b[3]))} % de la hausse", say(draw("Card recettes titre", since(b[0]))))
            first = next(g for g in draw("Card cabine", since(b[0])).iter(NS + "g") if uses(g, "#m"))
            forecast = "prévu" in b[0]
            self.assertIn("fill:var(--red-soft)" if forecast else "fill:var(--red);", first.get("style"))
            self.assertIn("plus de 25" if forecast else f"En {b[0]} : {b[3]:.1f}".replace(".", ","), say(draw("Card cabine", since(b[0]))))
        self.assertEqual(recettes.TABLES["Causes"][1][0][4:], ("50", "200"))

    def test_published_figures_agree(self):
        self.assertAlmostEqual(31.6 / data.SEATS_2037, .82, 2)
        self.assertEqual(sum(n for _, n in data.LINES), 106)
        for name, parts, total, _ in data.TOTALS:
            self.assertEqual(sum(parts), total, name)
