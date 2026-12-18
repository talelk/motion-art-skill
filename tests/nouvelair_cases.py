"""Nouvelair concept report: every panel in every state, its sentences, its native visuals and its geometry. Started by test_nouvelair.py."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sample/nouvelair"))
import report
import system

from pages import CARDS, COLORS, LIVERY, LOGO, NAMES as TITLES, pages

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
BASES, DELAYS, POSITIONS = ("Tunis", "Monastir", "Djerba"), range(0, 91, 15), ("Window", "Middle", "Aisle")
BASE = [{}] + [{("Route", "Base"): {b}} for b in BASES]
DELAY = [{("Delay", "Minutes"): {d}} for d in DELAYS]
SEAT = [{}] + [{("Seats", "Position"): {p}} for p in POSITIONS]
STATES = {"Card routes": BASE, "Card network titles": BASE, "Card day": DELAY, "Card rotation costs": DELAY, "Card cabin": SEAT, "Card seats": SEAT,
          "Card days cell": [{("Route", "Route"): {r[0]}} for r in report.TABLES["Route"][1]]}
PAGES = pages(report.base, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {"cabin": "cabin"})
TOKENS = system.TOKENS["Light"]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]


def luminance(c):
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))))


class Panels(unittest.TestCase):
    def test_every_state(self):
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                with self.subTest(name=name, flt=flt):
                    root = draw(name, flt)
                    text = ET.tostring(root, encoding="unicode")
                    self.assertNotRegex(text, r"NaN|nan|None|\binf\b")
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", text)), {*TOKENS, "from"})
                    for e in root.iter():  # a CSS transform animation would replace the attribute
                        self.assertFalse({"rise", "wide", "pop", "up", "ping", "slide", "drift", "back"} & set((e.get("class") or "").split()) and e.get("transform"), e.attrib)
                        for side in ("width", "height"):
                            self.assertGreaterEqual(float(e.get(side, 0)), 0)

    def test_pictures_stay_short(self):
        """Below 32,767 characters, a common ceiling for one text value."""
        for name in CARDS:
            for flt in STATES.get(name, [{}]):
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 32767, (name, flt))

    def test_colors_are_tokens(self):
        for name, flt in itertools.product(COLORS, [{}, *DELAY, *SEAT, *BASE]):
            self.assertIn(ENGINE.run(f"[{name}]", flt), TOKENS.values())

    def test_text_is_readable(self):
        for a, b in [("ink", "surface"), ("muted", "surface"), ("blue", "surface"), ("red-strong", "surface"), ("amber-strong", "surface"), ("on-blue", "blue"), ("on-blue", "deep"), ("white", "tray"), ("ink", "yellow"), ("ink", "ice"), ("ink", "coral"), ("yellow", "deep")]:
            hi, lo = sorted((luminance(TOKENS[a]), luminance(TOKENS[b])), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))


class Story(unittest.TestCase):
    def test_worst_route(self):
        """The headline must name the least punctual route, computed here from the rows."""
        routes = {r[0]: r for r in report.TABLES["Route"][1]}
        head = [c[0] if isinstance(c, tuple) else c for c in report.TABLES["Route"][0]]
        self.assertLessEqual({"City", "Base"}, set(head))
        for flt in BASE:
            base = next(iter(flt.values()))if flt else set(BASES)
            rate = {k: ENGINE.run("[On-time rate]", {("Route", "Route"): {k}}) for k, r in routes.items() if r[head.index("Base")] in base}
            worst = min(rate, key=lambda k: (round(rate[k], 9), routes[k][head.index("Order")]))
            self.assertTrue(any(w.startswith(routes[worst][head.index("City")] + " is the route") for w in words(draw("Card routes", flt))), (flt, worst))

    def test_delay_spreads(self):
        legs, head = report.TABLES["Legs"][1], [c[0] if isinstance(c, tuple) else c for c in report.TABLES["Legs"][0]]
        for flt, d in zip(DELAY, DELAYS):
            late = sum(d - r[head.index("Recovered")] > 15 for r in legs)
            self.assertEqual(ENGINE.run("[Late flights]", flt), late)
            root = draw("Card day", flt)
            fills = [e.get("style") for e in root.iter(NS + "rect") if "var(--coral)" in e.get("style", "") or "var(--yellow)" in e.get("style", "")]
            self.assertEqual(len(fills), late)  # one coloured bar for each late flight
            if late:
                self.assertIn(f"and {late} of {len(legs)} flights run late.", words(root))

    def test_planes_follow_the_base(self):
        for flt in BASE[1:]:
            shown = sum(1 for r in report.TABLES["Route"][1] if next(iter(flt.values())) & set(map(str, r)))
            self.assertGreaterEqual(len(list(draw("Card routes", flt).iter(NS + "animateMotion"))), shown)

    def test_strip_has_thirty_days(self):
        for flt in STATES["Card days cell"]:
            self.assertEqual(len(list(draw("Card days cell", flt).iter(NS + "rect"))), 30)

    def test_concept_is_labelled(self):
        for name in ("Card overview", "Card routes", "Card day", "Card cabin"):
            self.assertIn("Concept with sample data, November 2026", words(draw(name, {})))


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
        used = set(re.findall(r'"Property": "([^"]+)"', json.dumps([x["visual"] for p in PAGES for x in p.visuals])))
        columns = {c[0] if isinstance(c, tuple) else c for t in report.TABLES.values() for c in t[0]}
        self.assertLessEqual(used, {*MEASURES, *columns})

    def test_layout(self):
        self.assertEqual([p.name for p in PAGES], TITLES)
        for p in PAGES:
            boxes = [(v["visual"]["visualType"], *(v["position"][k] for k in ("x", "y", "width", "height"))) for v in p.visuals]
            for _, x, y, w, h in boxes:
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, x, y, w, h))
            for (_, x, y, w, h), (_, a, b, c, d) in itertools.combinations([b for b in boxes if b[0] in {*NAMES, "advancedSlicerVisual"}], 2):
                self.assertTrue(x + w <= a or a + c <= x or y + h <= b or b + d <= y, (p.name, (x, y), (a, b)))

    def test_livery_uses_the_logo(self):
        self.assertEqual({p["d"] for k in ("tail", "side") for p in LIVERY[k]["paths"]}, {p["d"] for p in LOGO["paths"]})


if __name__ == "__main__":
    unittest.main()
