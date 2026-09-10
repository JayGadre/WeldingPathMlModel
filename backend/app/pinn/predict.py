"""
PINN Predictor Module
=====================
Inference module for loading trained PyTorch PINN model checkpoint and generating temperature and 3D deformation predictions.
"""

import os
import torch
import numpy as np
from backend.app.pinn.model import WeldingPINN

class PINNPredictor:
    def __init__(self, model_path="models/pinn_best.pt"):
        self.model_path = model_path
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = WeldingPINN().to(self.device)
        self.is_loaded = False
        self.reload(model_path)

    def reload(self, model_path=None):
        if model_path is None:
            model_path = self.model_path
        else:
            self.model_path = model_path

        if os.path.exists(model_path):
            try:
                checkpoint = torch.load(model_path, map_location=self.device)
                self.model.load_state_dict(checkpoint["model_state_dict"])
                self.model.eval()
                self.is_loaded = True
                print(f"[INFO] Loaded PINN checkpoint from {model_path} (Epoch {checkpoint.get('epoch', '?')})")
            except Exception as e:
                print(f"[WARNING] Failed to load PINN checkpoint from {model_path}: {e}")
                self.is_loaded = False
        else:
            print(f"[WARNING] PINN checkpoint {model_path} not found. Running in fallback mode.")
            self.is_loaded = False

    def predict_trajectory(self, x_coords, t_coords, heat_input=2500.0, speed=0.005):
        """
        Generates predictions for a sequence of 3D trajectory points along seam.
        
        Parameters:
        - x_coords: Array of X coordinates along seam (meters)
        - t_coords: Array of time timestamps (seconds)
        
        Returns:
        - T_pred: Predicted temperatures (deg C)
        - uy_pred: Predicted lateral deformation (meters)
        - uz_pred: Predicted vertical deformation (meters)
        """
        N = len(x_coords)
        x_tensor = torch.tensor(np.array(x_coords).reshape(-1, 1), dtype=torch.float32).to(self.device)
        t_tensor = torch.tensor(np.array(t_coords).reshape(-1, 1), dtype=torch.float32).to(self.device)
        Q_tensor = torch.full((N, 1), heat_input, dtype=torch.float32).to(self.device)
        v_tensor = torch.full((N, 1), speed, dtype=torch.float32).to(self.device)
        
        with torch.no_grad():
            T_pred, uy_pred, uz_pred = self.model(x_tensor, t_tensor, Q_tensor, v_tensor)
            
        return (
            T_pred.cpu().numpy().flatten(),
            uy_pred.cpu().numpy().flatten(),
            uz_pred.cpu().numpy().flatten()
        )
