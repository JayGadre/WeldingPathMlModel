"""
FastAPI REST API Routes
=======================
Endpoints for health, configuration, simulation execution, custom PINN training,
dataset generation, telemetry streaming, experiment history, and PINN validation metrics.
"""

import os
import json
import csv
import threading
import numpy as np
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.simulation.runner import DigitalTwinRunner
from backend.app.pinn.evaluate import evaluate_pinn
from ml.pinn_studio import train_custom_pinn

router = APIRouter()
runner = DigitalTwinRunner()

LATEST_SIMULATION_RESULT = None
IS_TRAINING = False
TRAINING_STATUS = {"status": "IDLE", "message": "No training in progress"}

def _run_training_background(req: 'TrainPINNRequest'):
    global IS_TRAINING, TRAINING_STATUS
    IS_TRAINING = True
    TRAINING_STATUS = {"status": "IN_PROGRESS", "message": "PINN model training in progress..."}
    try:
        res = train_custom_pinn(
            w_pde=req.w_pde,
            w_ic=req.w_ic,
            w_bc=req.w_bc,
            w_data=req.w_data,
            w_mech=req.w_mech,
            epochs=req.epochs
        )
        runner.predictor.__init__(model_path=runner.model_path)
        TRAINING_STATUS = {"status": "COMPLETED", "message": "PINN model training completed successfully.", "result": res}
    except Exception as e:
        TRAINING_STATUS = {"status": "FAILED", "message": f"Training failed: {str(e)}"}
    finally:
        IS_TRAINING = False

class SimulationRequest(BaseModel):
    scenario: str = Field("THERMAL_WARPING", description="Experiment scenario mode")
    heat_input: float = Field(2500.0, description="Effective heat input Q in Watts")
    speed: float = Field(0.005, description="Robot welding speed in m/s")
    thermal_diffusivity: float = Field(1.2e-5, description="Thermal diffusivity m^2/s")
    thermal_expansion: float = Field(1.2e-5, description="Thermal expansion coefficient 1/K")
    seam_length: float = Field(0.5, description="Weld seam length in meters")
    num_points: int = Field(100, description="Trajectory sampling points")

class TrainPINNRequest(BaseModel):
    w_pde: float = Field(1.0, description="PDE physics residual loss weight")
    w_ic: float = Field(10.0, description="Initial condition loss weight")
    w_bc: float = Field(5.0, description="Boundary condition loss weight")
    w_data: float = Field(5.0, description="Data observation loss weight")
    w_mech: float = Field(2.0, description="Mechanical strain loss weight")
    epochs: int = Field(600, description="Number of training epochs")

class DatasetGenerateRequest(BaseModel):
    scenarios: list[str] = Field(["NOMINAL", "THERMAL_WARPING", "STRONG_WARPING"])
    num_samples_per_scenario: int = Field(100)

class PINNPredictRequest(BaseModel):
    x_coords: Optional[list[float]] = Field(None, description="Array of X coordinates along seam in meters")
    t_coords: Optional[list[float]] = Field(None, description="Array of timestamps in seconds")
    heat_input: float = Field(2500.0, description="Effective heat input Q in Watts")
    speed: float = Field(0.005, description="Robot welding speed in m/s")
    seam_length: float = Field(0.5, description="Weld seam length in meters")
    num_points: int = Field(50, description="Number of sample points if coords not provided")

class AdaptiveRunRequest(BaseModel):
    planned_y: Optional[list[float]] = Field(None, description="Nominal planned Y coordinates")
    planned_z: Optional[list[float]] = Field(None, description="Nominal planned Z coordinates")
    u_y_pred: Optional[list[float]] = Field(None, description="PINN predicted Y deformation")
    u_z_pred: Optional[list[float]] = Field(None, description="PINN predicted Z deformation")
    scenario: str = Field("THERMAL_WARPING", description="Experiment scenario mode")
    heat_input: float = Field(2500.0, description="Effective heat input Q in Watts")
    speed: float = Field(0.005, description="Robot welding speed in m/s")
    thermal_diffusivity: float = Field(1.2e-5, description="Thermal diffusivity m^2/s")
    thermal_expansion: float = Field(1.2e-5, description="Thermal expansion coefficient 1/K")
    seam_length: float = Field(0.5, description="Weld seam length in meters")
    num_points: int = Field(100, description="Trajectory sampling points")

@router.get("/health")
def get_health():
    return {
        "status": "ONLINE",
        "system": "Physics-Informed AI Digital Twin for Adaptive Robotic Welding",
        "pinn_loaded": runner.predictor.is_loaded
    }

@router.get("/config")
def get_default_config():
    return {
        "available_scenarios": [
            "NOMINAL",
            "RIGID_DISPLACEMENT",
            "THERMAL_WARPING",
            "STRONG_WARPING",
            "PARAMETER_VARIATION"
        ],
        "default_parameters": {
            "heat_input": 2500.0,
            "speed": 0.005,
            "thermal_diffusivity": 1.2e-5,
            "thermal_expansion": 1.2e-5,
            "seam_length": 0.5,
            "num_points": 100
        },
        "color_legend": {
            "YELLOW": "Planned Trajectory (Nominal reference path)",
            "RED": "Actual Deformed Seam (Ground-truth physics simulation)",
            "BLUE": "PINN Predicted Seam (Physics-Informed Neural Network)",
            "GREEN": "Adaptive Corrected Trajectory (Toolpath compensation output)"
        }
    }

@router.post("/simulation/run")
def run_simulation(req: SimulationRequest):
    global LATEST_SIMULATION_RESULT
    try:
        result = runner.run_digital_twin_simulation(
            scenario=req.scenario,
            heat_input=req.heat_input,
            speed=req.speed,
            thermal_diffusivity=req.thermal_diffusivity,
            thermal_expansion=req.thermal_expansion,
            seam_length=req.seam_length,
            num_points=req.num_points
        )
        LATEST_SIMULATION_RESULT = result
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/simulation/reset")
def reset_simulation():
    global LATEST_SIMULATION_RESULT
    LATEST_SIMULATION_RESULT = None
    return {
        "success": True,
        "message": "Simulation cache reset"
    }

@router.post("/pinn/predict")
def predict_pinn(req: PINNPredictRequest):
    try:
        speed = max(0.0001, float(req.speed))
        num_pts = max(2, int(req.num_points))
        
        if req.x_coords is not None and req.t_coords is not None and len(req.x_coords) > 0 and len(req.t_coords) > 0:
            x_coords = np.array(req.x_coords, dtype=float)
            t_coords = np.array(req.t_coords, dtype=float)
        else:
            x_coords = np.linspace(0, req.seam_length, num_pts)
            total_time = req.seam_length / speed
            t_coords = np.full(num_pts, total_time)
            
        T_pred, uy_pred, uz_pred = runner.predictor.predict_trajectory(
            x_coords, t_coords, heat_input=req.heat_input, speed=speed
        )
        return {
            "status": "SUCCESS",
            "x_coords": x_coords.tolist(),
            "t_coords": t_coords.tolist(),
            "temperature_pred": T_pred.tolist(),
            "u_y_pred": uy_pred.tolist(),
            "u_z_pred": uz_pred.tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/adaptive/run")
def run_adaptive_controller(req: AdaptiveRunRequest):
    try:
        speed = max(0.0001, float(req.speed))
        num_pts = max(2, int(req.num_points))
        
        if (req.planned_y is not None and req.planned_z is not None and
            req.u_y_pred is not None and req.u_z_pred is not None):
            
            planned_y = np.array(req.planned_y, dtype=float)
            planned_z = np.array(req.planned_z, dtype=float)
            u_y_pred = np.array(req.u_y_pred, dtype=float)
            u_z_pred = np.array(req.u_z_pred, dtype=float)
            
            corr_y, corr_z, u_y_corr, u_z_corr = runner.controller.compute_corrected_trajectory(
                planned_y, planned_z, u_y_pred, u_z_pred
            )
            return {
                "status": "SUCCESS",
                "corrected_y": corr_y.tolist(),
                "corrected_z": corr_z.tolist(),
                "u_y_corr": u_y_corr.tolist(),
                "u_z_corr": u_z_corr.tolist()
            }
        else:
            sim_res = runner.run_digital_twin_simulation(
                scenario=req.scenario,
                heat_input=req.heat_input,
                speed=speed,
                thermal_diffusivity=req.thermal_diffusivity,
                thermal_expansion=req.thermal_expansion,
                seam_length=req.seam_length,
                num_points=num_pts
            )
            return {
                "status": "SUCCESS",
                "simulation": sim_res
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pinn/train")
def train_pinn_custom(req: TrainPINNRequest):
    global IS_TRAINING
    if IS_TRAINING:
        return {
            "success": True,
            "message": "PINN model training is already running in background",
            "status": "IN_PROGRESS"
        }
    
    thread = threading.Thread(target=_run_training_background, args=(req,), daemon=True)
    thread.start()
    
    return {
        "success": True,
        "message": "PINN model training started in background thread",
        "status": "STARTED"
    }

@router.get("/pinn/training-progress")
def get_training_progress():
    return TRAINING_STATUS

@router.post("/dataset/generate")
def generate_dataset(req: DatasetGenerateRequest):
    try:
        records = []
        for sc in req.scenarios:
            sim_res = runner.run_digital_twin_simulation(
                scenario=sc, num_points=req.num_samples_per_scenario
            )
            for pt in sim_res["telemetry"]:
                pt["scenario"] = sc
                records.append(pt)
                
        output_csv = "digital_twin_dataset.csv"
        if records:
            with open(output_csv, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=records[0].keys())
                writer.writeheader()
                writer.writerows(records)
        
        return {
            "status": "SUCCESS",
            "total_samples": len(records),
            "csv_path": os.path.abspath(output_csv),
            "scenarios_generated": req.scenarios
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/results/latest")
def get_latest_results():
    global LATEST_SIMULATION_RESULT
    if LATEST_SIMULATION_RESULT is None:
        default_req = SimulationRequest()
        LATEST_SIMULATION_RESULT = runner.run_digital_twin_simulation(
            scenario=default_req.scenario,
            heat_input=default_req.heat_input,
            speed=default_req.speed
        )
    return LATEST_SIMULATION_RESULT

@router.get("/results/telemetry")
def get_telemetry_dataset():
    latest = get_latest_results()
    return {
        "num_points": len(latest["telemetry"]),
        "telemetry": latest["telemetry"]
    }

@router.get("/pinn/metrics")
def get_pinn_evaluation_metrics():
    try:
        eval_metrics = evaluate_pinn(model_path=runner.model_path)
        history_path = "models/training_history.json"
        history = []
        if os.path.exists(history_path):
            with open(history_path, "r") as f:
                history = json.load(f)
                
        return {
            "evaluation_metrics": eval_metrics,
            "training_history": history[-100:] if history else []
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/experiments")
def get_experiments():
    return {
        "experiments": [
            {
                "id": "exp_nominal",
                "scenario": "NOMINAL",
                "heat_input_w": 0.0,
                "speed_mps": 0.005,
                "description": "Ideal baseline welding trajectory without thermal deformation.",
                "config": {
                    "scenario": "NOMINAL",
                    "heat_input": 0.0,
                    "speed": 0.005,
                    "seam_length": 0.5,
                    "num_points": 100
                }
            },
            {
                "id": "exp_rigid",
                "scenario": "RIGID_DISPLACEMENT",
                "heat_input_w": 1500.0,
                "speed_mps": 0.005,
                "description": "Workpiece clamped with rigid lateral (3mm) and vertical (1.5mm) offset.",
                "config": {
                    "scenario": "RIGID_DISPLACEMENT",
                    "heat_input": 1500.0,
                    "speed": 0.005,
                    "seam_length": 0.5,
                    "num_points": 100
                }
            },
            {
                "id": "exp_thermal_warping",
                "scenario": "THERMAL_WARPING",
                "heat_input_w": 2500.0,
                "speed_mps": 0.005,
                "description": "Standard transient thermo-mechanical S-curve lateral and vertical bowing deformation.",
                "config": {
                    "scenario": "THERMAL_WARPING",
                    "heat_input": 2500.0,
                    "speed": 0.005,
                    "seam_length": 0.5,
                    "num_points": 100
                }
            },
            {
                "id": "exp_strong_warping",
                "scenario": "STRONG_WARPING",
                "heat_input_w": 3800.0,
                "speed_mps": 0.0035,
                "description": "High heat input and low welding speed causing severe thermal distortion.",
                "config": {
                    "scenario": "STRONG_WARPING",
                    "heat_input": 3800.0,
                    "speed": 0.0035,
                    "seam_length": 0.5,
                    "num_points": 100
                }
            }
        ]
    }
