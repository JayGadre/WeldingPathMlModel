"""Synthetic vision and controller regression checks."""

import unittest

import numpy as np

from mvp.controller import corrections
from mvp.vision import detect_seam, render_seam


class VisionControllerChecks(unittest.TestCase):
    def test_detection_and_dropout(self):
        x = np.linspace(0, 0.3, 101)
        actual = np.sin(np.pi * x / 0.3).astype(np.float32)
        rng = np.random.default_rng(10)
        observed = detect_seam(render_seam(x, actual, rng), x)
        self.assertTrue(np.isfinite(observed).all())
        self.assertLess(float(np.mean(np.abs(observed - actual))), 0.08)
        missing = detect_seam(render_seam(x, actual, rng, dropout=True), x)
        self.assertGreater(int(np.isnan(missing).sum()), 5)

    def test_correction_uses_prediction_when_camera_missing(self):
        predicted_y = np.full(101, 0.5)
        predicted_z = np.full(101, 0.2)
        observed = np.full(101, np.nan)
        paths = corrections(predicted_y, predicted_z, observed)
        np.testing.assert_allclose(paths["prediction_vision"][0], paths["prediction"][0])
        np.testing.assert_allclose(paths["prediction_vision"][1], paths["prediction"][1])
        observed[:] = 1.0
        fused = corrections(predicted_y, predicted_z, observed)["prediction_vision"][0]
        self.assertTrue(np.all(fused > predicted_y))
        self.assertTrue(np.all(fused < observed))


if __name__ == "__main__":
    unittest.main()
