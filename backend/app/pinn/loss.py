"""
Composite PINN Loss Module
==========================
Calculates weighted loss terms: L_total = w_pde*L_pde + w_ic*L_ic + w_bc*L_bc + w_data*L_data + w_mech*L_mech
"""

import math
import torch
import torch.nn as nn
from backend.app.pinn.physics import compute_pde_residuals

class PINNLoss(nn.Module):
    def __init__(
        self,
        w_pde=1.0,
        w_ic=10.0,
        w_bc=5.0,
        w_data=5.0,
        w_mech=2.0,
        lambda_pde=None,
        lambda_ic=None,
        lambda_bc=None,
        lambda_data=None,
        lambda_mech=None
    ):
        super(PINNLoss, self).__init__()
        self.w_pde = lambda_pde if lambda_pde is not None else w_pde
        self.w_ic = lambda_ic if lambda_ic is not None else w_ic
        self.w_bc = lambda_bc if lambda_bc is not None else w_bc
        self.w_data = lambda_data if lambda_data is not None else w_data
        self.w_mech = lambda_mech if lambda_mech is not None else w_mech

    def forward(self, model, collocation_data, ic_data, bc_data, obs_data=None):
        """
        Computes composite PINN loss.
        """
        # 1. PDE Physics Residual Loss
        x_col, t_col, Q_col, v_col = collocation_data
        R_T, R_mech_y, R_mech_z, _, _, _, _ = compute_pde_residuals(model, x_col, t_col, Q_col, v_col)
        
        L_pde = torch.mean(R_T**2)
        L_mech = torch.mean(R_mech_y**2 + R_mech_z**2)
        
        # 2. Initial Condition Loss (T = T_amb = 20 deg C at t = 0)
        x_ic, t_ic, Q_ic, v_ic = ic_data
        T_ic_pred, uy_ic_pred, uz_ic_pred = model(x_ic, t_ic, Q_ic, v_ic)
        
        L_ic = torch.mean((T_ic_pred - 20.0)**2) + torch.mean(uy_ic_pred**2 + uz_ic_pred**2)
        
        # 3. Boundary Condition Loss (dT/dx = 0 at x=0 and x=L)
        x_bc, t_bc, Q_bc, v_bc = bc_data
        _, _, _, _, _, _, dT_dx_bc = compute_pde_residuals(model, x_bc, t_bc, Q_bc, v_bc)
        L_bc = torch.mean(dT_dx_bc**2)
        
        # 4. Observation Data Loss (optional ground-truth supervision)
        L_data = torch.tensor(0.0, device=x_col.device)
        if obs_data is not None:
            x_obs, t_obs, Q_obs, v_obs, T_true, uy_true, uz_true = obs_data
            T_obs_pred, uy_obs_pred, uz_obs_pred = model(x_obs, t_obs, Q_obs, v_obs)
            
            L_data_T = torch.mean((T_obs_pred - T_true)**2)
            L_data_u = torch.mean((uy_obs_pred - uy_true)**2 + (uz_obs_pred - uz_true)**2)
            L_data = L_data_T + 100.0 * L_data_u
            
        L_total = (self.w_pde * L_pde) + (self.w_ic * L_ic) + (self.w_bc * L_bc) + (self.w_data * L_data) + (self.w_mech * L_mech)
        
        loss_dict = {
            "total_loss": L_total.item(),
            "pde_loss": L_pde.item(),
            "ic_loss": L_ic.item(),
            "bc_loss": L_bc.item(),
            "data_loss": L_data.item(),
            "mech_loss": L_mech.item()
        }
        
        return L_total, loss_dict
