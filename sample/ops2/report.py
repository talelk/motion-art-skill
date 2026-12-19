"""Operations sample, version 2, as an editable PBIP. Run: python3 sample/ops2/report.py

Same tables and measures as sample/build.py, on a split-flap board. Light is the station hall by day, dark is the hall at night. No custom visual.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import build as v1  # noqa: E402  its drawings read the v1 colours, so it comes before dress()
import generator  # noqa: E402
import kit  # noqa: E402
import system  # noqa: E402

kit.dress(HERE, "en-US")  # before the modules that read the colours
import cost  # noqa: E402
import days  # noqa: E402
import flaps  # noqa: E402
import screens  # noqa: E402

LOCALE, NAME = "en-US", "OpsSampleV2"
SPANS = [(1, 7), (8, 14), (15, 21), (22, 30)]


def style():
    """The style element of every picture. Shorter than the shared one: a board needs the room for its letters."""
    roles = lambda m: "svg{" + "".join(f"--{k}:{v};" for k, v in system.TOKENS[m].items()) + "}"
    sheet = ("text{font-family:'Segoe UI',Selawik,Arial,sans-serif;fill:var(--ink)}.num,.head{letter-spacing:-.02em;font-variant-numeric:tabular-nums}.b{font-weight:600}"
             + "".join(f".{k}{{font-size:{s}px;font-weight:{w}}}" for k, (s, w) in system.TOKENS["type"].items()) + flaps.MOTION + flaps.CSS + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    return f'"<style>" & IF ( {system.is_dark()}, "{roles("Dark")}", "{roles("Light")}" ) & "{sheet}</style>"'


def wider(table, columns, extra):
    """A v1 table with more columns. The v1 columns stay first and unchanged."""
    cols, rows = v1.TABLES[table]
    return [*cols, *columns], [(*r, *extra(r)) for r in rows]


def day(date):
    first, last = next(s for s in SPANS if date.day <= s[1])
    return date.day, f"{first:02}-{last:02}", f"from {first} to {last} November", f"{date:%A} {date.day} November", flaps.spell(f"{date:%a}", 3)


CODES = sorted(r[0] for r in v1.ROUTES)
TABLES = {"Operations": v1.TABLES["Operations"], "Theme": v1.TABLES["Theme"], "Desk": v1.TABLES["Desk"], **cost.TABLES,
          "Route": wider("Route", [("Line", "int64"), ("Name", "string"), ("Flaps", "string"), *days.COLUMNS], lambda r: (CODES.index(r[0]), v1.PLACES[r[0]][0], flaps.spell(v1.PLACES[r[0]][0], 10), *days.band(r[0]))),
          "Calendar": wider("Calendar", [("Day", "int64"), ("Days", "string"), ("Span", "string"), ("Long", "string"), ("Week flaps", "string")], lambda r: day(r[0]))}
FIGURES = {k: v for k, v in v1.MEASURES["Operations"].items() if not k.startswith("Card ")}
MEASURES = {"Operations": {**FIGURES, **cost.MEASURES}, "Desk": {**{k: (v, None) for k, v in {**screens.CARDS, **screens.COLORS}.items()}, "Desk style": (style(), None)}}
# Counted by hand from the rows of v1's facts()
CHECKS = [("Flights in November", "[Flights]", 630), ("Missed connections", "[Missed connections]", 846), ("Delay cost, MAD", "[Delay cost]", 2550000), ("Delay budget, MAD", "[Delay budget]", 2646000)]
MODEL = generator.Model(TABLES, MEASURES, v1.RELATIONSHIPS[:2], {("Calendar", "Day")}, checks=CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, LOCALE, data=("blue", "yellow", "red", "ink", "subtle", "muted"))
