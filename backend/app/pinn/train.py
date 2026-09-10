"""
PINN Training Pipeline
======================
Generates PDE physics collocation points, trains WeldingPINN using Adam optimizer,
logs individual physics loss components, and exports checkpoint to models/pinn_best.pt.
"""

import os
import json
import torch
import numpy as np
from backend.app.pinn.model import WeldingPINN
from backend.app.pinn.loss import PINNLoss
from backend.app.physics.thermo_model import ThermoMechanicalModel

def generate_training_datasets(num_collocation=2000, num_ic=200, num_bc=200, num_obs=400):
    """
    Generates domain collocation points, initial points, boundary points, and ground-truth observation points.
    """
    np.random.seed(42)
    torch.manual_seed(42)
    
    # 1. Domain Collocation Points
    x_coll = torch.tensor(np.random.uniform(0.0, 0.5, (num_collocation, 1)), dtype=torch.float32)
    t_coll = torch.tensor(np.random.uniform(0.0, 100.0, (num_collocation, 1)), dtype=torch.float32)
    Q_coll = torch.tensor(np.random.uniform(1500.0, 3500.0, (num_collocation, 1)), dtype=torch.float32)
    v_coll = torch.tensor(np.random.uniform(0.003, 0.008, (num_collocation, 1)), dtype=torch.float32)
    collocation_data = (x_coll, t_coll, Q_coll, v_coll)
    
    # 2. Initial Condition Points (t = 0)
    x_ic = torch.tensor(np.random.uniform(0.0, 0.5, (num_ic, 1)), dtype=torch.float32)
    t_ic = torch.zeros((num_ic, 1), dtype=torch.float32)
    Q_ic = torch.tensor(np.random.uniform(1500.0, 3500.0, (num_ic, 1)), dtype=torch.float32)
    v_ic = torch.tensor(np.random.uniform(0.003, 0.008, (num_ic, 1)), dtype=torch.float32)
    ic_data = (x_ic, t_ic, Q_ic, v_ic)
    
    # 3. Boundary Condition Points (x = 0 and x = 0.5)
    x_bc = torch.tensor(np.random.choice([0.0, 0.5], (num_bc, 1)), dtype=torch.float32)
    t_bc = torch.tensor(np.random.uniform(0.0, 100.0, (num_bc, 1)), dtype=torch.float32)
    Q_bc = torch.tensor(np.random.uniform(1500.0, 3500.0, (num_bc, 1)), dtype=torch.float32)
    v_bc = torch.tensor(np.random.uniform(0.003, 0.008, (num_bc, 1)), dtype=torch.float32)
    bc_data = (x_bc, t_bc, Q_bc, v_bc)
    
    # 4. Ground-truth Observation Points from ThermoMechanicalModel
    thermo = ThermoMechanicalModel()
    t_grid, T_field = thermo.solve_temperature_field(heat_input=2500.0, speed=0.005)
    u_y_field, u_z_field = thermo.compute_deformation_field(T_field, scenario="THERMAL_WARPING")
    
    obs_x, obs_t, obs_Q, obs_v, obs_T, obs_uy, obs_uz = [], [], [], [], [], [], []
    for _ in range(num_obs):
        idx_x = np.random.randint(0, thermo.N)
        idx_t = np.random.randint(0, len(t_grid))
        
        obs_x.append(thermo.x_grid[idx_x])
        obs_t.append(t_grid[idx_t])
        obs_Q.append(2500.0)
        obs_v.append(0.005)
        obs_T.append(T_field[idx_t, idx_x])
        obs_uy.append(u_y_field[idx_t, idx_x])
        obs_uz.append(u_z_field[idx_t, idx_x])
        
    obs_data = (
        torch.tensor(np.array(obs_x).reshape(-1, 1), dtype=torch.float32),
        torch.tensor(np.array(obs_t).reshape(-1, 1), dtype=torch.float32),
        torch.tensor(np.array(obs_Q).reshape(-1, 1), dtype=torch.float32),
        torch.tensor(np.array(obs_v).reshape(-1, 1), dtype=torch.float32),
        torch.tensor(np.array(obs_T).reshape(-1, 1), dtype=torch.float32),
        torch.tensor(np.array(obs_uy).reshape(-1, 1), dtype=torch.float32),
        torch.tensor(np.array(obs_uz).reshape(-1, 1), dtype=torch.float32)
    )
    
    return collocation_data, ic_data, bc_data, obs_data


def train_pinn_model(
    epochs=600,
    lr=1e-3,
    save_dir="models",
    model_filename="pinn_best.pt",
    lambda_pde=None,
    lambda_ic=None,
    lambda_bc=None,
    lambda_data=None,
    lambda_mech=None,
    w_pde=1.0,
    w_ic=10.0,
    w_bc=5.0,
    w_data=5.0,
    w_mech=2.0,
    progress_callback=None
):
    """
    Trains PINN model with custom loss weights and saves checkpoint file.
    """
    pde_w = lambda_pde if lambda_pde is not None else w_pde
    ic_w = lambda_ic if lambda_ic is not None else w_ic
    bc_w = lambda_bc if lambda_bc is not None else w_bc
    data_w = lambda_data if lambda_data is not None else w_data
    mech_w = lambda_mech if lambda_mech is not None else w_mech

    print("=" * 72)
    print("           PHYSICS-INFORMED NEURAL NETWORK (PINN) TRAINING")
    print("=" * 72)
    print(f"[INFO] Loss Weights: lambda_pde={pde_w}, lambda_ic={ic_w}, lambda_bc={bc_w}, lambda_data={data_w}, lambda_mech={mech_w}")
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[INFO] Training Device: {device}")
    
    model = WeldingPINN().to(device)
    loss_fn = PINNLoss(w_pde=pde_w, w_ic=ic_w, w_bc=bc_w, w_data=data_w, w_mech=mech_w)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    
    collocation_data, ic_data, bc_data, obs_data = generate_training_datasets()
    
    # Move to device
    collocation_data = [t.to(device) for t in collocation_data]
    ic_data = [t.to(device) for t in ic_data]
    bc_data = [t.to(device) for t in bc_data]
    obs_data = [t.to(device) for t in obs_data]
    
    best_loss = float("inf")
    history = []
    
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, model_filename)
    
    for epoch in range(1, epochs + 1):
        optimizer.zero_grad()
        loss, loss_dict = loss_fn(model, collocation_data, ic_data, bc_data, obs_data)
        loss.backward()
        optimizer.step()
        
        loss_dict["epoch"] = epoch
        history.append(loss_dict)
        
        if progress_callback is not None:
            try:
                progress_callback(epoch, epochs, loss_dict)
            except Exception as cb_err:
                print(f"[WARNING] Progress callback error: {cb_err}")

        if loss.item() < best_loss:
            best_loss = loss.item()
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "best_loss": best_loss,
                "loss_dict": loss_dict
            }, save_path)
            
        if epoch % 100 == 0 or epoch == 1 or epoch == epochs:
            print(f"  Epoch {epoch:4d}/{epochs:4d} | Total Loss: {loss.item():.6f} | "
                  f"PDE: {loss_dict['pde_loss']:.6f} | IC: {loss_dict['ic_loss']:.6f} | "
                  f"Data: {loss_dict['data_loss']:.6f}")
            
    # Save training history JSON
    history_path = os.path.join(save_dir, "training_history.json")
    with open(history_path, "w") as f:
        json.dump(history, f, indent=2)
        
    print(f"\n[SUCCESS] Training Completed! Best Loss: {best_loss:.6f}")
    print(f"[SUCCESS] Model Checkpoint Saved To: {os.path.abspath(save_path)}")
    print(f"[SUCCESS] Training History Saved To: {os.path.abspath(history_path)}")
    print("=" * 72)
    
    return model, save_path


def generate_and_export_dataset(
    num_collocation=2000,
    num_ic=200,
    num_bc=200,
    num_obs=400,
    scenario="THERMAL_WARPING",
    heat_input=2500.0,
    speed=0.005,
    export_dir="data",
    export_format="json"
):
    """
    Generates dataset points and exports CSV and/or JSON files.
    """
    os.makedirs(export_dir, exist_ok=True)
    collocation_data, ic_data, bc_data, obs_data = generate_training_datasets(
        num_collocation=num_collocation,
        num_ic=num_ic,
        num_bc=num_bc,
        num_obs=num_obs
    )
    
    x_coll, t_coll, Q_coll, v_coll = collocation_data
    x_ic, t_ic, Q_ic, v_ic = ic_data
    x_bc, t_bc, Q_bc, v_bc = bc_data
    obs_x, obs_t, obs_Q, obs_v, obs_T, obs_uy, obs_uz = obs_data

    records = []
    
    # 1. Collocation records
    for i in range(len(x_coll)):
        records.append({
            "point_type": "collocation",
            "x_m": float(x_coll[i].item()),
            "t_s": float(t_coll[i].item()),
            "heat_input_w": float(Q_coll[i].item()),
            "speed_mps": float(v_coll[i].item()),
            "temperature_c": None,
            "lateral_def_m": None,
            "vertical_def_m": None
        })

    # 2. IC records
    for i in range(len(x_ic)):
        records.append({
            "point_type": "ic",
            "x_m": float(x_ic[i].item()),
            "t_s": float(t_ic[i].item()),
            "heat_input_w": float(Q_ic[i].item()),
            "speed_mps": float(v_ic[i].item()),
            "temperature_c": 20.0,
            "lateral_def_m": 0.0,
            "vertical_def_m": 0.0
        })

    # 3. BC records
    for i in range(len(x_bc)):
        records.append({
            "point_type": "bc",
            "x_m": float(x_bc[i].item()),
            "t_s": float(t_bc[i].item()),
            "heat_input_w": float(Q_bc[i].item()),
            "speed_mps": float(v_bc[i].item()),
            "temperature_c": None,
            "lateral_def_m": None,
            "vertical_def_m": None
        })

    # 4. Observation records
    for i in range(len(obs_x)):
        records.append({
            "point_type": "observation",
            "x_m": float(obs_x[i].item()),
            "t_s": float(obs_t[i].item()),
            "heat_input_w": float(obs_Q[i].item()),
            "speed_mps": float(obs_v[i].item()),
            "temperature_c": float(obs_T[i].item()),
            "lateral_def_m": float(obs_uy[i].item()),
            "vertical_def_m": float(obs_uz[i].item())
        })

    exported_files = {}

    # JSON export
    if export_format in ["json", "both", "all"]:
        json_path = os.path.join(export_dir, "pinn_dataset.json")
        with open(json_path, "w") as f:
            json.dump({
                "metadata": {
                    "num_collocation": num_collocation,
                    "num_ic": num_ic,
                    "num_bc": num_bc,
                    "num_obs": num_obs,
                    "total_records": len(records),
                    "scenario": scenario,
                    "heat_input": heat_input,
                    "speed": speed
                },
                "records": records
            }, f, indent=2)
        exported_files["json"] = os.path.abspath(json_path)

    # CSV export
    if export_format in ["csv", "both", "all"]:
        csv_path = os.path.join(export_dir, "pinn_dataset.csv")
        import csv
        with open(csv_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["point_type", "x_m", "t_s", "heat_input_w", "speed_mps", "temperature_c", "lateral_def_m", "vertical_def_m"])
            for r in records:
                writer.writerow([
                    r["point_type"],
                    r["x_m"],
                    r["t_s"],
                    r["heat_input_w"],
                    r["speed_mps"],
                    "" if r["temperature_c"] is None else r["temperature_c"],
                    "" if r["lateral_def_m"] is None else r["lateral_def_m"],
                    "" if r["vertical_def_m"] is None else r["vertical_def_m"]
                ])
        exported_files["csv"] = os.path.abspath(csv_path)

    return {
        "total_records": len(records),
        "exported_files": exported_files,
        "preview": records[:10]
    }


if __name__ == '__main__':
    train_pinn_model()

