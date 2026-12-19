"""Atlas Keyrus, version 2 : chaque image dans chaque état, les quantités dessinées, les phrases et la mise en page. Lancé par test_keyrus2.py."""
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
sys.path[:0] = [str(ROOT / "sample/keyrus2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # ajoute sample/keyrus au chemin

import atlas
import ciel
import data
import lunette
import planches
import planisphere
import pose
import system

NS = "{http://www.w3.org/2000/svg}"
CARDS = planches.CARDS
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
choices = lambda t, c, values: [{}, *({(t, c): {v}} for v in values)]
both = lambda a, b: [{**x, **y} for x, y in itertools.product(a, b)]
SKY = both(choices("Questions", "Question", ciel.QUESTIONS), choices("Activite", "Activité", ciel.ACTS))
FLOWS = choices("Flux", "Flux", [f[0] for f in data.FLOWS])
DEALS = choices("Operation", "Opération", [r[-2] for r in pose.OPERATIONS[1]])
ZONES = choices("Zone", "Zone", data.ZONES)
LIGHT = choices("Rayons", "Lecture", lunette.READINGS)
STATES = {ciel: SKY, pose: both(FLOWS, DEALS), planisphere: ZONES, lunette: LIGHT}
EVERY = [(name, flt) for m, states in STATES.items() for name in m.CARDS for flt in states]
PAGES = planches.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


def draw(name, flt=None):
    uri = PANELS.run(f"[{name}]", flt or {})
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt=None: " ".join(words(draw(name, flt)))
fr = lambda v, sign=False: atlas.fr(v, sign)


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name, flt in [("Card fond", {}), *EVERY]:
            with self.subTest(name=name, flt=flt):
                root = draw(name, flt)
                self.assertNotRegex(ET.tostring(root, encoding="unicode"), r"NaN|nan\b|None|\binf\b")

    def test_both_themes(self):
        self.assertEqual(set(system.TOKENS["Light"]), set(system.TOKENS["Dark"]))
        for name, dax in CARDS.items():
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", dax)), set(system.TOKENS["Light"]), name)
        for table in (ciel.DESSINS, pose.POSES, pose.AMAS, planisphere.AMAS, planisphere.ETIQUETTES, lunette.RAYONS):
            for text in (c for r in table[1] for c in r if isinstance(c, str)):
                self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", text)), set(system.TOKENS["Light"]))
        self.assertNotEqual(*(ENGINE.run("[Desk style]", {("Theme", "Theme"): {t}}) for t in system.THEMES))

    def test_pictures_stay_short(self):
        for name, flt in [("Card fond", {}), *EVERY]:
            self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 28000, (name, flt))

    def test_contrast(self):
        for theme in ("Light", "Dark"):
            t = system.TOKENS[theme]
            for ink, back in itertools.product(("ink", "muted", "gc", "mm", "epm", "gold", "lost"), ("canvas", "rim")):
                self.assertGreaterEqual(check_design.contrast(t[ink], t[back]), 4.5, (theme, ink, back))


class Sky(unittest.TestCase):
    """Une étoile vaut un million d'euros, dans chaque question."""

    def test_counts(self):
        self.assertEqual(ciel.STARS, round(ciel.TOTAL))
        self.assertEqual([len(ciel.SHAPE[a]) for a in ciel.ACTS], [ciel.COUNT[a] for a in ciel.ACTS])
        for a in ciel.ACTS:
            self.assertLess(abs(ciel.COUNT[a] - ciel.VALUES[a]), 1)
        self.assertEqual(sum(ciel.NEW.values()), round(data.FLOWS[1][2]))
        self.assertEqual(len(ciel.OUT), round(-data.SCOPE))
        self.assertEqual(ciel.STARS - sum(ciel.NEW.values()), round(data.BASE))
        self.assertEqual(sum(ciel.CORE.values()), round(ciel.ROC))

    def test_same_stars_everywhere(self):
        for flt in SKY:
            uses = [u for u in draw("Card étoiles", flt).iter(NS + "use")]
            self.assertEqual([sum(u.get("class") == f"c{k}" for u in uses) for k in (1, 2, 3)], [ciel.COUNT[a] for a in ciel.ACTS], flt)
            act = flt.get(("Activite", "Activité"))
            if act:
                self.assertEqual(sum(u.get("opacity") is None for u in uses), ciel.COUNT[next(iter(act))])

    def test_travel_starts_where_the_last_question_ended(self):
        places = lambda q, k: [re.search(rf"--{k}:([^;]+)", g.get("style"))[1] for g in draw("Card étoiles", {("Questions", "Question"): {q}}).iter(NS + "g") if g.get("class") == "go" and g.find(NS + "use") is not None]
        for before, after in itertools.pairwise(ciel.QUESTIONS):
            self.assertEqual(places(before, "b"), places(after, "a"))

    def test_sentences_follow(self):
        seen = {said("Card lecture ciel", flt) for flt in SKY if len(flt) == 2 or ("Questions", "Question") in flt}
        self.assertEqual(len(seen), 12)
        epm = said("Card lecture ciel", {("Questions", "Question"): {ciel.QUESTIONS[2]}, ("Activite", "Activité"): {ciel.EPM}})
        self.assertIn("n. p.", epm)
        self.assertIn("n'est pas publié", epm)

    def test_printed_shares(self):
        text = said("Card lecture ciel")
        for a in ciel.ACTS:
            self.assertIn(f"{100 * ciel.VALUES[a] / ciel.TOTAL:.0f}{atlas.NB}%", text)


class Exposure(unittest.TestCase):
    def test_trails(self):
        drawn = {f: t.count("pathLength") for f, _, t in pose.POSES[1]}
        self.assertEqual(drawn, {pose.BASE: round(data.BASE), pose.OUT: round(-data.SCOPE), pose.IN: round(data.FLOWS[1][2])})

    def test_swarms(self):
        for (*_, drawing, _, _, _), d in zip(pose.AMAS[1], data.DEALS, strict=True):
            self.assertEqual(drawing.count("class='pop'"), round(d[7] or 0), d[0])
            self.assertEqual("non publié" in drawing, d[7] is None)

    def test_deal_opens(self):
        for d, flt in zip(data.DEALS, DEALS[1:], strict=True):
            text = said("Card lecture pose", flt)
            self.assertIn(d[0], text)
            self.assertIn(d[2], text)
            self.assertIn(fr(d[7]) if d[7] else "n. p.", text)
        self.assertEqual(len({said("Card lecture pose", f) for f in [*FLOWS, *DEALS[1:]]}), 12)


class World(unittest.TestCase):
    def test_stars(self):
        """Une étoile par point de variation, pleine ou vide selon le signe. Aucun montant par zone."""
        for name, _, _, drawing in planisphere.AMAS[1]:
            v = data.ZONES[name][0]
            self.assertEqual(drawing.count("<circle"), max(1, round(abs(v))), name)
            self.assertEqual("--gold" in drawing, v > 0, name)
        for flt in ZONES:
            self.assertNotIn("M€", said("Card zones", flt) + said("Card lecture monde", flt))
        self.assertIn("non publié", said("Card lecture monde"))

    def test_chosen_zone_reaches_the_rule(self):
        for z in data.ZONES:
            x, y = planisphere.rotate(planisphere.SPOT[z], planisphere.turn_of(z))
            self.assertAlmostEqual(y, 0, places=6)
            self.assertGreaterEqual(x, 0)
            text = said("Card zones", {("Zone", "Zone"): {z}})
            for other in data.ZONES:
                self.assertEqual(f"{other}" in text, other != z, (z, other))

    def test_sentences(self):
        for z, (v, based, *_) in data.ZONES.items():
            text = said("Card lecture monde", {("Zone", "Zone"): {z}})
            self.assertIn(("+" if v > 0 else atlas.MINUS) + fr(abs(v)), text)
            self.assertIn(based, text)
            self.assertIn("monte" if v > 0 else "recule", text)


class Telescope(unittest.TestCase):
    def test_steps(self):
        for name, (half, gain) in lunette.READINGS.items():
            now, plus, other, below, net = lunette.walls(name)
            self.assertEqual(now + plus + other + below, net)
            self.assertEqual(net, round(10 * (data.NET[half] - (data.GAIN if half == "2025 S1" and not gain else 0))), name)

    def test_rays(self):
        """Chaque rayon dessiné vaut cent mille euros, à l'entrée, entre les diaphragmes et à l'œil."""
        for name in lunette.READINGS:
            now, gain, other, below, net = lunette.walls(name)
            d = " ".join(re.findall(r" d='([^']+)'", lunette.light(name)))
            count = lambda start, d=d: len(re.findall(rf"M{start} ", d))
            self.assertEqual(len(re.findall(rf"M{lunette.LENS + 8} \S+H", d)), now)
            self.assertEqual(d.count(" -206V"), gain)
            self.assertEqual(count(lunette.STOP1 - 4), max(0, now + gain + other))
            self.assertEqual(count(lunette.STOP1 + 6), max(0, -(now + gain + other)))
            self.assertEqual(count(1046), abs(net))
            text = said("Card lumière", {("Rayons", "Lecture"): {name}})
            for v in (now, other, below, net):
                self.assertIn(fr(v / 10), text)
            self.assertIn(f"{abs(net)} rayons", text)

    def test_sentences(self):
        self.assertEqual(len({said("Card titre lunette", f) + said("Card conclusion lunette", f) for f in LIGHT[1:]}), 3)
        for f in LIGHT[1:]:
            year = next(iter(next(iter(f.values()))))[3:7]
            self.assertIn(f"1er semestre {year}", said("Card titre lunette", f))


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

    def test_text_columns_survive_the_engine(self):
        """Power BI confond deux textes qui ne diffèrent que par la casse : aucun dessin ne doit avoir un tel voisin."""
        for name, (columns, rows) in report.TABLES.items():
            for k, (c, kind) in enumerate(columns):
                if kind == "string":
                    values = {r[k] for r in rows}
                    self.assertEqual(len({v.casefold() for v in values}), len(values), (name, c))
                    self.assertLess(max(map(len, values)), 32767, (name, c))

    def test_layout(self):
        for p in PAGES:
            for v in p.visuals:
                x, y, w, h = (v["position"][k] for k in ("x", "y", "width", "height"))
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, v["name"]))
            self.assertLessEqual(len(p.visuals), 14, p.name)

    def test_native(self):
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx"})
        self.assertFalse((ROOT / "sample/KeyrusDeskV2/KeyrusDeskV2.Report/CustomVisuals").exists())
        for p in PAGES:
            self.assertEqual(sum(v["visual"]["visualType"] == "tableEx" for v in p.visuals), 1, p.name)

    def test_written_project(self):
        found = [f for f in check_design.inspect(ROOT / "sample/KeyrusDeskV2", [ROOT / "sample/KeyrusDesk"]) if f.level != "HINT"]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
