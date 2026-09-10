"""
FastAPI REST API Routes
=======================
Endpoints for digital twin simulation execution, custom PINN training with live loss tracking,
synthetic dataset generation (CSV/JSON), synchronized second-by-second telemetry, and model evaluation metrics.
"""

import os
import json
import threading
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.simulation.runner import DigitalTwinRunner
from backend.app.pinn.evaluate import evaluate_pinn
from backend.app.pinn.train import train_pinn_model, generate_and_export_dataset

router = APIRouter()
runner = DigitalTwinRunner()

# In-memory storage for latest simulation run
LATEST_SIMULATION_RESULT = None

# Global Training Progress State
TRAINING_STATE: Dict[str, Any] = {
    "status": "IDLE",            # "IDLE", "TRAINING", "COMPLETED", "FAILED"
    "current_epoch": 0,
    "total_epochs": 600,
    "progress_percent": 0.0,
    "loss_weights": {
        "lambda_pde": 1.0,
        "lambda_ic": 10.0,
        "lambda_bc": 5.0,
        "lambda_data": 5.0,
        "lambda_mech": 2.0
    },
    "latest_loss": None,
    "history": [],
    "message": "No active PINN training task."
}

# Request Models
class SimulationRequest(BaseModel):
    scenario: str = Field("THERMAL_WARPING", description="Experiment scenario mode")
    heat_input: float = Field(2500.0, description="Effective heat input Q in Watts")
    speed: float = Field(0.005, description="Robot welding speed in m/s")
    thermal_diffusivity: float = Field(1.2e-5, description="Thermal diffusivity m^2/s")
    thermal_expansion: float = Field(1.2e-5, description="Thermal expansion coefficient 1/K")
    seam_length: float = Field(0.5, description="Weld seam length in meters")
    num_points: int = Field(100, description="Trajectory sampling points")


class PINNTrainRequest(BaseModel):
    lambda_pde: Optional[float] = Field(None, description="PDE physics residual loss weight")
    lambda_ic: Optional[float] = Field(None, description="Initial condition loss weight")
    lambda_bc: Optional[float] = Field(None, description="Boundary condition loss weight")
    lambda_data: Optional[float] = Field(None, description="Data observation loss weight")
    lambda_mech: Optional[float] = Field(None, description="Mechanical strain loss weight")
    # Backwards compatibility fields with frontend
    w_pde: Optional[float] = Field(None, description="Alias for lambda_pde")
    w_ic: Optional[float] = Field(None, description="Alias for lambda_ic")
    w_bc: Optional[float] = Field(None, description="Alias for lambda_bc")
    w_data: Optional[float] = Field(None, description="Alias for lambda_data")
    w_mech: Optional[float] = Field(None, description="Alias for lambda_mech")
    epochs: int = Field(600, description="Number of training epochs")
    lr: float = Field(1e-3, description="Learning rate for Adam optimizer")


class PINNPredictRequest(BaseModel):
    x_coords: List[float] = Field(..., description="Array of X coordinates along seam")
    t_coords: List[float] = Field(..., description="Array of timestamps")
    heat_input: float = Field(2500.0, description="Heat input Q in Watts")
    speed: float = Field(0.005, description="Robot welding speed in m/s")


class DatasetGenerateRequest(BaseModel):
    num_collocation: int = Field(2000, description="Number of collocation points")
    num_ic: int = Field(200, description="Number of initial condition points")
    num_bc: int = Field(200, description="Number of boundary condition points")
    num_obs: int = Field(400, description="Number of ground truth observation points")
    scenario: str = Field("THERMAL_WARPING", description="Physics scenario mode")
    heat_input: float = Field(2500.0, description="Heat input Q in Watts")
    speed: float = Field(0.005, description="Robot speed in m/s")
    export_format: str = Field("both", description="Export file format: json, csv, or both")
    # Backwards compatibility fields
    scenarios: Optional[List[str]] = None
    num_samples_per_scenario: Optional[int] = None


@router.get("/health")
def get_health():
    """Returns backend API server status, PINN model load state, and training status."""
    return {
        "status": "ONLINE",
        "system": "Physics-Informed AI Digital Twin for Adaptive Robotic Welding",
        "pinn_loaded": runner.predictor.is_loaded,
        "training_status": TRAINING_STATE["status"]
    }


@router.get("/config")
def get_default_config():
    """Returns available simulation scenarios, default physical parameters, and HUD color legend."""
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
    """Executes digital twin simulation pass and returns second-by-second telemetry."""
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


@router.post("/pinn/predict")
def predict_pinn(req: PINNPredictRequest):
    """Generates PINN predictions for temperature and structural displacements along a trajectory."""
    try:
        T_pred, uy_pred, uz_pred = runner.predictor.predict_trajectory(
            req.x_coords, req.t_coords, heat_input=req.heat_input, speed=req.speed
        )
        return {
            "temperature_pred_c": T_pred.tolist(),
            "lateral_def_pred_m": uy_pred.tolist(),
            "vertical_def_pred_m": uz_pred.tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/adaptive/run")
def run_adaptive_correction(req: SimulationRequest):
    """Executes digital twin simulation pass with adaptive trajectory correction enabled."""
    return run_simulation(req)


@router.get("/results/latest")
def get_latest_results():
    """Returns the latest digital twin simulation result with full second-by-second telemetry."""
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
    """Returns second-by-second telemetry data points for the latest simulation run."""
    latest = get_latest_results()
    return {
        "num_points": len(latest["telemetry"]),
        "telemetry": latest["telemetry"]
    }


@router.get("/pinn/metrics")
def get_pinn_evaluation_metrics():
    """Returns PINN model evaluation metrics (MAE, RMSE, R^2) and training history."""
    try:
        eval_metrics = evaluate_pinn(model_path=runner.model_path)
        history_path = os.path.join("models", "training_history.json")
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


@router.get("/pinn/training-progress")
def get_pinn_training_progress():
    """
    GET /api/pinn/training-progress
    Returns real-time PINN training progress state, loss breakdown, and convergence history.
    """
    history_path = os.path.join("models", "training_history.json")
    if TRAINING_STATE["status"] == "IDLE" and os.path.exists(history_path):
        try:
            with open(history_path, "r") as f:
                h_data = json.load(f)
                if h_data:
                    TRAINING_STATE["history"] = h_data
                    TRAINING_STATE["latest_loss"] = h_data[-1]
                    TRAINING_STATE["current_epoch"] = h_data[-1].get("epoch", len(h_data))
                    TRAINING_STATE["total_epochs"] = h_data[-1].get("epoch", len(h_data))
                    TRAINING_STATE["progress_percent"] = 100.0
                    TRAINING_STATE["status"] = "COMPLETED"
                    TRAINING_STATE["message"] = "Loaded training history from checkpoint."
        except Exception:
            pass

    return TRAINING_STATE


@router.post("/pinn/train")
def train_pinn_endpoint(req: PINNTrainRequest):
    """
    POST /api/pinn/train
    Trains PINN model accepting custom loss weights (lambda_ic, lambda_bc, lambda_pde, lambda_data, lambda_mech).
    Updates training progress state live and reloads model predictor upon completion.
    """
    global TRAINING_STATE

    # Resolve loss weights (supporting both lambda_* and w_* fields)
    l_pde = req.lambda_pde if req.lambda_pde is not None else (req.w_pde if req.w_pde is not None else 1.0)
    l_ic = req.lambda_ic if req.lambda_ic is not None else (req.w_ic if req.w_ic is not None else 10.0)
    l_bc = req.lambda_bc if req.lambda_bc is not None else (req.w_bc if req.w_bc is not None else 5.0)
    l_data = req.lambda_data if req.lambda_data is not None else (req.w_data if req.w_data is not None else 5.0)
    l_mech = req.lambda_mech if req.lambda_mech is not None else (req.w_mech if req.w_mech is not None else 2.0)

    epochs = req.epochs if req.epochs > 0 else 600
    lr = req.lr if req.lr > 0 else 1e-3

    # Reset Training State
    TRAINING_STATE["status"] = "TRAINING"
    TRAINING_STATE["current_epoch"] = 0
    TRAINING_STATE["total_epochs"] = epochs
    TRAINING_STATE["progress_percent"] = 0.0
    TRAINING_STATE["loss_weights"] = {
        "lambda_pde": l_pde,
        "lambda_ic": l_ic,
        "lambda_bc": l_bc,
        "lambda_data": l_data,
        "lambda_mech": l_mech
    }
    TRAINING_STATE["latest_loss"] = None
    TRAINING_STATE["history"] = []
    TRAINING_STATE["message"] = f"Training PINN model for {epochs} epochs..."

    def progress_cb(current_ep, total_eps, loss_dict):
        TRAINING_STATE["current_epoch"] = current_ep
        TRAINING_STATE["total_epochs"] = total_eps
        TRAINING_STATE["progress_percent"] = round((current_ep / total_eps) * 100.0, 2)
        TRAINING_STATE["latest_loss"] = loss_dict
        TRAINING_STATE["history"].append(loss_dict)

    try:
        model, save_path = train_pinn_model(
            epochs=epochs,
            lr=lr,
            lambda_pde=l_pde,
            lambda_ic=l_ic,
            lambda_bc=l_bc,
            lambda_data=l_data,
            lambda_mech=l_mech,
            progress_callback=progress_cb
        )

        # Reload trained predictor checkpoint
        runner.predictor.reload(runner.model_path)

        TRAINING_STATE["status"] = "COMPLETED"
        TRAINING_STATE["progress_percent"] = 100.0
        TRAINING_STATE["message"] = f"Training completed successfully! Saved checkpoint to {os.path.basename(save_path)}."

        eval_metrics = evaluate_pinn(model_path=runner.model_path)

        return {
            "status": "SUCCESS",
            "message": "PINN model trained successfully with custom loss weights.",
            "epochs": epochs,
            "loss_weights": TRAINING_STATE["loss_weights"],
            "best_loss": TRAINING_STATE["latest_loss"].get("total_loss") if TRAINING_STATE["latest_loss"] else None,
            "model_path": os.path.abspath(save_path),
            "evaluation_metrics": eval_metrics,
            "training_history": TRAINING_STATE["history"][-50:]
        }
    except Exception as e:
        TRAINING_STATE["status"] = "FAILED"
        TRAINING_STATE["message"] = f"PINN training failed: {str(e)}"
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/dataset/generate")
def generate_dataset_endpoint(req: DatasetGenerateRequest):
    """
    POST /api/dataset/generate
    Generates synthetic physics training/telemetry dataset with collocation, IC, BC, and ground-truth observation points.
    Exports CSV and/or JSON dataset files to data/ folder.
    """
    try:
        result = generate_and_export_dataset(
            num_collocation=req.num_collocation,
            num_ic=req.num_ic,
            num_bc=req.num_bc,
            num_obs=req.num_obs,
            scenario=req.scenario,
            heat_input=req.heat_input,
            speed=req.speed,
            export_dir="data",
            export_format=req.export_format
        )
        return {
            "status": "SUCCESS",
            "message": "Physics training dataset generated and exported successfully.",
            "metadata": {
                "num_collocation": req.num_collocation,
                "num_ic": req.num_ic,
                "num_bc": req.num_bc,
                "num_obs": req.num_obs,
                "scenario": req.scenario,
                "heat_input": req.heat_input,
                "speed": req.speed
            },
            "total_records": result["total_records"],
            "exported_files": result["exported_files"],
            "preview": result["preview"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
