"""Places that the pictures read: where each cloud stands, how each route is drawn, where each aircraft calls. No figure is invented here."""
import math

import data

DAYS = ([("Date", "dateTime"), ("Day", "int64")], [(d, d.day) for d, in data.TABLES["Calendar"][1]])
LATE = [sum(r[2] - r[3] for r in data.TABLES["Daily"][1] if r[0] == d) for d, _ in DAYS[1]]
# Clouds in the order they come: the first one carries the label, the next ones stand clear of the aircraft, the last ones cross the sun.
PLACES = [(1150, 560, 1.1), (812, 190, 1.05), (660, 568, .95), (1120, 200, .9), (330, 600, .85), (915, 590, 1.15), (1000, 168, 1.0), (1310, 586, .9),
          (500, 594, .8), (970, 262, 1.1), (1236, 176, .7), (1085, 288, 1.0), (834, 264, .85), (790, 594, .7), (1050, 112, .7), (752, 118, .6)]
CLOUDS = ([("Cloud", "int64"), ("Place", "string"), ("Way", "int64")], [(i, f"translate({x} {y}) scale({s})", (-1) ** i * (14 + 3 * (i % 4))) for i, (x, y, s) in enumerate(PLACES, 1)])
assert max(LATE) <= len(PLACES), "a day has more late flights than the sky has places"

# The map of the first report, enlarged: x' = ZOOM * x + SHIFT. The land path is stored at twice the size.
ZOOM, SHIFT = 1.3, (-137.3, -2.5)
place = lambda x, y: (round(ZOOM * x + SHIFT[0], 1), round(ZOOM * y + SHIFT[1], 1))
_at = {k: place(*v) for k, v in data.MAP["at"].items()}
# Label beside its dot: shift and anchor, set by hand so that no name covers another one.
NAMES = {"Paris": (-12, -6, "end"), "Lyon": (-12, 4, "end"), "Marseille": (-12, 16, "end"), "Nice": (12, 18, "start"), "Brussels": (-12, -4, "end"), "Geneva": (12, 2, "start"), "Frankfurt": (12, 10, "start"), "Munich": (12, 4, "start"), "Milan": (12, 8, "start"),
         "Madrid": (-12, 4, "end"), "London": (-12, -8, "end"), "Istanbul": (0, 26, "middle"), "Algiers": (-10, 22, "end"), "Casablanca": (0, 26, "middle"), "Düsseldorf": (12, -4, "start"), "Hanover": (12, -6, "start"), "Nantes": (-12, 4, "end")}
PLACES_TABLE = ([("City", "string"), ("X", "double"), ("Y", "double"), ("Name x", "double"), ("Name y", "double"), ("Side", "string"), ("Place order", "int64")],
                [(c, *_at[c], _at[c][0] + dx, _at[c][1] + dy, side, i) for i, (c, (dx, dy, side)) in enumerate(NAMES.items(), 1)])


def arcs():
    """One curve for each route, and the place and heading of an aircraft halfway."""
    out = []
    for r in data.TABLES["Route"][1]:
        code, city, base, order, x1, y1, cx, cy, x2, y2, *_, far = r
        (x1, y1), (cx, cy), (x2, y2) = place(x1, y1), place(cx, cy), place(x2, y2)
        t = .42
        mx, my = ((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in ((x1, cx, x2), (y1, cy, y2)))
        dx, dy = (2 * (1 - t) * (b - a) + 2 * t * (c - b) for a, b, c in ((x1, cx, x2), (y1, cy, y2)))
        out.append((code, f"M{x1} {y1}Q{cx} {cy} {x2} {y2}", round(mx, 1), round(my, 1), round(math.degrees(math.atan2(dy, dx)) + 180, 1), order, code[:3], code[4:], round(far / 42 + 4, 1)))
    return [("Route", "string"), ("Path", "string"), ("Mid x", "double"), ("Mid y", "double"), ("Heading", "double"), ("Arc order", "int64"), ("From code", "string"), ("To code", "string"), ("Trip", "double")], out


ARCS = arcs()
LAYERS = ([("Layer", "string")], [("On time",), ("Seats filled",)])

# One day: x is the clock, y is how far the aircraft is from its base, counted in minutes of flight.
X0, PX, GROUND, RISE = 64, 1.2, 560, 1.9
clock = lambda minute: X0 + PX * (minute - 300)
TOWNS = {**data.CITIES, **data.BASES}


def path():
    """For each flight: where its curve starts and ends, the minutes won back before it, and the call that follows."""
    legs, out = data.TABLES["Legs"][1], []
    for i, (_, line, order, base, n, _a, b, leaves, length, won, _) in enumerate(legs):
        after = legs[i + 1] if i + 1 < len(legs) and legs[i + 1][1] == line else None
        top = round(GROUND - RISE * length, 1)
        home = TOWNS[b] == base
        out.append((i + 1, line, order, n, leaves, leaves + length, *((top, GROUND) if home else (GROUND, top)), won, TOWNS[b], after[7] if after else leaves + length, after[9] if after else won, int(not home), int(after is None)))
    return [("Step", "int64"), ("Aircraft", "string"), ("Row", "int64"), ("Number", "int64"), ("Leaves", "int64"), ("Lands", "int64"), ("Y from", "double"), ("Y to", "double"), ("Won", "int64"), ("Call", "string"), ("Next leaves", "int64"), ("Next won", "int64"), ("Away", "int64"), ("Last", "int64")], out


PATH = path()
# The cabin in six parts of five rows. The names sort in the order of the rows.
ZONES = ([("Row", "int64"), ("Rows", "string")], [(r, f"{(r - 1) // 5 * 5 + 1:02} to {(r - 1) // 5 * 5 + 5:02}") for r in range(1, 31)])
