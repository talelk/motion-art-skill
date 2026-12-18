"""Build the Nouvelair concept report as an editable PBIP. Run: python3 sample/nouvelair/report.py

It reuses the sample generator with its own tables, measures, tokens and pages.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import build as base  # noqa: E402
import system  # noqa: E402

tokens = json.loads((HERE / "tokens.json").read_text())
system.TOKENS["type"], system.TOKENS["Light"], system.TOKENS["Dark"] = tokens["type"], tokens["colors"], tokens["colors"]
system.RADIUS.clear(); system.RADIUS.update(tokens["radius"])  # noqa: E702
import native  # noqa: E402

native.FIXED = tokens["colors"]
import data  # noqa: E402
import pages  # noqa: E402

LOST = "MAX ( 0, __d - Legs[Recovered] )"
base.MEASURES = MEASURES = {
    "Daily": {
        "Flights": ("SUM ( Daily[Flights flown] )", "#,0"), "Passengers": ("SUM ( Daily[Passengers carried] )", "#,0"), "Passengers LY": ("SUM ( Daily[Passengers last year] )", "#,0"), "Seats offered": ("SUM ( Daily[Seats] )", "#,0"),
        "Load factor": ("DIVIDE ( [Passengers], [Seats offered] )", "0.0%"), "On-time rate": ("DIVIDE ( SUM ( Daily[Flights on time] ), [Flights] )", "0.0%"), "Passenger growth": ("DIVIDE ( [Passengers], [Passengers LY] ) - 1", "+0.0%;-0.0%")},
    # A flight is late after 15 minutes. Each stop on the ground above the 45 minute minimum wins time back.
    "Legs": {
        "Selected delay": ("SELECTEDVALUE ( Delay[Minutes], 45 )", "0"), "Planned flights": ("COUNTROWS ( Legs )", "#,0"), "Line base": ("MINX ( Legs, Legs[Base] )", None),
        "Late flights": (f"VAR __d = [Selected delay] RETURN IF ( ISBLANK ( [Planned flights] ), BLANK (), COALESCE ( COUNTROWS ( FILTER ( Legs, __d - Legs[Recovered] > 15 ) ), 0 ) )", "#,0"),
        "Passengers late": ("VAR __d = [Selected delay] RETURN IF ( ISBLANK ( [Planned flights] ), BLANK (), COALESCE ( SUMX ( FILTER ( Legs, __d - Legs[Recovered] > 15 ), Legs[Passengers] ), 0 ) )", "#,0"),
        "Back on time": ('VAR __d = [Selected delay] VAR __leg = MINX ( FILTER ( Legs, __d - Legs[Recovered] <= 15 ), Legs[Leg] ) RETURN IF ( __d <= 15, "All day", IF ( ISBLANK ( __leg ), "Not that day", "From flight " & __leg ) )', None)},
    "Seats": {
        "Seat count": ("COUNTROWS ( Seats )", "#,0"), "Seat occupancy": ("DIVIDE ( SUM ( Seats[Days sold] ), SUM ( Seats[Days offered] ) )", "0.0%"), "Bar sold": ("[Seat occupancy]", "0%"),
        "Seat revenue": ("SUM ( Seats[Revenue TND] )", "#,0"), "Revenue gap": ("[Seat revenue] - SUM ( Seats[Target TND] )", "#,0"),
        "Weak seats": ("IF ( ISBLANK ( [Seat count] ), BLANK (), COALESCE ( COUNTROWS ( FILTER ( Seats, Seats[Days sold] < 0.6 * Seats[Days offered] ) ), 0 ) )", "#,0"),
        "Cabin plan": ('IF ( SELECTEDVALUE ( Seats[Plan order] ) = CALCULATE ( MIN ( Seats[Plan order] ), ALLSELECTED ( Seats ) ), CONCATENATEX ( ALL ( Seats ), Seats[Seat] & ":" & ROUND ( 100 * DIVIDE ( Seats[Days sold], Seats[Days offered] ), 0 ), " " ) )', None)},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (pages.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Delay", "Minutes"), ("Legs", "Leg"), ("Seats", "Row")}
seats = lambda: [(0, (r[0], r[2], r[1], r[2], r[3], r[4], r[5])) for r in TABLES["Seats"][1]]  # same shape as the sample's seats, for the browser preview
NAME = "NouvelairDesk"

if __name__ == "__main__":
    base.build_edition(NAME, "Light", deck="design", design=pages.pages)
