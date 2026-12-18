"""Synthetic month for a Nouvelair concept report. Routes are published on nouvelair.com. Every figure is invented."""
import datetime as dt
import json
import math
import random
from pathlib import Path

MAP = json.loads((Path(__file__).parent / "map.json").read_text())  # Natural Earth 1:50m, public domain, equal-area projection
START, DAYS, SEATS_PER_FLIGHT = dt.date(2026, 11, 1), 30, 180
BASES = {"TUN": "Tunis", "MIR": "Monastir", "DJE": "Djerba"}
CITIES = {"CDG": "Paris", "LYS": "Lyon", "MRS": "Marseille", "NCE": "Nice", "BRU": "Brussels", "GVA": "Geneva", "FRA": "Frankfurt", "MUC": "Munich", "MXP": "Milan", "MAD": "Madrid",
          "LGW": "London", "IST": "Istanbul", "ALG": "Algiers", "CMN": "Casablanca", "DUS": "Düsseldorf", "HAJ": "Hanover", "NTE": "Nantes"}
# route: flights a day, chance that a normal day's flight is late
ROUTES = {"TUN-CDG": (4, .24), "TUN-LYS": (2, .12), "TUN-MRS": (2, .10), "TUN-NCE": (2, .08), "TUN-BRU": (1, .10), "TUN-GVA": (1, .05), "TUN-FRA": (1, .13), "TUN-MUC": (1, .06), "TUN-MXP": (1, .12), "TUN-MAD": (1, .09),
          "TUN-LGW": (1, .17), "TUN-IST": (1, .14), "TUN-ALG": (2, .07), "TUN-CMN": (1, .08), "MIR-CDG": (2, .15), "MIR-LYS": (1, .07), "MIR-NCE": (1, .06), "MIR-FRA": (1, .10), "MIR-DUS": (1, .11), "MIR-HAJ": (1, .05),
          "DJE-CDG": (2, .16), "DJE-LYS": (1, .09), "DJE-MRS": (1, .07), "DJE-NTE": (1, .05)}
# Label offset and anchor for each city, set by hand so no name covers a route.
LABELS = {"Paris": (-9, -8, "end"), "Lyon": (-10, 5, "end"), "Marseille": (-10, 13, "end"), "Nice": (9, 13, "start"), "Brussels": (-10, 5, "end"), "Geneva": (10, 3, "start"), "Frankfurt": (10, -3, "start"), "Munich": (10, 4, "start"), "Milan": (10, 4, "start"),
          "Madrid": (-10, 4, "end"), "London": (-9, -8, "end"), "Istanbul": (11, 4, "start"), "Algiers": (-10, -8, "end"), "Casablanca": (-10, 5, "end"), "Düsseldorf": (10, 1, "start"), "Hanover": (10, -3, "start"), "Nantes": (-10, 4, "end")}


def routes():
    seen, out = set(), []
    for i, code in enumerate(sorted(ROUTES, key=lambda r: (-ROUTES[r][0], r)), 1):
        base, city = BASES[code[:3]], CITIES[code[4:]]
        (x1, y1), (x2, y2) = MAP["at"][base], MAP["at"][city]
        far = math.hypot(x2 - x1, y2 - y1)
        bend = .16 * (1 if x2 < x1 else -1) * far  # arcs lean outward, away from the straight line north
        cx, cy = (x1 + x2) / 2 + bend * (y2 - y1) / far, (y1 + y2) / 2 - bend * (x2 - x1) / far
        dx, dy, anchor = LABELS[city]
        out.append((code, city, base, i, x1, y1, round(cx, 1), round(cy, 1), x2, y2, round(x2 + dx, 1), round(y2 + dy, 1), anchor, int(city not in seen), round(far)))
        seen.add(city)
    return out


def daily():
    rng, rows = random.Random(1989), []
    for d in range(DAYS):
        day = START + dt.timedelta(d)
        storm = .3 if d in (11, 12, 13) else 0
        busy = .05 if day.weekday() in (4, 5, 6) else 0
        for code, (flights, late) in ROUTES.items():
            on_time = sum(rng.random() >= late + storm for _ in range(flights))
            seats = flights * SEATS_PER_FLIGHT
            people = round(seats * min(.99, rng.gauss(.79 + busy, .06)))
            rows.append((day, code, flights, on_time, seats, people, round(people * rng.gauss(.93, .04))))
    return rows


HOURS = {"CDG": 150, "LYS": 115, "MRS": 95, "NCE": 85, "BRU": 165, "GVA": 110, "FRA": 150, "MUC": 130, "MXP": 100, "MAD": 130, "LGW": 170, "IST": 160, "ALG": 75, "CMN": 165, "DUS": 165, "HAJ": 175, "NTE": 160}
# One aircraft a line: first departure, then each round trip and the minutes planned on the ground before every later flight. 45 minutes is the shortest turn.
LINES = [("Aircraft 1", "TUN", 375, ["CDG", "MRS", "NCE"], [55, 70, 60, 65, 55]), ("Aircraft 2", "TUN", 400, ["LGW", "CDG"], [60, 80, 60]), ("Aircraft 3", "TUN", 420, ["LYS", "IST"], [50, 60, 55]),
         ("Aircraft 4", "MIR", 390, ["CDG", "NCE", "LYS"], [50, 55, 50, 60, 50]), ("Aircraft 5", "MIR", 450, ["DUS", "FRA"], [65, 95, 60]), ("Aircraft 6", "DJE", 410, ["CDG", "MRS"], [55, 75, 55])]


def legs():
    rng, out = random.Random(7), []
    for at, (name, base, clock, trips, ground) in enumerate(LINES, 1):
        pairs = [p for c in trips for p in ((base, c), (c, base))]
        spare = 0
        for i, (a, b) in enumerate(pairs):
            if i:
                clock += ground[i - 1]
                spare += ground[i - 1] - 45
            length = HOURS[b if a == base else a] + (20 if base == "DJE" else 0)
            out.append((f"{name} flight {i + 1}", name, at, BASES[base], i + 1, a, b, clock, length, spare, round(180 * rng.uniform(.72, .96))))
            clock += length
        assert clock < 24 * 60, name
    return out


def seats():
    rng, out = random.Random(320), []
    for row in range(1, 31):
        for slot, letter in enumerate("ABCDEF"):
            position = ("Window", "Middle", "Aisle", "Aisle", "Middle", "Window")[slot]
            odds = {"Window": .88, "Aisle": .85, "Middle": .67}[position] + (.05 if row <= 5 else 0) - (.13 if row >= 26 else 0)
            sold = min(30, max(0, round(30 * rng.gauss(odds, .07))))
            out.append((f"{row}{letter}", row, position, 30, sold, round(sold * 310 * rng.gauss(1, .06)), round(30 * .8 * 310), len(out)))
    return out


TABLES = {
    "Daily": ([("Date", "dateTime"), ("Route", "string"), ("Flights flown", "int64"), ("Flights on time", "int64"), ("Seats", "int64"), ("Passengers carried", "int64"), ("Passengers last year", "int64")], daily()),
    "Route": ([("Route", "string"), ("City", "string"), ("Base", "string"), ("Order", "int64"), *((c, "double") for c in ("Base x", "Base y", "Bend x", "Bend y", "City x", "City y", "Label x", "Label y")), ("Anchor", "string"), ("Named", "int64"), ("Distance", "int64")], routes()),
    "Calendar": ([("Date", "dateTime")], [(START + dt.timedelta(i),) for i in range(DAYS)]),
    "Legs": ([("Flight", "string"), ("Line", "string"), ("Line order", "int64"), ("Base", "string"), ("Leg", "int64"), ("From", "string"), ("To", "string"), ("Departs", "int64"), ("Minutes", "int64"), ("Recovered", "int64"), ("Passengers", "int64")], legs()),
    "Delay": ([("Minutes", "int64")], [(m,) for m in range(0, 105, 15)]),
    "Seats": ([("Seat", "string"), ("Row", "int64"), ("Position", "string"), ("Days offered", "int64"), ("Days sold", "int64"), ("Revenue TND", "int64"), ("Target TND", "int64"), ("Plan order", "int64")], seats()),
    "Desk": ([("Id", "int64")], [(1,)]),
}
RELATIONSHIPS = [("Daily", "Route", "Route"), ("Daily", "Calendar", "Date")]
