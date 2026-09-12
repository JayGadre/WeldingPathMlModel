# Original User Request

## Initial Request — 2026-09-10T15:50:10Z

Simulation-only research prototype of an AI-Based Adaptive Robotic Welding Digital Twin. Operates a PyBullet 3D kinematics cell, a reduced-order thermo-mechanical physics model, a PyTorch Physics-Informed Neural Network (PINN) with PDE physics loss, an adaptive trajectory compensation controller, a FastAPI backend service, and an interactive React + Three.js web dashboard.

Working directory: `d:\Coding Projects\VibeCodeIndustryProject`
Integrity mode: `development`

## Requirements

### R1. PyBullet 3D Simulation & Kinematic Robotic Cell
- PyBullet 6-DOF robotic arm (KUKA iiwa or UR5) carrying a welding torch TCP.
- Solves Inverse Kinematics (IK) to position torch tip along planned and corrected 3D waypoints.
- Metal butt-joint workpiece plates with configurable dimensions, thickness, and material properties.

### R2. Reduced-Order Thermo-Mechanical Physics Model
- Solves 1D/2D heat conduction equation: ∂T/∂t = α ∂²T/∂x² + Q(x,t)/(ρ c) - h_cool (T - T_amb).
- Computes thermal strain ε_thermal = α_T (T - T_amb) and structural displacements:
  - Lateral S-curve displacement u_y(x,t)
  - Vertical bowing displacement u_z(x,t)

### R3. PyTorch Physics-Informed Neural Network (PINN)
- Deep MLP mapping [x, t, Q, v] -> [T, u_y, u_z].
- Calculates PyTorch automatic differentiation (`torch.autograd`) heat PDE residual R_T.
- Optimizes composite loss: L = λ_pde L_pde + λ_ic L_ic + λ_bc L_bc + λ_data L_data + λ_mech L_mech.
- Saves model checkpoint to `models/pinn_best.pt` and evaluates MAE, RMSE, and R².

### R4. Adaptive Trajectory Compensation Controller
- Calculates toolpath compensation P_corrected = P_planned + u_predicted_dev with smoothing filters and safety velocity interlocks.

### R5. FastAPI Backend REST Service
- Exposes clean API endpoints: GET /api/health, GET /api/config, POST /api/simulation/run, POST /api/simulation/reset, POST /api/pinn/predict, POST /api/adaptive/run, GET /api/results/latest, GET /api/results/telemetry, GET /api/pinn/metrics, GET /api/experiments.

### R6. Interactive React + TypeScript + Three.js Web Dashboard
- Renders interactive 3D digital twin viewport showing 3D Robot Arm, Workpiece, Planned (YELLOW), Actual (RED), PINN Predicted (BLUE), Corrected (GREEN) paths, and 3D deviation vectors.
- Interactive controls for 5 experiment scenarios, sliders for heat input, speed, material diffusivity, expansion coefficient, thickness.
- Metrics panel, PINN physics loss breakdown, parameter glossary, and interactive Chart.js diagnostic plots.

## Acceptance Criteria

### 3D Digital Twin & Trajectory Semantics
- [ ] YELLOW line represents Planned Nominal Trajectory.
- [ ] RED line represents Actual Deformed Seam (Ground Truth Physics).
- [ ] BLUE line represents PINN Predicted Seam.
- [ ] GREEN line represents Adaptive Corrected Trajectory.
- [ ] 3D deviation vectors render between planned and actual points.

### Physics-Informed Neural Network (PINN)
- [ ] PyTorch autograd computes ∂T/∂t and ∂²T/∂x² for PDE physics loss.
- [ ] Loss weights λ_pde, λ_ic, λ_bc, λ_data, λ_mech are user-configurable.
- [ ] Model checkpoint is exported to models/pinn_best.pt.

### Web Dashboard & API Integration
- [ ] User can trigger simulation runs, PINN training, and adaptive correction directly from the browser UI.
- [ ] Telemetry data is exportable as CSV.
- [ ] `npm run build` compiles cleanly with zero TypeScript errors.
