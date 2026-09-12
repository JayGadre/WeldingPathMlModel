# Implementation Plan: AI-Based Adaptive Robotic Welding Digital Twin

## Architectural Blueprint
The project consists of 6 primary sub-systems (R1 through R6) plus E2E verification:
1. **PyBullet 3D Simulation & Kinematic Robotic Cell (R1)**: 6-DOF robot arm, torch TCP, IK solver, metal butt-joint workpiece.
2. **Reduced-Order Thermo-Mechanical Physics Model (R2)**: 1D/2D heat conduction PDE, Gaussian heat source, thermal strain & structural deformation ($u_y, u_z$).
3. **PyTorch Physics-Informed Neural Network (PINN) (R3)**: Deep MLP $[x, t, Q, v] \to [T, u_y, u_z]$, `torch.autograd` heat PDE residual $R_T$, loss weighting, checkpoint export to `models/pinn_best.pt`, evaluation metrics (MAE, RMSE, $R^2$).
4. **Adaptive Trajectory Compensation Controller (R4)**: Toolpath compensation $P_{corrected} = P_{planned} + u_{predicted}$, smoothing filter, velocity interlocks.
5. **FastAPI Backend REST Service (R5)**: Clean REST endpoints (`/api/health`, `/api/config`, `/api/simulation/run`, `/api/simulation/reset`, `/api/pinn/predict`, `/api/adaptive/run`, `/api/results/latest`, `/api/results/telemetry`, `/api/pinn/metrics`, `/api/experiments`).
6. **Interactive React + Three.js Web Dashboard (R6)**: 3D Digital Twin Viewport showing 3D Robot Arm, Workpiece, Planned (YELLOW), Actual (RED), PINN Predicted (BLUE), Corrected (GREEN) trajectories, 3D deviation vectors, interactive controls, metrics panel, physics loss breakdown, glossary, Chart.js diagnostic plots.

---

## Milestone Decomposition & Task Breakdown

### Milestone 0: Audit & Gap Analysis
- Explore existing repository structure, standalone scripts (`run_simulation.py`, `welding_simulation.py`, `train_pinn.py`, etc.), backend code in `backend/app/`, and frontend code in `frontend/src/`.
- Identify missing implementations, bugs, or unfulfilled acceptance criteria across R1-R6.

### Milestone 1: PyBullet 3D Kinematics Cell (R1)
- Verify/Implement 6-DOF robotic arm simulation with welding torch TCP.
- Implement IK solver for positioning torch tip along 3D waypoints.
- Configure metal butt-joint workpiece plates with configurable dimensions and properties.
- Verify standalone execution and integration with backend runner.

### Milestone 2: Reduced-Order Thermo-Mechanical Physics Engine (R2)
- Implement heat conduction solver $\frac{\partial T}{\partial t} = \alpha \frac{\partial^2 T}{\partial x^2} + \frac{Q}{\rho c} - h_{cool}(T - T_{amb})$.
- Implement Gaussian moving heat source $Q(x,t)$.
- Calculate thermal strain $\varepsilon_{thermal}$ and structural displacements $u_y(x,t)$ (lateral S-curve) and $u_z(x,t)$ (vertical bowing).
- Verify numerical stability and outputs.

### Milestone 3: PyTorch PINN Engine & Checkpoint Export (R3)
- Implement MLP architecture $[x, t, Q, v] \to [T, u_y, u_z]$.
- Implement `torch.autograd` PDE residual calculation $R_T$ for heat equation.
- Implement composite physics loss: $\mathcal{L} = \lambda_{pde}\mathcal{L}_{pde} + \lambda_{ic}\mathcal{L}_{ic} + \lambda_{bc}\mathcal{L}_{bc} + \lambda_{data}\mathcal{L}_{data} + \lambda_{mech}\mathcal{L}_{mech}$.
- Add model training & evaluation pipeline (MAE, RMSE, $R^2$).
- Export model checkpoint to `models/pinn_best.pt`.

### Milestone 4: Adaptive Trajectory Compensation Controller (R4)
- Implement toolpath compensation $P_{corrected}(x) = P_{planned}(x) + \mathbf{\hat{u}}(x,t)$.
- Implement moving average / Savitzky-Golay smoothing filter for trajectory continuity.
- Implement safety velocity interlocks (max torch speed limits, acceleration clamping).

### Milestone 5: FastAPI Backend REST Service (R5)
- Implement REST API endpoints:
  - GET `/api/health`
  - GET `/api/config`
  - POST `/api/simulation/run`
  - POST `/api/simulation/reset`
  - POST `/api/pinn/predict`
  - POST `/api/adaptive/run`
  - GET `/api/results/latest`
  - GET `/api/results/telemetry` (CSV export / json telemetry)
  - GET `/api/pinn/metrics`
  - GET `/api/experiments`
- Ensure CORS middleware and seamless connectivity with React frontend.

### Milestone 6: React + Three.js Web Dashboard (R6)
- Implement 3D Digital Twin Viewport:
  - 3D Robot Arm & Workpiece rendering.
  - Planned Trajectory (YELLOW).
  - Actual Deformed Seam (RED).
  - PINN Predicted Seam (BLUE).
  - Adaptive Corrected Trajectory (GREEN).
  - 3D deviation vectors between planned and actual points.
- Interactive controls for 5 experiment scenarios, sliders for heat input, speed, thermal diffusivity, expansion coefficient, plate thickness.
- Metrics panel, PINN physics loss breakdown, parameter glossary, Chart.js diagnostic plots.

### Milestone 7: E2E Verification & Audit Gate
- Run `npm run build` in `frontend/` to confirm zero TypeScript compile errors.
- Verify `models/pinn_best.pt` file exists and is valid.
- Test all REST endpoints.
- Confirm trajectory color semantics (YELLOW, RED, BLUE, GREEN) and interactive controls.
- Perform Forensic Auditor integrity check.

---

## Verification Criteria
1. Frontend build: `npm run build` succeeds cleanly.
2. Model Checkpoint: `models/pinn_best.pt` exists and is loadable.
3. Backend REST Service: All 10 API endpoints respond properly.
4. Trajectory Semantics: YELLOW=planned, RED=actual ground truth, BLUE=PINN predicted, GREEN=adaptive corrected.
5. Forensic Auditor: Verdict CLEAN with 0 integrity violations.
