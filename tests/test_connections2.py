"""Connections desk, version 2: colours and tables of its own, so a process of its own."""
import subprocess
import sys
import unittest
from pathlib import Path


class ConnectionsDeskV2(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "connections2_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
