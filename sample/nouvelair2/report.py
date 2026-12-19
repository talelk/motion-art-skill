"""Nouvelair concept report, version 2, as an editable PBIP. Run: python3 sample/nouvelair2/report.py

Same invented month as sample/nouvelair, whose data.py is imported. No custom visual.
The measures are those of the first report, text for text: its report.py changes the shared generator when imported, so they are written again here and tests/nouvelair2_cases.py compares them.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "nouvelair"), str(HERE.parents[1] / "powerbi-motion/assets/desk")]
import kit  # noqa: E402
import system  # noqa: E402

kit.dress(HERE, "en-US")  # before the modules that read the colours
system.THEMES[:] = ["Day", "Night"]
import data  # noqa: E402
import generator  # noqa: E402
import layout  # noqa: E402
import network  # noqa: E402
import poster  # noqa: E402
import screens  # noqa: E402

NAME, LOCALE = "NouvelairDeskV2", "en-US"
FIGURES = {
    "Daily": {
        "Flights": ("SUM ( Daily[Flights flown] )", "#,0"), "Passengers": ("SUM ( Daily[Passengers carried] )", "#,0"), "Passengers LY": ("SUM ( Daily[Passengers last year] )", "#,0"), "Seats offered": ("SUM ( Daily[Seats] )", "#,0"),
        "Load factor": ("DIVIDE ( [Passengers], [Seats offered] )", "0.0%"), "On-time rate": ("DIVIDE ( SUM ( Daily[Flights on time] ), [Flights] )", "0.0%"), "Passenger growth": ("DIVIDE ( [Passengers], [Passengers LY] ) - 1", "+0.0%;-0.0%")},
    # A flight is late after 15 minutes. Each stop on the ground above the 45 minute minimum wins time back.
    "Legs": {
        "Selected delay": ("SELECTEDVALUE ( Delay[Minutes], 45 )", "0"), "Planned flights": ("COUNTROWS ( Legs )", "#,0"),
        "Late flights": ("VAR __d = [Selected delay] RETURN IF ( ISBLANK ( [Planned flights] ), BLANK (), COALESCE ( COUNTROWS ( FILTER ( Legs, __d - Legs[Recovered] > 15 ) ), 0 ) )", "#,0"),
        "Passengers late": ("VAR __d = [Selected delay] RETURN IF ( ISBLANK ( [Planned flights] ), BLANK (), COALESCE ( SUMX ( FILTER ( Legs, __d - Legs[Recovered] > 15 ), Legs[Passengers] ), 0 ) )", "#,0"),
        "Back on time": ('VAR __d = [Selected delay] VAR __leg = MINX ( FILTER ( Legs, __d - Legs[Recovered] <= 15 ), Legs[Leg] ) RETURN IF ( __d <= 15, "All day", IF ( ISBLANK ( __leg ), "Not that day", "From flight " & __leg ) )', None)},
    "Seats": {
        "Seat count": ("COUNTROWS ( Seats )", "#,0"), "Seat occupancy": ("DIVIDE ( SUM ( Seats[Days sold] ), SUM ( Seats[Days offered] ) )", "0.0%"),
        "Seat revenue": ("SUM ( Seats[Revenue TND] )", "#,0"), "Revenue gap": ("[Seat revenue] - SUM ( Seats[Target TND] )", "#,0"),
        "Weak seats": ("IF ( ISBLANK ( [Seat count] ), BLANK (), COALESCE ( COUNTROWS ( FILTER ( Seats, Seats[Days sold] < 0.6 * Seats[Days offered] ) ), 0 ) )", "#,0")},
}
NOTES = {"On-time rate": "Flights that left on time, divided by flights flown.", "Load factor": "Passengers divided by seats offered.", "Seat occupancy": "Days a seat was sold, divided by days it was offered.",
         "Late flights": "Planned flights of the sample day more than 15 minutes late, for the chosen first delay.", "Back on time": "First flight of an aircraft that is 15 minutes late or less."}
TABLES = {**{t: v for t, v in data.TABLES.items() if t != "Calendar"}, "Days": layout.DAYS, "Clouds": layout.CLOUDS, "Places": layout.PLACES_TABLE, "Arcs": layout.ARCS, "Layers": layout.LAYERS, "Keys": network.KEYS, "Steps": layout.PATH, "Zones": layout.ZONES, "Theme": ([("Theme", "string")], [(t,) for t in system.THEMES])}
CHECKS = [("Flights in November", "[Flights]", 990), ("Seats in the cabin", "[Seat count]", 180), ("Late flights for 45 minutes", "[Late flights]", 15)]  # as in the first report, totals counted in data.py
MEASURES = {**FIGURES, "Desk": {**{k: (v, None) for k, v in {**screens.CARDS, **screens.COLORS}.items()}, "Desk style": (kit.style(poster.CSS), None)}}
MODEL = generator.Model(TABLES, MEASURES, [("Route", "Places", "City"), ("Route", "Arcs", "Route"), ("Daily", "Route", "Route"), ("Daily", "Days", "Date"), ("Seats", "Zones", "Row")], {("Days", "Day"), ("Delay", "Minutes"), ("Legs", "Leg"), ("Seats", "Row")}, notes=NOTES, checks=CHECKS)
TABLES, MEASURES, RELATIONSHIPS = MODEL.TABLES, MODEL.MEASURES, MODEL.RELATIONSHIPS

if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, LOCALE)
