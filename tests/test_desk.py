"""Connections desk: every panel must be valid, stay inside its frame and agree with the model in every state."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

import build
import desk
import desk_pages

NS = "{http://www.w3.org/2000/svg}"
ENGINE = Engine(FUNCTIONS, {k: v[0] for ms in build.MEASURES.values() for k, v in ms.items()} | {"UI Theme": '"x"'}, tables())
WAITS = [{("Departures", "Departure"): {d[0]}, ("Hold", "Minutes"): {h[0]}} for d, h in itertools.product(build.DEPARTURES, build.HOLDS)]
ROUTE = [{}] + [{("Route", "City"): {p[0]}} for p in build.PLACES.values()]
SEATS = [{k: {v} for k, v in ((("Seats", "Cabin"), c), (("Seats", "Position"), p)) if v} for c in (None, "Business", "Economy") for p in (None, "Window", "Middle", "Aisle")]
CABIN = {"Card seat plan", "Card seats sold", "Card position", "Card revenue gap", "Card hardest seats", "Card weakest position"}


def states(name):
    return WAITS if name in desk.CARDS else SEATS if name in CABIN else ROUTE


def draw(name, flt):
    uri = ENGINE.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


def words(root):
    return ["".join(t.itertext()) for t in root.iter(NS + "text")]


class Panels(unittest.TestCase):
    def test_every_state_is_valid_and_inside_the_frame(self):
        for name in build.MEASURES["Desk"]:
            for flt in states(name):
                root = draw(name, flt)
                w, h = float(root.get("width")), float(root.get("height"))
                for e in root.iter():
                    for k in ("x", "y", "width", "height", "cx", "cy", "r", "x1", "x2", "y1", "y2"):
                        if e.get(k) is not None:
                            self.assertGreaterEqual(float(e.get(k)), 0 if k in ("width", "height", "r") else -60, (name, flt, e.tag, k))
                for e in root.iter(NS + "text"):
                    self.assertTrue(0 <= float(e.get("x")) <= w and 0 < float(e.get("y")) <= h, (name, flt, words(root)))

    def test_numbers_match_the_model(self):
        for flt in WAITS:
            n = lambda m: f"{ENGINE.run(f'[{m}]', flt) or 0:,.0f}"
            made = (ENGINE.run("[Connecting passengers]", flt) or 0) - (ENGINE.run("[Missed at hold]", flt) or 0)
            self.assertTrue(words(draw("Card boarding", flt))[1].startswith(f"{made}of {n('Connecting passengers')} "))
            self.assertIn(n("Disruption cost") + "MAD", words(draw("Card decision", flt)))
            people = [u.get("fill") for u in draw("Card boarding", flt).iter(NS + "use")]
            self.assertEqual((people.count(desk.AMBER), len(people)), (made, ENGINE.run("[Connecting passengers]", flt)))

    def test_story_headlines(self):
        self.assertIn("Fix Paris first", words(draw("Card worst route", {})))
        self.assertIn("Middle seats hold the cabin back", words(draw("Card weakest position", {})))
        plan = draw("Card seat plan", {})
        self.assertEqual(len(list(plan.iter(NS + "use"))), 302)
        self.assertEqual(len([r for r in draw("Card days", {}).iter(NS + "rect") if r.get("width") == "37"]), 180)

    def test_pages_do_not_overlap(self):
        grid = {"width": 1440, "height": 900, "margin": 36, "gap": 12}
        here = sys.modules["build"]
        for p in (desk.decision_page(here, grid, "x"), desk_pages.network_page(here, grid), desk_pages.cabin_page(here, grid)):
            boxes = [(v["visual"]["visualType"], *(v["position"][k] for k in ("x", "y", "width", "height"))) for v in p.visuals]
            for _, x, y, w, h in boxes:
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900)
            pictures = [b[1:] for b in boxes if b[0] == "image" and b[1:] != (322, 92, 790, 572)]  # the map runs under its buttons
            for (x, y, w, h), (a, b, c, d) in itertools.combinations(pictures, 2):
                self.assertFalse(x < a + c and a < x + w and y < b + d and b < y + h, (p.name, (x, y), (a, b)))
            targets = re.findall(r"navigationSection.*?Value\": \"'(\w+)'", json.dumps(p.visuals))
            self.assertEqual(targets, [desk.page_id(here, n) for n in desk.NAMES])


if __name__ == "__main__":
    unittest.main()
