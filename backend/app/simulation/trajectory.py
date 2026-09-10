"""
Trajectory & Deviation Analytics Module
=======================================
Manages 3D trajectories:
  - YELLOW: Planned Trajectory (Nominal reference path)
  - RED: Actual / Deformed Weld Seam (Ground-truth simulation physics)
  - BLUE: PINN Predicted Seam (Physics-Informed Neural Network prediction)
  - GREEN: Adaptive Corrected Trajectory (Controller compensation output)

Calculates dx, dy, dz, 3D Euclidean deviation, Mean, Max, and RMS error metrics.
"""

import math
import numpy as np

class TrajectoryManager:
    def __init__(self, seam_length=0.5, num_points=100, nominal_standoff=0.015):
        self.L = seam_length
        self.N = num_points
        self.standoff = nominal_standoff
        
        # Planned Nominal Trajectory (Straight line along X-axis at Y=0, Z=standoff)
        self.x_coords = np.linspace(0.0, self.L, self.N)
        self.planned_y = np.zeros(self.N)
        self.planned_z = np.full(self.N, self.standoff)
        
        self.actual_y = np.zeros(self.N)
        self.actual_z = np.full(self.N, self.standoff)
        
        self.pinn_y = np.zeros(self.N)
        self.pinn_z = np.full(self.N, self.standoff)
        
        self.corrected_y = np.zeros(self.N)
        self.corrected_z = np.full(self.N, self.standoff)

    def set_trajectories(self, u_y_actual, u_z_actual, u_y_pinn, u_z_pinn, u_y_corr, u_z_corr):
        """
        Updates actual, PINN predicted, and adaptive corrected trajectory profiles.
        """
        self.actual_y = self.planned_y + u_y_actual
        self.actual_z = self.planned_z + u_z_actual
        
        self.pinn_y = self.planned_y + u_y_pinn
        self.pinn_z = self.planned_z + u_z_pinn
        
        self.corrected_y = self.planned_y + u_y_corr
        self.corrected_z = self.planned_z + u_z_corr

    def compute_deviation_metrics(self):
        """
        Calculates ground-truth vs unadapted error and PINN adaptive error metrics.
        """
        # Unadapted Fixed Path Error (Distance between Planned torch path and Actual seam)
        dy_unadapted = self.actual_y - self.planned_y
        dz_unadapted = self.actual_z - self.planned_z
        dev_3d_unadapted = np.sqrt(dy_unadapted**2 + dz_unadapted**2)
        
        # Adaptive Corrected Path Error (Distance between Corrected torch path and Actual seam)
        dy_adaptive = self.corrected_y - self.actual_y
        dz_adaptive = self.corrected_z - self.actual_z
        dev_3d_adaptive = np.sqrt(dy_adaptive**2 + dz_adaptive**2)
        
        # PINN Prediction Error (Distance between PINN predicted seam and Actual seam)
        dy_pinn = self.pinn_y - self.actual_y
        dz_pinn = self.pinn_z - self.actual_z
        dev_3d_pinn = np.sqrt(dy_pinn**2 + dz_pinn**2)
        
        def stats(arr_y, arr_z, arr_3d):
            return {
                "mean_y_mm": float(np.mean(np.abs(arr_y)) * 1000.0),
                "mean_z_mm": float(np.mean(np.abs(arr_z)) * 1000.0),
                "mean_3d_mm": float(np.mean(arr_3d) * 1000.0),
                "max_3d_mm": float(np.max(arr_3d) * 1000.0),
                "rms_3d_mm": float(np.sqrt(np.mean(arr_3d**2)) * 1000.0)
            }
            
        unadapted_stats = stats(dy_unadapted, dz_unadapted, dev_3d_unadapted)
        adaptive_stats = stats(dy_adaptive, dz_adaptive, dev_3d_adaptive)
        pinn_stats = stats(dy_pinn, dz_pinn, dev_3d_pinn)
        
        # Percentage error reduction
        pct_improvement = 0.0
        if unadapted_stats["mean_3d_mm"] > 1e-4:
            pct_improvement = max(0.0, (1.0 - (adaptive_stats["mean_3d_mm"] / unadapted_stats["mean_3d_mm"])) * 100.0)
            
        return {
            "unadapted_fixed_path": unadapted_stats,
            "adaptive_corrected_path": adaptive_stats,
            "pinn_prediction_error": pinn_stats,
            "percentage_improvement": float(pct_improvement)
        }

    def export_telemetry_dict(self, t_grid, T_true_field, T_pinn_field):
        """
        Exports synchronized second-by-second simulation trajectory & sensor telemetry dictionary.
        """
        N = self.N
        points = []
        
        for i in range(N):
            t_s = float(t_grid[i] if i < len(t_grid) else t_grid[-1])
            unadapted_dev_3d = math.sqrt((self.actual_y[i] - self.planned_y[i])**2 + (self.actual_z[i] - self.planned_z[i])**2)
            predicted_dev_3d = math.sqrt((self.pinn_y[i] - self.planned_y[i])**2 + (self.pinn_z[i] - self.planned_z[i])**2)
            residual_error_3d = math.sqrt((self.corrected_y[i] - self.actual_y[i])**2 + (self.corrected_z[i] - self.actual_z[i])**2)
            
            gt_temp = float(T_true_field[-1, i]) if hasattr(T_true_field, "ndim") and T_true_field.ndim == 2 else float(T_true_field[i])
            torch_temp = float(T_true_field[i, i]) if (hasattr(T_true_field, "ndim") and T_true_field.ndim == 2 and i < T_true_field.shape[0]) else gt_temp
            
            pt = {
                "step": i,
                "x_m": float(self.x_coords[i]),
                "t_s": t_s,
                "planned": [float(self.x_coords[i]), float(self.planned_y[i]), float(self.planned_z[i])],
                "actual": [float(self.x_coords[i]), float(self.actual_y[i]), float(self.actual_z[i])],
                "pinn_predicted": [float(self.x_coords[i]), float(self.pinn_y[i]), float(self.pinn_z[i])],
                "adaptive_corrected": [float(self.x_coords[i]), float(self.corrected_y[i]), float(self.corrected_z[i])],
                "deviation_vector": [
                    0.0,
                    float(self.actual_y[i] - self.planned_y[i]),
                    float(self.actual_z[i] - self.planned_z[i])
                ],
                "deviation_3d_mm": float(unadapted_dev_3d * 1000.0),
                "predicted_deviation_3d_mm": float(predicted_dev_3d * 1000.0),
                "residual_error_3d_mm": float(residual_error_3d * 1000.0),
                "lateral_deformation_mm": float((self.actual_y[i] - self.planned_y[i]) * 1000.0),
                "vertical_deformation_mm": float((self.actual_z[i] - self.planned_z[i]) * 1000.0),
                "pinn_lateral_deformation_mm": float((self.pinn_y[i] - self.planned_y[i]) * 1000.0),
                "pinn_vertical_deformation_mm": float((self.pinn_z[i] - self.planned_z[i]) * 1000.0),
                "temperature_ground_truth_c": gt_temp,
                "temperature_torch_c": torch_temp,
                "temperature_pinn_c": float(T_pinn_field[i]),
                "thermal_strain": float(1.2e-5 * (gt_temp - 20.0))
            }
            points.append(pt)
            
        return points
