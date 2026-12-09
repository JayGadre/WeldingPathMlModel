"""Write dependency-free SVG diagnostics from generated scenarios."""

import argparse
from pathlib import Path

import numpy as np

from phase_1.reduced_order import simulate


def _path(values: np.ndarray, low: float, high: float, x0=60, y0=30, width=700, height=170) -> str:
    span = max(high - low, 1e-6)
    return " ".join(f"{'M' if i == 0 else 'L'}{x0 + width*i/(len(values)-1):.1f},{y0 + height*(high-float(y))/span:.1f}"
                    for i, y in enumerate(values))


def write_plots(output: Path) -> None:
    # Hold the thermal inputs constant so only asymmetry changes between lines.
    chosen = [simulate(3500.0, 0.005, a) for a in (-1.0, 0.0, 1.0)]
    colors = ("#dc5252", "#777777", "#3178bd")
    panels = []
    for title, field, frame in (("Peak temperature through time (C)", "temperature_c", None),
                                ("Lateral seam at mid weld (mm)", "u_y_mm", 40),
                                ("Vertical seam at mid weld (mm)", "u_z_mm", 40)):
        series = []
        for data in chosen:
            values = data[field].max(axis=1) if frame is None else data[field][frame]
            series.append(values)
        low = float(min(np.min(s) for s in series))
        high = float(max(np.max(s) for s in series))
        parts = [f'<text x="60" y="24" font-size="16" fill="#17324f">{title}</text>',
                 f'<text x="60" y="220" font-size="11" fill="#52657a">range {low:.2f} to {high:.2f}</text>']
        for color, values in zip(colors, series):
            parts.append(f'<path d="{_path(values, low, high)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        panels.append('<svg viewBox="0 0 800 240" xmlns="http://www.w3.org/2000/svg">' + "".join(parts) + '</svg>')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text('<!doctype html><meta charset="utf-8"><title>Phase 1 diagnostics</title>'
                      '<style>body{font:16px system-ui;background:#f3f6fa;color:#17324f;max-width:900px;margin:40px auto}'
                      'svg{display:block;background:white;border:1px solid #d5dfe9;margin:16px 0}</style>'
                      '<h1>Phase 1 diagnostics</h1><p>Fixed power 3500 W and speed 0.005 m/s. Red: negative asymmetry; grey: zero; blue: positive. Temperature curves overlap because asymmetry changes only the displacement proxy.</p>'
                      + "".join(panels), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("output/mvp/phase1_diagnostics.html"))
    args = parser.parse_args()
    write_plots(args.output)
    print(args.output)
