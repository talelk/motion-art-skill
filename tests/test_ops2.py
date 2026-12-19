"""Operations sample, version 2: its own colours and data, so its own process."""
import subprocess
import sys
import unittest
from pathlib import Path


class OpsSampleV2(unittest.TestCase):
    def test_report(self):
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", "ops2_cases"], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
