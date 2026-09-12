"""
Configuration parameters for the welding simulation.

This module contains all configurable constants for the simulation,
including plate geometry, welding parameters, grid resolution,
and boundary condition definitions.
"""

# ── Dataset generation control ────────────────────────────────────────────────
NUM_SAMPLES = 1  # Number of random weld scenarios to generate

# ── Plate geometry [SI units: metres] ─────────────────────────────────────────
PLATE_LENGTH = 0.3       # m  (300 mm)
PLATE_WIDTH = 0.2        # m  (200 mm)
PLATE_THICKNESS = 0.01   # m  (10 mm)

# ── Environment ───────────────────────────────────────────────────────────────
AMBIENT_TEMP = 293.15    # K  (20 °C)

# ── Fixture / clamping definition ─────────────────────────────────────────────
# The plate is clamped at both short edges (x = 0 and x = PLATE_LENGTH).
# CLAMP_WIDTH defines how far inward from each edge the clamp extends.
CLAMP_WIDTH = 0.015      # m  (15 mm clamp zone on each end)

# ── Grid resolution ──────────────────────────────────────────────────────────
# These control how many spatial points are sampled.
# Higher values produce more data points per simulation but take longer.
NX = 30   # Points along weld direction (x)
NY = 25   # Points across the plate (y) — non-uniform, denser near weld line
NZ = 5    # Points through thickness (z)
NT = 20   # Number of timesteps

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_CSV = "welding_dataset.csv"
