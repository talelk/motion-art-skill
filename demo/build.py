"""Build demo/index.html: the sample report's pages as an interactive browser preview.

Cards are the real KR function output for every selection, evaluated by powerbi-motion/assets/desk/daxsim.py.
Charts, tables and the map are approximations of the native Power BI visuals. Run: python3 demo/build.py
"""
import base64
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "sample")]
sys.dont_write_bytecode = True
import build as sample  # noqa: E402
import test_components as components  # noqa: E402
from test_functions import DARK, FUNCTIONS, LIGHT, Engine, tables  # noqa: E402

DARK = DARK.replace("|0|", "|900|").replace("fr-FR", "en-US")
pool, index = [], {}


def keep(uri):
    svg = unquote(uri.split(",", 1)[1])
    if svg not in index:
        index[svg] = len(pool)
        pool.append(svg)
    return index[svg]


def main():
    data = tables()
    measures = {k: v[0] for ms in sample.MEASURES.values() for k, v in ms.items()}
    engines = {m: Engine(FUNCTIONS, {**measures, "UI Theme": f'"{t}"'}, data) for m, t in (("light", LIGHT), ("dark", DARK))}
    run = engines["light"].run
    cards = lambda table, flt: {m: [keep(e.run(f"[{n}]", flt)) for n in sample.card_names(table)] for m, e in engines.items()}
    routes = [r[0] for r in sample.ROUTES]
    days = [row[0] for row in sample.TABLES["Calendar"][1]]
    ops = {}
    for route in ["All", *routes]:
        flt = {} if route == "All" else {("Route", "Route"): {route}}
        ops[route] = {"cards": cards("Operations", flt), "trend": [run("[On-time rate]", {**flt, ("Calendar", "Date"): {d}}) for d in days]}
    detail = [[r] + [run(f"[{m}]", {("Route", "Route"): {r}}) for m in ("Flights", "Passengers", "Load factor", "On-time rate", "Missed connections", "Delay cost", "Delay budget")] for r in routes]
    hold = {}
    for d in sample.DEPARTURES:
        steps = []
        for (h,) in sample.HOLDS:
            flt = {("Departures", "Departure"): {d[0]}, ("Hold", "Minutes"): {h}}
            links = [[c[0], c[3], c[2], run("[Connection outcome]", {**flt, ("Connections", "Inbound"): {c[0]}})] for c in sample.CONNECTIONS if c[1] == d[0]]
            steps.append({"minutes": h, "headline": run("[Hold headline]", flt), "rebook": run("[Rebooking cost]", flt) or 0, "holding": run("[Holding cost]", flt) or 0, "cards": cards("Departures", flt), "links": links})
        hold[d[0]] = steps
    cabin = {c: cards("Seats", {} if c == "All" else {("Seats", "Cabin"): {c}}) for c in ("All", "Business", "Economy")}
    topo = sample.seat_topology()
    sold = {row[0]: row[5] / row[4] for _, row in sample.seats()}
    seats = [[g["properties"]["seat"], g["properties"]["cabin"], *topo["arcs"][g["arcs"][0][0]][1], *topo["arcs"][g["arcs"][0][0]][3], round(sold[g["properties"]["seat"]], 3)] for g in topo["objects"]["seats"]["geometries"]]
    components.Components.setUpClass()
    names = {"AreaSpark": "Passengers", "ColumnSpark": "Passengers by day", "WinLoss": "Days over goal", "Bullet": "Service score", "RadialGauge": "Capacity used", "SegmentMeter": "Rollout", "Rating": "Guest rating", "BeforeAfter": "Claims", "RangeMarker": "Fuel index",
             "Split": "Direct share", "Countdown": "Days to launch", "Rank": "Network rank", "Pictogram": "Would recommend", "Bridge": "Cash bridge", "BudgetBurn": "Budget spent", "Aging": "Over 90 days", "Runway": "Months of cash"}
    wall = []
    for dax in components.CARDS:
        fn = re.match(r"KR\.(\w+)", dax)[1]
        wall.append(keep(components.Components.engine.run(dax.replace('"L", 5,', '"L", SUM ( Operations[Passengers carried] ),').replace('"0", "n"', '"#,0", "n"').replace('"L"', f'"{names[fn]}"').replace('"n"', f'"KR.{fn}"'))))
    image = lambda n: "data:image/png;base64," + base64.b64encode((ROOT / "demo" / n).read_bytes()).decode()
    payload = {"pool": pool, "ops": ops, "detail": detail, "days": [d.isoformat() for d in days], "hold": hold, "cabin": cabin, "seats": seats, "wall": wall}
    html = (ROOT / "demo/template.html").read_text(encoding="utf-8")
    html = html.replace("/*DATA*/", json.dumps(payload, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")).replace("AIRCRAFT_PNG", image("aircraft.png")).replace("SITES_PNG", image("sites.png"))
    (ROOT / "demo/index.html").write_text(html, encoding="utf-8")
    print(f"Wrote demo/index.html, {len(html) // 1024} KB, {len(pool)} distinct cards")


if __name__ == "__main__":
    main()
