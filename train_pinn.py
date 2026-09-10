#!/usr/bin/env python3
"""
Root CLI Entrypoint: Train Physics-Informed Neural Network (PINN)
================================================================
Run this script to train the PyTorch PINN model with PDE heat equation physics loss.
Saves model checkpoint to models/pinn_best.pt.
"""

from backend.app.pinn.train import train_pinn_model
from backend.app.pinn.evaluate import evaluate_pinn

if __name__ == '__main__':
    print("[1/2] Training Welding PINN Model...")
    model, save_path = train_pinn_model(epochs=600, lr=1e-3)
    
    print("\n[2/2] Evaluating PINN Accuracy vs Physics Ground Truth...")
    evaluate_pinn(model_path=save_path)
