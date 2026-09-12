import sys
import os
import json
import traceback

PROJECT_ROOT = r"d:\Coding Projects\VibeCodeIndustryProject"
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

def test_rest_endpoints():
    print("=" * 60)
    print("TEST 1: FastAPI TestClient Verification for All 10 Endpoints")
    print("=" * 60)
    
    from fastapi.testclient import TestClient
    from backend.app.main import app
    
    client = TestClient(app)
    
    endpoints = [
        ("GET", "/api/health", None),
        ("GET", "/api/config", None),
        ("POST", "/api/simulation/run", {
            "scenario": "THERMAL_WARPING",
            "heat_input": 2500.0,
            "speed": 0.005,
            "seam_length": 0.5,
            "num_points": 20
        }),
        ("POST", "/api/simulation/reset", None),
        ("POST", "/api/pinn/predict", {
            "x_coords": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5],
            "t_coords": [0.0, 20.0, 40.0, 60.0, 80.0, 100.0],
            "heat_input": 2500.0,
            "speed": 0.005
        }),
        ("POST", "/api/adaptive/run", {
            "planned_y": [0.0, 0.0, 0.0],
            "planned_z": [0.0, 0.0, 0.0],
            "u_y_pred": [0.001, 0.002, 0.003],
            "u_z_pred": [0.0005, 0.001, 0.0015]
        }),
        ("GET", "/api/results/latest", None),
        ("GET", "/api/results/telemetry", None),
        ("GET", "/api/pinn/metrics", None),
        ("GET", "/api/experiments", None)
    ]
    
    passed_count = 0
    results = {}
    
    for method, path, payload in endpoints:
        if method == "GET":
            response = client.get(path)
        elif method == "POST":
            response = client.post(path, json=payload) if payload else client.post(path)
            
        status = response.status_code
        is_ok = (status == 200)
        symbol = "[PASS]" if is_ok else "[FAIL]"
        print(f"{symbol} {method} {path} -> Status {status}")
        results[f"{method} {path}"] = status
        
        if is_ok:
            passed_count += 1
        else:
            print(f"   Response body: {response.text[:200]}")
            
    # Also test endpoints mounted without /api prefix
    print("\n--- Testing Root Mount Paths ---")
    for method, path, payload in [
        ("POST", "/pinn/predict", {"heat_input": 2500.0, "speed": 0.005}),
        ("POST", "/adaptive/run", {"scenario": "THERMAL_WARPING"})
    ]:
        if method == "POST":
            response = client.post(path, json=payload)
        status = response.status_code
        print(f"[{'PASS' if status == 200 else 'FAIL'}] {method} {path} -> Status {status}")
        
    print(f"\nEndpoint Test Summary: {passed_count}/{len(endpoints)} endpoints returned 200 OK.")
    assert passed_count == len(endpoints), f"Expected all {len(endpoints)} endpoints to return 200 OK, got {passed_count}"
    return results

def test_thermo_model_num_points_guard():
    print("\n" + "=" * 60)
    print("TEST 2: ThermoMechanicalModel Boundary Guard for num_points <= 1")
    print("=" * 60)
    
    from backend.app.physics.thermo_model import ThermoMechanicalModel
    
    for np_val in [1, 0, -5, 10]:
        model = ThermoMechanicalModel(seam_length=0.5, num_points=np_val)
        print(f"Input num_points={np_val} -> Clamped self.N={model.N}, self.dx={model.dx:.6f}, len(x_grid)={len(model.x_grid)}")
        assert model.N >= 2, f"Expected self.N >= 2, got {model.N}"
        assert not sys.exc_info()[0], "Exception raised"
        
    print("[PASS] ThermoMechanicalModel num_points <= 1 boundary guard verified.")

def test_runner_speed_guard():
    print("\n" + "=" * 60)
    print("TEST 3: DigitalTwinRunner Boundary Guard for speed == 0.0")
    print("=" * 60)
    
    from backend.app.simulation.runner import DigitalTwinRunner
    runner = DigitalTwinRunner()
    
    res_zero = runner.run_digital_twin_simulation(speed=0.0, num_points=10)
    print(f"Input speed=0.0 -> Executed successfully without ZeroDivisionError. Config speed_mps={res_zero['config']['speed_mps']}")
    assert res_zero["config"]["speed_mps"] == 0.0001, f"Expected speed clamped to 0.0001, got {res_zero['config']['speed_mps']}"
    
    res_neg = runner.run_digital_twin_simulation(speed=-0.01, num_points=10)
    print(f"Input speed=-0.01 -> Executed successfully without ZeroDivisionError. Config speed_mps={res_neg['config']['speed_mps']}")
    assert res_neg["config"]["speed_mps"] == 0.0001
    
    print("[PASS] DigitalTwinRunner speed == 0.0 boundary guard verified.")

if __name__ == "__main__":
    try:
        ep_results = test_rest_endpoints()
        test_thermo_model_num_points_guard()
        test_runner_speed_guard()
        print("\n" + "=" * 60)
        print("ALL VERIFICATION TESTS PASSED SUCCESSFULLY!")
        print("=" * 60)
    except Exception as e:
        print(f"\n[FAIL] Test suite failed: {e}")
        traceback.print_exc()
        sys.exit(1)
