"""Flight deck, version 2: its colours and tables are its own, so it runs in its own process."""
import subprocess
import sys
import unittest
from pathlib import Path


class FlightDeckV2(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "flightdeck2_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
