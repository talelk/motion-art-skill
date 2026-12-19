"""Royal Air Maroc, plan 2037: its colours and its data are its own, so it runs in a process of its own."""
import subprocess
import sys
import unittest
from pathlib import Path


class RoyalAirMaroc2037(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "ram_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
