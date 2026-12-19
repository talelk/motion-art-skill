"""The BNET report changes the colours and data of the generator, so its checks run in their own process."""
import subprocess
import sys
import unittest
from pathlib import Path


class Bnet(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "bnet_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
