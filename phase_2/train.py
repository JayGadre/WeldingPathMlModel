"""Reproducible CPU training for supervised and physics-informed SeamNet."""

import argparse
import json
from pathlib import Path
import time

import numpy as np
import torch

from phase_2.model import SeamNet, heat_residual, initial_boundary_loss, normalized_target_loss


def load_points(dataset: Path, split: str, per_scenario: int = 256, seed: int = 9):
    index = json.loads((dataset / "index.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(seed)
    xs, ys = [], []
    for scenario in index["scenarios"]:
        if scenario["split"] != split:
            continue
        with np.load(dataset / scenario["file"]) as data:
            nt, nx = data["temperature_c"].shape
            ids = rng.choice(nt * nx, size=min(per_scenario, nt * nx), replace=False)
            ti, xi = np.divmod(ids, nx)
            xs.append(np.column_stack((data["x_m"][xi], data["t_s"][ti],
                                       np.full(len(ids), scenario["power_w"]),
                                       np.full(len(ids), scenario["speed_m_s"]),
                                       np.full(len(ids), scenario["asymmetry"]))))
            ys.append(np.column_stack((data["temperature_c"][ti, xi],
                                       data["u_y_mm"][ti, xi], data["u_z_mm"][ti, xi])))
    if not xs:
        raise ValueError(f"No scenarios in split {split}")
    return torch.tensor(np.concatenate(xs), dtype=torch.float32), torch.tensor(np.concatenate(ys), dtype=torch.float32)


def train(dataset: Path, output: Path, kind: str, steps: int = 500,
          budget_minutes: float = 20.0, seed: int = 41) -> dict:
    if kind not in {"baseline", "baseline_extended", "pinn"}:
        raise ValueError("kind must be baseline, baseline_extended, or pinn")
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    train_x, train_y = load_points(dataset, "train")
    val_x, val_y = load_points(dataset, "val", per_scenario=512)
    model = SeamNet()
    initialized_from_baseline = False
    if kind in {"baseline_extended", "pinn"}:
        if not (output / "baseline.pt").exists():
            raise FileNotFoundError("Train the baseline before either continuation")
        model.load_state_dict(torch.load(output / "baseline.pt", map_location="cpu", weights_only=True)["model_state"])
        initialized_from_baseline = True
    optimizer = torch.optim.Adam(model.parameters(), lr=0.002)
    rng = np.random.default_rng(seed)
    collocation_rng = np.random.default_rng(seed + 1000)
    output.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    best = float("inf")
    best_step = 0
    history = []
    patience = 100
    for step in range(1, steps + 1):
        ids = rng.integers(0, len(train_x), size=384)
        bx, by = train_x[ids], train_y[ids]
        prediction = model(bx)
        data_loss = normalized_target_loss(prediction, by)
        loss = data_loss
        pde_value = 0.0
        if kind == "pinn":
            cids = collocation_rng.integers(0, len(train_x), size=96)
            collocation = train_x[cids].clone()
            collocation[:, 0] = torch.tensor(collocation_rng.random(len(collocation)) * 0.30, dtype=torch.float32)
            traverse = 0.30 / collocation[:, 3]
            collocation[:, 1] = torch.tensor(collocation_rng.random(len(collocation)), dtype=torch.float32) * 1.2 * traverse
            residual = heat_residual(model, collocation)
            pde = ((residual / 30.0) ** 2).mean()
            loss = loss + 0.15 * pde + 0.10 * initial_boundary_loss(model, collocation)
            pde_value = float(pde.detach())
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if step == 1 or step % 10 == 0 or step == steps:
            with torch.no_grad():
                vp = model(val_x)
                val_loss = normalized_target_loss(vp, val_y).item()
                val_path_mae = torch.abs(vp[:, 1:] - val_y[:, 1:]).mean().item()
            history.append({"step": step, "data_loss": float(data_loss.detach()),
                            "pde_loss": pde_value, "val_loss": val_loss,
                            "val_path_mae_mm": val_path_mae})
            if val_path_mae < best:
                best, best_step = val_path_mae, step
                torch.save({"model_state": model.state_dict(), "kind": kind,
                            "dataset_seed": json.loads((dataset / "index.json").read_text())["dataset_seed"],
                            "best_step": step}, output / f"{kind}.pt")
        if step - best_step >= patience or time.monotonic() - start > budget_minutes * 60:
            break
    result = {"kind": kind, "initialized_from_baseline": initialized_from_baseline,
              "best_step": best_step, "steps_run": step,
              "validation_displacement_mae_mm": best,
              "elapsed_s": round(time.monotonic() - start, 2), "history": history}
    (output / f"{kind}_training.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=Path("data/mvp"))
    parser.add_argument("--output", type=Path, default=Path("models/mvp"))
    parser.add_argument("--kind", choices=["baseline", "baseline_extended", "pinn", "all"], default="all")
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--budget-minutes", type=float, default=20.0)
    args = parser.parse_args()
    for kind in (["baseline", "baseline_extended", "pinn"] if args.kind == "all" else [args.kind]):
        result = train(args.dataset, args.output, kind, args.steps, args.budget_minutes)
        print(f"{kind}: best val displacement MAE {result['validation_displacement_mae_mm']:.4f} mm at step {result['best_step']}")
