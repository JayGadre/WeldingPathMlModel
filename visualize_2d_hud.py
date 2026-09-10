#!/usr/bin/env python3
"""
CLI Entrypoint: Render 2D Orthographic Seam Trajectory SCADA HUD
==================================================================
Loads digital_twin_results.json and exports a high-resolution 2D SCADA HUD image.
"""

import json
import os
from backend.app.simulation.visualizer_2d import OrthographicHUDVisualizer

def main():
    json_path = "digital_twin_results.json"
    output_png = "digital_twin_2d_hud.png"
    
    if not os.path.exists(json_path):
        print(f"[INFO] {json_path} not found. Running simulation first to generate telemetry...")
        from backend.app.simulation.runner import DigitalTwinRunner
        runner = DigitalTwinRunner()
        results = runner.run_digital_twin_simulation(scenario="THERMAL_WARPING")
        with open(json_path, "w") as f:
            json.dump(results, f, indent=2)
    else:
        with open(json_path, "r") as f:
            results = json.load(f)
            
    print("=" * 72)
    print("      GENERATING 2D ORTHOGRAPHIC SEAM TRACKING SCADA HUD")
    print("=" * 72)
    
    visualizer = OrthographicHUDVisualizer(img_size=800)
    saved_path = visualizer.save_hud_image(results, output_path=output_png)
    
    print(f"\n[SUMMARY RESULTS]")
    metrics = results.get("metrics", {})
    unadapted = metrics.get("unadapted_fixed_path", {})
    adaptive = metrics.get("adaptive_corrected_path", {})
    print(f"  - Unadapted Path RMS Error : {unadapted.get('rms_3d_mm', 0.0):.4f} mm")
    print(f"  - Adaptive Path RMS Error  : {adaptive.get('rms_3d_mm', 0.0):.4f} mm")
    print(f"  - Error Reduction          : {metrics.get('percentage_improvement', 0.0):.2f}%")
    print("=" * 72)

if __name__ == '__main__':
    main()
