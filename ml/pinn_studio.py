"""
ML PINN Training Studio Engine
==============================
Supports custom user-specified loss weights:
  lambda_ic, lambda_bc, lambda_pde, lambda_data, lambda_mech
Trains PyTorch PINN model with autograd heat PDE residuals, provides live epoch loss tracking,
saves model checkpoint to models/pinn_best.pt, and includes evaluate_model function computing MAE, RMSE, R^2.
"""

import os
import sys
import json
from pathlib import Path

# Ensure project root is in python path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import torch
import numpy as np
from backend.app.pinn.model import WeldingPINN
from backend.app.pinn.loss import PINNLoss
from backend.app.pinn.train import generate_training_datasets


def compute_metrics(y_true, y_pred):
    """
    Computes MAE, RMSE, and R^2 score for given ground truth and predictions.
    
    Parameters:
        y_true: array-like ground truth values
        y_pred: array-like predicted values
        
    Returns:
        dict: {"mae": float, "rmse": float, "r2": float}
    """
    y_true = np.asarray(y_true, dtype=np.float64)
    y_pred = np.asarray(y_pred, dtype=np.float64)
    
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    r2 = float(1.0 - (ss_res / (ss_tot + 1e-8)))
    
    return {
        "mae": mae,
        "rmse": rmse,
        "r2": r2
    }


def evaluate_model(
    y_true=None,
    y_pred=None,
    model_path="models/pinn_best.pt",
    heat_input=2500.0,
    speed=0.005
):
    """
    Evaluates PINN model accuracy.
    
    If y_true and y_pred are explicitly provided as arrays/tensors,
    computes MAE, RMSE, and R^2 directly.
    
    Otherwise, loads the trained model from model_path and evaluates against
    the ground-truth ThermoMechanicalModel PDE simulation.
    
    Returns:
        dict: Evaluation metrics (MAE, RMSE, R^2)
    """
    if y_true is not None and y_pred is not None:
        return compute_metrics(y_true, y_pred)
        
    from backend.app.physics.thermo_model import ThermoMechanicalModel
    from backend.app.pinn.predict import PINNPredictor

    thermo = ThermoMechanicalModel()
    t_grid, T_true_field = thermo.solve_temperature_field(heat_input=heat_input, speed=speed)
    uy_true_field, uz_true_field = thermo.compute_deformation_field(T_true_field, scenario="THERMAL_WARPING")
    
    predictor = PINNPredictor(model_path=model_path)
    
    N = thermo.N
    x_coords = thermo.x_grid
    t_samples = np.full(N, t_grid[-1])
    
    T_true_flat = T_true_field[-1, :]
    uy_true_flat = uy_true_field[-1, :]
    uz_true_flat = uz_true_field[-1, :]
    
    T_pred_flat, uy_pred_flat, uz_pred_flat = predictor.predict_trajectory(
        x_coords, t_samples, heat_input=heat_input, speed=speed
    )
    
    temp_metrics = compute_metrics(T_true_flat, T_pred_flat)
    uy_metrics = compute_metrics(uy_true_flat, uy_pred_flat)
    uz_metrics = compute_metrics(uz_true_flat, uz_pred_flat)
    
    dev_true = np.sqrt(uy_true_flat**2 + uz_true_flat**2)
    dev_pred = np.sqrt(uy_pred_flat**2 + uz_pred_flat**2)
    dev_metrics = compute_metrics(dev_true, dev_pred)
    
    overall_mae = float(np.mean([temp_metrics["mae"], uy_metrics["mae"], uz_metrics["mae"]]))
    overall_rmse = float(np.mean([temp_metrics["rmse"], uy_metrics["rmse"], uz_metrics["rmse"]]))
    overall_r2 = float(np.mean([temp_metrics["r2"], uy_metrics["r2"], uz_metrics["r2"]]))
    
    results = {
        "mae": overall_mae,
        "rmse": overall_rmse,
        "r2": overall_r2,
        "temperature": temp_metrics,
        "lateral_deformation_m": uy_metrics,
        "vertical_deformation_m": uz_metrics,
        "3d_deviation_m": dev_metrics
    }
    
    return results


def train_custom_pinn(
    lambda_ic: float = 10.0,
    lambda_bc: float = 5.0,
    lambda_pde: float = 1.0,
    lambda_data: float = 5.0,
    lambda_mech: float = 2.0,
    epochs: int = 600,
    lr: float = 1e-3,
    save_dir: str = "models",
    model_filename: str = "pinn_best.pt",
    log_interval: int = 50,
    progress_callback=None,
    **kwargs
):
    """
    Trains PyTorch PINN with configurable loss weights and live loss tracking.
    
    Parameters:
        lambda_ic: Initial condition loss weight
        lambda_bc: Boundary condition loss weight
        lambda_pde: PDE heat residual loss weight
        lambda_data: Observation data loss weight
        lambda_mech: Mechanical strain consistency loss weight
        epochs: Number of training epochs
        lr: Learning rate for Adam optimizer
        save_dir: Directory to save model checkpoint
        model_filename: File name for best checkpoint (default: 'pinn_best.pt')
        log_interval: Interval for live progress logging
        progress_callback: Optional callable callback(epoch, loss_dict)
    """
    # Allow w_* alias parameters if passed by caller
    lambda_pde = kwargs.get("w_pde", lambda_pde)
    lambda_ic = kwargs.get("w_ic", lambda_ic)
    lambda_bc = kwargs.get("w_bc", lambda_bc)
    lambda_data = kwargs.get("w_data", lambda_data)
    lambda_mech = kwargs.get("w_mech", lambda_mech)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = WeldingPINN().to(device)
    
    loss_fn = PINNLoss(
        lambda_pde=lambda_pde,
        lambda_ic=lambda_ic,
        lambda_bc=lambda_bc,
        lambda_data=lambda_data,
        lambda_mech=lambda_mech
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    
    collocation_data, ic_data, bc_data, obs_data = generate_training_datasets()
    
    collocation_data = [t.to(device) for t in collocation_data]
    ic_data = [t.to(device) for t in ic_data]
    bc_data = [t.to(device) for t in bc_data]
    obs_data = [t.to(device) for t in obs_data]
    
    history = []
    best_loss = float("inf")
    
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, model_filename)
    
    for epoch in range(1, epochs + 1):
        optimizer.zero_grad()
        loss, loss_dict = loss_fn(model, collocation_data, ic_data, bc_data, obs_data)
        loss.backward()
        optimizer.step()
        
        loss_dict["epoch"] = epoch
        history.append(loss_dict)
        
        if loss.item() < best_loss:
            best_loss = loss.item()
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "best_loss": best_loss,
                "loss_dict": loss_dict,
                "weights": {
                    "lambda_pde": lambda_pde,
                    "lambda_ic": lambda_ic,
                    "lambda_bc": lambda_bc,
                    "lambda_data": lambda_data,
                    "lambda_mech": lambda_mech
                }
            }, save_path)
            
        # Live epoch loss tracking log
        if epoch % log_interval == 0 or epoch == 1 or epoch == epochs:
            print(
                f"[PINN Studio] Epoch {epoch:4d}/{epochs:4d} | Total: {loss.item():.6f} | "
                f"PDE: {loss_dict['pde_loss']:.6f} | IC: {loss_dict['ic_loss']:.6f} | "
                f"BC: {loss_dict['bc_loss']:.6f} | Data: {loss_dict['data_loss']:.6f} | "
                f"Mech: {loss_dict['mech_loss']:.6f}"
            )
            
        if progress_callback is not None:
            progress_callback(epoch, loss_dict)
            
    # Save training history JSON
    history_path = os.path.join(save_dir, "training_history.json")
    with open(history_path, "w") as f:
        json.dump(history, f, indent=2)
        
    return {
        "status": "SUCCESS",
        "epochs": epochs,
        "best_loss": float(best_loss),
        "save_path": os.path.abspath(save_path),
        "final_loss_dict": history[-1]
    }


# Alias for convenience
train_pinn = train_custom_pinn


if __name__ == "__main__":
    print("Training PINN via PINN Studio pipeline...")
    res = train_custom_pinn(epochs=100)
    print("Training Result:", res)
    print("Evaluating PINN Model Metrics...")
    metrics = evaluate_model()
    print("Evaluation Metrics:", metrics)
