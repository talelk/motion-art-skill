"""TAQA Morocco, édition application : couleurs et données à part, donc processus à part."""
import subprocess
import sys
import unittest
from pathlib import Path


class TaqaCockpit(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "cockpit_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
