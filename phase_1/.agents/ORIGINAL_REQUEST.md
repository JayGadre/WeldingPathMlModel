# Original User Request

## Initial Request — 2026-09-12T16:05:48+05:30

Build Phase 1 of a welding path optimization system: a physics-based heat warping simulation that generates a structured dataset suitable for training a Physics-Informed Neural Network (PINN) to predict weld-induced metal deformations. The simulation models a welding arc moving along a predefined straight line on a flat rectangular mild steel plate, computing the transient temperature field, thermal stresses, and resulting deformations at every point and timestep. The output is a comprehensive CSV dataset capturing all spatiotemporal variables needed for PINN training.

This is part of a larger 5-phase prototype project. The code must be production-quality: modular, well-named, thoroughly documented, and easy to understand — as if written by a senior engineer at an industrial robotics company.

Working directory: `D:\Coding Projects\VibeCodeIndustryProject\phase_1`
Integrity mode: development

## Team Structure

Organise the work using these specialised roles:

1. **Head Orchestrator** — Plans the architecture, assigns tasks to other agents, reviews outputs, ensures consistency across all modules, and makes final integration decisions.
2. **Physics Domain Expert** — Deeply analyses the thermomechanical physics of welding: identifies all factors responsible for heat-induced deformation (Goldak heat source model, Rosenthal solution, thermal expansion, residual stress, phase transformations, boundary conditions, cooling effects). Produces a written physics specification that the simulation engineer implements.
3. **Simulation & Dataset Engineer** — Implements the simulation code and dataset generation pipeline based on the physics specification. Writes modular, well-tested Python code.
4. **Documentation & Walkthrough Writer** — Creates comprehensive documentation: a README, a walkthrough guide explaining how the simulation works and how the dataset is generated, inline docstrings, and a data dictionary for the output CSV columns.
5. **Additional agents** as needed (e.g., a code reviewer, a testing agent).

## Requirements

### R1. Physics-Based Thermal-Mechanical Simulation

Build an analytical (non-FEA) simulation of a welding arc moving along a straight line on a flat rectangular mild steel plate. The simulation must model:
- Transient temperature field using the Goldak double-ellipsoid or Rosenthal moving heat source model
- Temperature-dependent material properties of mild steel
- Thermal strain and deformation computation from the temperature gradients
- Appropriate boundary conditions (convection, radiation, clamping/fixtures)
- The welding arc moving at a configurable speed along a predefined path

The simulation must be parameterised so that welding conditions (speed, power, voltage, current), plate geometry (length, width, thickness), and material properties can be varied to generate diverse training samples.

### R2. PINN-Ready Dataset Output

The simulation must produce a CSV dataset where each row represents a measurement at a specific spatial point and timestep. The dataset must include all fields that a PINN would need as inputs and training targets:
- Spatial coordinates (x, y, z)
- Time (t)
- Welding process parameters (speed, power, heat input, etc.)
- Material properties used
- Plate geometry (dimensions)
- Temperature at that point and time
- Displacement / deformation components (u_x, u_y, u_z)
- Stress and strain components if computed
- Distance from the weld line
- Any boundary condition flags

Include a configurable variable `NUM_SAMPLES` (default = 1) controlling how many different weld scenarios are generated. Each scenario should vary the welding parameters randomly within physically realistic ranges.

### R3. Modular, Professional Code Structure

All code must be organised into clearly named Python modules within the `phase_1/` directory. Expected structure (the team may adjust as needed, but the spirit must be maintained):
- Separate modules for: configuration/constants, material properties, heat source model, temperature solver, deformation computation, dataset generation pipeline, and a main entry point
- Every function must have a docstring
- Every module must have a module-level docstring
- A `requirements.txt` listing all dependencies
- A single `main.py` entry point that runs the full pipeline

### R4. Documentation & Walkthrough

Produce:
- A `README.md` explaining the project, how to install dependencies, how to run the simulation, and what the output contains
- A `WALKTHROUGH.md` that explains step-by-step how the simulation generates the dataset: the physics model used, the mathematical equations implemented, the flow of data through the code, and a description of every column in the output CSV (data dictionary)
- A `PHYSICS_SPEC.md` documenting the physics domain analysis: all factors responsible for welding deformation, which ones are modelled and which are simplified, and the governing equations with variable definitions

### R5. Correctness Verification

The simulation must include a verification script or test that:
- Runs the simulation with `NUM_SAMPLES = 1`
- Validates that the output CSV is non-empty and has the expected columns
- Checks that temperature values are physically plausible (ambient ≤ T ≤ melting point of steel)
- Checks that deformation values are in a realistic range (sub-millimeter to a few mm)
- Prints a summary of the generated dataset (shape, column names, min/max of key fields)

## Acceptance Criteria

### Simulation Correctness
- [ ] Running `main.py` with `NUM_SAMPLES = 1` produces a CSV file with at least 100 data points
- [ ] Temperature values in the dataset fall within [20°C, 1500°C] (ambient to near-melting for steel)
- [ ] Maximum deformation values are in the range [0, 10mm] — physically plausible for a welded steel plate
- [ ] The temperature field shows expected behaviour: highest near the weld line, decreasing with distance
- [ ] Deformation shows expected behaviour: largest near the weld zone, decreasing toward plate edges

### Code Quality
- [ ] All Python files have module-level docstrings
- [ ] All functions have docstrings
- [ ] Code runs without errors on Python 3.10+ with only standard scientific Python libraries (NumPy, SciPy, pandas, matplotlib)
- [ ] A `requirements.txt` file exists and lists all dependencies

### Documentation
- [ ] `README.md` exists with install and run instructions
- [ ] `WALKTHROUGH.md` exists with step-by-step explanation of the simulation pipeline and a data dictionary
- [ ] `PHYSICS_SPEC.md` exists with the physics analysis and governing equations

### Dataset Structure
- [ ] Output CSV includes at minimum: x, y, z, t, temperature, u_x, u_y, u_z, weld_speed, heat_input
- [ ] The CSV has a header row with descriptive column names
- [ ] Each row represents a unique (x, y, z, t) measurement point

### Verification
- [ ] A verification script exists and passes when run after `main.py`
- [ ] The verification script prints a human-readable summary of the dataset
