"""Meaningful validation of the reduced-order generator and split contract."""

from pathlib import Path
import tempfile
import unittest

import numpy as np

from phase_1.generate import generate
from phase_1.reduced_order import DEFAULT, gaussian_source, simulate


class ReducedOrderChecks(unittest.TestCase):
    def test_units_source_and_initial_boundary_conditions(self):
        x = np.linspace(0, DEFAULT.length_m, DEFAULT.nx)
        for center in (0.0, 0.15, DEFAULT.length_m):
            self.assertAlmostEqual(np.trapezoid(gaussian_source(x, center), x), 1.0, places=10)
        self.assertAlmostEqual(DEFAULT.heated_area_m2, 0.0004)
        self.assertTrue(0 < DEFAULT.diffusivity_m2_s < 2e-5)
        d = simulate(3500, 0.005, 1)
        np.testing.assert_allclose(d["temperature_c"][0], DEFAULT.ambient_c)
        np.testing.assert_allclose(d["u_y_mm"][0], 0)
        np.testing.assert_allclose(d["u_z_mm"][0], 0)
        np.testing.assert_allclose(d["u_y_mm"][:, [0, -1]], 0, atol=1e-6)
        np.testing.assert_allclose(d["u_z_mm"][:, [0, -1]], 0, atol=1e-6)
        self.assertTrue(np.isfinite(d["temperature_c"]).all())
        self.assertLess(d["temperature_c"].max(), 1100)

    def test_cooling_sensitivity_and_signed_seam(self):
        base = simulate(3500, 0.005, 1)
        negative = simulate(3500, 0.005, -1)
        zero = simulate(3500, 0.005, 0)
        hot = simulate(4500, 0.005, 1)
        slow = simulate(3500, 0.003, 1)
        self.assertGreater(base["temperature_c"].max(), DEFAULT.ambient_c + 20)
        self.assertLess(base["temperature_c"][-1].mean(), base["temperature_c"][-18].mean())
        self.assertGreater(hot["temperature_c"].max(), base["temperature_c"].max())
        self.assertGreater(slow["temperature_c"].max(), base["temperature_c"].max())
        np.testing.assert_allclose(base["u_y_mm"], -negative["u_y_mm"])
        np.testing.assert_allclose(zero["u_y_mm"], 0)
        self.assertGreater(np.max(np.abs(base["u_y_mm"])), 0.1)

    def test_reproducibility_and_split_isolation(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            ia = generate(Path(a), count=20, seed=2026)
            ib = generate(Path(b), count=20, seed=2026)
            self.assertEqual(ia, ib)
            ids = {s: {r["scenario_id"] for r in ia["scenarios"] if r["split"] == s}
                   for s in ("train", "val", "test")}
            self.assertEqual([len(ids[s]) for s in ("train", "val", "test")], [14, 3, 3])
            self.assertFalse(ids["train"] & ids["val"])
            self.assertFalse(ids["train"] & ids["test"])
            with np.load(Path(a) / ia["scenarios"][0]["file"]) as x, np.load(Path(b) / ib["scenarios"][0]["file"]) as y:
                np.testing.assert_array_equal(x["temperature_c"], y["temperature_c"])


if __name__ == "__main__":
    unittest.main()
