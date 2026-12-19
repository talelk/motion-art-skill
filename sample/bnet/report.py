"""Unofficial Arabic report on BNET and fibre in Bahrain, as an editable PBIP. Run: python3 sample/bnet/report.py

Uses the shared generator with its own tables, measures, colours and pages. No custom visual: everything is native or SVG computed in DAX.
Names in the model are in English, what the reader sees is in Arabic with Latin digits.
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

NAME = "BnetFibre"
homes = lambda i: (f'SUMX ( FILTER ( Subscriptions, Subscriptions[Operator] = "{data.OPERATORS[i]}" ), Subscriptions[Home lines] )', "#,0")
every = "Subscriptions[Home lines] + Subscriptions[Business lines]"
base.MEASURES = MEASURES = {
    "Quarters": {
        "Quarter number": ("SELECTEDVALUE ( Quarters[N], 9 )", "0"),
        "Traffic": ("SUM ( Quarters[Petabytes] )", "#,0"),
        "Traffic growth": ("DIVIDE ( [Traffic], MAXX ( FILTER ( ALL ( Quarters ), Quarters[N] = 1 ), Quarters[Petabytes] ) ) - 1", "0%"),
        "Monthly GB per line": ("DIVIDE ( [Traffic] * 1000000 / 3, [Lines] )", "#,0")},
    "Subscriptions": {
        "Homes": ("SUM ( Subscriptions[Home lines] )", "#,0"), "Business": ("SUM ( Subscriptions[Business lines] )", "#,0"), "Lines": ("[Homes] + [Business]", "#,0"),
        "Homes Batelco": homes(0), "Homes Zain": homes(1), "Homes stc": homes(2), "Homes others": homes(3),
        "Homes per 100": (f"DIVIDE ( 100 * [Homes], {data.HOUSEHOLDS} )", "0.0"),
        "Share": ("VAR __n = [Quarter number] RETURN DIVIDE ( [Lines], SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __n ), " + every + " ) )", "0.0%"),
        "Share bar": ("[Share]", "0%"),
        "Year change": (f'VAR __n = [Quarter number] VAR __o = SELECTEDVALUE ( Subscriptions[Operator], "" ) VAR __was = SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __n - 4 && Subscriptions[Operator] = __o ), {every} ) RETURN IF ( __n > 4, [Lines] - __was )', "#,0;-#,0;0"),
        "Net additions": (f"VAR __n = [Quarter number] RETURN IF ( __n > 1, [Lines] - SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = __n - 1 ), {every} ) )", "#,0"),
        "Lines growth": (f"DIVIDE ( [Lines], SUMX ( FILTER ( ALL ( Subscriptions ), Subscriptions[Period] = 1 ), {every} ) ) - 1", "0%")},
    "Speeds": {
        "Speed share": ("DIVIDE ( SUM ( Speeds[Percent] ), 100 )", "0%"), "Speed bar": ("[Speed share]", "0%"),
        "Speed share 2018": ("VAR __r = SELECTEDVALUE ( Speeds[Rank] ) RETURN DIVIDE ( SUMX ( FILTER ( ALL ( Speeds ), Speeds[Year] = 2018 && Speeds[Rank] = __r ), Speeds[Percent] ), 100 )", "0%"),
        "Fast share": ("VAR __slow = SUMX ( FILTER ( Speeds, Speeds[Rank] = 5 ), Speeds[Percent] ) RETURN IF ( NOT ISBLANK ( __slow ), 1 - DIVIDE ( __slow, 100 ) )", "0%")},
    "Use": {"Fixed use": ("SUM ( Use[Fixed GB] )", "#,0"), "Fixed bar": ("[Fixed use]", "#,0"), "Mobile use": ("SUM ( Use[Mobile GB] )", "#,0"), "Use multiple": ("DIVIDE ( [Fixed use], [Mobile use] )", "0.0")},
    "Rates": {"First visit rate": ("IF ( COUNTROWS ( Rates ) = 1, SUM ( Rates[Success] ), 0.982 )", "0.0%"), "Extra visits": (f"{data.INSTALLS} * ( 1 - [First visit rate] )", "#,0")},
    "Desk": {**{k: (v, None) for k, v in {**pages.CARDS, **pages.COLORS}.items()}, "Desk style": (pages.style(), None)},
}
base.TABLES, base.RELATIONSHIPS = TABLES, RELATIONSHIPS = data.TABLES, data.RELATIONSHIPS
base.VISIBLE_NUMBERS = {("Speeds", "Year"), ("Use", "Use year")}


def right_to_left(folder):
    """The page navigator has no right-to-left setting. Storing the pages in reverse puts the first one on the right. The report still opens on it."""
    file = folder / f"{NAME}.Report/definition/pages/pages.json"
    book = json.loads(file.read_text())
    book["pageOrder"].reverse()
    file.write_text(json.dumps(book, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
base.CHECKS = [("First visit rate, %", "100 * [First visit rate]", 98.2, .05), ("Fixed use per line, GB", "CALCULATE ( [Fixed use], ALL ( Use ) )", 2200)]  # Published by the regulator


if __name__ == "__main__":
    base.build_edition(NAME, "Light", design=pages.pages, visuals=(), data=("blue", "aqua", "sky", "lilac", "subtle", "coral"))
    right_to_left(HERE.parent / NAME)
