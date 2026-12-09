"""Build the presentation or explicitly run the earlier synthetic-vision benchmark."""

import argparse
import base64
import json
from pathlib import Path
import time

import numpy as np
import torch

from mvp.controller import corrections
from phase_2.model import SeamNet
from phase_2.evaluate import evaluate as evaluate_models


def load_model(path: Path, dataset_seed: int) -> SeamNet:
    model = SeamNet()
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    if checkpoint.get("dataset_seed") != dataset_seed:
        raise ValueError(f"{path} was trained on a different dataset seed; retrain before evaluating")
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    return model


def predict(model: SeamNet, x: np.ndarray, t_s: float, scenario: dict) -> tuple[np.ndarray, float]:
    features = np.column_stack((x, np.full(len(x), t_s),
                                np.full(len(x), scenario["power_w"]),
                                np.full(len(x), scenario["speed_m_s"]),
                                np.full(len(x), scenario["asymmetry"]))).astype(np.float32)
    started = time.perf_counter()
    with torch.inference_mode():
        values = model(torch.from_numpy(features)).numpy()
    return values, (time.perf_counter() - started) * 1000.0


def choose_model(models: Path) -> tuple[str, Path]:
    options = []
    for kind in ("baseline", "baseline_extended", "pinn"):
        info = models / f"{kind}_training.json"
        checkpoint = models / f"{kind}.pt"
        if info.exists() and checkpoint.exists():
            metric = json.loads(info.read_text(encoding="utf-8"))["validation_displacement_mae_mm"]
            options.append((metric, kind, checkpoint))
    if not options:
        raise FileNotFoundError("Train at least the baseline with python -m phase_2.train")
    _, name, path = min(options)
    return name, path


def evaluate(dataset: Path, models: Path, output: Path) -> dict:
    import cv2
    from mvp.vision import detect_seam, render_seam

    comparison = evaluate_models(dataset, models, output)
    index = json.loads((dataset / "index.json").read_text(encoding="utf-8"))
    kind, checkpoint = choose_model(models)
    model = load_model(checkpoint, index["dataset_seed"])
    test_scenarios = [r for r in index["scenarios"] if r["split"] == "test"]
    rng = np.random.default_rng(3821)
    errors = {key: [] for key in ("fixed", "prediction", "vision", "prediction_vision")}
    temp_errors, displacement_errors, vision_errors, inference_ms = [], [], [], []
    example = None
    frame_ids = (0, 14, 28, 42, 56, 70, 80)
    for s_idx, scenario in enumerate(test_scenarios):
        with np.load(dataset / scenario["file"]) as data:
            x = data["x_m"]
            for frame in frame_ids:
                true_y = data["u_y_mm"][frame]
                true_z = data["u_z_mm"][frame]
                truth_temp = data["temperature_c"][frame]
                prediction, latency = predict(model, x, float(data["t_s"][frame]), scenario)
                inference_ms.append(latency)
                temp_errors.extend(np.abs(prediction[:, 0] - truth_temp).tolist())
                displacement_errors.extend(np.sqrt((prediction[:, 1] - true_y)**2 +
                                                    (prediction[:, 2] - true_z)**2).tolist())
                dropout = frame in (42, 56)
                picture = render_seam(x, true_y, rng, dropout=dropout)
                observed = detect_seam(picture, x)
                visible = np.isfinite(observed)
                vision_errors.extend(np.abs(observed[visible] - true_y[visible]).tolist())
                paths = corrections(prediction[:, 1], prediction[:, 2], observed)
                for name, (corr_y, corr_z) in paths.items():
                    errors[name].extend(np.sqrt((corr_y - true_y)**2 + (corr_z - true_z)**2).tolist())
                if s_idx == 0:
                    ok, image_bytes = cv2.imencode(".png", picture)
                    if not ok:
                        raise RuntimeError("Could not encode synthetic camera frame")
                    row = {"phase": round(float(frame) / 80 * 1.2, 3),
                           "t_s": round(float(data["t_s"][frame]), 2),
                           "x_mm": (x * 1000).round(2).tolist(),
                           "actual_y_mm": true_y.round(3).tolist(),
                           "actual_z_mm": true_z.round(3).tolist(),
                           "predicted_y_mm": prediction[:, 1].round(3).tolist(),
                           "predicted_z_mm": prediction[:, 2].round(3).tolist(),
                           "observed_y_mm": [None if not np.isfinite(v) else round(float(v), 3) for v in observed],
                           "corrected_y_mm": paths["prediction_vision"][0].round(3).tolist(),
                           "corrected_z_mm": paths["prediction_vision"][1].round(3).tolist(),
                           "image": "data:image/png;base64," + base64.b64encode(image_bytes).decode("ascii")}
                    if example is None:
                        example = {"scenario": scenario, "frames": [row]}
                    else:
                        example["frames"].append(row)
    metrics = {"selected_model": kind, "selection_basis": "lowest validation displacement MAE",
               "model_comparison": comparison,
               "test_scenarios": len(test_scenarios), "frames_per_scenario": len(frame_ids),
               "temperature_mae_c": float(np.mean(temp_errors)),
               "displacement_mae_mm": float(np.mean(displacement_errors)),
               "vision_mae_mm": float(np.mean(vision_errors)),
               "inference_ms_mean": float(np.mean(inference_ms)),
               "paths": {name: {"mean_mm": float(np.mean(value)), "worst_mm": float(np.max(value))}
                         for name, value in errors.items()}}
    metrics["improvement_over_fixed_percent"] = 100.0 * (
        1 - metrics["paths"]["prediction_vision"]["mean_mm"] / metrics["paths"]["fixed"]["mean_mm"])
    output.mkdir(parents=True, exist_ok=True)
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    template = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    html = template.replace("/*DATA_JSON*/", json.dumps({"metrics": metrics, "example": example}))
    (output / "vision_benchmark.html").write_text(html, encoding="utf-8")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=Path("data/mvp"))
    parser.add_argument("--models", type=Path, default=Path("models/mvp"))
    parser.add_argument("--output", type=Path, default=Path("output/mvp"))
    parser.add_argument("--vision-benchmark", action="store_true",
                        help="Evaluate the separate synthetic-camera experiment")
    args = parser.parse_args()
    if args.vision_benchmark:
        print(json.dumps(evaluate(args.dataset, args.models, args.output), indent=2))
    else:
        from mvp.build_dashboard import build_dashboard
        print(build_dashboard(args.output / "demo.html").resolve())
