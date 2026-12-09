# Phase 1: reduced-order seam dataset

Run from the repository root with Python 3.12 and NumPy:

```powershell
python -m phase_1.generate
python -m unittest phase_1.checks
python -m phase_1.diagnostics
```

`data/mvp/index.json` assigns whole scenarios to train/validation/test (84/18/18 at the default 120 scenarios). Every `scenario_*.npz` stores `x_m`, `t_s`, `temperature_c`, `u_y_mm`, `u_z_mm`, and its process parameters. The arrays are noiseless; image sensor noise is generated separately in the demo.

The previous 36-column `welding_dataset.csv`, Rosenthal modules, `verify.py`, and related CSVs are retained only as **legacy experiments**. They do not feed the MVP or its PINN. The current equations and limitations are in `PHYSICS_SPEC.md`.
