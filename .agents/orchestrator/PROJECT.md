# Project: AI-Based Adaptive Robotic Welding Digital Twin

## Architecture
- **Backend Service**: FastAPI REST API (`backend/app/main.py`, `backend/app/api/routes.py`).
- **Physics Engine**: 1D/2D continuous transient heat conduction & thermal strain thermo-mechanical model (`backend/app/physics/thermo_model.py`).
- **PINN Neural Net**: PyTorch Physics-Informed Neural Network mapping $[x, t, Q, v] \to [T, u_y, u_z]$ with autograd heat PDE residual loss (`backend/app/pinn/`).
- **Kinematic Cell**: PyBullet 3D simulation with 6-DOF KUKA iiwa / UR5 manipulator, torch TCP, and IK solver (`backend/app/simulation/`).
- **Adaptive Controller**: Trajectory compensation $P_{corrected} = P_{planned} + u_{predicted}$ with smoothing and velocity interlocks (`backend/app/control/adaptive_controller.py`).
- **Web Dashboard**: React 18, TypeScript, Three.js 3D viewport, Chart.js diagnostic plots, interactive controls (`frontend/src/`).
- **Model Checkpoints**: Exported weights saved to `models/pinn_best.pt`.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | PyBullet 3D Kinematics Cell (R1) | `backend/app/simulation/` | none | PLANNED |
| M2 | Reduced-Order Thermo-Mechanical Physics (R2) | `backend/app/physics/` | none | PLANNED |
| M3 | PyTorch PINN Model & Checkpoint Export (R3) | `backend/app/pinn/`, `models/pinn_best.pt` | M2 | PLANNED |
| M4 | Adaptive Trajectory Compensation Controller (R4) | `backend/app/control/` | M2, M3 | PLANNED |
| M5 | FastAPI Backend REST Service (R5) | `backend/app/api/`, `backend/app/main.py` | M1-M4 | PLANNED |
| M6 | React + Three.js Web Dashboard (R6) | `frontend/src/` | M5 | PLANNED |
| M7 | E2E Integration & Verification | Project Root | M1-M6 | PLANNED |

## Interface Contracts
### Backend REST API ↔ React Frontend
- `GET /api/health` -> `{ status: "ok", timestamp: string, models_loaded: boolean }`
- `GET /api/config` -> `{ scenarios: object, default_config: object, color_legend: object }`
- `POST /api/simulation/run` -> `{ success: boolean, telemetry: Array<TelemetryPoint>, metrics: SimulationMetrics }`
- `POST /api/simulation/reset` -> `{ success: boolean, message: string }`
- `POST /api/pinn/predict` -> `{ T: float[], u_y: float[], u_z: float[] }`
- `POST /api/adaptive/run` -> `{ corrected_trajectory: Array<Point3D> }`
- `GET /api/results/latest` -> `{ result: SimulationResult }`
- `GET /api/results/telemetry` -> `{ csv_string / json }`
- `GET /api/pinn/metrics` -> `{ mae: float, rmse: float, r2: float, loss_history: object }`
- `GET /api/experiments` -> `{ experiments: Array<ExperimentSpec> }`
