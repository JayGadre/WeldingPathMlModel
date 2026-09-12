# Comprehensive Audit Report: Backend Python Subsystem

**Project**: Physics-Informed AI Digital Twin for Adaptive Robotic Welding  
**Target Directory**: `backend/app/`  
**Auditor Agent**: `teamwork_preview_explorer_m0_1`  
**Date**: 2026-09-10  

---

## 1. Executive Summary

A comprehensive, line-by-line audit of all 16 Python source files in `backend/app/` was performed against requirements R1 to R5 defined in `ORIGINAL_REQUEST.md` and `PROJECT_SPEC.md`.

Key Findings:
1. **Core Architecture**: The core modules (thermo-mechanical physics, PyTorch PINN model, PyBullet robot IK, adaptive trajectory compensation, and FastAPI server) are structurally sound and functional.
2. **PyTorch Autograd Heat PDE Residual (R3 / Task 3)**: PyTorch autograd is correctly used in `pinn/physics.py` (`torch.autograd.grad`) to evaluate $\frac{\partial T}{\partial t}$ and $\frac{\partial^2 T}{\partial x^2}$. However, `WeldingPINN` in `pinn/model.py` uses `torch.relu` on temperature output, creating zero derivatives for negative inputs and causing dead PDE residual gradients.
3. **Model Checkpoint Export (R3 / Task 4)**: `train_pinn_model()` in `pinn/train.py` correctly saves best model weights to `models/pinn_best.pt`, which is present and loadable by `PINNPredictor`.
4. **FastAPI REST Endpoints (R5 / Task 5)**: 8 out of 10 required REST endpoints are fully implemented. **2 required endpoints are missing**: `POST /api/simulation/reset` and `GET /api/experiments`.
5. **Bugs & Edge Cases (Task 6)**: Identified 8 bugs/gaps including blocking synchronous training requests, numerical instability in explicit finite difference heat equation when parameters change, invalid PyBullet URDF fallback handling, and initial controller filter attenuation.

---

## 2. Requirement Compliance Matrix

| Req | Description | Implementation File(s) | Status | Audit Notes |
|---|---|---|---|---|
| **R1** | PyBullet 3D Simulation & Kinematic Robotic Cell | `simulation/environment.py`, `simulation/robot.py`, `simulation/workpiece.py` | **PASS** (with minor edge case) | PyBullet environment loads ground plane, KUKA iiwa manipulator, butt-joint plates, and calculates IK for TCP. Fallback URDF handling has bug. |
| **R2** | Reduced-Order Thermo-Mechanical Physics Model | `physics/thermo_model.py` | **PASS** (with stability caveat) | Implements transient 1D heat equation with moving Gaussian heat source, thermal strain $\varepsilon = \alpha_T (T - T_{amb})$, lateral S-curve $u_y$, and vertical bowing $u_z$. Euler step stability bounds need enforcement. |
| **R3** | PyTorch Physics-Informed Neural Network (PINN) & Checkpoint | `pinn/model.py`, `pinn/physics.py`, `pinn/loss.py`, `pinn/train.py`, `pinn/evaluate.py`, `pinn/predict.py` | **PARTIAL** | MLP architecture maps $[x, t, Q, v] \to [T, u_y, u_z]$. PDE loss uses `torch.autograd.grad`. Exports `models/pinn_best.pt`. `torch.relu` in `model.py` causes dead PDE gradients. |
| **R4** | Adaptive Trajectory Compensation Controller | `control/adaptive_controller.py` | **PASS** | Calculates $P_{corrected} = P_{planned} + u_{pred}$ with exponential smoothing filter ($\alpha=0.6$) and saturation clamp ($10\text{ mm}$). Initial step filter state needs fix. |
| **R5** | FastAPI Backend REST Service | `main.py`, `api/routes.py` | **PARTIAL** | 8/10 endpoints implemented. Missing `POST /api/simulation/reset` and `GET /api/experiments`. Synchronous training blocks HTTP thread. |

---

## 3. Detailed Audit Tasks Findings

### Task 3: PyTorch Autograd Heat PDE Residual Audit

* **File Inspected**: `backend/app/pinn/physics.py` (lines 11–71)
* **PDE Residual Formulated**:
  $$R_T = \frac{\partial T}{\partial t} - \alpha \frac{\partial^2 T}{\partial x^2} - \frac{Q(x,t)}{\rho c} + h_{cool}(T - T_{ambient})$$
* **Autograd Code Inspection**:
  ```python
  # Line 26-32: First derivative w.r.t. t
  dT_dt = torch.autograd.grad(
      outputs=T_pred, inputs=t,
      grad_outputs=torch.ones_like(T_pred),
      create_graph=True, retain_graph=True
  )[0]

  # Line 35-41: First derivative w.r.t. x
  dT_dx = torch.autograd.grad(
      outputs=T_pred, inputs=x,
      grad_outputs=torch.ones_like(T_pred),
      create_graph=True, retain_graph=True
  )[0]

  # Line 44-50: Second derivative w.r.t. x
  d2T_dx2 = torch.autograd.grad(
      outputs=dT_dx, inputs=x,
      grad_outputs=torch.ones_like(dT_dx),
      create_graph=True, retain_graph=True
  )[0]

  # Line 58: Physics residual calculation
  R_T = dT_dt - (alpha * d2T_dx2) - Q_dist + h_cool * (T_pred - T_amb)
  ```
* **Verification Outcome**: **CORRECT AUTOGRAD USAGE**, but identified a critical interaction bug in `pinn/model.py`:
  * In `pinn/model.py` line 73: `T_pred = 20.0 + torch.relu(out[:, 0:1]) * 1500.0`.
  * `torch.relu` has zero derivative for inputs $< 0$ and non-differentiable at 0. If `out[:, 0:1] <= 0`, `dT_dt` and `dT_dx` evaluate to `0.0`, resulting in zero backpropagated gradients for PDE physics loss.
  * **Recommended Action**: Replace `torch.relu` in `pinn/model.py` with `torch.nn.functional.softplus` or smooth activation.

---

### Task 4: Model Training and Saving Checkpoint Audit

* **Files Inspected**: `backend/app/pinn/train.py` (lines 75–166), `backend/app/pinn/predict.py` (lines 12–39)
* **Checkpoint Logic**:
  * Default parameters: `save_dir="models"`, `model_filename="pinn_best.pt"`.
  * Path resolved: `models/pinn_best.pt`.
  * Best model updated conditionally:
    ```python
    if loss.item() < best_loss:
        best_loss = loss.item()
        torch.save({
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "best_loss": best_loss,
            "loss_dict": loss_dict
        }, save_path)
    ```
* **Verification Outcome**: **VERIFIED**. Checkpoint file `models/pinn_best.pt` exists on disk and is loaded by `PINNPredictor`.

---

### Task 5: FastAPI REST Endpoints Implementation Audit

* **Files Inspected**: `backend/app/main.py`, `backend/app/api/routes.py`
* **Endpoint Status Summary**:

| Expected Endpoint | Method | Status | File & Line | Notes |
|---|---|---|---|---|
| `/api/health` | GET | **PRESENT** | `api/routes.py:91` | Returns system status & model state |
| `/api/config` | GET | **PRESENT** | `api/routes.py:102` | Returns scenarios, params, color legend |
| `/api/simulation/run` | POST | **PRESENT** | `api/routes.py:130` | Runs digital twin simulation |
| `/api/simulation/reset` | POST | **MISSING** | — | **Not implemented in `routes.py`** |
| `/api/pinn/predict` | POST | **PRESENT** | `api/routes.py:150` | Predicts T, uy, uz along trajectory |
| `/api/adaptive/run` | POST | **PRESENT** | `api/routes.py:166` | Wrapper invoking simulation runner |
| `/api/results/latest` | GET | **PRESENT** | `api/routes.py:172` | Returns cached latest simulation result |
| `/api/results/telemetry` | GET | **PRESENT** | `api/routes.py:186` | Returns telemetry array |
| `/api/pinn/metrics` | GET | **PRESENT** | `api/routes.py:196` | Computes MAE, RMSE, R² & history |
| `/api/experiments` | GET | **MISSING** | — | **Not implemented in `routes.py`** |

* **Additional Endpoints Present**:
  * `GET /api/pinn/training-progress` (`api/routes.py:215`)
  * `POST /api/pinn/train` (`api/routes.py:240`)
  * `POST /api/dataset/generate` (`api/routes.py:319`)

---

### Task 6: Bugs, Edge Cases, Missing Functions & Unhandled Exceptions

1. **Bug 1: Missing Endpoints (`POST /api/simulation/reset` and `GET /api/experiments`)**
   * *Location*: `backend/app/api/routes.py`
   * *Impact*: API requests to `/api/simulation/reset` or `/api/experiments` return HTTP 404.
   * *Fix Recommendation*: Implement `reset_simulation()` resetting `LATEST_SIMULATION_RESULT = None` and `get_experiments()` returning experiment definitions.

2. **Bug 2: Dead Gradient Issue in PINN Output Activation**
   * *Location*: `backend/app/pinn/model.py:73`
   * *Code*: `T_pred = 20.0 + torch.relu(out[:, 0:1]) * 1500.0`
   * *Impact*: `torch.relu` has zero derivative when input $< 0$, causing zero gradient in `torch.autograd.grad` for PDE loss.
   * *Fix Recommendation*: Use `T_pred = 20.0 + torch.nn.functional.softplus(out[:, 0:1]) * 1500.0`.

3. **Bug 3: Finite Difference Numerical Instability in Heat Equation**
   * *Location*: `backend/app/physics/thermo_model.py:59-84`
   * *Impact*: Explicit Euler scheme for 1D heat equation requires $dt \le \frac{dx^2}{2 \alpha}$. For $N=100$, $dx \approx 0.00505\text{ m}$, $\alpha=1.2\times 10^{-5}\text{ m}^2/\text{s}$, max stable step $dt_{max} \approx 1.06\text{ s}$. If $num\_timesteps < 100$ or duration is long, temperatures oscillate and diverge to infinity/NaN. Also `num_timesteps=1` causes `ZeroDivisionError`.
   * *Fix Recommendation*: Clamp $dt \le \frac{0.45 \cdot dx^2}{\alpha}$ using sub-stepping or implicit scheme.

4. **Bug 4: Synchronous Blocking in PINN Training Endpoint**
   * *Location*: `backend/app/api/routes.py:240`
   * *Impact*: `POST /api/pinn/train` runs model training synchronously on the main thread, blocking HTTP request for tens of seconds/minutes and causing HTTP gateway timeouts.
   * *Fix Recommendation*: Run `train_pinn_model` in a background thread or FastAPI `BackgroundTasks`.

5. **Bug 5: PyBullet Fallback URDF Exception in `robot.py`**
   * *Location*: `backend/app/simulation/robot.py:34-36, 57-64`
   * *Impact*: If `kuka_iiwa/model.urdf` load fails, code falls back to `plane.urdf`. `plane.urdf` has 0 joints, causing `p.calculateInverseKinematics` to fail when querying link 6.
   * *Fix Recommendation*: Check joint count before solving IK; if fallback active, perform dummy kinematic transform.

6. **Bug 6: Initial Filter Attenuation in `adaptive_controller.py`**
   * *Location*: `backend/app/control/adaptive_controller.py:32-40`
   * *Impact*: `prev_y` and `prev_z` initialized to `0.0`. Step $i=0$ is artificially attenuated by $(1 - \alpha)$ factor.
   * *Fix Recommendation*: Initialize `prev_y = raw_y[0]` and `prev_z = raw_z[0]` prior to loop.

7. **Bug 7: Double-Prefix Route Risk in `main.py`**
   * *Location*: `backend/app/main.py:27-28`
   * *Code*: `app.include_router(api_router, prefix="/api")` and `app.include_router(api_router)`
   * *Impact*: Works currently because routes in `routes.py` don't include `/api`, but duplicate route inclusion can lead to confusing OpenAPI documentation and double route handling.

8. **Bug 8: Array Index Assumption in `export_telemetry_dict`**
   * *Location*: `backend/app/simulation/trajectory.py:106-107`
   * *Impact*: Assumes 2D `T_true_field` shape aligns with `self.N`. If `num_timesteps != num_points`, index bounds check can access outdated values.

---

## 4. Summary of Recommended Actions

1. **Add Missing Endpoints to `api/routes.py`**:
   * Add `@router.post("/simulation/reset")`
   * Add `@router.get("/experiments")`
2. **Fix Output Activation in `pinn/model.py`**:
   * Replace `torch.relu` with `torch.nn.functional.softplus`.
3. **Asynchronous Training in `api/routes.py`**:
   * Offload `train_pinn_model` to `threading.Thread(target=...)`.
4. **Stabilize Thermo Simulation in `physics/thermo_model.py`**:
   * Enforce sub-stepping loop when $dt > \frac{0.45 \cdot dx^2}{\alpha}$.
5. **Fix Adaptive Controller Initializer in `control/adaptive_controller.py`**:
   * Initialize `prev_y` and `prev_z` with `raw_y[0]` and `raw_z[0]`.

