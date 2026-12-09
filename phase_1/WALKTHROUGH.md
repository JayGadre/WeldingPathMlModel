# Legacy Phase 1 Walkthrough: Welding Dataset Generation

**Historical note:** This describes the earlier 3D Rosenthal CSV experiment. The current MVP uses `reduced_order.py`, `generate.py`, and the scientific contract in `PHYSICS_SPEC.md`. Do not train or evaluate the current PINN from the dataset described below.

This document explains the architecture of the Phase 1 codebase, the physics implemented, and a data dictionary for the final PINN-ready dataset.

## Codebase Architecture

The project is structured into modular Python files to ensure maintainability:

1. **`config.py`**: Centralises parameters (plate geometry, ambient temperature, clamping dimensions, grid resolution).
2. **`material.py`**: Defines the `MildSteel` class. Crucially, it models temperature-dependent yield stress and integrated thermal strain ($\int \alpha(T) dT$), which captures the non-linear expansion at high temperatures.
3. **`heat_source.py`**: Models the welding arc, converting voltage, current, and efficiency into effective heat input ($Q$).
4. **`temperature.py`**: Implements the Rosenthal transient 3D analytical solution for a moving point heat source. It computes the temperature field based on distance to the arc and thermal properties.
5. **`deformation.py`**: Implements a mechanistic thermal-stress model. It calculates unconstrained thermal stress, applies a temperature-dependent yield cap (perfect plasticity), and derives elastic and plastic strains. The displacement field ($u_x, u_y, u_z$) is then constructed based on these strains and the structural constraints of the clamped plate.
6. **`dataset.py`**: Orchestrates the process. It builds a non-uniform spatial grid (denser near the weld line), iterates through time steps, and generates both "true" physics variables and "observed" (noisy) variables.
7. **`main.py`**: The CLI entry point to run the dataset generation or a single-row verification.

## Generation Pipeline

> [!TIP]
> Run `python main.py --verify-row` to see a detailed, human-readable printout of a single data point with units, perfect for quickly validating the physics chain without generating the full dataset.

When generating the full dataset (`python main.py`):
1. A random set of welding parameters (V, I, speed, efficiency) is sampled.
2. A temporal-spatial grid is constructed ($30 \times 25 \times 5$ spatial points across 20 timesteps).
3. The temperature solver calculates the local temperature.
4. The mechanics solver computes the integrated thermal strain, yield-capped stress, and displacements.
5. Simulated sensor noise is added to separate deterministic ground truth from realistic training data.
6. The row is appended to a pandas DataFrame and saved to `welding_dataset.csv`.

## Data Dictionary (36 Columns)

The output CSV contains 75,000 rows (for 1 sample) with the following schema:

### Identifiers & Grid
* `sample_id`: Integer ID for the welding scenario.
* `x, y, z`: Spatial coordinates in meters.
* `t`: Time since start of weld in seconds.

### Process Parameters
* `voltage` (V), `current` (A), `efficiency` (-), `weld_speed` (m/s)
* `power` (W): Effective heat power ($Q = \eta V I$).
* `heat_input` (J/m): Heat per unit length ($Q / v$).

### Material Identity
* `material`: String identifier ("mild_steel").
* `thermal_conductivity`, `specific_heat`, `density`, `youngs_modulus`: Constant base properties.
* `thermal_expansion_coeff`: CTE evaluated at the local temperature ($1/K$).

### Geometry & Heat Source
* `plate_length`, `plate_width`, `plate_thickness`: Plate dimensions (m).
* `weld_x_position`: Instantaneous x-coordinate of the moving arc (m).
* `dist_to_weld`: Shortest distance to the weld centreline (m).
* `dist_to_arc`: 3D Euclidean distance to the instantaneous arc position (m).

### True Physics Outputs (Ground Truth)
* `temperature`: True calculated temperature (°C).
* `thermal_strain`: Integrated thermal strain (-).
* `stress_approx`: True stress constrained by the yield limit (MPa).
* `u_x, u_y, u_z`: True structural displacement (mm).
* `displacement_magnitude`: Euclidean norm of displacement (mm).

### Noisy Sensor Observations (PINN Training Inputs)
* `temperature_obs`: Temperature with Gaussian noise ($\sigma = 2^\circ C$).
* `u_x_obs, u_y_obs, u_z_obs`: Displacements with Gaussian noise ($\sigma = 0.05$ mm).

### Boundary Condition Flags
* `is_boundary`: $1$ if the point lies on any outer face of the plate.
* `is_clamped`: $1$ if the point lies within the clamped fixture zones at either end.
