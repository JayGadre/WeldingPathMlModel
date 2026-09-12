"""
Independent Verification Test Suite for Victory Audit
======================================================
Tests:
  1. Thermo-Mechanical Physics Solver (Finite Difference, Heat Conduction, Thermal Strain, Displacements)
  2. Model loading from models/pinn_best.pt
  3. PyTorch Autograd PDE Residual & Loss Calculation
  4. Adaptive Controller Path Compensation Math
  5. FastAPI REST API endpoints (all 10 required endpoints) via Starlette/FastAPI TestClient
"""

import sys
import os
import math
import numpy as np
import torch

# Ensure project root is in sys.path
PROJECT_ROOT = r"d:\Coding Projects\VibeCodeIndustryProject"
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.app.physics.thermo_model import ThermoMechanicalModel
from backend.app.pinn.model import WeldingPINN
from backend.app.pinn.physics import compute_pde_residuals
from backend.app.pinn.loss import PINNLoss
from backend.app.pinn.predict import PINNPredictor
from backend.app.control.adaptive_controller import AdaptiveController
from backend.app.main import app
from fastapi.testclient import TestClient

def test_thermo_model():
    print("--- [TEST 1] Thermo-Mechanical Physics Solver ---")
    model = ThermoMechanicalModel(seam_length=0.5, num_points=50)
    t_grid, T_field = model.solve_temperature_field(heat_input=2500.0, speed=0.005, total_time=100.0, num_timesteps=50)
    assert len(t_grid) == 50, "Time grid length mismatch"
    assert T_field.shape == (50, 50), f"T_field shape mismatch: {T_field.shape}"
    assert np.max(T_field) > 20.0, "Temperature should rise above ambient"
    
    u_y, u_z = model.compute_deformation_field(T_field, scenario="THERMAL_WARPING")
    assert u_y.shape == (50, 50), "u_y shape mismatch"
    assert u_z.shape == (50, 50), "u_z shape mismatch"
    assert np.max(np.abs(u_y)) > 0, "u_y should be non-zero"
    assert np.max(np.abs(u_z)) > 0, "u_z should be non-zero"
    print("-> PASSED: Thermo-Mechanical Physics Solver")

def test_pinn_model_loading():
    print("--- [TEST 2] PINN Model Checkpoint Loading ---")
    model_path = os.path.join(PROJECT_ROOT, "models", "pinn_best.pt")
    assert os.path.exists(model_path), f"Checkpoint not found at {model_path}"
    
    predictor = PINNPredictor(model_path=model_path)
    assert predictor.is_loaded, "Predictor failed to load model checkpoint"
    
    x = np.linspace(0, 0.5, 20)
    t = np.full(20, 100.0)
    T_pred, uy_pred, uz_pred = predictor.predict_trajectory(x, t, heat_input=2500.0, speed=0.005)
    assert len(T_pred) == 20
    assert len(uy_pred) == 20
    assert len(uz_pred) == 20
    print("-> PASSED: PINN Model Checkpoint Loading & Prediction")

def test_autograd_pde():
    print("--- [TEST 3] PyTorch Autograd PDE Calculation ---")
    pinn = WeldingPINN()
    x = torch.linspace(0, 0.5, 10).view(-1, 1)
    t = torch.linspace(0, 100, 10).view(-1, 1)
    Q = torch.full((10, 1), 2500.0)
    v = torch.full((10, 1), 0.005)
    
    R_T, R_mech_y, R_mech_z, T_pred, uy_pred, uz_pred, dT_dx = compute_pde_residuals(pinn, x, t, Q, v)
    assert R_T.shape == (10, 1), f"R_T shape mismatch: {R_T.shape}"
    assert R_mech_y.shape == (10, 1)
    assert R_mech_z.shape == (10, 1)
    assert dT_dx.shape == (10, 1)
    assert R_T.requires_grad, "PDE residual must retain autograd computation graph"
    
    loss_fn = PINNLoss()
    coll = (x, t, Q, v)
    ic = (x[:2], torch.zeros(2, 1), Q[:2], v[:2])
    bc = (torch.tensor([[0.0], [0.5]]), torch.tensor([[10.0], [10.0]]), torch.tensor([[2500.0], [2500.0]]), torch.tensor([[0.005], [0.005]]))
    
    total_loss, loss_dict = loss_fn(pinn, coll, ic, bc)
    assert "total_loss" in loss_dict
    assert "pde_loss" in loss_dict
    assert "ic_loss" in loss_dict
    assert "bc_loss" in loss_dict
    assert "mech_loss" in loss_dict
    print("-> PASSED: PyTorch Autograd PDE Calculation & Loss Breakdown")

def test_adaptive_controller():
    print("--- [TEST 4] Adaptive Trajectory Compensation Controller ---")
    ctrl = AdaptiveController(smoothing_alpha=0.6)
    plan_y = np.zeros(20)
    plan_z = np.zeros(20)
    u_y_pred = np.linspace(0, 0.005, 20)
    u_z_pred = np.linspace(0, 0.003, 20)
    
    corr_y, corr_z, u_y_corr, u_z_corr = ctrl.compute_corrected_trajectory(plan_y, plan_z, u_y_pred, u_z_pred)
    assert len(corr_y) == 20
    assert len(corr_z) == 20
    assert np.allclose(corr_y, u_y_corr), "corr_y should equal plan_y + u_y_corr when plan_y is 0"
    print("-> PASSED: Adaptive Trajectory Compensation Controller")

def test_all_10_rest_endpoints():
    print("--- [TEST 5] All 10 Backend REST Endpoints Verification ---")
    client = TestClient(app)
    
    # 1. GET /api/health
    r = client.get("/api/health")
    assert r.status_code == 200, f"Health endpoint failed: {r.status_code} {r.text}"
    assert r.json()["status"] == "ONLINE"
    print("  [1/10] GET /api/health -> 200 OK")
    
    # 2. GET /api/config
    r = client.get("/api/config")
    assert r.status_code == 200
    assert "color_legend" in r.json()
    print("  [2/10] GET /api/config -> 200 OK")
    
    # 3. POST /api/simulation/run
    r = client.post("/api/simulation/run", json={"scenario": "THERMAL_WARPING", "num_points": 20})
    assert r.status_code == 200
    assert "telemetry" in r.json()
    print("  [3/10] POST /api/simulation/run -> 200 OK")
    
    # 4. POST /api/simulation/reset
    r = client.post("/api/simulation/reset")
    assert r.status_code == 200
    print("  [4/10] POST /api/simulation/reset -> 200 OK")
    
    # 5. POST /api/pinn/predict
    r = client.post("/api/pinn/predict", json={"heat_input": 2500.0, "speed": 0.005, "num_points": 20})
    assert r.status_code == 200
    assert "temperature_pred" in r.json()
    print("  [5/10] POST /api/pinn/predict -> 200 OK")
    
    # 6. POST /api/adaptive/run
    r = client.post("/api/adaptive/run", json={"scenario": "THERMAL_WARPING", "num_points": 20})
    assert r.status_code == 200
    print("  [6/10] POST /api/adaptive/run -> 200 OK")
    
    # 7. GET /api/results/latest
    r = client.get("/api/results/latest")
    assert r.status_code == 200
    print("  [7/10] GET /api/results/latest -> 200 OK")
    
    # 8. GET /api/results/telemetry
    r = client.get("/api/results/telemetry")
    assert r.status_code == 200
    assert "telemetry" in r.json()
    print("  [8/10] GET /api/results/telemetry -> 200 OK")
    
    # 9. GET /api/pinn/metrics
    r = client.get("/api/pinn/metrics")
    assert r.status_code == 200
    assert "evaluation_metrics" in r.json()
    print("  [9/10] GET /api/pinn/metrics -> 200 OK")
    
    # 10. GET /api/experiments
    r = client.get("/api/experiments")
    assert r.status_code == 200
    assert "experiments" in r.json()
    print("  [10/10] GET /api/experiments -> 200 OK")
    
    print("-> PASSED: All 10 REST Endpoints Validated Successfully!")

if __name__ == "__main__":
    try:
        test_thermo_model()
        test_pinn_model_loading()
        test_autograd_pde()
        test_adaptive_controller()
        test_all_10_rest_endpoints()
        print("\n==========================================")
        print("ALL PYTHON VERIFICATION TESTS PASSED SUCCESSFULLY!")
        print("==========================================")
    except Exception as e:
        print(f"\n[FAILURE] Verification Test Failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
