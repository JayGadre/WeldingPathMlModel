# Shared Context Index

## Project Scope
AI-Based Adaptive Robotic Welding Digital Twin featuring:
- PyBullet 3D kinematic robotic cell (6-DOF robot arm + torch TCP + IK solver + butt-joint plate)
- 1D/2D reduced-order thermo-mechanical physics PDE model (heat conduction, Gaussian moving heat source, thermal strain, $u_y, u_z$ displacements)
- PyTorch Physics-Informed Neural Network (PINN) with autograd heat PDE residual loss, loss weighting, MAE/RMSE/$R^2$ metrics, checkpoint saved to `models/pinn_best.pt`
- Adaptive trajectory compensation controller ($P_{corrected} = P_{planned} + u_{predicted}$), smoothing, safety velocity interlocks
- FastAPI backend REST service (10 REST endpoints)
- React + Three.js web dashboard (3D Digital Twin, YELLOW/RED/BLUE/GREEN path rendering, 3D deviation vectors, experiment scenarios, controls, loss breakdown, diagnostic plots)

## Working Directory Layout
- `.agents/orchestrator/` — Orchestrator metadata
- `backend/app/` — FastAPI REST API, physics, PINN, simulation, control modules
- `frontend/src/` — React, Three.js, Lucide icons, Chart.js components
- `models/` — Exported PINN model checkpoints (`models/pinn_best.pt`)
- `data/` — Simulation datasets (`data/pinn_dataset.csv`)

## Trajectory Color Semantics (Strict Standard)
- **YELLOW**: Planned Nominal Trajectory
- **RED**: Actual Deformed Seam (Ground Truth Physics)
- **BLUE**: PINN Predicted Seam
- **GREEN**: Adaptive Corrected Trajectory
