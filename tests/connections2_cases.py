"""Connections desk, version 2: every picture in every state, the drawn people against the figures, the sentences, the v1 figures. Run by test_connections2.py."""
import itertools
import json
import math
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "sample/connections2")]
import build as v1
import report

import approach
import enroute
import field
import ramp
import screens
import system

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
OLD = Engine(FUNCTIONS, {k: v[0] for t, ms in v1.MEASURES.items() if t in ("Operations", "Departures", "Connections") for k, v in ms.items()} | {"UI Theme": '"x"'}, tables(v1))
HOLDS = [h for h, in v1.HOLDS]
STAY = [{("Departures", "Departure"): {d[0]}, ("Hold", "Minutes"): {h}} for d in v1.DEPARTURES for h in HOLDS]
ROUTES = [None, *(p[0] for p in v1.PLACES.values())]
TRIP = [{**({("Route", "City"): {c}} if c else {}), **({("Calendar", "Period"): {w}} if w else {})} for c in ROUTES for w in (None, *enroute.PERIODS)]
PAGE = {**dict.fromkeys(approach.CARDS, STAY), **dict.fromkeys(enroute.CARDS, TRIP), **dict.fromkeys(ramp.CARDS, STAY)}
number = lambda m, flt: ENGINE.run(f"[{m}]", flt) or 0
STATIC = {"Card desk wait", "Card field", "Card desk network", "Card chart", "Card route tray", "Card routes plate", "Card desk passengers", "Card ground"}


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


said = lambda name, flt: " ".join("".join(t.itertext()) for t in draw(name, flt).iter(NS + "text"))
people = lambda path: path.count("h")
paths = lambda root, hue, width: [p.get("d") for p in root.iter(NS + "path") if f"var(--{hue})" in (p.get("style") or "") and p.get("stroke-width") == width]


class Pictures(unittest.TestCase):
    def test_every_state(self):
        for name in screens.CARDS:
            for flt in PAGE[name][:1] if name in STATIC else PAGE[name]:
                with self.subTest(name=name, flt=flt):
                    self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 28000)
                    text = ET.tostring(draw(name, flt), encoding="unicode")
                    self.assertFalse(re.search(r"NaN|nan\b|None|\binf\b", text))
                    for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                        self.assertGreaterEqual(float(side), 0)

    def test_both_themes(self):
        self.assertEqual(set(system.TOKENS["Light"]), set(system.TOKENS["Dark"]))
        for name, dax in screens.CARDS.items():
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", dax)), set(system.TOKENS["Light"]), name)
        for name, (theme, key) in itertools.product(screens.COLORS, (("Light", "Light"), ("Dark", "Dark"))):
            self.assertIn(ENGINE.run(f"[{name}]", {("Theme", "Theme"): {theme}, **STAY[0]}), system.TOKENS[key].values())

    def test_no_custom_visual(self):
        folder = ROOT / "sample/ConnectionsDeskV2/ConnectionsDeskV2.Report"
        self.assertFalse((folder / "CustomVisuals").exists())
        known = {"image", "pageNavigator", "advancedSlicerVisual", "tableEx"}
        self.assertLessEqual({json.loads(f.read_text())["visual"]["visualType"] for f in folder.rglob("visual.json")}, known)


class SameFigures(unittest.TestCase):
    def test_v1(self):
        """Every business measure kept from v1 gives the v1 answer."""
        for t, ms in report.FIGURES.items():
            for m in ms:
                for flt in (TRIP[:1] if t == "Operations" else STAY):
                    self.assertEqual(ENGINE.run(f"[{m}]", flt), OLD.run(f"[{m}]", flt), (m, flt))
        for r in v1.ROUTES:
            for m in ("Missed connections", "On-time rate", "Delay cost"):
                self.assertEqual(ENGINE.run(f"[{m}]", {("Route", "Route"): {r[0]}}), OLD.run(f"[{m}]", {("Route", "Route"): {r[0]}}))

    def test_rows(self):
        for t in ("Connections", "Departures", "Route", "Calendar"):
            n = len(v1.TABLES[t][0])
            self.assertEqual([r[:n] for r in report.TABLES[t][1]], v1.TABLES[t][1])

    def test_cost_parts(self):
        for flt in STAY:
            parts = sum(number(m, flt) for m in ("Crew and aircraft cost", "This flight cost", "Next flight cost"))
            self.assertEqual(parts, number("Holding cost", flt))
            self.assertEqual(parts + number("Rebooking cost", flt), number("Disruption cost", flt))


class Airport(unittest.TestCase):
    def test_distance_is_minutes_short(self):
        gates = {r[0]: (r[9], r[10]) for r in report.TABLES["Departures"][1]}
        self.assertEqual([c for c, _ in report.TABLES["Departures"][0]][9:11], ["Gate x", "Gate y"])
        for r in report.TABLES["Connections"][1]:
            x, y = r[8:10]
            self.assertAlmostEqual(math.dist((x, y), gates[r[1]]) / field.MINUTE, r[3], delta=.02, msg=r[0])

    def test_walk(self):
        """The ring is the wait, and the people inside it are the people who board."""
        for flt in STAY:
            root, h = draw("Card walk", flt), next(iter(flt["Hold", "Minutes"]))
            missed, late = number("Missed at hold", flt), number("Connecting passengers", flt)
            rings = [float(c.get("r")) for c in root.iter(NS + "circle") if c.get("fill") == "url(#reach)"]
            self.assertEqual(rings, [12 * h] if h else [])
            self.assertEqual(sum(map(people, paths(root, "blue", "5.6"))), late - missed, flt)
            self.assertEqual(sum(map(people, paths(root, "magenta", "5.6"))), missed, flt)
            classes = [c.get("class") for c in root.iter(NS + "circle")]
            self.assertEqual((classes.count("board"), classes.count("pop")), (late - missed, late - missed))


class Network(unittest.TestCase):
    def test_clouds_and_days(self):
        for flt in TRIP:
            period = {k: v for k, v in flt.items() if k[0] == "Calendar"}
            root = draw("Card people", flt)
            drawn = [people(p.get("d")) for g in root.iter(NS + "g") if g.get("class") == "dots pop" for p in g]
            self.assertEqual(sum(drawn), number("Missed connections", period))
            city = {k: v for k, v in flt.items() if k[0] == "Route"}
            month = [people(p.get("d")) for p in draw("Card month", flt).iter(NS + "path") if p.get("stroke-width") == "4.2"]
            self.assertEqual(sum(month), number("Missed connections", city))

    def test_shares_add_up(self):
        for period in TRIP[:4]:
            total = sum(number("Fair share", {**period, ("Route", "City"): {c}}) for c in ROUTES[1:])
            self.assertAlmostEqual(total, number("Missed connections", period))


class Passengers(unittest.TestCase):
    def test_seats(self):
        for flt in STAY:
            root = draw("Card cabin", flt)
            missed, late, booked = number("Missed at hold", flt), number("Connecting passengers", flt), ENGINE.run("SUM ( Departures[Onboard] )", flt)
            self.assertEqual(sum(map(people, paths(root, "seated", "11"))), booked - late)
            self.assertEqual(sum(map(people, paths(root, "blue", "11.5"))), late - missed)
            self.assertEqual(sum(people(d) for d in paths(root, "magenta", "12")), missed)
            waiting = [c for c in root.iter(NS + "circle") if c.get("r") == "5"]
            self.assertEqual(len(waiting), missed)

    def test_places_are_distinct(self):
        for d in v1.DEPARTURES:
            spots = [r[2] for r in ramp.TABLES["Cabin"][1] if r[0] == d[0]]
            self.assertEqual(len(spots), len(set(spots)))
            self.assertGreaterEqual(len(spots), d[1])


class Sentences(unittest.TestCase):
    def test_wait(self):
        for flt in STAY:
            (d,), (h,) = flt["Departures", "Departure"], flt["Hold", "Minutes"]
            text, best = said("Card headline", flt), number("Lowest-cost hold", flt)
            self.assertIn(d, text)
            self.assertIn(f"Wait {h} minutes" if h else "Leave on time", text)
            self.assertEqual("The cheapest" in text, h == best, flt)
            gap = number("Cost without hold", flt) - number("Disruption cost", flt) if h == best else number("Disruption cost", flt) - number("Lowest cost", flt)
            if h or h != best:
                self.assertIn(f"{gap:,} MAD", text)
            hour, minute = map(int, d[-5:].split(":"))
            t = 60 * hour + minute + h
            self.assertIn(f"Doors close {t // 60}:{t % 60:02d}", said("Card walk", flt))

    def test_passengers(self):
        for flt in STAY:
            text, h = said("Card passengers headline", flt), next(iter(flt["Hold", "Minutes"]))
            made = number("Connecting passengers", flt) - number("Missed at hold", flt)
            self.assertIn("Nobody waits" if not h else f"{number('Passengers delayed', flt)} bookings leave late", text)
            if h:
                self.assertIn(f"so that {made} board" if made else "no latecomer boards", text)
            self.assertIn(f"{number('Disruption cost', flt):,} MAD", text)

    def test_network(self):
        for flt in TRIP:
            text = said("Card network headline", flt)
            period = {k: v for k, v in flt.items() if k[0] == "Calendar"}
            city = next(iter(flt.get(("Route", "City"), {"Paris"})))
            here = {**period, ("Route", "City"): {city}}
            self.assertIn(f"{city}{'' if ('Route', 'City') in flt else ' first'}: {number('Missed connections', here)} of {number('Missed connections', period)}", text)
            gap = number("Delay cost", here) - number("Delay budget", here)
            self.assertIn(f"{abs(gap):,} MAD {'over' if gap > 0 else 'under'}", text)
            self.assertIn(next(iter(period.values()), {"November"}).copy().pop(), text)


if __name__ == "__main__":
    unittest.main()
