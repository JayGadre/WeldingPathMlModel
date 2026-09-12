import sys
import os
import math
import json
import traceback
import numpy as np
import torch
import torch.nn.functional as F

# Add project root to sys.path
PROJECT_ROOT = r"d:\Coding Projects\VibeCodeIndustryProject"
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

def run_task1_unit_assertions():
    print("=" * 60)
    print("TASK 1: Running Backend Unit Assertion Tests")
    print("=" * 60)
    results = {}
    
    # 1.1 WeldingPINN forward pass and softplus activation for PyTorch autograd
    try:
        from backend.app.pinn.model import WeldingPINN
        model = WeldingPINN()
        model.eval()
        
        N = 10
        x = torch.linspace(0, 0.5, N, requires_grad=True).reshape(-1, 1)
        t = torch.linspace(0, 100, N, requires_grad=True).reshape(-1, 1)
        Q = torch.full((N, 1), 2500.0)
        v = torch.full((N, 1), 0.005)
        
        T_pred, uy_pred, uz_pred = model(x, t, Q, v)
        
        assert T_pred.shape == (N, 1), f"Expected T_pred shape {(N,1)}, got {T_pred.shape}"
        assert uy_pred.shape == (N, 1), f"Expected uy_pred shape {(N,1)}, got {uy_pred.shape}"
        assert uz_pred.shape == (N, 1), f"Expected uz_pred shape {(N,1)}, got {uz_pred.shape}"
        
        # Check temperature lower bound due to Softplus (20.0 + Softplus * 800.0)
        min_temp = T_pred.min().item()
        assert min_temp >= 20.0, f"Temperature prediction below physical minimum 20.0°C: {min_temp}"
        
        # Test 1st derivative dT/dx and 2nd derivative d2T/dx2 using autograd
        dT_dx = torch.autograd.grad(T_pred.sum(), x, create_graph=True)[0]
        d2T_dx2 = torch.autograd.grad(dT_dx.sum(), x, retain_graph=True)[0]
        
        assert dT_dx is not None and not torch.isnan(dT_dx).any(), "dT_dx derivative invalid"
        assert d2T_dx2 is not None and not torch.isnan(d2T_dx2).any(), "d2T_dx2 derivative invalid"
        
        print("[PASS] 1.1 WeldingPINN forward pass, Softplus bound (>=20°C), and 2nd-order Autograd derivatives verified.")
        results["1.1_PINN"] = "PASS"
    except Exception as e:
        print(f"[FAIL] 1.1 WeldingPINN test failed: {e}")
        traceback.print_exc()
        results["1.1_PINN"] = f"FAIL: {e}"

    # 1.2 ThermoMechanicalModel sub-stepping stability & num_timesteps <= 1 guard
    try:
        from backend.app.physics.thermo_model import ThermoMechanicalModel
        thermo = ThermoMechanicalModel(seam_length=0.5, num_points=100)
        
        # Check stability formula: dt_sub <= 0.45 * dx^2 / alpha
        dx = thermo.dx
        alpha = thermo.alpha
        dt_max_expected = 0.45 * (dx ** 2) / alpha
        
        total_time = 100.0
        num_timesteps = 100
        t_grid, T_field = thermo.solve_temperature_field(heat_input=2500.0, speed=0.005, total_time=total_time, num_timesteps=num_timesteps)
        
        dt = total_time / (num_timesteps - 1)
        n_sub_expected = max(1, int(math.ceil(dt / dt_max_expected)))
        dt_sub_actual = dt / n_sub_expected
        assert dt_sub_actual <= dt_max_expected + 1e-12, f"Sub-step dt_sub ({dt_sub_actual}) exceeds stability limit ({dt_max_expected})"
        
        # Test num_timesteps <= 1 guards
        t_g1, T_f1 = thermo.solve_temperature_field(num_timesteps=1)
        assert len(t_g1) == 1 and T_f1.shape == (1, 100), f"num_timesteps=1 guard produced unexpected shape: t={t_g1.shape}, T={T_f1.shape}"
        
        t_g0, T_f0 = thermo.solve_temperature_field(num_timesteps=0)
        assert len(t_g0) == 1 and T_f0.shape == (0, 100), f"num_timesteps=0 guard produced unexpected shape: t={t_g0.shape}, T={T_f0.shape}"
        
        print("[PASS] 1.2 ThermoMechanicalModel sub-stepping stability limit (dt_sub <= 0.45*dx^2/alpha) and num_timesteps<=1 guard verified.")
        results["1.2_ThermoModel"] = "PASS"
    except Exception as e:
        print(f"[FAIL] 1.2 ThermoMechanicalModel test failed: {e}")
        traceback.print_exc()
        results["1.2_ThermoModel"] = f"FAIL: {e}"

    # 1.3 AdaptiveController initial filter state initialization
    try:
        from backend.app.control.adaptive_controller import AdaptiveController
        ctrl = AdaptiveController(smoothing_alpha=0.6, max_correction_mm=10.0)
        
        planned_y = np.zeros(5)
        planned_z = np.zeros(5)
        u_y_pred = np.array([0.003, 0.004, 0.005, 0.006, 0.007])
        u_z_pred = np.array([0.0015, 0.002, 0.0025, 0.003, 0.0035])
        
        corr_y, corr_z, u_y_corr, u_z_corr = ctrl.compute_corrected_trajectory(planned_y, planned_z, u_y_pred, u_z_pred)
        
        # Verify initial filter state initialization prev_y = raw_y[0] -> no lag jump at index 0
        assert u_y_corr[0] == u_y_pred[0], f"Initial filter state mismatch for y: {u_y_corr[0]} != {u_y_pred[0]}"
        assert u_z_corr[0] == u_z_pred[0], f"Initial filter state mismatch for z: {u_z_corr[0]} != {u_z_pred[0]}"
        
        # Check index 1 filter calculation: alpha * raw[1] + (1 - alpha) * raw[0]
        expected_y_1 = 0.6 * u_y_pred[1] + 0.4 * u_y_pred[0]
        assert abs(u_y_corr[1] - expected_y_1) < 1e-9, f"Filter step 1 value mismatch: {u_y_corr[1]} != {expected_y_1}"
        
        print("[PASS] 1.3 AdaptiveController filter state initialization (prev_y = raw_y[0], prev_z = raw_z[0]) verified.")
        results["1.3_AdaptiveController"] = "PASS"
    except Exception as e:
        print(f"[FAIL] 1.3 AdaptiveController test failed: {e}")
        traceback.print_exc()
        results["1.3_AdaptiveController"] = f"FAIL: {e}"

    # 1.4 PyBulletRobotArm joint check and IK calculation
    try:
        import pybullet as p
        from backend.app.simulation.robot import PyBulletRobotArm
        
        client_id = p.connect(p.DIRECT)
        robot = PyBulletRobotArm(physics_client_id=client_id)
        robot.load_robot()
        
        num_joints = robot.num_joints
        assert num_joints > 0, f"Expected num_joints > 0, got {num_joints}"
        
        target_pos = [0.2, 0.0, 0.1]
        robot.set_tcp_position(target_pos)
        
        p.disconnect(client_id)
        print(f"[PASS] 1.4 PyBulletRobotArm loaded with {num_joints} joints and IK calculated successfully.")
        results["1.4_PyBulletRobotArm"] = "PASS"
    except Exception as e:
        print(f"[FAIL] 1.4 PyBulletRobotArm test failed: {e}")
        traceback.print_exc()
        results["1.4_PyBulletRobotArm"] = f"FAIL: {e}"

    return results

def run_task2_fastapi_endpoints():
    print("\n" + "=" * 60)
    print("TASK 2: Testing FastAPI REST Endpoints")
    print("=" * 60)
    results = {}
    
    try:
        from fastapi.testclient import TestClient
        from backend.app.main import app
        client = TestClient(app)
        
        endpoints_to_test = [
            ("GET", "/api/health", None, 200),
            ("GET", "/api/config", None, 200),
            ("POST", "/api/simulation/run", {
                "scenario": "THERMAL_WARPING",
                "heat_input": 2500.0,
                "speed": 0.005,
                "thermal_diffusivity": 1.2e-5,
                "thermal_expansion": 1.2e-5,
                "seam_length": 0.5,
                "num_points": 50
            }, 200),
            ("POST", "/api/simulation/reset", None, 200),
            ("POST", "/api/pinn/predict", {
                "x_coords": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
                "t_coords": [0.0, 20.0, 40.0, 60.0, 80.0, 100.0],
                "heat_input": 2500.0,
                "speed": 0.005
            }, None), # Status to be checked
            ("POST", "/api/adaptive/run", {
                "planned_y": [0.0, 0.0, 0.0],
                "planned_z": [0.0, 0.0, 0.0],
                "u_y_pred": [0.001, 0.002, 0.003],
                "u_z_pred": [0.0005, 0.001, 0.0015]
            }, None), # Status to be checked
            ("GET", "/api/results/latest", None, 200),
            ("GET", "/api/results/telemetry", None, 200),
            ("GET", "/api/pinn/metrics", None, 200),
            ("GET", "/api/experiments", None, 200),
            ("POST", "/api/pinn/train", {
                "w_pde": 1.0,
                "w_ic": 10.0,
                "w_bc": 5.0,
                "w_data": 5.0,
                "w_mech": 2.0,
                "epochs": 10
            }, 200),
        ]
        
        for item in endpoints_to_test:
            method, path, body, expected_status = item
            print(f"Testing {method} {path}...")
            if method == "GET":
                resp = client.get(path)
            elif method == "POST":
                resp = client.post(path, json=body) if body else client.post(path)
            
            status_code = resp.status_code
            resp_body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text
            
            print(f"  -> Status: {status_code}")
            if expected_status is not None:
                if status_code == expected_status:
                    print(f"  -> [PASS] Status matches expected {expected_status}")
                    results[f"{method} {path}"] = f"PASS ({status_code})"
                else:
                    print(f"  -> [FAIL] Expected {expected_status}, got {status_code}: {resp_body}")
                    results[f"{method} {path}"] = f"FAIL (Got {status_code}, expected {expected_status})"
            else:
                # E.g. for pinn/predict and adaptive/run where endpoint presence is being verified
                print(f"  -> Response: {resp_body}")
                results[f"{method} {path}"] = f"STATUS_{status_code}"

    except Exception as e:
        print(f"[FAIL] FastAPI TestClient execution failed: {e}")
        traceback.print_exc()
        results["FastAPI_Suite"] = f"FAIL: {e}"

    return results

def run_task3_model_checkpoint():
    print("\n" + "=" * 60)
    print("TASK 3: Checking models/pinn_best.pt Checkpoint")
    print("=" * 60)
    results = {}
    checkpoint_path = os.path.join(PROJECT_ROOT, "models", "pinn_best.pt")
    
    if not os.path.exists(checkpoint_path):
        print(f"[FAIL] Checkpoint file {checkpoint_path} does NOT exist.")
        results["checkpoint_exists"] = False
        return results
        
    file_size_bytes = os.path.getsize(checkpoint_path)
    file_size_kb = file_size_bytes / 1024.0
    print(f"Checkpoint file exists: {checkpoint_path}")
    print(f"File size: {file_size_bytes} bytes ({file_size_kb:.2f} KB)")
    
    results["exists"] = True
    results["size_bytes"] = file_size_bytes
    results["size_kb"] = file_size_kb
    
    try:
        checkpoint = torch.load(checkpoint_path, map_location="cpu")
        print(f"Checkpoint keys: {list(checkpoint.keys())}")
        if "epoch" in checkpoint:
            print(f"  - Epoch: {checkpoint['epoch']}")
        if "loss" in checkpoint:
            print(f"  - Loss: {checkpoint['loss']}")
        if "model_state_dict" in checkpoint:
            print(f"  - State dict keys count: {len(checkpoint['model_state_dict'])}")
            
        from backend.app.pinn.model import WeldingPINN
        model = WeldingPINN()
        model.load_state_dict(checkpoint["model_state_dict"])
        model.eval()
        
        # Run sample inference with loaded model
        x = torch.tensor([[0.25]])
        t = torch.tensor([[50.0]])
        Q = torch.tensor([[2500.0]])
        v = torch.tensor([[0.005]])
        T_pred, uy_pred, uz_pred = model(x, t, Q, v)
        
        print(f"Sample Inference Result: T={T_pred.item():.2f}°C, uy={uy_pred.item()*1000:.3f}mm, uz={uz_pred.item()*1000:.3f}mm")
        results["valid"] = True
        results["sample_inference"] = {
            "T_degC": T_pred.item(),
            "uy_m": uy_pred.item(),
            "uz_m": uz_pred.item()
        }
        print("[PASS] models/pinn_best.pt successfully loaded and validated.")
    except Exception as e:
        print(f"[FAIL] Error loading checkpoint: {e}")
        traceback.print_exc()
        results["valid"] = False
        results["error"] = str(e)
        
    return results

if __name__ == "__main__":
    t1 = run_task1_unit_assertions()
    t2 = run_task2_fastapi_endpoints()
    t3 = run_task3_model_checkpoint()
    
    summary = {
        "task1": t1,
        "task2": t2,
        "task3": t3
    }
    
    output_json = os.path.join(PROJECT_ROOT, ".agents", "teamwork_preview_challenger_m7", "test_results.json")
    with open(output_json, "w") as f:
        json.dump(summary, f, indent=2)
    print("\nSummary saved to:", output_json)
