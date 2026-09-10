"""
PINN Evaluation Pipeline
========================
Evaluates PINN prediction accuracy against ground-truth physics simulation data.
Computes MAE, RMSE, Max Error, and R^2 score for temperature, lateral deformation, and vertical deformation.
"""

import numpy as np
from backend.app.physics.thermo_model import ThermoMechanicalModel
from backend.app.pinn.predict import PINNPredictor

def evaluate_pinn(model_path="models/pinn_best.pt", heat_input=2500.0, speed=0.005):
    """
    Evaluates PINN model against ground-truth thermo-mechanical simulation.
    """
    thermo = ThermoMechanicalModel()
    t_grid, T_true_field = thermo.solve_temperature_field(heat_input=heat_input, speed=speed)
    uy_true_field, uz_true_field = thermo.compute_deformation_field(T_true_field, scenario="THERMAL_WARPING")
    
    predictor = PINNPredictor(model_path=model_path)
    
    # Evaluate at mid-weld trajectory points
    N = thermo.N
    x_coords = thermo.x_grid
    t_coords = t_grid
    
    T_true_flat = T_true_field[-1, :]  # Temperature at end of weld
    uy_true_flat = uy_true_field[-1, :]
    uz_true_flat = uz_true_field[-1, :]
    
    t_samples = np.full(N, t_grid[-1])
    T_pred_flat, uy_pred_flat, uz_pred_flat = predictor.predict_trajectory(
        x_coords, t_samples, heat_input=heat_input, speed=speed
    )
    
    def calc_metrics(y_true, y_pred):
        mae = np.mean(np.abs(y_true - y_pred))
        rmse = np.sqrt(np.mean((y_true - y_pred)**2))
        max_err = np.max(np.abs(y_true - y_pred))
        ss_res = np.sum((y_true - y_pred)**2)
        ss_tot = np.sum((y_true - np.mean(y_true))**2) + 1e-8
        r2 = 1.0 - (ss_res / ss_tot)
        return {"mae": float(mae), "rmse": float(rmse), "max_error": float(max_err), "r2": float(r2)}

    temp_metrics = calc_metrics(T_true_flat, T_pred_flat)
    uy_metrics = calc_metrics(uy_true_flat, uy_pred_flat)
    uz_metrics = calc_metrics(uz_true_flat, uz_pred_flat)
    
    dev_true = np.sqrt(uy_true_flat**2 + uz_true_flat**2)
    dev_pred = np.sqrt(uy_pred_flat**2 + uz_pred_flat**2)
    dev_metrics = calc_metrics(dev_true, dev_pred)
    
    results = {
        "temperature": temp_metrics,
        "lateral_deformation_m": uy_metrics,
        "vertical_deformation_m": uz_metrics,
        "3d_deviation_m": dev_metrics
    }
    
    print("=" * 70)
    print("               PINN VALIDATION & EVALUATION METRICS")
    print("=" * 70)
    print(f"Temperature RMSE:           {temp_metrics['rmse']:.4f} °C (R² = {temp_metrics['r2']:.4f})")
    print(f"Lateral Def. (u_y) RMSE:    {uy_metrics['rmse']*1000:.4f} mm (MAE = {uy_metrics['mae']*1000:.4f} mm)")
    print(f"Vertical Def. (u_z) RMSE:   {uz_metrics['rmse']*1000:.4f} mm (MAE = {uz_metrics['mae']*1000:.4f} mm)")
    print(f"3D Trajectory Dev. RMSE:   {dev_metrics['rmse']*1000:.4f} mm (R² = {dev_metrics['r2']:.4f})")
    print("=" * 70)
    
    return results

if __name__ == '__main__':
    evaluate_pinn()
