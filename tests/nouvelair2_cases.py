"""Nouvelair, version 2: every picture in every state, quantities drawn equal to the figures, sentences that follow each choice. Run by test_nouvelair2.py."""
import itertools
import json
import math
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "sample/nouvelair2"), str(ROOT / "powerbi-motion/scripts")]
import check_design
import report  # puts sample/nouvelair on the path

import cabinplan
import data
import layout
import month
import network
import rotation
import screens
import system

NS = "{http://www.w3.org/2000/svg}"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
NAMES = json.loads((Path(__file__).parent / "native_names.json").read_text())
DAYS = [{}, *({("Days", "Day"): {d}} for d in range(1, 31))]
BASES = [None, "Tunis", "Monastir", "Djerba"]
ROUTES = [{("Layers", "Layer"): {layer}, **({("Route", "Base"): {b}} if b else {})} for b in BASES for layer in ("On time", "Seats filled")]
LINES = [line[0] for line in data.LINES]
DELAYS = range(0, 105, 15)
TRIPS = [{("Delay", "Minutes"): {d}, ("Legs", "Line"): {line}} for d in DELAYS for line in LINES]
PLACES, ZONES = [None, "Aisle", "Middle", "Window"], [None, *sorted({z for _, z in layout.ZONES[1]})]
CABIN = [{**({("Seats", "Position"): {p}} if p else {}), **({("Zones", "Rows"): {z}} if z else {})} for p in PLACES for z in ZONES]
PAGES = screens.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
STATES = [({k: screens.CARDS[k] for k in module.CARDS}, states) for module, states in ((month, DAYS), (network, ROUTES), (rotation, TRIPS), (cabinplan, CABIN))]
EVERY = [(name, flt) for cards, states in STATES for name in cards for flt in states]
DAILY = [dict(zip([c for c, _ in data.TABLES["Daily"][0]], r, strict=True)) for r in data.TABLES["Daily"][1]]
SEATS = [dict(zip([c for c, _ in data.TABLES["Seats"][0]], r, strict=True)) for r in data.TABLES["Seats"][1]]
LEGS = [dict(zip([c for c, _ in data.TABLES["Legs"][0]], r, strict=True)) for r in data.TABLES["Legs"][1]]
whole = lambda x: math.floor(x + .5 + 1e-9)
total = lambda rows, column: sum(r[column] for r in rows)


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(words(draw(name, flt)))
number = lambda text: float(text.replace(",", ""))


class Pictures(unittest.TestCase):
    def test_every_state(self):
        for name, flt in EVERY:
            with self.subTest(name=name, flt=flt):
                text = ET.tostring(draw(name, flt), encoding="unicode")
                self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b|\{\{")
                for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                    self.assertGreaterEqual(float(side), 0)
                self.assertLess(len(ENGINE.run(f"[{name}]", flt)), 28000)

    def test_both_themes(self):
        """A colour that one theme lacks is drawn in black."""
        self.assertEqual(set(system.TOKENS["Light"]), set(system.TOKENS["Dark"]))
        for name, dax in screens.CARDS.items():
            self.assertLessEqual(set(re.findall(r"var\(--([\w-]{2,})\)", dax)) - {"go", "x", "y"}, set(system.TOKENS["Light"]), name)
        sheets = [ENGINE.run("[Desk style]", {("Theme", "Theme"): {t}}) for t in system.THEMES]
        self.assertNotEqual(*sheets)
        self.assertEqual({c for _, _, c, _ in network.KEYS[1]} - set(system.TOKENS["Light"]), set())

    def test_label(self):
        """Each page says that its figures are invented."""
        for name in ("Card jet", "Card map", "Card day", "Card cabin"):
            self.assertIn("Concept, November 2026 Invented figures on published routes", said(name, {}), name)


class Figures(unittest.TestCase):
    def test_same_measures_as_the_first_report(self):
        """Text for text. The first report changes the shared generator when imported, so it is read in another process."""
        code = "import json, report; print(json.dumps({t: report.MEASURES[t] for t in ('Daily', 'Legs', 'Seats')}))"
        first = json.loads(subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT / "sample/nouvelair", capture_output=True, text=True, check=True).stdout.splitlines()[-1])
        for table, own in report.FIGURES.items():
            for name, (dax, fmt) in own.items():
                self.assertEqual([dax, fmt], first[table][name], name)

    def test_tables_come_from_the_first_report(self):
        for name in ("Daily", "Route", "Legs", "Delay", "Seats"):
            self.assertIs(report.TABLES[name], data.TABLES[name])


class Month(unittest.TestCase):
    def test_windows_clouds_and_words(self):
        for flt in DAYS:
            day = next(iter(flt.get(("Days", "Day"), {0})))
            rows = [r for r in DAILY if not day or r["Date"].day == day]
            flights, good, seats, people = (total(rows, c) for c in ("Flights flown", "Flights on time", "Seats", "Passengers carried"))
            root, text = draw("Card month", flt), said("Card month", flt)
            sold = whole(180 * people / seats)
            lit = [float(r.get("height")) / 4.6 for r in root.iter(NS + "rect") if "pane-on" in r.get("style", "") and r.get("width") == "3.2"]
            self.assertAlmostEqual(6 * sum(lit), sold, delta=.2, msg=day)
            self.assertIn(f"{sold} of 180 seats", text)
            clouds = whole((flights - good) / (1 if day else 30))
            self.assertEqual(len(list(draw("Card clouds", flt).iter(NS + "use"))), clouds, day)
            self.assertIn(f"{clouds} late flight{'s' * (clouds != 1)} of 33", text)
            self.assertIn("translate(1150 560)", next(draw("Card clouds", flt).iter(NS + "use")).get("transform"))  # the label points at this cloud
            big = [int(t.replace("%", "")) for t in words(root) if re.fullmatch(r"\d+%", t)]
            self.assertEqual(big, [whole(100 * good / flights), whole(100 * people / seats)])
            if not day:
                rates = [whole(100 * total(d, "Flights on time") / total(d, "Flights flown")) for d in ([r for r in DAILY if r["Date"].day == n] for n in range(1, 31))]
                self.assertIn(f"{sum(r >= 88 for r in rates)} of 30 days on target. {rates.index(min(rates)) + 1} November fell to {min(rates)}%.", text)
            if day:
                self.assertIn(f"{day} November", text)
                points = big[0] - whole(100 * total(DAILY, "Flights on time") / total(DAILY, "Flights flown"))
                self.assertIn("of flights left on time, " + ("as in the month" if not points else f"{abs(points)} point"), text)
                self.assertEqual("below the month" in text.split("of seats")[0], points < 0)

    def test_thirty_days(self):
        root = draw("Card days", {})
        drawn = [int(t) for t in words(root) if t.isdigit()]
        for day, shown in enumerate(drawn, 1):
            rows = [r for r in DAILY if r["Date"].day == day]
            self.assertEqual(shown, whole(100 * total(rows, "Flights on time") / total(rows, "Flights flown")))
        self.assertEqual(len(drawn), 30)

    def test_passengers(self):
        """The length of each small aircraft follows its passengers."""
        root = draw("Card people", {})
        bars = [float(r.get("width")) / 12.4 * 10000 for r in root.iter(NS + "rect") if r.get("fill") == "url(#win)"]
        base = {r[0]: r[2] for r in data.TABLES["Route"][1]}
        wanted = Counter()
        for r in DAILY:
            wanted[base[r["Route"]]] += r["Passengers carried"]
        self.assertEqual([round(b / 100) for b in sorted(bars)], [round(v / 100) for v in sorted(wanted.values())])


class Routes(unittest.TestCase):
    def test_answer(self):
        info = {r[0]: r for r in data.TABLES["Route"][1]}
        for base, layer in itertools.product(BASES, ("On time", "Seats filled")):
            flt = {("Layers", "Layer"): {layer}, **({("Route", "Base"): {base}} if base else {})}
            rate = {}
            for code, r in info.items():
                if base in (None, r[2]):
                    rows = [d for d in DAILY if d["Route"] == code]
                    rate[code] = total(rows, "Flights on time") / total(rows, "Flights flown") if layer == "On time" else total(rows, "Passengers carried") / total(rows, "Seats")
            low = min(rate, key=lambda c: (rate[c], info[c][3]))
            text, ticket = said("Card names", flt), said("Card pass", flt)
            for part in (info[low][1], f"{whole(100 * rate[low])}%", *([f"from {base}"] if base else [])):
                self.assertIn(part, text)
            for part in (low[:3], low[4:], info[low][1], info[low][2]):
                self.assertIn(part, ticket)
            shown = {t.rsplit(" ", 1)[0] if "%" in t else t: t for t in (re.sub(r"(\d+%)$", r" \1", w) for w in words(draw("Card names", flt))[2:])}
            for city in {r[1] for r in info.values()}:  # each city carries its weakest route
                own = [v for c, v in rate.items() if info[c][1] == city]
                self.assertEqual(shown[city], f"{city} {whole(100 * min(own))}%" if own else city, flt)
            arcs = draw("Card arcs", flt)
            self.assertEqual(sum(g.get("class") == "draw" and g.tag == NS + "g" for g in arcs.iter()), len(rate), (base, layer))

    def test_width_is_flights(self):
        widths = Counter(round((float(u.get("stroke-width")) - 1.5) / 2) for g in draw("Card arcs", ROUTES[0]).iter(NS + "g") if g.get("class") == "draw" for u in list(g)[1:])
        self.assertEqual(widths, Counter(v[0] for v in data.ROUTES.values()))


class Day(unittest.TestCase):
    def test_ribbon_is_the_delay(self):
        for flt in TRIPS:
            (d,), (line,) = flt["Delay", "Minutes"], flt["Legs", "Line"]
            mine = [g for g in LEGS if g["Line"] == line]
            lost = [max(0, d - g["Recovered"]) for g in mine]
            ribbons = [p for p in draw("Card flight", flt).iter(NS + "path") if p.get("opacity") == ".82"]
            self.assertEqual(len(ribbons), sum(x > 0 for x in lost), flt)
            for path, leg, late in zip(ribbons, [g for g, x in zip(mine, lost, strict=True) if x], [x for x in lost if x], strict=True):
                shape = path.get("d")
                end, shifted = float(re.search(r"([\d.]+) [\d.]+H", shape)[1]), float(re.search(r"H([\d.]+)", shape)[1])
                self.assertAlmostEqual((shifted - end) / layout.PX, late, delta=.1)
                self.assertAlmostEqual(float(re.match(r"M([\d.]+)", shape)[1]), layout.clock(leg["Departs"]), delta=.1)
                self.assertEqual("coral" in path.get("style"), late > 15)

    def test_answer(self):
        for flt in TRIPS:
            (d,), (line,) = flt["Delay", "Minutes"], flt["Legs", "Line"]
            text = said("Card flight", flt)
            back = next((g["Leg"] for g in LEGS if g["Line"] == line and d - g["Recovered"] <= 15), None)
            self.assertIn(line, text)
            late = [g for g in LEGS if d - g["Recovered"] > 15]
            if d > 15:
                self.assertIn("never recovers" if back is None else f"on time again at flight {back}.", text)
            if d:
                self.assertIn(f"{len(late)} of 28 flights run late, with {total(late, 'Passengers'):,} passengers", text)

    def test_signs(self):
        for d in DELAYS:
            uses = [u.get("style") for u in draw("Card cost", {("Delay", "Minutes"): {d}, ("Legs", "Line"): {"Aircraft 2"}}).iter(NS + "use")]
            self.assertEqual(len(uses), 7 * 28)
            self.assertEqual(sum("--red" in s for s in uses), sum(d - g["Recovered"] > 15 for g in LEGS), d)

    def test_fleet_ignores_the_chosen_aircraft(self):
        text = said("Card fleet", {("Delay", "Minutes"): {45}, ("Legs", "Line"): {"Aircraft 3"}})
        for line in LINES:
            mine = [g for g in LEGS if g["Line"] == line]
            self.assertIn(f"{sum(45 - g['Recovered'] > 15 for g in mine)} of {len(mine)}", text)

    def test_calls(self):
        """Each stop drawn is the next departure of the same aircraft, never under 45 minutes."""
        for row in layout.PATH[1]:
            _, line, _, n, leaves, lands, *_, won, _, following, then, _, last = row
            here = next(g for g in LEGS if (g["Line"], g["Leg"]) == (line, n))
            self.assertEqual((leaves, lands, won), (here["Departs"], here["Departs"] + here["Minutes"], here["Recovered"]))
            if not last:
                self.assertEqual(following - lands - 45, then - won)


class Seats(unittest.TestCase):
    def test_colours_and_words(self):
        for place, zone in itertools.product(PLACES, ZONES):
            flt = {**({("Seats", "Position"): {place}} if place else {}), **({("Zones", "Rows"): {zone}} if zone else {})}
            first, last = map(int, zone.split(" to ")) if zone else (1, 30)
            mine = [s for s in SEATS if place in (None, s["Position"]) and first <= s["Row"] <= last]
            root, text = draw("Card seats", flt), said("Card seats", flt)
            uses = list(root.iter(NS + "use"))
            self.assertEqual(len(uses), 180)
            self.assertEqual(sum(u.get("opacity") is None for u in uses), len(mine), flt)
            kind = Counter(u.get("href") for u in uses)
            self.assertEqual(kind["#r"], sum(s["Days sold"] < 18 for s in SEATS))
            self.assertEqual(kind["#b"], sum(s["Days sold"] / 30 >= .85 for s in SEATS))
            told = mine if flt else [s for s in SEATS if s["Position"] == "Middle"]
            gap = total(told, "Revenue TND") - total(told, "Target TND")
            self.assertIn(f"sell {whole(100 * total(told, 'Days sold') / total(told, 'Days offered'))}%", text)
            self.assertIn(f"TND {abs(gap):,} {'under' if gap < 0 else 'over'} the target", text)
            self.assertIn(f"{sum(s['Days sold'] < 18 for s in told)} of {len(told)} sell less", text)
            low = min(mine, key=lambda s: (s["Days sold"], s["Plan order"]))
            self.assertIn(f"Seat {low['Seat']}: {low['Days sold']} of 30 days", text)

    def test_rows_stand_under_the_cabin(self):
        bars = [float(re.match(r"M([\d.]+)", p.get("d"))[1]) for p in draw("Card rows", {}).iter(NS + "path") if p.get("d").endswith("V192Z")]
        self.assertEqual(len(bars), 30)
        for row, x in enumerate(bars):
            self.assertAlmostEqual(cabinplan.BARS[0] + x - 4 + cabinplan.STEP / 2, cabinplan.NOSE + cabinplan.SCALE * (cabinplan.FIRST + cabinplan.PITCH * row), delta=.2)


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
            self.assertLessEqual(len(p.visuals), 14, p.name)

    def test_native(self):
        """No custom visual, and every page keeps native buttons."""
        kinds = {v["visual"]["visualType"] for p in PAGES for v in p.visuals}
        self.assertEqual(kinds, {"image", "advancedSlicerVisual", "pageNavigator", "tableEx"})
        self.assertFalse((ROOT / "sample/NouvelairDeskV2/NouvelairDeskV2.Report/CustomVisuals").exists())

    def test_one_line_measures(self):
        """A line break inside a measure must be indented in TMDL, so there is none."""
        self.assertEqual([k for k, dax in MEASURES.items() if "\n" in dax], [])

    def test_written_project(self):
        found = check_design.inspect(ROOT / "sample/NouvelairDeskV2", [ROOT / "sample/NouvelairDesk"])
        self.assertEqual([f for f in found if f.level != "HINT" or "layout" in f.words], [])


if __name__ == "__main__":
    unittest.main()
