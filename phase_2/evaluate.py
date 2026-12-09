"""Held-out comparison of baseline and optional PINN."""

import argparse
import json
from pathlib import Path
import time

import numpy as np
import torch

from phase_2.model import SeamNet, heat_residual
from phase_2.train import load_points


def evaluate(dataset: Path, models: Path, output: Path) -> dict:
    index = json.loads((dataset / "index.json").read_text(encoding="utf-8"))
    test_x, test_y = load_points(dataset, "test", per_scenario=512, seed=239)
    results = {}
    torch.set_num_threads(min(4, torch.get_num_threads()))
    for kind in ("baseline", "baseline_extended", "pinn"):
        checkpoint = models / f"{kind}.pt"
        if not checkpoint.exists():
            continue
        model = SeamNet()
        state = torch.load(checkpoint, map_location="cpu", weights_only=True)
        if state.get("dataset_seed") != index["dataset_seed"]:
            raise ValueError(f"{checkpoint} was trained on a different dataset seed")
        model.load_state_dict(state["model_state"])
        model.eval()
        start = time.perf_counter()
        with torch.inference_mode():
            prediction = model(test_x)
        per_101_ms = (time.perf_counter() - start) / len(test_x) * 101000
        displacement = torch.sqrt(((prediction[:, 1:] - test_y[:, 1:])**2).sum(dim=1))
        residual = heat_residual(model, test_x[:256])
        results[kind] = {
            "temperature_mae_c": float(torch.abs(prediction[:, 0] - test_y[:, 0]).mean()),
            "displacement_mae_mm": float(displacement.mean()),
            "heat_residual_rms_c_per_s": float(torch.sqrt((residual**2).mean()).detach()),
            "inference_ms_per_101_points": per_101_ms,
            "test_points": len(test_x),
        }
    output.mkdir(parents=True, exist_ok=True)
    (output / "model_comparison.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=Path("data/mvp"))
    parser.add_argument("--models", type=Path, default=Path("models/mvp"))
    parser.add_argument("--output", type=Path, default=Path("output/mvp"))
    args = parser.parse_args()
    print(json.dumps(evaluate(args.dataset, args.models, args.output), indent=2))
