"""Le rapport Banque de Tunisie change les couleurs et les données du générateur : ses contrôles tournent dans leur propre processus."""
import subprocess
import sys
import unittest
from pathlib import Path


class BanqueTunisie(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "bt_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
