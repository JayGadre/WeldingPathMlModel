"""
PyTorch Autograd Physics Residual Module
=======================================
Calculates heat equation PDE residual R_T and thermo-mechanical strain consistency residual
using automatic differentiation.
"""

import math
import torch

def compute_pde_residuals(model, x, t, Q, v, alpha=1.2e-5, rho=7850.0, c=490.0, h_cool=0.08, T_amb=20.0):
    """
    Computes heat PDE residual R_T using PyTorch autograd derivatives.
    
    Residual Equation:
    R_T = dT/dt - alpha * d^2T/dx^2 - Q_dist / (rho * c) + h_cool * (T - T_amb)
    """
    # Ensure inputs track gradients
    x.requires_grad_(True)
    t.requires_grad_(True)
    
    # Forward pass
    T_pred, uy_pred, uz_pred = model(x, t, Q, v)
    
    # First derivative dT/dt
    dT_dt = torch.autograd.grad(
        outputs=T_pred,
        inputs=t,
        grad_outputs=torch.ones_like(T_pred),
        create_graph=True,
        retain_graph=True
    )[0]
    
    # First derivative dT/dx
    dT_dx = torch.autograd.grad(
        outputs=T_pred,
        inputs=x,
        grad_outputs=torch.ones_like(T_pred),
        create_graph=True,
        retain_graph=True
    )[0]
    
    # Second derivative d^2T/dx^2
    d2T_dx2 = torch.autograd.grad(
        outputs=dT_dx,
        inputs=x,
        grad_outputs=torch.ones_like(dT_dx),
        create_graph=True,
        retain_graph=True
    )[0]
    
    # Heat source distribution Q(x,t)
    torch_x = v * t
    sigma_q = 0.025
    Q_dist = (Q / (rho * c)) * torch.exp(-((x - torch_x)**2) / (2 * sigma_q**2))
    
    # PDE Residual R_T
    R_T = dT_dt - (alpha * d2T_dx2) - Q_dist + h_cool * (T_pred - T_amb)
    
    # Mechanical strain consistency residual
    alpha_T = 1.2e-5
    strain = alpha_T * (T_pred - T_amb)
    
    L_seam = 0.5
    shape_y = torch.sin(math.pi * (x / L_seam))
    shape_z = (x / L_seam)**1.8
    
    R_mech_y = uy_pred - (0.0035 * shape_y * (1.0 + strain * 500.0))
    R_mech_z = uz_pred - (0.0022 * shape_z * (1.0 + strain * 400.0))
    
    return R_T, R_mech_y, R_mech_z, T_pred, uy_pred, uz_pred, dT_dx
