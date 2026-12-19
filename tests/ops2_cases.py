"""Operations sample, version 2: every picture in every state and theme, drawn quantities against v1's rows, and the sentences. Run by test_ops2.py."""
import itertools
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from test_functions import FUNCTIONS, Engine, tables

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "sample/ops2"), str(ROOT / "powerbi-motion/scripts")]
import report

import check_design
import cost
import days
import flaps
import month
import screens
import system

NS, USE = "{http://www.w3.org/2000/svg}", "{http://www.w3.org/2000/svg}use"
MEASURES = {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}
ENGINE = Engine(FUNCTIONS, MEASURES, tables(report))
PANELS = Engine(FUNCTIONS, MEASURES | {"Desk style": '"<style/>"'}, tables(report))
ROWS = report.v1.TABLES["Operations"][1]  # date, route, flights, on time, seats, passengers, last year, missed, cost, budget
CODES, CITY = report.CODES, {r[0]: report.v1.PLACES[r[0]][0] for r in report.v1.ROUTES}
R, D, W, G = ("Route", "Route"), ("Calendar", "Day"), ("Calendar", "Days"), ("Goal", "Goal")
ROUTE = [None, *CODES]
SPAN = {f"{a:02}-{b:02}": (a, b) for a, b in report.SPANS}
mix = lambda **kv: {{"r": R, "d": D, "w": W, "g": G}[k]: {v} for k, v in kv.items() if v is not None}
STATES = {month: [mix(r=r, w=w) for r, w in itertools.product(ROUTE, [None, *SPAN])], days: [mix(r=r, d=d) for r, d in itertools.product(ROUTE, [None, 1, 4, 14, 22, 30])],
          cost: [mix(r=r, g=g) for r, g in itertools.product(ROUTE, [g[0] for g in cost.GOALS])]}
EVERY = [(name, flt) for page, states in STATES.items() for name in page.CARDS if "hall" not in name for flt in states] + [(n, {}) for n in screens.CARDS if "hall" in n]


def draw(name, flt):
    uri = PANELS.run(f"[{name}]", flt)
    assert uri.startswith("data:image/svg+xml;utf8,<svg") and "#" not in uri and "\n" not in uri, name
    return ET.fromstring(unquote(uri.split(",", 1)[1]))


words = lambda root: ["".join(t.itertext()) for t in root.iter(NS + "text")]
said = lambda name, flt: " ".join(words(draw(name, flt)))
href = lambda root, id: [u for u in root.iter(USE) if u.get("href") == f"#{id}"]


def total(i, route=None, first=1, last=30):
    return sum(r[i] for r in ROWS if route in (None, r[1]) and first <= r[0].day <= last)


def letters(group):
    """What the modules of a row say at rest: the lower halves of the cells that stay, {column: letter}."""
    out = {}

    def walk(g):
        if g.get("class") in ("o", "y"):
            return
        m = re.fullmatch(r"(?:m )?c(\d+)", g.get("class") or "")
        if m:
            out[int(m[1])] = next(u.get("href")[2:] for u in g.iter(USE) if u.get("href").startswith("#B"))
        for c in g:
            walk(c)
    walk(group)
    return out


def board_rows(name, flt):
    """The seven rows of the board, as texts."""
    n = 16 if "figures" in name else 17
    rows = [g for g in draw(name, flt) if g.tag == NS + "g" and "--r" in (g.get("style") or "")]
    return ["".join(letters(g).get(i, "_") for i in range(1, n + 1)) for g in rows]


class Pictures(unittest.TestCase):
    def test_every_state(self):
        for name, flt in EVERY:
            with self.subTest(name=name, flt=flt):
                text = ET.tostring(draw(name, flt), encoding="unicode")
                self.assertNotRegex(text, r"NaN|nan\b|None|\binf\b")
                for side in re.findall(r' (?:width|height|r)="([^"%]+)"', text):
                    self.assertGreaterEqual(float(side), 0)
                ids = set(re.findall(r' id="([^"]+)"', text))
                self.assertLessEqual(set(re.findall(r'href="#([^"]+)"', text)), ids, "a flap without its letter")

    def test_pictures_stay_short(self):
        for name, flt in EVERY:
            for theme in system.THEMES:
                self.assertLessEqual(len(ENGINE.run(f"[{name}]", flt | {("Theme", "Theme"): {theme}})), 28000, (name, flt))

    def test_both_themes(self):
        self.assertEqual(set(system.TOKENS["Light"]), set(system.TOKENS["Dark"]))
        for name, dax in screens.CARDS.items():
            self.assertLessEqual(set(re.findall(r"var\(--([a-z][\w-]+)\)", dax)), set(system.TOKENS["Light"]), name)
        for hue in ("flap", "flap-hi", "pit", "letter", "yellow", "red"):  # the board is the same object by day and by night
            self.assertEqual(system.TOKENS["Light"][hue], system.TOKENS["Dark"][hue])


class Board(unittest.TestCase):
    def test_figures(self):
        for flt in STATES[month]:
            span = SPAN[next(iter(flt[W]))] if W in flt else (1, 30)
            rows = board_rows("Card board figures", flt)
            self.assertEqual(len(rows), 7)
            for code, row in zip([*CODES, None], rows):
                f, ok, seats, people, missed = (total(i, code, *span) for i in (2, 3, 4, 5, 7))
                tenths = lambda a, b: int(1000 * a / b + .5 + 1e-9)
                want = f"{f:3}{tenths(ok, f):4}{tenths(people, seats):3}{f - ok:3}{missed:3}".replace(" ", "_")
                self.assertEqual(row, want, (code, flt))

    def test_words(self):
        for flt in STATES[month]:
            span = SPAN[next(iter(flt[W]))] if W in flt else (1, 30)
            rows = board_rows("Card board words", flt)
            for code, row in zip([*CODES, None], rows):
                rate = total(3, code, *span) / total(2, code, *span)
                name = CITY[code] if code else "All routes"
                self.assertEqual(row, name.upper().replace(" ", "_").ljust(10, "_") + ("ON_TIME" if rate >= .85 else "WATCH__" if rate >= .8 else "DELAYED"), (code, flt))

    def test_starts_from_the_month(self):
        """A choice of days shows the figures of the month first. Without a choice the board opens blank."""
        self.assertFalse([u for g in draw("Card board figures", {}).iter(NS + "g") if g.get("class") == "o" for u in g.iter(USE)])
        old = [g for g in draw("Card board figures", mix(w="08-14")).iter(NS + "g") if g.get("class") == "o"]
        self.assertEqual("".join(next(u.get("href")[2:] for u in c.iter(USE) if u.get("href").startswith("#B")) for c in old[0])[:3], "180")

    def test_only_the_chosen_route_turns(self):
        moving = [g for g in draw("Card board figures", mix(r="CMN-MAD")).iter(NS + "g") if (g.get("class") or "").startswith("m ")]
        self.assertLessEqual(len(moving), 16)
        self.assertGreater(len(moving), 8)

    def test_late_plate_and_seats(self):
        for flt in STATES[month]:
            span = SPAN[next(iter(flt[W]))] if W in flt else (1, 30)
            route = next(iter(flt[R])) if R in flt else None
            self.assertEqual(len(href(draw("Card late flights", flt), "f")), total(2, None, *span) - total(3, None, *span))
            seats = [g for g in draw("Card seats", flt).iter(NS + "g") if "--letter" in (g.get("style") or "")]
            self.assertEqual(len(href(seats[0], "s")), int(100 * total(5, route, *span) / total(4, route, *span) + .5), flt)

    def test_clock(self):
        for flt in STATES[month]:
            span = SPAN[next(iter(flt[W]))] if W in flt else (1, 30)
            route = next(iter(flt[R])) if R in flt else None
            turns = [float(m) for m in re.findall(r"rotate\(([\d.]+)\)", ET.tostring(draw("Card clock", flt), encoding="unicode"))]
            self.assertIn(round(3.6 * round(100 * total(3, route, *span) / total(2, route, *span), 1), 1), [round(t, 1) for t in turns])

    def test_headline(self):
        self.assertIn("The network: 83.7% on time, 1.3 points under the line", said("Card headline", {}))
        self.assertIn("Without Paris, the other five routes reach 87.3%", said("Card headline", {}))
        self.assertIn("46 of the 103 late flights and 415 of the 846 missed connections in November.", said("Card headline", mix(r="CMN-CDG")))
        for flt in STATES[month]:
            text = said("Card headline", flt)
            self.assertIn("from" if W in flt else "in November", text)
            self.assertIn(CITY[next(iter(flt[R]))] if R in flt else "The network", text)

    def test_taken_out(self):
        for flt in STATES[month]:
            span = SPAN[next(iter(flt[W]))] if W in flt else (1, 30)
            rest = {c: (total(3, None, *span) - total(3, c, *span)) / (total(2, None, *span) - total(2, c, *span)) for c in CODES}
            code = next(iter(flt[R])) if R in flt else max(rest, key=rest.get)
            text = said("Card without", flt)
            self.assertIn(f"Without {CITY[code]}", text)
            a, b = (int(1000 * v + .5 + 1e-9) / 10 for v in (total(3, None, *span) / total(2, None, *span), rest[code]))  # halves go up, as in DAX
            self.assertIn("does not move" if a == b else f"{abs(b - a):.1f} points {'better' if b > a else 'worse'}", text)


class Days(unittest.TestCase):
    def test_one_flap_one_flight(self):
        self.assertEqual(sum(n for _, n in days.DAILY) * 30, total(2))
        self.assertEqual(dict(days.DAILY), {r[0]: r[2] for r in report.v1.ROUTES})
        for r in ROUTE:
            self.assertEqual(len(href(draw("Card wall", mix(r=r)), "f")), total(2) - total(3))

    def test_flaps_stand_on_their_day(self):
        found = sorted((round(float(u.get("x"))), float(u.get("y"))) for u in href(draw("Card wall", {}), "f"))
        want = sorted((days.STEP * (r[0].day - 1), days.BANDS[r[1]] - days.CASE[1] + days.FP * r[2] - days.FP * k) for r in ROWS for k in range(1, r[2] - r[3] + 1))
        self.assertEqual(found, want)

    def test_worst_run(self):
        self.assertIn("29 of the 103 late flights in four days 12 to 15 November. On the other 26 days, the network ran 86.4% on time", said("Card days headline", {}))
        for r in ROUTE:
            late = [total(2, r, d, d) - total(3, r, d, d) for d in range(1, 31)]
            runs = [sum(late[i:i + 4]) for i in range(27)]
            first = runs.index(max(runs)) + 1
            text = said("Card days headline", mix(r=r))
            self.assertIn(f"{max(runs)} of ", text)
            self.assertIn(f"{first} to {first + 3} November", text)
            self.assertIn(f"{100 - 100 * (sum(late) - max(runs)) / (total(2, r) * 26 / 30):.1f}%", text)

    def test_day(self):
        for r, d in itertools.product(ROUTE, range(1, 31)):
            f, late, c, g = total(2, r, d, d), total(2, r, d, d) - total(3, r, d, d), total(8, r, d, d), total(9, r, d, d)
            text, unit = said("Card days headline", mix(r=r, d=d)), said("Card day unit", mix(r=r, d=d))
            self.assertIn(f" {d} November: ", text)
            self.assertIn(f"{late} of {f} " if late else "on time", text)
            self.assertIn(f"{c:,} MAD, {c / g:.1f} times" if c else "No delay cost", text)
            self.assertIn(f"{c:,}", unit)
        self.assertIn("Saturday 14 November: 9 of 21 flights late", said("Card days headline", mix(d=14)))

    def test_sheet(self):
        for r in ROUTE:
            rates = [total(3, r, d, d) / total(2, r, d, d) for d in range(1, 31)]
            text = words(draw("Card sheet", mix(r=r)))
            self.assertEqual([int(t) for t in text[30:36:2]], [sum(x >= .85 for x in rates), sum(.8 <= x < .85 for x in rates), sum(x < .8 for x in rates)], r)


class Cost(unittest.TestCase):
    def after(self, code, goal):
        f, ok, c = (total(i, code) for i in (2, 3, 8))
        late, may = f - ok, f * (1 - goal)
        return int(c * may / late / 1000 + .5 + 1e-9) * 1000 if late > may + 1e-9 else c

    def test_lines(self):
        """White up to the budget, red past it, hollow for what the goal saves."""
        for flt in STATES[cost]:
            goal, root = dict(cost.GOALS)[next(iter(flt[G]))], draw("Card lines", flt)
            white = red = hollow = 0
            for c in CODES:
                n, was, limit = (round(v / cost.UNIT + 1e-9) for v in (self.after(c, goal), total(8, c), 0))
                limit = total(9, c) // cost.UNIT
                white, red, hollow = white + min(n, limit), red + max(0, n - limit), hollow + was - n
            self.assertEqual((len(href(root, "a")), len(href(root, "r")), len(href(root, "h"))), (white, red, hollow), flt)

    def test_counter(self):
        for flt in STATES[cost]:
            goal, route = dict(cost.GOALS)[next(iter(flt[G]))], next(iter(flt[R])) if R in flt else None
            value = sum(self.after(c, goal) for c in ([route] if route else CODES))
            group = next(g for g in draw("Card counter", flt) if g.tag == NS + "g")
            got = letters(group)
            self.assertEqual("".join(got.get(i, "_") for i in range(1, 8)), str(value).rjust(7, "_"), flt)
            gap = value - total(9, route)
            if goal == 0:
                want = f"{CITY[route]}: {abs(gap):,} MAD {'over' if gap > 0 else 'under'} its delay budget" if route else f"{abs(gap):,} MAD {'more' if gap > 0 else 'less'} than planned"
                self.assertIn(want, said("Card cost headline", flt))

    def test_counter_starts_from_the_last_question(self):
        """A goal starts from the same choice as flown, a route from the whole network."""
        for flt, want in ((mix(r="CMN-CDG", g="85%"), "1073000"), (mix(r="CMN-CDG", g="As flown"), "2550000"), (mix(g="90%"), "2550000")):
            old = next(g for g in draw("Card counter", flt).iter(NS + "g") if g.get("class") == "o")
            self.assertEqual("".join(u.get("href")[2:] for u in old.iter(USE) if u.get("href").startswith("#B")), want)

    def test_running_total(self):
        for r in ROUTE:
            red = [d for d in range(1, 31) if total(8, r, 1, d) > total(9, r, 1, d)]
            text = said("Card running", mix(r=r))
            self.assertEqual(ET.tostring(draw("Card running", mix(r=r)), encoding="unicode").count("fill:var(--red)"), len(red))
            self.assertIn("never over" if not red else "over every day" if len(red) == 30 else f"over on {len(red)} day", text)
        self.assertIn("The network: over on 16 days, back under on the 28th", said("Card running", {}))

    def test_late_flights_at_goal(self):
        """The plate prints whole flights, rounded once, and says about when it rounded. The cost does not move."""
        for flt in STATES[cost]:
            goal, route = dict(cost.GOALS)[next(iter(flt[G]))], next(iter(flt[R])) if R in flt else None
            codes = [route] if route else CODES
            late = total(2, route) - total(3, route)
            left = round(sum(min(total(2, c) - total(3, c), total(2, c) * (1 - goal)) for c in codes), 6)
            whole = int(left + .5)
            want = "85% is the line" if not goal else "No late flight to take out." if left == late else "Less than one late flight to take out" if whole == late else f"fall from {late} to {'' if whole == left else 'about '}{whole}, computed"
            self.assertIn(want, said("Card goal", flt), flt)
        self.assertIn("Late flights fall from 103 to about 83, computed route by route.", said("Card goal", mix(g="85%")))
        self.assertIn("2,071,000 MAD", said("Card goal", mix(g="85%")))
        self.assertIn("saves 479,000 MAD", said("Card cost headline", mix(g="85%")))

    def test_headline(self):
        self.assertIn("Delay cost 96,000 MAD less than planned Paris alone went 317,000 MAD over. The other five routes stayed 413,000 MAD under.", said("Card cost headline", {}))


class WholeCounts(unittest.TestCase):
    """Flights, passengers, seats and connections are whole. A decimal is a share, points, a ratio or a labelled average."""
    ALLOWED = re.compile(r"\d\.\d+(?:%| points?\b| times\b| a day\b)")

    def test_no_choice_prints_a_fraction(self):
        every_day = [(name, mix(r=r, d=d)) for name in days.CARDS if "hall" not in name for r in ROUTE for d in range(1, 31)]
        for name, flt in EVERY + every_day:
            for line in words(draw(name, flt)):
                self.assertNotRegex(self.ALLOWED.sub("", line), r"\d\.\d", (name, flt))
                if " a day" in line and re.search(r"\d\.\d", line):
                    self.assertIn("on average", line)

    def test_tables_charts_and_acceptance(self):
        files = [f.read_text() for f in (ROOT / "sample/OpsSampleV2").rglob("*.tmdl")]
        decimals = [m for f in files for m in re.findall(r"measure '?([^'=\n]+?)'? =(?:(?!\n\t(?:measure|column|partition)).)*?formatString: (0\.0[^\n]*)", f, re.S)]
        self.assertEqual({f for _, f in decimals}, {"0.0%"}, decimals)
        for name in ("Flights", "Passengers", "Missed connections"):
            self.assertEqual(report.FIGURES[name][1], "#,0")
        self.assertTrue(all(isinstance(want, int) for _, _, want in report.CHECKS))
        for p in (ROOT / "sample/OpsSampleV2").rglob("visual.json"):  # alt texts and titles
            self.assertNotRegex(p.read_text(), r"\d\.\d+ (?:late |missed )?(?:flights?|passengers?|seats?|connections?)\b")


class Report(unittest.TestCase):
    def test_same_measures_as_v1(self):
        for name, pair in report.FIGURES.items():
            self.assertEqual(pair, report.v1.MEASURES["Operations"][name])
        for name, i in (("Flights", 2), ("Passengers", 5), ("Missed connections", 7), ("Delay cost", 8), ("Delay budget", 9)):
            self.assertEqual(ENGINE.run(f"[{name}]"), total(i))

    def test_pages(self):
        pages = screens.pages(report.MODEL, {"width": 1440, "height": 900, "margin": 16, "gap": 16}, {})
        self.assertEqual([p.name for p in pages], flaps.NAMES)
        for p in pages:
            self.assertLessEqual(len(p.visuals), 14)
            self.assertLessEqual({v["visual"]["visualType"] for v in p.visuals}, {"image", "pageNavigator", "advancedSlicerVisual", "tableEx", "columnChart"})

    def test_design(self):
        found = check_design.inspect(ROOT / "sample/OpsSampleV2")
        self.assertFalse([f for f in found if f.level != "HINT"])


if __name__ == "__main__":
    unittest.main()
