"""Flight deck, version 2, as an editable PBIP. Run: python3 sample/flightdeck2/report.py

Same tables and measures as sample/build.py. The cinematic scene of version 1 was a WebGL custom visual: here it is SVG returned by DAX, so it plays in a tenant that blocks custom visuals.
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
import night  # noqa: E402
import screens  # noqa: E402

LOCALE, NAME = "en-US", "FlightDeckV2"
system.add_motion(night.MOTION, ".lamp,.run")
KEEP = ("Departures", "Connections", "Hold")
TABLES = {**{t: v1.TABLES[t] for t in (*KEEP, "Desk", "Theme")}, **screens.TABLES(v1)}
FIGURES = {t: {k: v for k, v in v1.MEASURES[t].items() if not k.startswith(("Card ", "Deck "))} for t in KEEP if t in v1.MEASURES}
MEASURES = {**{t: ms for t, ms in FIGURES.items() if ms}, "Desk": {"Hold saving": v1.MEASURES["Desk"]["Hold saving"], **screens.MEASURES, **{k: (v, None) for k, v in {**screens.CARDS, **screens.COLORS}.items()}, "Desk style": (kit.style(night.CSS), None)}}
# Literal answers, worked out by hand from the inputs: see the acceptance page
CHECKS = [("Late passengers, four departures", "[Connecting passengers]", 85), ("Cost of leaving on time, MAD", "[Cost without hold]", 294100),
          ("Cheapest wait of JFK 17:45, minutes", 'CALCULATE ( [Lowest-cost hold], Departures[Departure] = "JFK 17:45" )', 25), ("Its cost, MAD", 'CALCULATE ( [Lowest cost], Departures[Departure] = "JFK 17:45" )', 57400)]
MODEL = generator.Model(TABLES, MEASURES, [r for r in v1.RELATIONSHIPS if r[0] in KEEP], v1.VISIBLE_NUMBERS - {("Seats", "Row")}, checks=CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, LOCALE, data=("cyan", "magenta", "green", "amber", "steel", "muted"))
