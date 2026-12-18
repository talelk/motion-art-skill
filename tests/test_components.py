"""Checks for the wider KR component set, against independently stated expectations."""
import unittest

from test_functions import ARABIC, FUNCTIONS, LIGHT, NS, Engine, svg, tables, texts

T = f'"{LIGHT}"'
AXIS = "'Calendar'[Date], SUM ( Operations[Passengers carried] )"
# call -> (headline, headline when every input is blank)
CARDS = {
    f'KR.AreaSpark ( "L", 5, {AXIS}, "0", "n", {T} )': "5",
    f'KR.ColumnSpark ( "L", 5, {AXIS}, "0", "n", {T} )': "5",
    f'KR.WinLoss ( "L", {AXIS}, 2900, "n", {T} )': None,
    f'KR.Bullet ( "L", 80, 90, 50, 75, "0", "n", {T} )': "80",
    f'KR.RadialGauge ( "L", 0.42, "n", {T} )': "42.0%",
    f'KR.SegmentMeter ( "L", 0.68, "n", {T} )': "68%",
    f'KR.Rating ( "L", 3.6, 5, "n", {T} )': "3.6 / 5",
    f'KR.BeforeAfter ( "L", 40, 30, FALSE (), "0", "n", {T} )': "30",
    f'KR.RangeMarker ( "L", 7, 0, 10, "0", "n", {T} )': "7",
    f'KR.Split ( "L", 30, 70, "n", {T} )': "30.0%",
    f'KR.Countdown ( "L", 12, 60, "n", {T} )': "12",
    f'KR.Rank ( "L", 2, 9, "n", {T} )': "#2 / 9",
    f'KR.Pictogram ( "L", 0.72, "n", {T} )': "7 in 10",
    f'KR.Bridge ( "L", 100, 40, 25, "0", "n", {T} )': "115",
    f'KR.BudgetBurn ( "L", 60, 100, 0.5, "n", {T} )': "60.0%",
    f'KR.Aging ( "L", 50, 25, 15, 10, "n", {T} )': "10.0%",
    f'KR.Runway ( "L", 900, 100, 12, "n", {T} )': "9.0",
}
BLANKS = ['KR.Bullet ( "L", BLANK (), BLANK (), 50, 75, "0", "n", {} )', 'KR.RadialGauge ( "L", BLANK (), "n", {} )', 'KR.SegmentMeter ( "L", BLANK (), "n", {} )',
          'KR.Rating ( "L", BLANK (), 5, "n", {} )', 'KR.BeforeAfter ( "L", BLANK (), BLANK (), TRUE (), "0", "n", {} )', 'KR.RangeMarker ( "L", BLANK (), 0, 10, "0", "n", {} )',
          'KR.Split ( "L", BLANK (), BLANK (), "n", {} )', 'KR.Countdown ( "L", BLANK (), 60, "n", {} )', 'KR.Rank ( "L", BLANK (), 9, "n", {} )', 'KR.Pictogram ( "L", BLANK (), "n", {} )',
          'KR.Bridge ( "L", BLANK (), BLANK (), BLANK (), "0", "n", {} )', 'KR.BudgetBurn ( "L", BLANK (), BLANK (), 0.5, "n", {} )', 'KR.Aging ( "L", BLANK (), BLANK (), BLANK (), BLANK (), "n", {} )',
          'KR.Runway ( "L", BLANK (), 100, 12, "n", {} )']


class Components(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = tables()
        cls.engine = Engine(FUNCTIONS, {}, cls.tables)

    def marks(self, dax, tag="rect"):
        return svg(self.engine.run(dax)).findall(f".//{NS}{tag}")

    def test_headlines_and_bounds(self):
        for dax, headline in CARDS.items():
            for theme in (LIGHT, ARABIC):
                root = svg(self.engine.run(dax.replace(LIGHT, theme)))
                if headline:
                    self.assertEqual(texts(root)[1], headline.replace("#,0", ""), dax)
                for r in root.iter(NS + "rect"):
                    x, w = float(r.get("x", 0)), float(r.get("width"))
                    self.assertTrue(0 <= x and w >= 0 and x + w <= 264.01, (dax, r.attrib))

    def test_blanks(self):
        for dax in BLANKS:
            self.assertEqual(texts(svg(self.engine.run(dax.format(T))))[1], "—", dax)

    def test_series(self):
        daily = {}
        for r in self.tables["Operations"]:
            daily[r[("Operations", "Date")]] = daily.get(r[("Operations", "Date")], 0) + r[("Operations", "Passengers carried")]
        wins = sum(v >= 2900 for v in daily.values())
        self.assertTrue(0 < wins < len(daily))
        self.assertEqual(texts(svg(self.engine.run(f'KR.WinLoss ( "L", {AXIS}, 2900, "n", {T} )')))[1], f"{wins} / {len(daily)}")
        bars = self.marks(f'KR.ColumnSpark ( "L", 5, {AXIS}, "0", "n", {T} )')[1:]
        self.assertEqual(len(bars), len(daily))
        self.assertAlmostEqual(max(float(b.get("height")) for b in bars), 26, places=2)
        self.assertEqual([b.get("fill") for b in bars].count("#BF1239"), 1)

    def test_geometry(self):
        widths = [float(r.get("width")) for r in self.marks(f'KR.Aging ( "L", 50, 25, 15, 10, "n", {T} )')[1:]]
        self.assertEqual(widths, [116, 58, 34.8, 23.2])
        bridge = [float(r.get("height")) for r in self.marks(f'KR.Bridge ( "L", 100, 40, 25, "0", "n", {T} )')[1:]]
        self.assertAlmostEqual(bridge[0] + bridge[1] - bridge[2], bridge[3], places=1)
        self.assertEqual(self.marks(f'KR.BudgetBurn ( "L", 60, 100, 0.5, "n", {T} )')[2].get("fill"), "#B1201F")
        self.assertEqual(self.marks(f'KR.BudgetBurn ( "L", 40, 100, 0.5, "n", {T} )')[2].get("fill"), "#00776C")

    def test_insights(self):
        run = self.engine.run
        self.assertEqual(run('KR.Insight.Change ( "Revenue", 110, 100, "last year", "en-US" )'), "Revenue is up 10.0% against last year.")
        self.assertEqual(run('KR.Insight.Change ( "Revenue", 100, 100, "last year", "en-US" )'), "Revenue is level with last year.")
        self.assertEqual(run('KR.Insight.Change ( "Revenue", 5, 0, "last year", "en-US" )'), "Revenue: not enough data to compare.")
        self.assertEqual(run('KR.Insight.Gap ( "Cost", 80, 100, FALSE (), "0", "en-US" )'), "Cost meets its target, with a margin of 20.")
        by = {}
        for r in self.tables["Operations"]:
            by[r[("Operations", "Route")]] = by.get(r[("Operations", "Route")], 0) + r[("Operations", "Passengers carried")]
        top = max(by, key=by.get)
        self.assertEqual(run('KR.Insight.TopDriver ( "passengers", Route[Route], SUM ( Operations[Passengers carried] ), "en-US" )'), f"{top} accounts for {by[top] / sum(by.values()):.1%} of passengers.")


if __name__ == "__main__":
    unittest.main()
