"""Generate the synthetic operations sample as an editable PBIP. Run: python3 sample/build.py"""
import datetime as dt
import hashlib
import json
import re
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "powerbi-motion/assets/desk"))
import desk  # noqa: E402
import desk_pages  # noqa: E402
import frame  # noqa: E402
import native  # noqa: E402
import system  # noqa: E402

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "powerbi-motion"
OUT = HERE / "OpsSample"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
ROUTES = [("CMN-CDG", "Europe", 6, 180), ("CMN-JFK", "Americas", 2, 302), ("CMN-DKR", "Africa", 3, 174),
          ("CMN-MAD", "Europe", 4, 174), ("CMN-RAK", "Domestic", 5, 70), ("CMN-DXB", "Middle East", 1, 302)]
# City, bend of its curve and label position on the map. Cities and country outlines come from land.json, so they match the projection.
PLACES = {"CMN-CDG": ("Paris", 405, 170, 484, 96), "CMN-MAD": ("Madrid", 450, 222, 462, 172), "CMN-DXB": ("Dubai", 610, 320, 712, 140),
          "CMN-JFK": ("New York", 300, 95, 20, 108), "CMN-RAK": ("Marrakech", 421, 242, 268, 238), "CMN-DKR": ("Dakar", 345, 290, 224, 340)}
START, DAYS = dt.date(2026, 11, 1), 30

BOOKED = "Connections[Connecting passengers]"
# table: {measure: (DAX, format string or None)}
MEASURES = {
    "Operations": {
        "Flights": ("SUM ( Operations[Flights operated] )", "#,0"),
        "Passengers": ("SUM ( Operations[Passengers carried] )", "#,0"),
        "Passengers LY": ("SUM ( Operations[Passengers last year] )", "#,0"),
        "Load factor": ("DIVIDE ( [Passengers], SUM ( Operations[Seats] ) )", "0.0%"),
        "On-time rate": ("DIVIDE ( SUM ( Operations[Flights on time] ), [Flights] )", "0.0%"),
        "Missed connections": ("SUM ( Operations[Connections missed] )", "#,0"),
        "Delay cost": ("SUM ( Operations[Delay cost MAD] )", "#,0"),
        "Delay budget": ("SUM ( Operations[Delay budget MAD] )", "#,0"),
        "Card load factor": ('KR.Progress ( "Load factor", [Load factor], "ring", "Passengers / seats", [UI Theme] )', None),
        "Card passengers": ('KR.KpiVariance ( "Passengers", [Passengers], [Passengers LY], "#,0", TRUE (), "vs same days last year", [UI Theme] )', None),
        "Card punctuality": ('KR.Status ( "On-time rate", [On-time rate], 0.85, 0.80, "0.0%", "On track|Watch|Action needed|No data", "Watch at 85%, act at 80%", [UI Theme] )', None),
        "Card missed connections": ("KR.Sparkline ( \"Missed connections\", [Missed connections], 'Calendar'[Date], [Missed connections], \"#,0\", \"Daily trend, scaled min to max\", [UI Theme] )", None),
        "Card delay cost": ('KR.TargetBar ( "Delay cost (MAD)", [Delay cost], [Delay budget], "#,0", FALSE (), "Tick marks the budget", [UI Theme] )', None),
    },
    # The hold applies to every selected departure. Every figure shows what the hold costs as well as what it saves.
    "Departures": {
        "Selected hold": ("SELECTEDVALUE ( Hold[Minutes], 0 )", "0"),
        "Connecting passengers": (f"SUM ( {BOOKED} )", "#,0"),
        "Missed at hold": (f"VAR __h = [Selected hold] RETURN IF ( ISBLANK ( [Connecting passengers] ), BLANK (), COALESCE ( SUMX ( FILTER ( Connections, Connections[Minutes short] > __h ), {BOOKED} ), 0 ) )", "#,0"),
        "Missed without hold": ("CALCULATE ( [Missed at hold], Hold[Minutes] = 0 )", "#,0"),
        "Connections protected": ("DIVIDE ( [Connecting passengers] - [Missed at hold], [Connecting passengers] )", "0.0%"),
        "Passengers delayed": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, IF ( __h = 0, 0, Departures[Onboard] + IF ( __h > Departures[Buffer minutes], Departures[Downstream passengers], 0 ) ) )", "#,0"),
        "Rebooking cost": (f"VAR __h = [Selected hold] RETURN SUMX ( FILTER ( Connections, Connections[Minutes short] > __h ), {BOOKED} * RELATED ( Departures[Rebooking MAD] ) )", "#,0"),
        "Holding cost": ("VAR __h = [Selected hold] RETURN SUMX ( Departures, __h * ( Departures[Hold MAD per minute] + Departures[Onboard] * Departures[Delay MAD per passenger minute] ) + MAX ( 0, __h - Departures[Buffer minutes] ) * Departures[Downstream passengers] * Departures[Delay MAD per passenger minute] )", "#,0"),
        "Disruption cost": ("[Rebooking cost] + [Holding cost]", "#,0"),
        "Cost without hold": ("CALCULATE ( [Disruption cost], Hold[Minutes] = 0 )", "#,0"),
        "Lowest cost": ("MINX ( ALL ( Hold[Minutes] ), [Disruption cost] )", "#,0"),
        "Lowest-cost hold": ("MINX ( TOPN ( 1, ALL ( Hold[Minutes] ), [Disruption cost], ASC, Hold[Minutes], ASC ), Hold[Minutes] )", "0"),
        "Connection outcome": ('IF ( ISBLANK ( [Connecting passengers] ), BLANK (), IF ( [Missed at hold] = 0, "Protected", "Misses" ) )', None),
        "Hold headline": ('VAR __h = [Selected hold] VAR __change = [Disruption cost] - [Cost without hold] RETURN IF ( __h = 0, "Leaving on time costs " & FORMAT ( [Disruption cost], "#,0", "en-US" ) & " MAD.", "Holding " & __h & " min costs " & FORMAT ( ABS ( __change ), "#,0", "en-US" ) & " MAD " & IF ( __change > 0, "more", "less" ) & " than leaving on time." ) & " Lowest cost: " & [Lowest-cost hold] & " min."', None),
        "Card connections protected": ('KR.Progress ( "Connections protected", [Connections protected], "ring", "Share of connecting guests", [UI Theme] )', None),
        "Card missed at hold": ('KR.KpiVariance ( "Missed connections", [Missed at hold], [Missed without hold], "#,0", FALSE (), "vs leaving on time", [UI Theme] )', None),
        "Card passengers delayed": ('KR.Status ( "Passengers delayed", [Passengers delayed], 1, SUM ( Departures[Onboard] ) + 1, "#,0", "None|Held flight only|Later flights too|No data", "Caused by the hold", [UI Theme] )', None),
        "Card disruption cost": ('KR.KpiVariance ( "Disruption cost (MAD)", [Disruption cost], [Cost without hold], "#,0", FALSE (), "vs leaving on time", [UI Theme] )', None),
        "Card cost above best": ('KR.Status ( "Cost above best hold (MAD)", [Disruption cost] - [Lowest cost], 1, 25000, "#,0", "Lowest cost|Near the best|Costly|No data", "Costly from 25,000 MAD", [UI Theme] )', None),
    },
    "Connections": {  # one value per connecting flight, for the Flight Deck visual
        "Deck booked": ("MAXX ( Connections, RELATED ( Departures[Onboard] ) )", "#,0"),
        "Deck next flight": ("MAXX ( Connections, RELATED ( Departures[Downstream passengers] ) )", "#,0"),
        "Deck buffer": ("MAXX ( Connections, RELATED ( Departures[Buffer minutes] ) )", "#,0"),
        "Deck rebooking": ("MAXX ( Connections, RELATED ( Departures[Rebooking MAD] ) )", "#,0"),
        "Deck hold per minute": ("MAXX ( Connections, RELATED ( Departures[Hold MAD per minute] ) )", "#,0"),
        "Deck delay per passenger": ("MAXX ( Connections, RELATED ( Departures[Delay MAD per passenger minute] ) )", "#,0"),
        "Deck minutes short": ("MAXX ( Connections, Connections[Minutes short] )", "#,0"),
        "Deck hold": ("IF ( NOT ISBLANK ( [Connecting passengers] ), [Selected hold] )", "0"),
        "Deck seat plan": ('IF ( NOT ISBLANK ( [Connecting passengers] ), CONCATENATEX ( ALL ( Seats ), Seats[Seat] & ":" & ROUND ( 100 * DIVIDE ( Seats[Days sold], Seats[Days offered] ), 0 ), " " ) )', None),
    },
    "Seats": {
        "Seat count": ("COUNTROWS ( Seats )", "#,0"),
        "Seat occupancy": ("DIVIDE ( SUM ( Seats[Days sold] ), SUM ( Seats[Days offered] ) )", "0.0%"),
        "Seat revenue": ("SUM ( Seats[Revenue MAD] )", "#,0"),
        "Seat revenue target": ("SUM ( Seats[Target MAD] )", "#,0"),
        "Revenue per day sold": ("DIVIDE ( [Seat revenue], SUM ( Seats[Days sold] ) )", "#,0"),
        "Revenue vs target": ("DIVIDE ( [Seat revenue], [Seat revenue target] )", "0.0%"),
        "Weak seats": ("IF ( ISBLANK ( [Seat count] ), BLANK (), COALESCE ( COUNTROWS ( FILTER ( Seats, Seats[Days sold] < 0.6 * Seats[Days offered] ) ), 0 ) )", "#,0"),
        "Card seat occupancy": ('KR.Progress ( "Seat occupancy", [Seat occupancy], "ring", "Days sold / days offered", [UI Theme] )', None),
        "Card seat revenue": ('KR.TargetBar ( "Seat revenue (MAD)", [Seat revenue], [Seat revenue target], "#,0", TRUE (), "Tick marks the target", [UI Theme] )', None),
        "Card revenue per day": ('KR.KpiVariance ( "Revenue per day sold (MAD)", [Revenue per day sold], DIVIDE ( [Seat revenue target], 0.8 * SUM ( Seats[Days offered] ) ), "#,0", TRUE (), "vs plan at 80% occupancy", [UI Theme] )', None),
        "Card occupancy by row": ('KR.Sparkline ( "Occupancy by row", [Seat occupancy], Seats[Row], [Seat occupancy], "0.0%", "Front to back, scaled min to max", [UI Theme] )', None),
        "Card weak seats": ('KR.Status ( "Weak seats", [Weak seats], 0.1 * [Seat count], 0.2 * [Seat count], "#,0", "Few|Watch|Many|No data", "Sold under 60% of days", [UI Theme] )', None),
    },
}
MEASURES["Desk"] = {k: (v, None) for k, v in {**frame.CARDS, **desk.CARDS, **desk_pages.CARDS}.items()}
MEASURES["Desk"] |= {**{k: (v, None) for k, v in native.COLORS.items()},
                    "Cabin plan": ('IF ( SELECTEDVALUE ( Seats[Plan order] ) = CALCULATE ( MIN ( Seats[Plan order] ), ALLSELECTED ( Seats ) ), CONCATENATEX ( ALL ( Seats ), Seats[Seat] & ":" & ROUND ( 100 * DIVIDE ( Seats[Days sold], Seats[Days offered] ), 0 ), " " ) )', None),
                    **{k: (f"[{v}]", "0") for k, v in (("Bar sold", "Seat occupancy"), ("Bar short", "Deck minutes short"), ("Bar saving", "Hold saving"))},  # a table cannot show one measure as number and as bar
                    "Passenger growth": ("DIVIDE ( [Passengers], [Passengers LY] ) - 1", "+0.0%;-0.0%"), "Revenue gap": ("[Seat revenue] - [Seat revenue target]", "#,0"), "Hold saving": ("[Cost without hold] - [Lowest cost]", "#,0"),
                    "Desk style": (system.style(), None), "Deck dark": ('IF ( NOT ISBLANK ( [Connecting passengers] ), IF ( SELECTEDVALUE ( Theme[Theme], "Light" ) = "Dark", 1, 0 ) )', "0")}
HOLDS = [(m,) for m in range(0, 45, 5)]
DEPARTURE_COLUMNS = [("Departure", "string"), ("Onboard", "int64"), ("Downstream passengers", "int64"), ("Buffer minutes", "int64"),
                     ("Rebooking MAD", "int64"), ("Hold MAD per minute", "int64"), ("Delay MAD per passenger minute", "int64"), ("Order", "int64")]
DEPARTURES = [("JFK 17:45", 266, 240, 15, 4200, 900, 2, 1), ("DKR 18:20", 141, 160, 20, 2600, 450, 2, 2),
              ("DXB 18:55", 251, 0, 60, 3400, 900, 2, 3), ("CDG 19:15", 152, 310, 10, 1500, 450, 2, 4)]
CONNECTION_COLUMNS = [("Inbound", "string"), ("Departure", "string"), ("Connecting passengers", "int64"), ("Minutes short", "int64"), ("Order", "int64")]
CONNECTIONS = [
    ("From CDG", "JFK 17:45", 14, 8), ("From MAD", "JFK 17:45", 9, 12), ("From RAK", "JFK 17:45", 6, 18),
    ("From TUN", "JFK 17:45", 5, 24), ("From LIS", "JFK 17:45", 4, 35),
    ("From BCN", "DKR 18:20", 7, 5), ("From FCO", "DKR 18:20", 5, 14), ("From BRU", "DKR 18:20", 3, 28),
    ("From AGA", "DXB 18:55", 11, 9), ("From DKR", "DXB 18:55", 8, 22), ("From ABJ", "DXB 18:55", 6, 33),
    ("From NDR", "CDG 19:15", 4, 6), ("From OUD", "CDG 19:15", 3, 16)]
CONNECTIONS = [(*c, sum(o[1] == c[1] and o[3] <= c[3] for o in CONNECTIONS)) for c in CONNECTIONS]  # order within the departure
SEAT_COLUMNS = [("Seat", "string"), ("Cabin", "string"), ("Row", "int64"), ("Position", "string"), ("Days offered", "int64"),
                ("Days sold", "int64"), ("Revenue MAD", "int64"), ("Target MAD", "int64"), ("Plan x", "int64"), ("Plan y", "int64"), ("Plan order", "int64")]


def card_names(table):
    return [n for n in MEASURES[table] if n.startswith("Card ")]


def seats():
    """302 schematic seats: 26 business (1-2-1) and 276 economy (3-3-3). Yields (letter slot, data row)."""
    rng = random.Random(787)

    def seat(row, letter, slot, cabin, position):
        fare = 24000 if cabin == "Business" else 4600
        odds = {"Window": 0.86, "Aisle": 0.84, "Middle": 0.66}[position] - (0.12 if row >= 36 else 0) + (0.05 if row in (10, 11) else 0)
        sold = min(30, max(0, round(30 * rng.gauss(odds, 0.07))))
        return slot, (f"{row}{letter}", cabin, row, position, 30, sold, round(sold * fare * rng.gauss(1, 0.06)), round(30 * 0.8 * fare))

    for row in range(1, 8):
        for letter, slot in ((("A", 0), ("E", 3.4), ("F", 4.6), ("K", 8)) if row < 7 else (("E", 3.4), ("F", 4.6))):
            yield seat(row, letter, slot, "Business", "Window" if letter in "AK" else "Aisle")
    for row in range(10, 41):
        for slot, letter in enumerate("ABCDEFHJK"):
            if row == 40 and letter in "ABC":
                continue
            yield seat(row, letter, slot, "Economy", {"A": "Window", "K": "Window", "B": "Middle", "E": "Middle", "J": "Middle"}.get(letter, "Aisle"))


COLUMNS = [("Date", "dateTime"), ("Route", "string"), ("Flights operated", "int64"), ("Flights on time", "int64"),
           ("Seats", "int64"), ("Passengers carried", "int64"), ("Passengers last year", "int64"),
           ("Connections missed", "int64"), ("Delay cost MAD", "int64"), ("Delay budget MAD", "int64")]
M_TYPES = {"double": "number", "dateTime": "date", "string": "text", "int64": "Int64.Type"}


def facts():
    rng, rows = random.Random(2026), []
    for d in range(DAYS):
        day = START + dt.timedelta(d)
        storm = 0.25 if 11 <= d <= 14 else 0
        for route, _, flights, seats in ROUTES:
            late = sum(rng.random() < 0.11 + storm + (0.06 if route == "CMN-CDG" else 0) for _ in range(flights))
            cap = flights * seats
            pax = round(cap * min(0.99, rng.gauss(0.81, 0.05)))
            rows.append((day, route, flights, flights - late, cap, pax, round(pax * rng.gauss(0.95, 0.04)),
                         sum(rng.randint(2, 14) for _ in range(late)), late * rng.randint(14, 34) * 1000, flights * 4200))
    return rows


q = lambda n: f"'{n}'" if not n.isalnum() else n


def literal(v):
    if isinstance(v, dt.date):
        return f"#date({v.year}, {v.month}, {v.day})"
    return json.dumps(v)


def check_names():
    """Power BI refuses a measure named like a column of its table, two measures with one name, and a measure used directly as a CALCULATE filter value."""
    seen = set()
    for table, ms in MEASURES.items():
        clash = {m.casefold() for m in ms} & {c.casefold() for c, _ in TABLES.get(table, ([], []))[0]} | {m.casefold() for m in ms} & seen
        bad = [m for m, (dax, _) in ms.items() if re.search(r"CALCULATE \((?:[^()]|\([^()]*\))*?\w+\[[^\]]+\] = \[[^\]@]+\]", dax)]
        if clash or bad:
            raise SystemExit(f"{table}: names used twice {sorted(clash)}, measures used as a filter value {bad}")
        seen |= {m.casefold() for m in ms}


def date_format(column):
    """Format of a date column in the model. The browser preview reads it here too, so both show the same text."""
    return "mmm" if column in ("Mois", "Month") else "d mmm"


def tmdl_table(name, columns, rows, measures=""):
    out = [f"table {q(name)}", ""]
    out += [measures] if measures else []
    for c, t in columns:
        out += [f"\tcolumn {q(c)}", f"\t\tdataType: {t}"]
        if t == "dateTime":
            out.append(f"\t\tformatString: {date_format(c)}")
        if t in ("int64", "double") and (name, c) not in VISIBLE_NUMBERS or c == "Shape":
            out.append("\t\tisHidden")
        out += ["\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}", ""]
    types = ", ".join(f'#"{c}" = {M_TYPES[t]}' for c, t in columns)
    body = ",\n".join("\t\t\t\t\t{" + ", ".join(map(literal, r)) + "}" for r in rows)
    out += [f"\tpartition {q(name)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
            f"\t\t\t\t\tSource = #table(type table [{types}], {{", body, "\t\t\t\t\t})", "\t\t\t\tin", "\t\t\t\t\tSource", ""]
    return "\n".join(out)


def measures_tmdl(items):
    out = []
    for name, (dax, fmt) in items.items():
        out.append(f"\tmeasure '{name}' = {dax}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        if name.startswith("Card "):
            out.append("\t\tdataCategory: ImageUrl")
        if name == "UI Theme":
            out.append("\t\tisHidden")
        out.append("")
    return "\n".join(out)


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def field(kind, entity, prop):
    return {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def projection(kind, entity, prop, active=False):
    p = {"field": field(kind, entity, prop), "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}
    return {**p, "active": True} if active else p


def measure(name):
    return projection("Measure", next(t for t, ms in MEASURES.items() if name in ms), name)


def title(text=None, bound=None):
    value = {"expr": measure(bound)["field"]} if bound else lit(f"'{text}'")
    return {"title": [{"properties": {"show": lit("true"), "text": value}}]}


class Page:
    """One report page. Every page shares the same header, selector and card positions."""

    def __init__(self, name, grid, question, caption):
        self.name, self.grid = name, grid
        self.id = hashlib.sha1(f"page {name}".encode()).hexdigest()[:20]
        self.m, self.gap = grid["margin"], grid["gap"]
        self.inner = grid["width"] - 2 * self.m
        self.visuals, self.interactions, self.background = [], [], None
        run = lambda t, size, weight: {"textRuns": [{"value": t, "textStyle": {"fontSize": size, "fontWeight": weight}}]}
        self.add("title", (self.m, 20, 780, 72), {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [run(question, "18pt", "bold"), run(caption, "11pt", "normal")]}}]},
            "visualContainerObjects": {"background": [{"properties": {"show": lit("false")}}]}})

    def add(self, key, box, visual):
        z = 1000 * (len(self.visuals) + 1)
        x, y, w, h = box
        name = hashlib.sha1(f"{self.name} {key}".encode()).hexdigest()[:20]
        self.visuals.append({"$schema": SCHEMA + "item/report/definition/visualContainer/2.9.0/schema.json", "name": name,
                             "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
                             "visual": {**visual, "drillFilterOtherVisuals": True}})
        return name

    def slicer(self, right, entity, prop, mode="Dropdown", single=False):
        """right = 0 is the last slot, 1 the slot before it."""
        x = self.m + (792 if right else 1044)
        objects = {"data": [{"properties": {"mode": lit(f"'{mode}'")}}]}
        if single:
            objects["selection"] = [{"properties": {"singleSelect": lit("true")}}]
        return self.add(f"slicer {prop}", (x, 20, 240 if right else self.inner - 1044, 72), {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [projection("Column", entity, prop, True)]}}}, "objects": objects})

    def cards(self, names, slots=5):
        # Reuse the skill's own image binding so the sample also tests that asset.
        card = json.loads((SKILL / "assets/card.visual.json").read_text())["visual"]
        w = (self.inner - (slots - 1) * self.gap) // slots
        for i, name in enumerate(names):
            v = json.loads(json.dumps(card))
            v["objects"]["image"][0]["properties"]["sourceField"] = {"expr": measure(name)["field"]}
            v["visualContainerObjects"]["general"] = [{"properties": {"altText": lit(f"'{name[5:].capitalize()}. The table on this page holds the detail.'")}}]
            self.add(name, (self.m + i * (w + self.gap), 104, w, 136), v)

    def chart(self, key, box, kind, category, measures, heading):
        return self.add(key, box, {
            "visualType": kind,
            "query": {"queryState": {"Category": {"projections": [projection("Column", *category, True)]},
                                     "Y": {"projections": [measure(n) for n in measures]}}},
            "visualContainerObjects": title(heading)})

    def table(self, box, columns, measures, **heading):
        return self.add("table", box, {
            "visualType": "tableEx",
            "query": {"queryState": {"Values": {"projections": [projection("Column", *c) for c in columns] + [measure(n) for n in measures]}}},
            "visualContainerObjects": title(**heading)})

    def halves(self):
        left = (self.inner - self.gap) // 2
        return (self.m, 252, left, 612), (self.m + left + self.gap, 252, self.inner - left - self.gap, 612)

    def files(self):
        page = {"$schema": SCHEMA + "item/report/definition/page/2.0.0/schema.json", "name": self.id, "displayName": self.name,
                "displayOption": "FitToPage", "height": self.grid["height"], "width": self.grid["width"]}
        if self.interactions:
            page["visualInteractions"] = [{"source": a, "target": b, "type": "NoFilter"} for a, b in self.interactions]
        if self.background:
            page["objects"] = {"background": [{"properties": {"color": {"solid": {"color": lit(f"'{self.background}'")}}, "transparency": lit("0D")}}]}
        yield f"{self.id}/page.json", page
        for v in self.visuals:
            yield f"{self.id}/visuals/{v['name']}/visual.json", v


def operations(grid):
    p = Page("Operations", grid, "Are we flying full, on time and within the delay budget?", "November 2026. Synthetic data for demonstration.")
    p.slicer(1, "Route", "Route")
    p.slicer(0, "Calendar", "Date", "Between")
    p.cards(card_names("Operations"))
    left, right = p.halves()
    p.chart("trend", left, "lineChart", ("Calendar", "Date"), ["On-time rate"], "On-time rate by day")
    p.table(right, [("Route", "Route")], ["Flights", "Passengers", "Load factor", "On-time rate", "Missed connections", "Delay cost", "Delay budget"], text="Route detail")
    return p


def hold(grid):
    p = Page("Hold decision", grid, "Should this departure wait for its connecting passengers?", "Pick a departure and a hold in minutes. Synthetic data and cost assumptions.")
    p.slicer(1, "Departures", "Departure", single=True)
    minutes = p.slicer(0, "Hold", "Minutes", single=True)
    p.cards(card_names("Departures"))
    left, right = p.halves()
    curve = p.chart("curve", left, "columnChart", ("Hold", "Minutes"), ["Rebooking cost", "Holding cost"], "Disruption cost by hold in minutes (MAD)")
    p.interactions.append((minutes, curve))  # keep the whole curve visible while the hold changes
    p.table(right, [("Connections", "Inbound"), ("Departures", "Departure"), ("Connections", "Minutes short")],
            ["Connecting passengers", "Connection outcome"], bound="Hold headline")
    return p


SEAT_MAP = "cabin787.topojson"
PACKED = HERE.parent / "build/visuals"
DECK_ROLES = {"People": "Connecting passengers", "MinutesShort": "Deck minutes short", "Booked": "Deck booked", "NextFlight": "Deck next flight", "Buffer": "Deck buffer",
              "Rebooking": "Deck rebooking", "HoldPerMinute": "Deck hold per minute", "DelayPerPassenger": "Deck delay per passenger", "Hold": "Deck hold", "SeatPlan": "Deck seat plan"}


def flight_deck(grid, guid):
    """Full-bleed page holding only the packaged custom visual."""
    p = Page("Flight deck", grid, "", "")
    p.visuals.clear()
    state = {r: {"projections": [projection("Column", "Connections", c, True)]} for r, c in (("Inbound", "Inbound"), ("Departure", "Departure"))}
    state.update({r: {"projections": [measure(m)]} for r, m in DECK_ROLES.items()})
    p.add("deck", (0, 0, grid["width"], grid["height"]), {"visualType": guid, "query": {"queryState": state},
          "visualContainerObjects": {"background": [{"properties": {"show": lit("false")}}], "title": [{"properties": {"show": lit("false")}}]}})
    return p


def seat_topology():
    """Cabin plan as TopoJSON, nose to the left. Coordinates sit within a few degrees of 0,0 so Mercator barely distorts them."""
    arcs, shapes, unit = [], [], 0.1
    for slot, row in seats():
        seat, cabin, number = row[:3]
        wide = cabin == "Business"
        x = (number - 1) * 1.7 if wide else 13 + (number - 10)
        y = 5 - (slot + (slot > 2.5) * 0.8 + (slot > 5.5) * 0.8)
        w, h = (1.3, 0.95) if wide else (0.78, 0.82)
        left, right, low, high = (round(v * unit, 4) for v in (x - 22, x - 22 + w, y - h / 2, y + h / 2))
        arcs.append([[left, low], [left, high], [right, high], [right, low], [left, low]])  # clockwise, as d3 expects
        shapes.append({"type": "Polygon", "arcs": [[len(arcs) - 1]], "properties": {"seat": seat, "cabin": cabin}})
    return {"type": "Topology", "objects": {"seats": {"type": "GeometryCollection", "geometries": shapes}}, "arcs": arcs}


def cabin(grid, colors):
    p = Page("Cabin", grid, "Which seats do we fail to sell?", "Schematic 302-seat cabin, nose on the left. Synthetic data for 30 days.")
    p.slicer(1, "Seats", "Cabin")
    p.slicer(0, "Seats", "Position")
    p.cards(card_names("Seats"))
    color = lambda v: {"color": lit(f"'{v}'")}
    # Structure copied from reports saved by Power BI: projectionEnum sits beside map, and the Value role drives the gradient.
    p.add("cabin", (p.m, 252, p.inner, 340), {
        "visualType": "shapeMap",
        "query": {"queryState": {"Category": {"projections": [projection("Column", "Seats", "Seat", True)]},
                                 "Value": {"projections": [measure("Seat occupancy")]},
                                 "Tooltips": {"projections": [measure("Seat revenue")]}}},
        "objects": {
            "shape": [{"properties": {
                "datasourceType": lit("'file_upload'"),
                "map": {"geoJson": {"type": lit("'packaged'"), "name": lit(f"'{SEAT_MAP}'"),
                                    "content": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": SEAT_MAP}}}}},
                "projectionEnum": lit("'mercator'")}}],
            "dataPoint": [{"properties": {"fillRule": {"linearGradient2": {
                "min": color(colors["Line"]), "max": color(colors["Accent"]),
                "nullColoringStrategy": {"strategy": lit("'noColor'")}}}}}]},
        "visualContainerObjects": title("Seat occupancy, darker sells better" if colors["Card"] == "#FFFFFF" else "Seat occupancy, brighter sells better")})
    p.table((p.m, 604, p.inner, 260), [("Seats", "Cabin"), ("Seats", "Position")],
            ["Seat count", "Seat occupancy", "Weak seats", "Seat revenue", "Seat revenue target", "Revenue vs target"], text="Cabin and position detail")
    return p


def build_edition(name, mode, deck=False, design=None, visuals=("cabin",), culture="en-US", data=("blue", "yellow", "sky", "red", "subtle", "ice")):
    """design: function (generator, grid, GUID of each custom visual) that returns the pages of a report with its own tables and measures.
    visuals are the custom visuals it embeds, possibly none. culture is the language of the model. data are the colour roles of the theme."""
    check_names()
    with tempfile.TemporaryDirectory() as tmp:
        pack = Path(tmp) / "pack"
        subprocess.run(["node", SKILL / "scripts/design.cjs", SKILL / "assets/design/brands.json", pack, "3" if deck == "desk" or design else "0"], check=True, stdout=subprocess.DEVNULL)
        tokens, grid, look = (json.loads((pack / f).read_text()) for f in ("tokens.json", "grid.json", f"{mode}.theme.json"))
        functions = (pack / "functions.tmdl").read_text()
    c = tokens[mode]
    theme = "|".join([c[k] for k in ("Card", "Ink", "Muted", "Line", "Accent", "Good", "Warning", "Bad")]
                     + [str(tokens["grid"]["radius"]), str(tokens["duration"]), tokens["font"], "en-US", "ltr"])
    target = HERE / name
    if target.exists():
        shutil.rmtree(target)

    def write(path, data):
        p = target / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data if isinstance(data, str) else json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    report, model, d = f"{name}.Report/", f"{name}.SemanticModel/", "item/report/definition/"
    write(f"{name}.pbip", {"$schema": SCHEMA + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                           "artifacts": [{"report": {"path": f"{name}.Report"}}], "settings": {"enableAutoRecovery": True}})
    write(report + "definition.pbir", {"$schema": SCHEMA + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                                       "datasetReference": {"byPath": {"path": f"../{name}.SemanticModel"}}})
    write(report + "definition/version.json", {"$schema": SCHEMA + d + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    if design:  # native visuals fall back to the theme, so it carries the report's own colours
        own = system.TOKENS["Light"]
        look = look | {"name": name, "dataColors": [own[k] for k in data], "foreground": own["ink"], "background": own["surface"], "tableAccent": own["blue"]}
    theme_file = f"{name if design else 'Desk' if deck == 'desk' else 'Atlas'}{mode}.json"
    packages, guids = [], {}
    if deck:
        for key in visuals if design else ("flightdeck", "cabin") if deck == "desk" else ("flightdeck",):
            source = next((PACKED / key / "dist/resources").glob("*.pbiviz.json"), None)
            if not source:
                raise SystemExit(f"Package the visual first: cd visuals && node build.cjs {key}")
            plugin = json.loads(source.read_text(encoding="utf-8"))
            guid, file = plugin["visual"]["guid"], source.name
            guids[key] = guid
            write(report + f"CustomVisuals/{guid}/package.json", {"version": plugin["visual"]["version"], "author": plugin["author"], "visual": plugin["visual"],
                  "resources": [{"resourceId": "rId0", "sourceType": 5, "file": f"resources/{file}"}], "metadata": {"pbivizjson": {"resourceId": "rId0"}}})
            write(report + f"CustomVisuals/{guid}/resources/{file}", source.read_text(encoding="utf-8"))
            packages.append({"name": guid, "type": "CustomVisual", "items": [{"name": file, "path": file, "type": "CustomVisualMetadata"}]})
    write(report + "definition/report.json", {
        "$schema": SCHEMA + d + "report/3.0.0/schema.json",
        "themeCollection": {"customTheme": {"name": theme_file, "type": "RegisteredResources",
                                            "reportVersionAtImport": {"visual": "2.9.0", "report": "3.0.0", "page": "2.0.0"}}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": theme_file, "path": theme_file, "type": "CustomTheme"},
                                        *([] if design else [{"name": SEAT_MAP, "path": SEAT_MAP, "type": "ShapeMap"}])]}, *packages]})
    write(report + "StaticResources/RegisteredResources/" + theme_file, look)
    if not design:
        write(report + "StaticResources/RegisteredResources/" + SEAT_MAP, json.dumps(seat_topology(), separators=(",", ":")))
    if design:
        pages = design(sys.modules[__name__], grid, guids)
    elif deck == "desk":
        here = sys.modules[__name__]
        pages = [desk.wait_page(here, grid, guids["flightdeck"]), *desk_pages.pages(here, grid, guids["cabin"])]
    else:
        pages = [*([flight_deck(grid, guids["flightdeck"])] if deck else []), operations(grid), hold(grid), cabin(grid, c)]
    write(report + "definition/pages/pages.json", {"$schema": SCHEMA + d + "pagesMetadata/1.0.0/schema.json",
                                                   "pageOrder": [p.id for p in pages], "activePageName": pages[0].id})
    for p in pages:
        for path, data in p.files():
            write(report + "definition/pages/" + path, data)

    used = {t: v for t, v in TABLES.items() if t not in ("Desk", "Theme") or design or deck == "desk"}
    write(model + "definition.pbism", {"$schema": SCHEMA + "item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
    write(model + "definition/database.tmdl", "database\n\tcompatibilityLevel: 1702\n")
    write(model + "definition/model.tmdl", f"model Model\n\tculture: {culture}\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: {culture}\n\n"
          "annotation __PBI_TimeIntelligenceEnabled = 0\n\n" + "".join(f"ref table {t}\n" for t in used))
    write(model + "definition/functions.tmdl", functions)
    write(model + "definition/relationships.tmdl", "\n".join(
        f"relationship {a.lower()}_{b.lower()}\n\tfromColumn: {q(a)}.{q(k)}\n\ttoColumn: {q(b)}.{q(k)}\n" for a, b, k in RELATIONSHIPS))
    for table, (columns, rows) in used.items():
        items = {**MEASURES.get(table, {}), **({"UI Theme": (json.dumps(theme), None)} if table == "Operations" else {})}
        write(model + f"definition/tables/{table}.tmdl", tmdl_table(table, columns, rows, measures_tmdl(items)))
    print(f"Wrote {target}")


TABLES = {
    "Operations": (COLUMNS, facts()),
    "Route": ([("Route", "string"), ("Region", "string"), ("City", "string"), ("Order", "int64"), *((c, "int64") for c in ("Curve x", "Curve y", "Chip x", "Chip y")), ("Map x", "double"), ("Map y", "double"), ("Shape", "string")],
              [(*r[:2], PLACES[r[0]][0], i, *PLACES[r[0]][1:], *desk_pages.MAP["at"][PLACES[r[0]][0]], desk_pages.MAP["countries"][PLACES[r[0]][0]]) for i, r in enumerate(sorted(ROUTES, key=lambda r: -r[2]), 1)]),
    "Calendar": ([("Date", "dateTime")], [(START + dt.timedelta(i),) for i in range(DAYS)]),
    "Departures": (DEPARTURE_COLUMNS, DEPARTURES),
    "Connections": (CONNECTION_COLUMNS, CONNECTIONS),
    "Desk": ([("Id", "int64")], [(1,)]),  # holds the panel measures
    "Theme": ([("Theme", "string")], [("Light",), ("Dark",)]),  # disconnected, read by the panel style
    "Hold": ([("Minutes", "int64")], HOLDS),
    "Seats": (SEAT_COLUMNS, [(*row, (138 + 34 * row[2]) if row[1] == "Business" else 122 + 29 * row[2], round(101 + 17 * slot + 12 * ((slot > 2.5) + (slot > 5.5))), i) for i, (slot, row) in enumerate(seats())]),
}
RELATIONSHIPS = [("Operations", "Route", "Route"), ("Operations", "Calendar", "Date"), ("Connections", "Departures", "Departure")]
VISIBLE_NUMBERS = {("Hold", "Minutes"), ("Connections", "Minutes short"), ("Seats", "Row")}


def main():
    build_edition("OpsSample", "Light")
    build_edition("OpsSampleDark", "Dark")
    if "--deck" in sys.argv:  # needs the packaged custom visual and a tenant that allows it
        build_edition("FlightDeck", "Dark", deck=True)
        build_edition("ConnectionsDesk", "Light", deck="desk")


if __name__ == "__main__":
    main()
