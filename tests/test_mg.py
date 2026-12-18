"""The Magasin Général report swaps the design tokens and the data of the generator, so its checks run in a process of their own."""
import subprocess
import sys
import unittest
from pathlib import Path


class MagasinGeneral(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "mg_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
