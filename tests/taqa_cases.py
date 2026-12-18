"""Rapport TAQA Morocco : chaque image dans chaque état, les phrases, les totaux publiés et la mise en page. Lancé par test_taqa.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # ajoute sample/ au chemin

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sample/taqa"))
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
STEP = [{("Etapes", "Étape"): {s}} for s in data.STEPS]
JOB = [{}] + [{("Metiers", "Métier"): {m[0]}} for m in data.BUSINESS]
PERIOD = [{("Periodes", "Période"): {p[0]}} for p in data.PERIODS]
CHAPTER = [{}] + [{("Recit", "Chapitre"): {c}, ("Recit", "Numero"): {i}} for i, c in enumerate(data.CHAPTERS)] + [{("Recit", "Chapitre"): {data.CHAPTERS[0]}, ("Points", "Stade"): {s}} for s in data.STAGES]
PAIRS = [{("Depart", "Depuis"): {a}, ("Comptes", "Année"): {b}} for a in data.YEARS[:-1] for b in data.YEARS]
GOAL = [{**p, ("Objectifs", "Objectif"): {g}} for p in PERIOD for g in data.GOALS]
STATES = {"Card recit": CHAPTER, "Card lecons": CHAPTER, "Card objectif": GOAL, "Card plateau": STEP, "Card projets": JOB, "Card centrale": PERIOD, "Card resultats": [{}] + PAIRS, "Card chiffres": [{}] + YEAR, "Card etape": [{("Projets", "Projet"): {p[1]}} for p in data.PROJECTS]}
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
        for i, y in enumerate(data.YEARS):
            v = {k: x[i] for k, x in data.ACCOUNTS.items()}
            self.assertAlmostEqual(v["Chiffre affaires"], v["Puissance"] + v["Énergie"] + v["Autres revenus"], delta=2, msg=y)
            self.assertAlmostEqual(v["Exploitation"], v["Chiffre affaires"] + v["Autres produits"] + v["Reprises"] - v["Achats"] - v["Taxes"] - v["Personnel"] - v["Dotations"], delta=3, msg=y)
            self.assertAlmostEqual(v["Consolidé"], v["Exploitation"] + v["Financier"] + v["Non courant"] - v["Impots"], delta=3, msg=y)
            self.assertAlmostEqual(v["Consolidé"], v["Part groupe"] + v["Minoritaires"], delta=2, msg=y)

    def test_programme(self):
        """Parts et multiple de la page 12 de la présentation du 17 septembre 2026."""
        size = {t: mw for t, _, mw in data.TECHNOLOGIES}
        self.assertEqual([round(100 * v / sum(size.values())) for v in size.values()], [23, 21, 56])
        self.assertEqual(sum(mw for _, mw in data.GREEN), size["Renouvelable"])
        self.assertEqual(sum(p[2] for p in data.PROJECTS if p[0] == "Dessalement"), 900)
        self.assertEqual(sum(p[2] for p in data.PROJECTS if p[0] == "Gaz"), size["Gaz"])
        self.assertAlmostEqual(sum(b[1] or 0 for b in data.BUSINESS), 143, delta=.2)

    def test_availability_is_the_weighted_mean(self):
        for name, every, first, last, *_ in data.PERIODS:
            self.assertAlmostEqual((1356 * first + 700 * last) / 2056, every, delta=.12, msg=name)


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                with self.subTest(name=name, flt=flt):
                    root = draw(name, flt)
                    text = ET.tostring(root, encoding="unicode")
                    self.assertNotRegex(re.sub(r"base64,[^\"']+", "", text), r"NaN|nan\b|None|\binf\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", text)), set(TOKENS))
                    for e in root.iter():  # une animation CSS de transform remplacerait l'attribut
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "turn", "puff"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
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
        for name, flt in itertools.product(COLORS, [{}, *YEAR, *STEP, *JOB, *PERIOD, *({("Arrets", "Nature"): {n}} for n in ("Inspection", "Révision mineure"))]):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("blue", "surface"), ("warm-strong", "surface"), ("volt-strong", "surface"), ("on-blue", "blue"), ("on-blue", "deep"), ("white", "tray"), ("white", "blue"), ("ink", "volt"), ("volt", "blue"), ("on-blue", "tray"), ("white", "land"), ("on-blue", "land"), ("white", "lagoon"), ("warm", "deep")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))


class Story(unittest.TestCase):
    def test_causes_give_the_published_change(self):
        """Pour chaque paire d'années, les six effets se recalculent depuis les comptes et redonnent l'écart du résultat d'exploitation."""
        x = {k: dict(zip(data.YEARS, v)) for k, v in data.ACCOUNTS.items()}
        mine = [lambda y: x["Énergie"][y] - x["Achats"][y], lambda y: x["Puissance"][y], lambda y: x["Autres revenus"][y] + x["Autres produits"][y] + x["Reprises"][y], lambda y: -x["Dotations"][y], lambda y: -x["Personnel"][y], lambda y: -x["Taxes"][y]]
        unit = 1000 if max(x["Exploitation"].values()) > 1e5 else 1
        for flt in PAIRS:
            (a,), (b,) = flt[("Depart", "Depuis")], flt[("Comptes", "Année")]
            got = [ENGINE.run("[Effet]", {**flt, ("Causes", "Numéro cause"): {k}}) for k in range(1, 7)]
            for g, f in zip(got, mine):
                self.assertAlmostEqual(g, (f(b) - f(a)) / unit, delta=.01, msg=(a, b))
            self.assertAlmostEqual(sum(got), (x["Exploitation"][b] - x["Exploitation"][a]) / unit, delta=.02, msg=(a, b))
            self.assertEqual(sorted(ENGINE.run("[Rang de la cause]", {**flt, ("Causes", "Numéro cause"): {k}}) for k in range(1, 7)), [1, 2, 3, 4, 5, 6])

    def test_cascade_lands(self):
        """Le dernier pas de la cascade arrive à la hauteur du pilier d'arrivée."""
        for flt in PAIRS:
            if flt[("Depart", "Depuis")] == flt[("Comptes", "Année")]:
                continue
            bars = [e for e in draw("Card resultats", flt).iter(NS + "rect") if e.get("width") == "78"]
            caps, steps = [float(e.get("y")) for e in bars if e.get("height") == "5"], [e for e in bars if e.get("rx") == "3"]
            self.assertEqual((len(caps), len(steps)), (2, 6))
            last = max(steps, key=lambda e: float(e.get("x")))
            self.assertTrue(min(abs(float(last.get("y")) - caps[1]), abs(float(last.get("y")) + float(last.get("height")) - caps[1])) < 2.2, flt)

    def test_points(self):
        """86 points de 100 MW redonnent les capacités publiées, arrondies, et chaque chapitre les montre tous, sans chevauchement."""
        rows = data.points()
        self.assertEqual(len(rows), 86)
        for tech, _, mw in data.TECHNOLOGIES:
            self.assertAlmostEqual(100 * sum(r[1] == tech for r in rows), mw, delta=50, msg=tech)
        for k in range(5, 10):
            spots = [tuple(float(v) for v in r[k].replace("px", "").split(",")) for r in rows]
            self.assertEqual(len(set(spots)), 86)
            self.assertGreater(min((a - c) ** 2 + (b - d) ** 2 for (a, b), (c, d) in itertools.combinations(spots, 2)) ** .5, 8 if k == 8 else 18)
            for x, y in spots:
                self.assertTrue(470 < x < 1420 and 60 < y < 540, (k, x, y))
        for flt in CHAPTER:
            self.assertEqual(sum(e.tag == NS + "use" for e in draw("Card recit", flt).iter()), 86)

    def test_goal(self):
        """Un point de disponibilité : production divisée par disponibilité, et un centième des jours."""
        for name, every, _, _, days, gwh, *_ in data.PERIODS:
            flt = {("Periodes", "Période"): {name}, ("Objectifs", "Objectif"): {96}}
            self.assertAlmostEqual(ENGINE.run("[GWh gagnés]", flt), gwh / every * (96 - every), delta=.01)
            self.assertAlmostEqual(ENGINE.run("[Jours gagnés]", flt), days * (96 - every) / 100, delta=.001)

    def test_one_outline(self):
        """Le Maroc est un seul contour, sans ligne intérieure, et il contient Tanger comme Laâyoune et Dakhla."""
        import re as r
        d = data.MAP["land"]
        self.assertEqual((d.count("M"), d.count("z")), (1, 1))
        n = [int(x) for x in r.findall(r"-?\d+", d)]
        ring = [(n[0], n[1])]
        for dx, dy in zip(n[2::2], n[3::2]):
            ring.append((ring[-1][0] + dx, ring[-1][1] + dy))
        for name, place in (("Rabat", (33.9, -6.7)), ("Laâyoune", (27.1, -13.0)), ("Dakhla", (23.6, -15.6)), ("Smara", (26.74, -11.67))):
            x, y = data.at(*place)
            inside = sum((b > y) != (f > y) and x < (e - a) * (y - b) / (f - b) + a for (a, b), (e, f) in zip(ring, ring[1:] + ring[:1]))
            self.assertEqual(inside % 2, 1, name)
        ground = draw("Card carte", {})
        self.assertEqual(sum(e.get("d") == d for e in ground.iter(NS + "path")), 2)  # le halo et la terre, même tracé

    def test_headlines(self):
        shown = lambda name, flt: words(draw(name, flt))
        self.assertIn("tout au charbon.", shown("Card plateau", STEP[0]))
        self.assertIn("4,3 fois la capacité actuelle.", shown("Card plateau", STEP[2]))
        self.assertIn("13 projets, du Nord au Sud,", shown("Card projets", {}))
        self.assertIn("900 Mm³ par an.", shown("Card projets", JOB[1]))
        self.assertIn("soit 29 jours d'arrêt.", shown("Card centrale", PERIOD[3]))
        self.assertIn("perd 470 MDH.", shown("Card resultats", {}))
        self.assertIn("Première cause : l'énergie, -322 MDH.", shown("Card resultats", {}))
        self.assertIn("un seul est en chantier.", shown("Card recit", CHAPTER[-6]))

    def test_rotors_follow_the_programme(self):
        for flt, unit in zip(PERIOD, (None, (1, 5), (2,), (6,), (3,))):
            self.assertEqual(sum(w.startswith("Révision 25 j") for w in words(draw("Card centrale", flt))), len(unit or ()))
        self.assertIn("Programme des arrêts absent des documents utilisés.", words(draw("Card centrale", PERIOD[0])))

    def test_names_need_no_quotes(self):
        """En DAX, un nom de table accentué devrait être entre apostrophes."""
        for t in report.TABLES:
            self.assertRegex(t, r"^[A-Za-z]+$")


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
        """Un locataire d'entreprise bloque souvent les visuels non certifiés."""
        self.assertLessEqual({v["visual"]["visualType"] for p in PAGES for v in p.visuals}, {"image", "pageNavigator", "advancedSlicerVisual", "tableEx", "columnChart"})


if __name__ == "__main__":
    unittest.main()
