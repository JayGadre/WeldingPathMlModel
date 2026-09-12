"""
Physics-Informed Neural Network (PINN) Model
=============================================
PyTorch Deep Multi-Layer Perceptron (MLP) mapping normalized spatial-temporal and physical parameters
to temperature and deformation predictions.

Inputs: [x, t, Q, v] (4 features)
Outputs: [T, u_y, u_z] (3 targets)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

class WeldingPINN(nn.Module):
    def __init__(self, input_dim=4, hidden_dim=64, num_layers=5, output_dim=3):
        super(WeldingPINN, self).__init__()
        
        layers = []
        # Input layer
        layers.append(nn.Linear(input_dim, hidden_dim))
        layers.append(nn.Tanh())  # Tanh activation for smooth second derivatives required by PDE autograd
        
        # Hidden layers
        for _ in range(num_layers - 1):
            layers.append(nn.Linear(hidden_dim, hidden_dim))
            layers.append(nn.Tanh())
            
        # Output layer
        layers.append(nn.Linear(hidden_dim, output_dim))
        
        self.network = nn.Sequential(*layers)
        
        # Normalization scale parameters (mean & std for inputs and outputs)
        self.register_buffer("x_min", torch.tensor(0.0))
        self.register_buffer("x_max", torch.tensor(0.5))
        self.register_buffer("t_min", torch.tensor(0.0))
        self.register_buffer("t_max", torch.tensor(100.0))
        self.register_buffer("Q_min", torch.tensor(500.0))
        self.register_buffer("Q_max", torch.tensor(5000.0))
        self.register_buffer("v_min", torch.tensor(0.001))
        self.register_buffer("v_max", torch.tensor(0.015))

    def normalize_input(self, x, t, Q, v):
        """
        Normalizes physical inputs into [-1, 1] range for stable neural network training.
        """
        x_norm = 2.0 * (x - self.x_min) / (self.x_max - self.x_min + 1e-8) - 1.0
        t_norm = 2.0 * (t - self.t_min) / (self.t_max - self.t_min + 1e-8) - 1.0
        Q_norm = 2.0 * (Q - self.Q_min) / (self.Q_max - self.Q_min + 1e-8) - 1.0
        v_norm = 2.0 * (v - self.v_min) / (self.v_max - self.v_min + 1e-8) - 1.0
        
        return torch.cat([x_norm, t_norm, Q_norm, v_norm], dim=-1)

    def forward(self, x, t, Q, v):
        """
        Forward pass.
        
        Parameters:
        - x: (N, 1) spatial coordinate tensor (requires_grad=True for autograd)
        - t: (N, 1) temporal coordinate tensor (requires_grad=True for autograd)
        - Q: (N, 1) heat input tensor
        - v: (N, 1) welding speed tensor
        
        Returns:
        - T_pred: (N, 1) predicted temperature field
        - uy_pred: (N, 1) predicted lateral deformation field
        - uz_pred: (N, 1) predicted vertical deformation field
        """
        inputs = self.normalize_input(x, t, Q, v)
        out = self.network(inputs)
        
        # Smooth Softplus activation for non-zero second-order autograd derivatives
        T_pred = 20.0 + F.softplus(out[:, 0:1]) * 800.0
        uy_pred = out[:, 1:2] * 0.010  # Scale to meters (~10 mm max)
        uz_pred = out[:, 2:3] * 0.008  # Scale to meters (~8 mm max)
        
        return T_pred, uy_pred, uz_pred
