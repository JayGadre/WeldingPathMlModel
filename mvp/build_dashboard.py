"""Package the Phase 1 solver responses and Phase 2 predictor in an offline HTML file."""

import argparse
import base64
from dataclasses import asdict
import json
from pathlib import Path

import numpy as np

from mvp.controller import MAX_OFFSET_MM, SMOOTHING_WEIGHTS
from phase_1.reduced_order import DEFAULT, simulate


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dashboard"
MODEL_CONFIG = SOURCE / "config.json"
REFERENCE_POWER_W = 3500.0
SPEEDS_MM_S = tuple(i / 2 for i in range(6, 17))


def export_predictor(reference):
    """Export a compatible SeamNet checkpoint, or bundle a custom browser predictor."""
    path = (ROOT / reference).resolve()
    if path.suffix == ".js":
        return {"format": "custom", "file": path.name}, path.read_text(encoding="utf-8")
    if path.suffix != ".pt":
        raise ValueError("model_ref must point to a SeamNet .pt or a browser predictor .js")

    import torch
    from phase_2.model import SeamNet

    state = torch.load(path, map_location="cpu", weights_only=True)
    weights = state["model_state"]
    model = SeamNet(width=weights["net.0.weight"].shape[0])
    model.load_state_dict(weights, strict=True)
    layers = [
        {"weight": layer.weight.detach().tolist(), "bias": layer.bias.detach().tolist()}
        for layer in model.net if isinstance(layer, torch.nn.Linear)
    ]
    names = {"baseline": "Supervised MLP", "baseline_extended": "Extended supervised MLP",
             "pinn": "Physics-informed MLP"}
    return {
        "format": "seamnet-v1", "file": path.name, "kind": state.get("kind"),
        "name": names.get(state.get("kind"), path.stem), "step": state.get("best_step"),
        "datasetSeed": state.get("dataset_seed"), "layers": layers,
    }, ""


def pack_data(reference):
    model, adapter = export_predictor(reference)
    responses = []
    for speed in SPEEDS_MM_S:
        field = simulate(REFERENCE_POWER_W, speed / 1000, 1.0)["temperature_c"]
        rise = np.asarray(field - DEFAULT.ambient_c, dtype="<f4")
        responses.append(base64.b64encode(rise.tobytes()).decode("ascii"))
    return {
        "physics": asdict(DEFAULT), "referencePowerW": REFERENCE_POWER_W,
        "speeds": SPEEDS_MM_S, "response": responses, "model": model,
        "control": {"limitMm": MAX_OFFSET_MM, "kernel": SMOOTHING_WEIGHTS},
    }, adapter


def build_dashboard(destination, model_ref=None):
    reference = model_ref or json.loads(MODEL_CONFIG.read_text(encoding="utf-8"))["model_ref"]
    data, adapter = pack_data(reference)
    # Escape '<' so metadata and serialized data cannot terminate the JSON element.
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    sources = ("predictor.js", "simulation.js", "geometry.js", "workcell.js",
               "graphics.js", "results.js", "calculations.js", "app.js")
    scripts = [adapter] + [(SOURCE / name).read_text(encoding="utf-8") for name in sources]
    html = (SOURCE / "layout.html").read_text(encoding="utf-8")
    html = html.replace("/*__STYLES__*/", (SOURCE / "style.css").read_text(encoding="utf-8"))
    html = html.replace("<!--__RUN_DATA__-->", '<script type="application/json" id="run-data">' + payload + "</script>")
    html = html.replace("<!--__MODULES__-->", "\n".join("<script>\n" + s + "\n</script>" for s in scripts if s))
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write a single presentation to this path")
    parser.add_argument("--model-ref", help="Override the model reference in dashboard/config.json")
    args = parser.parse_args()
    path = build_dashboard(args.output or SOURCE / "index.html", args.model_ref)
    if args.output is None:
        mirror = ROOT / "output" / "mvp" / "demo.html"
        mirror.parent.mkdir(parents=True, exist_ok=True)
        mirror.write_bytes(path.read_bytes())
    print(path.resolve())
