"""Connections desk, version 2, as an editable PBIP. Run: python3 sample/connections2/report.py

Same tables and measures as sample/build.py, drawn as a printed airport chart on a desk. No custom visual.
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
import field  # noqa: E402
import inks  # noqa: E402
import ramp  # noqa: E402
import screens  # noqa: E402

LOCALE, NAME = "en-US", "ConnectionsDeskV2"
system.add_motion(inks.MOTION)
KEEP = ("Operations", "Route", "Calendar", "Departures", "Connections", "Hold", "Desk", "Theme")


def wider(table, columns, extra):
    """A v1 table with the places this report draws at. The v1 columns stay first and unchanged."""
    cols, rows = v1.TABLES[table]
    return [*cols, *columns], [(*r, *extra(r)) for r in rows]


TABLES = {**{t: v1.TABLES[t] for t in KEEP},
          "Connections": wider("Connections", field.COLUMNS, lambda r: field.place(*r[:4])),
          "Departures": wider("Departures", field.GATE_COLUMNS, lambda r: field.gate(r[0])), **screens.TABLES}
FIGURES = {t: {k: v for k, v in ms.items() if not k.startswith(("Card ", "Deck "))} for t, ms in v1.MEASURES.items() if t in KEEP and t != "Desk"}
OWN = {k: v1.MEASURES["Desk"][k] for k in ("Hold saving", "Passenger growth")}
MEASURES = {**{t: ms for t, ms in FIGURES.items() if ms}, "Desk": {**OWN, **screens.MEASURES, **{k: (v, None) for k, v in {**screens.CARDS, **screens.COLORS}.items()}, "Desk style": (kit.style(inks.CSS), None)}}
# Literal answers, worked out by hand from the inputs: see the acceptance page
CHECKS = [("Late passengers tonight", "[Connecting passengers]", 85), ("Missed connections in November", "[Missed connections]", 846), ("Flights in November", "[Flights]", 630)]
MODEL = generator.Model(TABLES, MEASURES, [*v1.RELATIONSHIPS, *ramp.RELATIONSHIPS], v1.VISIBLE_NUMBERS - {("Seats", "Row")}, checks=CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, LOCALE, data=("blue", "magenta", "ink", "yellow", "subtle", "muted"))
