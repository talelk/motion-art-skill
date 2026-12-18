"""Connections desk: every panel must be valid, follow the design system, stay inside its frame and agree with the model in every state."""
import itertools
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables  # adds sample/ to the path

import build
import desk
import desk_pages
import frame
import system

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in build.MEASURES.values() for k, v in ms.items()} | {"UI Theme": '"x"'}
ENGINE = Engine(FUNCTIONS, MEASURES, tables())
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables())
SEEN = {}
WAITS = [{("Departures", "Departure"): {d[0]}, ("Hold", "Minutes"): {h[0]}} for d, h in itertools.product(build.DEPARTURES, build.HOLDS)]
ROUTE = [{}] + [{("Route", "City"): {p[0]}} for p in build.PLACES.values()]
SEATS = [{k: {v} for k, v in ((("Seats", "Cabin"), c), (("Seats", "Position"), p)) if v} for c in (None, "Business", "Economy") for p in (None, "Window", "Middle", "Aisle")]
CABIN = {"Card cabin stage", "Card position", "Card weakest position"}
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
GRID = {"width": 1440, "height": 900, "margin": 16, "gap": 16}
PAGES = [desk.wait_page(build, GRID, "deck"), *desk_pages.pages(build, GRID, "cabin")]


CARDS = {**frame.CARDS, **desk.CARDS, **desk_pages.CARDS}
FIXED = {*frame.CARDS, "Card world", "Card route plate", "Card tonight plate", "Card mix plate", "Card row plate", "Card hard plate", "Card system", "Card type", "Card colour", "Card parts", "Card shape"}
ROLES = set(system.TOKENS["Light"])
STYLE = ENGINE.run("[Desk style]", {})  # tested on its own below, so each panel is drawn with a short stand-in


def states(name):
    return [{}] if name in FIXED else WAITS if name in desk.CARDS else SEATS if name in CABIN else ROUTE


def draw(name, flt):
    if (name, str(flt)) in SEEN:
        return SEEN[name, str(flt)]
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri
    SEEN[name, str(flt)] = ET.fromstring(unquote(uri.split(",", 1)[1]))
    return SEEN[name, str(flt)]


def luminance(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return sum(k * (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4) for k, x in zip((.2126, .7152, .0722), v))


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def words(root):
    return ["".join(t.itertext()) for t in root.iter(NS + "text")]


class Frame(unittest.TestCase):
    def check(self, names):
        for name in names:
            for flt in states(name):
                root = draw(name, flt)
                left, top, w, h = (float(v) for v in root.get("viewBox").split())
                for e in root.iter():
                    for k in ("width", "height", "r"):
                        if e.get(k) and "%" not in e.get(k):
                            self.assertGreaterEqual(float(e.get(k)), 0, (name, flt, e.tag, k))
                    # colours come from roles, never from a literal
                    paint = " ".join(filter(None, (e.get(k) for k in ("style", "fill", "stroke"))))
                    self.assertFalse(re.search(r"#[0-9A-Fa-f]{3,8}\b|rgb", re.sub(r"url\([^)]*\)", "", paint)), (name, paint))
                    self.assertLessEqual(set(re.findall(r"var\(--([\w-]+)\)", paint)), ROLES, (name, flt))
                    if e.tag == NS + "rect" and e.get("rx") and e.get("style"):  # icon paths keep their own corners
                        pill = abs(float(e.get("rx")) - min(float(e.get("height")), 999) / 2) < .51
                        self.assertTrue(pill or float(e.get("rx")) in system.RADIUS.values() or float(e.get("rx")) == system.RADIUS["panel"] - .5, (name, e.attrib))
                for e in root.iter(NS + "text"):
                    self.assertLessEqual(set(e.get("class").split()) - {"b"}, set(system.TOKENS["type"]), name)
                    self.assertIsNone(e.get("opacity"), name)
                    if e.get("x"):
                        self.assertTrue(left <= float(e.get("x")) <= left + w and top < float(e.get("y")) <= top + h, (name, flt, words(root)))

    def test_wait_page(self):
        self.check(desk.CARDS)

    def test_other_pages(self):
        self.check([n for n in CARDS if n not in desk.CARDS])


class Story(unittest.TestCase):
    def test_numbers_match_the_model(self):
        for flt in WAITS:
            n = lambda m: f"{ENGINE.run(f'[{m}]', flt) or 0:,.0f}"
            made = (ENGINE.run("[Connecting passengers]", flt) or 0) - (ENGINE.run("[Missed at hold]", flt) or 0)
            self.assertIn(f"{made}of {n('Connecting passengers')}", words(draw("Card boarding", flt)))
            self.assertIn(n("Disruption cost") + "MAD", words(draw("Card decision", flt)))
            people = [u.get("style") for u in draw("Card boarding", flt).iter(NS + "use")]
            self.assertEqual((sum("amber" in p for p in people), len(people)), (made, ENGINE.run("[Connecting passengers]", flt)))

    def test_headlines(self):
        self.assertIn("Fix Paris first", words(draw("Card worst route", {})))
        self.assertIn("Middle seats sell worst", words(draw("Card weakest position", {})))

    def test_map(self):
        routes = draw("Card routes", {})
        self.assertEqual({p[0] for p in build.PLACES.values()}, {t for t in words(routes)} & {p[0] for p in build.PLACES.values()})
        self.assertEqual(len(list(routes.iter(NS + "animateMotion"))), 10)  # one aircraft each way on every route but Marrakech, 12 px from the hub
        self.assertEqual(len(list(draw("Card routes", {("Route", "City"): {"Paris"}}).iter(NS + "animateMotion"))), 2)
        for city in (p[0] for p in build.PLACES.values()):
            self.assertEqual(len(list(draw("Card days cell", {("Route", "City"): {city}}).iter(NS + "rect"))), 30)

    def test_pictures_stay_short(self):
        """Below 32,767 characters, a common ceiling for one text value. The strip of days is only used inside a row."""
        for name in set(CARDS) - {"Card days cell"}:
            self.assertLess(len(ENGINE.run(f"[{name}]", {("Theme", "Theme"): {"Light"}})), 32767, name)

    def test_motion_never_fights_a_transform(self):
        """A CSS transform animation replaces the transform attribute, so the two may not share an element."""
        for name in CARDS:
            for e in draw(name, states(name)[0]).iter():
                moving = set((e.get("class") or "").split()) & {"rise", "wide", "pop", "up", "turn", "ping"}
                self.assertFalse(moving and e.get("transform"), (name, e.attrib))


class Native(unittest.TestCase):
    """Native visuals may only use documented properties, and measures only where Power BI offers them."""

    def test_properties_are_documented(self):
        seen = set()
        for p in PAGES:
            for v in (x["visual"] for x in p.visuals if x["visual"]["visualType"] in NAMES):
                seen.add(v["visualType"])
                for part, entries in v["objects"].items():
                    known = NAMES[v["visualType"]].get(part, NAMES["container"].get(part))
                    self.assertIsNotNone(known, (v["visualType"], part))
                    for e in entries:
                        self.assertLessEqual(set(e["properties"]), set(known), (v["visualType"], part))
        self.assertEqual(seen, {"tableEx", "pageNavigator", "columnChart", "lineChart"})

    def test_measures_only_where_offered(self):
        allowed = {("values", "fontColor"), ("values", "backColor"), ("categoryAxis", "labelColor"), ("valueAxis", "labelColor"), ("dataPoint", "fill"), ("lineStyles", "strokeColor")}  # the last one follows a community guide, the others the Power BI format pane
        literals = set()
        for p in PAGES:
            for v in (x["visual"] for x in p.visuals if x["visual"]["visualType"] in {*NAMES, "advancedSlicerVisual"}):
                for part, entries in v["objects"].items():
                    for e in entries:
                        for k, value in e["properties"].items():
                            if '"Measure"' in json.dumps(value):
                                self.assertIn((part, k), allowed)
                literals |= set(re.findall(r"#[0-9A-Fa-f]{6}", json.dumps(v["objects"])))
        self.assertLessEqual(literals, set(system.TOKENS["Light"].values()))

    def test_color_measures_return_a_token(self):
        import native
        for theme, name in itertools.product(("Light", "Dark"), native.COLORS):
            for city in ("Paris", "Dubai"):
                self.assertIn(ENGINE.run(f"[{name}]", {("Theme", "Theme"): {theme}, ("Route", "City"): {city}}), system.TOKENS[theme].values())


class System(unittest.TestCase):
    def test_both_themes_define_every_role(self):
        self.assertEqual(ROLES, set(system.TOKENS["Dark"]))
        for theme in ("Light", "Dark"):
            css = ENGINE.run("[Desk style]", {("Theme", "Theme"): {theme}})
            for role, value in system.TOKENS[theme].items():
                self.assertIn(f"--{role}:{value}".replace("#", "%23"), css.replace("#", "%23"))

    def test_text_is_readable(self):
        pairs = [("ink", "surface"), ("muted", "surface"), ("ink", "canvas"), ("muted", "canvas"), ("muted", "sunken"), ("on-ink", "ink"), ("night-ink", "night"), ("night-muted", "night"), ("n-teal", "night"), ("n-red", "night"),
                 ("teal-strong", "teal-tint"), ("amber-strong", "amber-tint"), ("red-strong", "red-tint"), ("red-strong", "surface")]
        for theme in ("Light", "Dark"):
            t = system.TOKENS[theme]
            for a, b in pairs:
                self.assertGreaterEqual(contrast(t[a], t[b]), 4.5, (theme, a, b))

    def test_pages_do_not_overlap(self):
        for p in PAGES:
            boxes = [(v["visual"]["visualType"], *(v["position"][k] for k in ("x", "y", "width", "height"))) for v in p.visuals]
            plates = {(x + 16, y + 16, w - 32, h - 32) for t, x, y, w, h in boxes if t == "image" and h not in (80, 900) and (x, y) != (16, 152)}  # 16 px bleed for the shadow
            on_top = [b for b in boxes if b[0] != "image"]
            for x, y, w, h in [*plates, *(b[1:] for b in on_top)]:
                self.assertTrue(x >= 16 and y >= 16 and x + w <= 1424 and y + h <= 884, (p.name, x, y, w, h))
            for (x, y, w, h), (a, b, c, d) in itertools.combinations(plates, 2):
                self.assertTrue(x + w + 16 <= a or a + c + 16 <= x or y + h + 16 <= b or b + d + 16 <= y, (p.name, (x, y), (a, b)))
            for t, x, y, w, h in on_top:  # every native visual sits on one plate
                self.assertTrue(any(a <= x and b <= y and x + w <= a + c and y + h <= b + d for a, b, c, d in plates), (p.name, t))
            data = [b[1:] for b in on_top if b[0] in ("tableEx", "columnChart", "lineChart")]
            for (x, y, w, h), (a, b, c, d) in itertools.combinations(data, 2):
                self.assertTrue(x + w <= a or a + c <= x or y + h <= b or b + d <= y, p.name)
            self.assertEqual([t for t, *_ in boxes].count("pageNavigator"), 1)


if __name__ == "__main__":
    unittest.main()
