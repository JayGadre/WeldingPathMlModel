"""Bounded, spatially smoothed toolpath offsets in millimetres."""

import numpy as np


MAX_OFFSET_MM = 3.0
SMOOTHING_WEIGHTS = (1, 2, 3, 2, 1)


def smooth_bounded(offset_mm: np.ndarray, max_mm: float = MAX_OFFSET_MM) -> np.ndarray:
    values = np.clip(np.asarray(offset_mm, dtype=np.float64), -max_mm, max_mm)
    if len(values) < 3:
        return values
    padded = np.pad(values, (2, 2), mode="edge")
    return np.convolve(padded, np.asarray(SMOOTHING_WEIGHTS) / sum(SMOOTHING_WEIGHTS), mode="valid")


def corrections(pred_y: np.ndarray, pred_z: np.ndarray,
                observed_y: np.ndarray) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    zero = np.zeros_like(pred_y)
    visible = np.isfinite(observed_y)
    vision_y = np.where(visible, observed_y, 0.0)
    fused_y = np.where(visible, pred_y + 0.85 * (observed_y - pred_y), pred_y)
    return {
        "fixed": (zero, zero),
        "prediction": (smooth_bounded(pred_y), smooth_bounded(pred_z)),
        "vision": (smooth_bounded(vision_y), zero),
        "prediction_vision": (smooth_bounded(fused_y), smooth_bounded(pred_z)),
    }
