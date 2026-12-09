"""Generate scenario-split NPZ datasets for the new MVP model."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

import numpy as np

from phase_1.reduced_order import DEFAULT, simulate


def generate(output: Path, count: int = 120, seed: int = 2026) -> dict:
    if count < 10:
        raise ValueError("Generate at least 10 scenarios so every split is useful")
    output.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    order = rng.permutation(count)
    n_train = round(count * 0.70)
    n_val = round(count * 0.15)
    split_for = {int(i): ("train" if j < n_train else "val" if j < n_train + n_val else "test")
                 for j, i in enumerate(order)}
    records = []
    for i in range(count):
        scenario_seed = seed + i + 1
        local = np.random.default_rng(scenario_seed)
        power = float(local.uniform(2500.0, 4500.0))
        speed = float(local.uniform(0.003, 0.008))
        asymmetry = float([-1.0, -0.5, 0.0, 0.5, 1.0][i % 5])
        fields = simulate(power, speed, asymmetry)
        name = f"scenario_{i:03d}.npz"
        np.savez_compressed(output / name, **fields, power_w=power,
                            speed_m_s=speed, asymmetry=asymmetry,
                            scenario_seed=scenario_seed)
        records.append({"scenario_id": i, "file": name, "split": split_for[i],
                        "power_w": power, "speed_m_s": speed,
                        "asymmetry": asymmetry, "seed": scenario_seed})
    index = {"model": "reduced_order_seam_v1", "dataset_seed": seed,
             "settings": asdict(DEFAULT), "scenarios": records}
    (output / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    return index


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/mvp"))
    parser.add_argument("--count", type=int, default=120)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    result = generate(args.output, args.count, args.seed)
    print(f"Generated {len(result['scenarios'])} scenarios in {args.output}")
