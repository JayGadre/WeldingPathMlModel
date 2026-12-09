"""Run the current Phase 1 checks without changing any dataset file."""

import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase_1.checks import ReducedOrderChecks


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ReducedOrderChecks))
    raise SystemExit(0 if result.wasSuccessful() else 1)
