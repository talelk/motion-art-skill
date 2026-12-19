"""Flight deck, version 2: every picture in every state, drawn quantities against the figures, sentences, layout. Run by test_flightdeck2.py."""
import functools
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
sys.path[:0] = [str(ROOT / "sample/flightdeck2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # adds sample/ and the kit to the path

import apron
import build as v1
import cost
import night
import runway
import screens
import system

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
OLD = Engine(FUNCTIONS, {k: v[0] for t in ("Departures", "Connections") for k, v in v1.MEASURES[t].items() if not k.startswith(("Card", "Deck"))}, tables(v1))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
state = lambda d, h: {("Departures", "Departure"): {d}, ("Hold", "Minutes"): {h}}
CHOICES = {(d[0], h): state(d[0], h) for d in v1.DEPARTURES for h in night.HOLDS}
LOOSE = [{}, {("Departures", "Departure"): {"JFK 17:45", "DXB 18:55"}}, {("Hold", "Minutes"): {10, 20}}]  # nothing chosen, several chosen
PAGES = screens.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})


@functools.cache
def uri(name, key):
    return PANELS.run(f"[{name}]", CHOICES[key] if isinstance(key, tuple) else LOOSE[key])


def draw(name, key):
    return ET.fromstring(unquote(uri(name, key).split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, key: " ".join(words(draw(name, key)))
whole = lambda v: f"{round(v):,}"


def figures(d, h):
    """The answer worked out from the inputs, without DAX."""
    _, aboard, after, margin, ticket, crew, minute, _ = next(x for x in v1.DEPARTURES if x[0] == d)
    people = [(c[2], c[3]) for c in v1.CONNECTIONS if c[1] == d]
    miss = sum(n for n, short in people if short > h)
    late = max(0, h - margin) if after else 0
    return {"all": sum(n for n, _ in people), "miss": miss, "ticket": miss * ticket, "crew": h * crew, "seat": h * aboard * minute, "after": late * after * minute, "late": late, "next": after, "margin": margin, "aboard": aboard,
            "cost": miss * ticket + h * crew + h * aboard * minute + late * after * minute}


def best(d):
    return min(night.HOLDS, key=lambda h: (figures(d, h)["cost"], h))


class Pictures(unittest.TestCase):
    def test_every_state(self):
        for name, key in itertools.product(screens.CARDS, [*CHOICES, *range(len(LOOSE))]):
            with self.subTest(name=name, key=key):
                text = uri(name, key)
                self.assertTrue(text.startswith("data:image/svg+xml;utf8,<svg") and "#" not in text and "\n" not in text)
                self.assertLess(len(text) + len(ENGINE.run("[Desk style]")), 32767)
                drawn = ET.tostring(draw(name, key), encoding="unicode")
                self.assertNotRegex(drawn, r"NaN|\bnan\b|None(?!</)|\binf\b")
                for side in re.findall(r' (?:width|height|r)="([^"%]+)"', drawn):
                    self.assertGreaterEqual(float(side), 0)

    def test_colours_exist(self):
        for name, dax in screens.CARDS.items():
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", dax)), set(system.TOKENS["Light"]), name)


class Scene(unittest.TestCase):
    def test_one_light_one_passenger(self):
        for (d, h), want in ((k, figures(*k)) for k in CHOICES):
            used = [u.get("href") for u in draw("Card apron", (d, h)).iter(NS + "use")]
            self.assertEqual((used.count("#g"), used.count("#a")), (want["all"] - want["miss"], want["miss"]), (d, h))

    def test_place_is_minutes(self):
        """The first passenger of a group stands at its exact distance, nobody stands closer."""
        for inbound, _, _, short, order in v1.CONNECTIONS:
            near = max(r[5] for r in report.TABLES["Walkers"][1] if r[0] == inbound) + apron.VIEW[1]
            want = apron.CAM.hor + apron.CAM.down(short * math.cos(math.radians(apron.ANGLE[order])))
            self.assertLessEqual(near, want + .1, inbound)
            self.assertGreater(near, want - 3, inbound)

    def test_labels_inside_the_glass(self):
        """No passenger and no label hides behind the post between the two windows."""
        for x, y in [(r[4], r[5] + 56) for r in report.TABLES["Walkers"][1]] + [(r[2] + s * 58, 190) for r in report.TABLES["Tags"][1] for s in (-1, 1)]:
            left = 904 + 46 * (y - 64) / 388
            self.assertFalse(left - 8 < x < left + 64, (x, y))

    def test_reach_of_the_light(self):
        for (d, h) in CHOICES:
            bands = [p for p in draw("Card apron", (d, h)).iter(NS + "path") if p.get("fill") == "url(#side)"]
            self.assertEqual(len(bands), h // 5)


class Dials(unittest.TestCase):
    def test_blades(self):
        """The length of each part of a blade is its cost, on one scale for the nine waits."""
        for d in (x[0] for x in v1.DEPARTURES):
            top = max(figures(d, h)["cost"] for h in night.HOLDS)
            for card, long, parts, width in (("Card figure", cost.LONG, ("crew", "seat", "after", "ticket"), "54"), ("Card gauge", apron.LONG, None, "22")):
                rise = [g for g in draw(card, (d, 15)).iter(NS + "g") if g.get("class") == "rise"]
                self.assertEqual(len(rise), 9)
                for h, g in zip(night.HOLDS, rise, strict=True):
                    f = figures(d, h)
                    want = [f[p] for p in parts] if parts else [f["cost"] - f["ticket"], f["ticket"]]
                    got = [float(r.get("height")) for r in g.iter(NS + "rect") if r.get("width") == width]
                    for a, b in zip(got, want, strict=True):
                        self.assertAlmostEqual(a, long * b / top, delta=.01, msg=(d, h, card))

    def test_needle_and_target(self):
        for (d, h) in CHOICES:
            for card in ("Card gauge", "Card figure"):
                turns = [float(a) for a in re.findall(r"transform:rotate\(([-\d.]+)deg\)", ET.tostring(draw(card, (d, h)), encoding="unicode"))]
                self.assertEqual(sorted(turns), sorted([night.START + 6 * h, night.START + 6 * best(d)]), (d, h, card))

    def test_small_instruments(self):
        for (d, h), want in ((k, figures(*k)) for k in CHOICES):
            text = words(draw("Card cluster", (d, h)))
            minute = int(d[4:6]) * 60 + int(d[7:]) + h
            self.assertIn(f"{minute // 60}:{minute % 60:02d}", text)
            self.assertIn(f"of {want['all']}", text)
            self.assertIn(str(want["miss"]), text)
            self.assertIn("None" if not want["next"] else f"+{want['late']}" if want["late"] else "0", text)
            gap = figures(d, 0)["cost"] - want["cost"]
            self.assertIn(whole(gap) if gap >= 0 else f"+{whole(-gap)}", text)

    def test_runway(self):
        """One light, one booking on the next flight, and amber only when that flight is late."""
        for (d, h), want in ((k, figures(*k)) for k in CHOICES):
            root = draw("Card runway", (d, h))
            lamps, = (g for g in root.iter(NS + "g") if g.get("stroke-dasharray") == "0 12")
            n = sum(int(abs(float(v)) / 12 + .01) + 1 for p in lamps.iter(NS + "path") if p.get("stroke-width") == "2.6" for v in re.findall(r"h(-?[\d.]+)", p.get("d")))
            self.assertEqual(n, want["next"], d)
            self.assertIn("var(--amber)" if want["late"] else "var(--cream)", lamps.get("style"))


class Figures(unittest.TestCase):
    def test_same_as_v1(self):
        """The measures kept from version 1 give the same figures, and the new ones add up to them."""
        for key, flt in CHOICES.items():
            want = figures(*key)
            for name in ("Connecting passengers", "Missed at hold", "Rebooking cost", "Holding cost", "Disruption cost", "Cost without hold", "Lowest cost", "Lowest-cost hold"):
                self.assertEqual(ENGINE.run(f"[{name}]", flt), OLD.run(f"[{name}]", flt), (key, name))
            for name, part in (("Crew and aircraft cost", "crew"), ("This flight delay cost", "seat"), ("Next flight cost", "after"), ("New tickets", "ticket"), ("Disruption cost", "cost")):
                self.assertEqual(ENGINE.run(f"[{name}]", flt) or 0, want[part], (key, name))
            self.assertEqual(want["crew"] + want["seat"] + want["after"], ENGINE.run("[Holding cost]", flt) or 0)

    def test_printed_difference(self):
        """In the verdict, what is printed adds up: avoided less waiting is the result."""
        for (d, h), want in ((k, figures(*k)) for k in CHOICES if k[1]):
            text = said("Card verdict", (d, h))
            avoided, waiting = figures(d, 0)["ticket"] - want["ticket"], want["cost"] - want["ticket"]
            net = avoided - waiting
            self.assertIn(("loses " if net < 0 else "saves ") + whole(abs(net)) + " MAD.", text, (d, h))
            for v in (avoided, waiting, want["crew"], want["seat"], want["after"], want["ticket"]):
                self.assertIn(whole(v), text, (d, h))


class Sentences(unittest.TestCase):
    def test_wait(self):
        for (d, h), want in ((k, figures(*k)) for k in CHOICES):
            text = words(draw("Card apron", (d, h)))
            made = want["all"] - want["miss"]
            first = next(t for t in text if t.startswith(("Wait ", "Leave on time")))
            self.assertIn(f"all {want['all']} " if made in (0, want["all"]) and (h == 0 or made) else f"none of the {want['all']} " if made == 0 else f"{made} of {want['all']} ", first)
            second = next(t for t in text if t.startswith(d))
            low = figures(d, best(d))["cost"]
            self.assertIn(f"cheapest choice, {whole(low)} MAD" if h == best(d) else f"{whole(want['cost'] - low)} MAD less", second)

    def test_next_flight(self):
        for (d, h), want in ((k, figures(*k)) for k in CHOICES):
            text = said("Card runway", (d, h))
            expected = "Nobody is booked" if not want["next"] else f"{want['late']} min late." if want["late"] else "on time."
            self.assertIn(expected, text, (d, h))
            self.assertIn(whole(want["after"]), said("Card bill", (d, h)))

    def test_bookings_are_not_people_on_board(self):
        """The model holds bookings, late passengers included: no text may call them people on board or on the next flight."""
        wrong = r"(?i)on[ -]board|aboard|seated|carries|people (wait|late)|people[, ]+(on |its )*next|people ×|next people"
        shown = [(k, said(name, k)) for name in screens.CARDS for k in CHOICES]
        shown += [(p.name, json.dumps(v["visual"], ensure_ascii=False)) for p in PAGES for v in p.visuals]
        shown += [("tour", (ROOT / "demo/desk/flightdeck2.json").read_text()), ("measures", " ".join(MEASURES)), ("checks", " ".join(str(r) for r in report.CHECKS))]
        for where, text in shown:
            self.assertNotRegex(text, wrong, where)
        for (d, h), want in ((k, figures(*k)) for k in CHOICES):
            lamp, after = (words(draw("Card cluster", (d, h))).index(t) for t in ("bookings delayed, this flight", "bookings delayed, next flight" if want["next"] else "nobody on a later flight"))
            text = words(draw("Card cluster", (d, h)))
            self.assertEqual((text[lamp - 1], text[after - 1]), (str(want["aboard"] if h else 0), str(want["next"] if want["late"] else 0)), (d, h))

    def test_every_choice_is_heard(self):
        for name in ("Card apron", "Card gauge", "Card figure", "Card verdict", "Card readout"):
            self.assertEqual(len({said(name, k) for k in CHOICES}), len(CHOICES), name)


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

    def test_native_only(self):
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx"})
        self.assertFalse((ROOT / "sample/FlightDeckV2/FlightDeckV2.Report/CustomVisuals").exists())

    def test_layout(self):
        for p in PAGES:
            self.assertLessEqual(len(p.visuals), 14)
            for v in p.visuals:
                x, y, w, h = (v["position"][k] for k in ("x", "y", "width", "height"))
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1440 and y + h <= 900, (p.name, v["name"]))

    def test_tables_stay_quiet(self):
        """A click on a row filters neither a picture nor a slicer: it would show another departure than the chosen one."""
        for p in PAGES:
            table, = (v["name"] for v in p.visuals if v["visual"]["visualType"] == "tableEx")
            others = {v["name"] for v in p.visuals if v["visual"]["visualType"] in ("image", "advancedSlicerVisual")}
            self.assertEqual({b for a, b in p.interactions if a == table}, others, p.name)

    def test_written_project(self):
        found = check_design.inspect(ROOT / "sample/FlightDeckV2", [ROOT / "sample/FlightDeck", ROOT / "sample/ConnectionsDesk"])
        self.assertEqual([f for f in found if f.level != "HINT" or "layout" in f.words], [])


assert runway
if __name__ == "__main__":
    unittest.main()
