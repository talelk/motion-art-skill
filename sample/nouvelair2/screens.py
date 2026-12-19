"""Nouvelair, version 2: one aircraft in a travel poster.

The idea: the aircraft is the chart, because an airline sells the seats inside it and loses time on its path through the day.
Two ideas were left out: a departures board alone (any airport has one), and the boarding pass (it says nothing of delays).
One hand for the four pages: flat bands of sky, the sun of the logo, one jet drawn in true profile and true plan. Day and night are the two themes.

Contract of each page: question | object | what one mark is worth | what a choice moves | where the same figures stand in a native visual
1. The month: how full, how punctual? | the jet in profile | a lit window: one row of six seats, a cloud: one late flight of the day, a cabin window: one day | a day lights other windows, gathers its clouds and darkens the sky | the day buttons, the routes board on page 2
2. Routes: which ones fill, which ones run late? | the coast seen from the jet | an arc: one route, its width is its flights | a base keeps its arcs, a layer repaints them by punctuality or by seats | the departures board
3. One day: what does a morning delay become? | the path of one aircraft from city to city | the ribbon: the minutes lost, on the axis of the clock | another delay or another aircraft moves the path, the ribbon and the jet | the flights of the aircraft
4. The cabin: which seats do not sell? | the jet in plan, roof open | a seat: one real seat, coloured by the days it was sold | a position keeps its seats lit, the rows and the gain follow | the hardest seats
"""
import cabinplan
import month
import network
import rotation
from frame import picture, slicer
from kit import blank
from native import Native, pick
from kit import color
from poster import PAGES, TABS, THEME_AT, W, H
from system import THEMES

CARDS = {k: v.replace("\n", " ") for k, v in {**month.CARDS, **network.CARDS, **rotation.CARDS, **cabinplan.CARDS}.items()}  # one line each: TMDL reads a line without indent as a new object
COLORS = {"Ui surface": pick([], "surface"), "Ui ink": pick([], "ink"), "Ui muted": pick([], "muted"), "Color line": pick([], "blue"),
          "Color weak": pick([("[Seat occupancy] < 0.6", "red-strong"), ("[Seat occupancy] < 0.75", "amber-strong")], "ink"),
          "Board back": color([], "night-raised"), "Board ink": color([], "night-ink"), "Board quiet": color([], "night-muted"),
          "Board on time": color([("ROUND ( [On-time rate], 2 ) >= 0.88", "night-ink"), ("ROUND ( [On-time rate], 2 ) >= 0.8", "yellow")], "coral")}


def pages(b, grid, guids):
    put = lambda p, name, place, alt, bleed=0: picture(b, p, name, place, alt, bleed)

    col, m = lambda t, c: b.projection("Column", t, c), b.measure

    def dark(p):
        """The last table takes the dark of the board in both themes."""
        o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
        o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("night-muted"), backColor=n.fixed("night-raised"))
        o["grid"][0]["properties"]["rowPadding"] = b.lit("2D")
        for v in o["values"]:
            if "backColor" in v["properties"]:
                v["properties"]["backColor"] = n.bound("Board back")

    def paper(p):
        """The last table sits on a card that changes with the theme, so its header takes a colour that reads on both."""
        o, n = p.visuals[-1]["visual"]["objects"], Native(b, p)
        o["columnHeaders"][0]["properties"].update(fontColor=n.fixed("night-ink"), backColor=n.fixed("night-line"))
        o["grid"][0]["properties"]["rowPadding"] = b.lit("2D")

    def start(i, ground, alt):
        """The poster, the native page tabs and the day or night switch."""
        p = blank(b, PAGES[i], grid, "air-1")
        put(p, ground, (0, 0, W, H), alt)
        return p

    def controls(p):
        x, y, w, h = TABS
        n = Native(b, p)
        n.tabs((x + 4, y + 4, w - 8, h - 8), len(PAGES))
        p.visuals[-1]["visual"]["objects"]["shape"][0]["properties"]["rectangleRoundedCurve"] = b.lit("14L")
        x, y, w, h = THEME_AT
        slicer(b, p, "theme", (x + 4, y + 4, w - 8, h - 8), "Theme", "Theme", THEMES[0], count=2, size=10, radius=5)
        return n

    one = start(0, "Card sky", "Poster sky with the sun, the sea and a white village on the coast")
    put(one, "Card clouds", (0, 0, W, H), "One cloud for each late flight of the day")
    put(one, "Card jet", (0, 0, W, H), "Single-aisle jet of the airline in profile")
    put(one, "Card month", month.HERO, "Share of flights on time and share of seats filled, with the sold rows lit on the aircraft")
    put(one, "Card days", month.STRIP, "Thirty days: flights on time and seats filled", 16)
    put(one, "Card people", month.PEOPLE, "Passengers of each base", 16)
    slicer(b, one, "day", month.DAY_TILES, "Days", "Day", None, count=30, size=9, radius=5, gap=2)
    controls(one)

    two = start(1, "Card map", "Coast of Europe and North Africa, with clouds")
    put(two, "Card arcs", network.MAP_AT, "One arc for each route, as wide as its flights")
    put(two, "Card names", (0, 72, W, 620), "The answer, the cities and their figure, and the aircraft over the route to look at first")
    put(two, "Card board", network.BOARD, "Frame of the departures board", 16)
    put(two, "Card legend", (460, 812, 472, 72), "Colours and widths of the arcs")
    put(two, "Card pass", network.PASS, "Boarding pass of the route under the aircraft", 16)
    slicer(b, two, "base", network.BASES, "Route", "Base", None, count=3, size=9, radius=5)
    slicer(b, two, "layer", network.LAYER, "Layers", "Layer", "On time", count=2, size=9, radius=5)
    n = controls(two)
    n.table("board", network.TABLE, [(col("Route", "City"), "To", 102, {"left": True, "color": "Board ink"}), (col("Route", "Base"), "From", 84, {"left": True, "color": "Board quiet"}), (m("On-time rate"), "On time", 78, {"color": "Board on time"}), (m("Load factor"), "Seats", 70, {"color": "Board quiet"})],
            (m("On-time rate"), "Ascending"), "Punctuality and seats filled of every route")
    dark(two)

    three = start(2, "Card day", "A day over the coast, from dawn on the left to night on the right")
    put(three, "Card flight", rotation.FIELD, "The flights of the aircraft from city to city, planned and flown, with the delay between them")
    put(three, "Card cost", rotation.COST, "Late flights of the fleet for each first delay", 16)
    put(three, "Card fleet", rotation.FLEET, "Planned and expected flights of the six aircraft", 16)
    slicer(b, three, "delay", rotation.DELAY_TILES, "Delay", "Minutes", 45, count=7, size=10, radius=5)
    slicer(b, three, "line", rotation.LINE_TILES, "Legs", "Line", "Aircraft 1", count=1, rows=6, size=9, radius=5)
    controls(three)

    four = start(3, "Card cabin", "The jet from above without its roof, over an island")
    put(four, "Card seats", cabinplan.SEATS, "180 seats coloured by their share of days sold")
    put(four, "Card where", cabinplan.WHERE, "Share of days sold for aisle, middle and window seats", 16)
    put(four, "Card rows", cabinplan.BARS, "Share of days sold for each row, under the row it describes", 16)
    put(four, "Card list", cabinplan.LIST, "Frame of the list of seats", 16)
    slicer(b, four, "position", cabinplan.WHERE_TILES, "Seats", "Position", None, count=3, size=10, radius=5)
    slicer(b, four, "zone", cabinplan.ZONE_TILES, "Zones", "Rows", None, count=6, size=10, radius=5, gap=0)
    n = controls(four)
    n.table("hardest", cabinplan.TABLE, [(col("Seats", "Seat"), "Seat", 52, {"left": True}), (col("Seats", "Position"), "Position", 84, {"left": True}), (m("Seat occupancy"), "Sold", 70, {"color": "Color weak"})], (m("Seat occupancy"), "Ascending"), "Seats with the lowest share of days sold")
    paper(four)
    return [one, two, three, four]
