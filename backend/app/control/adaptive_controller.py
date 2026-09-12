"""
Adaptive Trajectory Controller
==============================
Takes PINN predicted workpiece deformation [u_y_pred, u_z_pred] and calculates corrected torch trajectory.
P_corrected = P_planned + u_pred (with exponential smoothing filter and maximum velocity limits).
"""

import numpy as np

class AdaptiveController:
    def __init__(self, smoothing_alpha=0.6, max_correction_mm=10.0):
        self.alpha = smoothing_alpha
        self.max_corr_m = max_correction_mm / 1000.0

    def compute_corrected_trajectory(self, planned_y, planned_z, u_y_pred, u_z_pred):
        """
        Computes corrected Y and Z torch coordinates.
        
        Parameters:
        - planned_y, planned_z: Nominal planned trajectories
        - u_y_pred, u_z_pred: PINN predicted deformation fields
        
        Returns:
        - corr_y, corr_z: Corrected torch trajectories
        - u_y_corr, u_z_corr: Active applied correction offsets
        """
        N = len(planned_y)
        u_y_corr = np.zeros(N)
        u_z_corr = np.zeros(N)
        
        if N == 0:
            return planned_y + u_y_corr, planned_z + u_z_corr, u_y_corr, u_z_corr

        # Apply velocity smoothing filter & saturation clamps
        raw_y_arr = np.clip(u_y_pred, -self.max_corr_m, self.max_corr_m)
        raw_z_arr = np.clip(u_z_pred, -self.max_corr_m, self.max_corr_m)

        prev_y = float(raw_y_arr[0])
        prev_z = float(raw_z_arr[0])
        
        for i in range(N):
            raw_y = raw_y_arr[i]
            raw_z = raw_z_arr[i]
            
            filt_y = self.alpha * raw_y + (1.0 - self.alpha) * prev_y
            filt_z = self.alpha * raw_z + (1.0 - self.alpha) * prev_z
            
            u_y_corr[i] = filt_y
            u_z_corr[i] = filt_z
            
            prev_y = filt_y
            prev_z = filt_z
            
        corr_y = planned_y + u_y_corr
        corr_z = planned_z + u_z_corr
        
        return corr_y, corr_z, u_y_corr, u_z_corr
