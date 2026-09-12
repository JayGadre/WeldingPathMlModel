# Progress

- Read user instructions.
- Investigated `dataset.py`, `temperature.py`, `material.py` to understand the simulation logic.
- Identified that the lateral y-grid in `dataset.py` skipped the weld centerline `y=0`, causing maximum observed temperatures to only reach ~371 C instead of the expected melting point (~1500 C).
- Fixed the bug by modifying `ys = np.linspace(-PLATE_WIDTH/2, PLATE_WIDTH/2, 11)` in `dataset.py` so it includes `0.0`.
- Created `verify.py` to generate 1 sample dataset and enforce all correctness assertions (CSV structure, temperature bounds, max deformation bounds, and weld proximity for max values).
- Ran `python verify.py` which completed successfully with realistic temperature range (20 C to 1500 C) and max deformation (~1.4 mm).

Last visited: 2026-09-12T16:11:00+05:30
