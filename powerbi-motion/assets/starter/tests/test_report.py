"""Run from the report folder: python3 -m unittest discover -s tests"""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import report  # noqa: E402
import daxsim  # noqa: E402

FUNCTIONS = daxsim.parse_functions((report.skill / "assets/dax/functions.tmdl").read_text())
RUN = daxsim.Engine(FUNCTIONS, {k: v[0] for ms in report.MEASURES.values() for k, v in ms.items()}, daxsim.tables(report.MODEL)).run
STATES = [{("Years", "Year"): {y}} for y in report.data.YEARS]


class Report(unittest.TestCase):
    def test_every_picture_in_every_state(self):
        for name in report.pages.CARDS:
            for state in STATES:
                with self.subTest(name, state=state):
                    uri = RUN(f"[{name}]", state)
                    self.assertLess(len(uri), 32767)
                    ET.fromstring(unquote(uri.split(",", 1)[1]))

    def test_headline_figure(self):
        """Compute the expected figure from the data, not from the measure."""
        self.assertAlmostEqual(RUN("[Sales]", STATES[-1]), sum(v[-1] for v in report.data.SALES.values()))
        self.assertIn(RUN(f'FORMAT ( [Sales], "0.0", "{report.LOCALE}" )', STATES[-1]), unquote(RUN("[Card sales]", STATES[-1])))


if __name__ == "__main__":
    unittest.main()
