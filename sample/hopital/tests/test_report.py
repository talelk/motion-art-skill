"""Run from the report folder: python3 -m unittest discover -s tests"""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import report  # noqa: E402
import daxsim  # noqa: E402

D = report.data
FUNCTIONS = daxsim.parse_functions((report.skill / "assets/dax/functions.tmdl").read_text())
RUN = daxsim.Engine(FUNCTIONS, {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}, daxsim.tables(report.MODEL)).run
MONTHS = [{("Months", "Mois"): {f"{i + 1:02d} {m}"}} for i, m in enumerate(D.MONTHS)]
HOURS = [{("Hours", "Heure"): {h[1]}} for h in D.HOURS]
LEVERS = [{("Levers", "Levier"): {r[1]}} for r in D.LEVER_ROWS]
PAGE = {"Card floors": MONTHS, "Card er": HOURS, "Card levers": LEVERS, "Card ground 1": [{}], "Card ground 2": [{}], "Card ground 3": [{}]}


def svg_of(uri):
    return unquote(uri.split(",", 1)[1])


class Report(unittest.TestCase):
    def test_every_picture_in_every_state(self):
        for name in report.pages.CARDS:
            for state in PAGE[name]:
                with self.subTest(name, state=state):
                    uri = RUN(f"[{name}]", state)
                    self.assertLess(len(uri), 28000)
                    ET.fromstring(svg_of(uri))

    def test_beds_drawn_are_beds_counted(self):
        """January: the missing beds in the title are the census above capacity, computed from the data."""
        jan = [o for o in D.OCCUPATION if o[0] == 1]
        over = sum(max(0, n - D.SERVICES[i - 1][4]) for _, i, n in jan)
        self.assertEqual(RUN("[Over]", MONTHS[0]), over)
        self.assertIn(f"il manque {over} lits", svg_of(RUN("[Card floors]", MONTHS[0])))

    def test_stretchers_follow_the_month(self):
        for i, state in enumerate(MONTHS):
            board = D.ED[i][2]
            picture = svg_of(RUN("[Card floors]", state))
            self.assertEqual(picture.count("href='#s'"), board, D.MONTHS[i])

    def test_hour_scene(self):
        for h, state in zip(D.HOURS, HOURS, strict=True):
            picture = svg_of(RUN("[Card er]", state))
            self.assertEqual(picture.count("href='#S'"), h[5], h[1])  # stretchers in the corridor
            self.assertEqual(picture.count("href='#O'"), h[4], h[1])  # patients in boxes
            self.assertEqual(picture.count("href='#P'"), h[3], h[1])  # patients in the waiting room

    def test_lever_cost_beside_gain(self):
        for r, state in zip(D.LEVER_ROWS, LEVERS, strict=True):
            picture = svg_of(RUN("[Card levers]", state))
            self.assertIn(RUN('FORMAT ( [Lever cost], "0.00", "fr-FR" )', state), picture)
            self.assertEqual(picture.count("href='#R'"), max(0, D.BASE_EFFECT[0] - r[6]), r[1])


if __name__ == "__main__":
    unittest.main()
