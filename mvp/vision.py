"""Synthetic top-view camera and classical OpenCV seam extraction."""

import cv2
import numpy as np


X0_PX = 36
X_PX_PER_MM = 2.0
Y0_PX = 90
Y_PX_PER_MM = 8.0
IMAGE_WIDTH = 680
IMAGE_HEIGHT = 180


def render_seam(x_m: np.ndarray, y_mm: np.ndarray, rng: np.random.Generator,
                dropout: bool = False) -> np.ndarray:
    image = np.full((IMAGE_HEIGHT, IMAGE_WIDTH), 224, dtype=np.uint8)
    noise = rng.normal(0, 7, image.shape)
    image = np.clip(image.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    points = np.column_stack((np.rint(X0_PX + 1000 * x_m * X_PX_PER_MM),
                              np.rint(Y0_PX - y_mm * Y_PX_PER_MM))).astype(np.int32)
    cv2.polylines(image, [points], False, 20, 2, lineType=cv2.LINE_8)
    if dropout:
        left, right = 260, 360
        image[:, left:right] = 224
    return image


def detect_seam(image: np.ndarray, x_m: np.ndarray) -> np.ndarray:
    """Return lateral millimetres; NaN means no camera observation."""
    mask = image < 90
    found = np.full(len(x_m), np.nan, dtype=np.float32)
    for i, x in enumerate(x_m):
        column = int(round(X0_PX + 1000 * x * X_PX_PER_MM))
        ys = np.flatnonzero(mask[:, max(0, column - 1):column + 2].any(axis=1))
        if len(ys):
            found[i] = (Y0_PX - float(np.mean(ys))) / Y_PX_PER_MM
    return found
