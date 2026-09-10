#!/usr/bin/env python3
"""
Root CLI Entrypoint: Run Digital Twin Simulation
===============================================
Executes full thermo-mechanical physics, PINN inference, adaptive control, and telemetry export.
"""

import json
import os
from backend.app.simulation.runner import DigitalTwinRunner

def main():
    runner = DigitalTwinRunner()
    
    print("=" * 72)
    print("     PHYSICS-INFORMED AI DIGITAL TWIN FOR ADAPTIVE ROBOTIC WELDING")
    print("=" * 72)
    
    result = runner.run_digital_twin_simulation(
        scenario="THERMAL_WARPING",
        heat_input=2500.0,
        speed=0.005,
        num_points=100,
        use_pybullet_vis=False
    )
    
    metrics = result["metrics"]
    print("\n[SUMMARY RESULTS]")
    print(f"  - Unadapted Fixed Path Error:  {metrics['unadapted_fixed_path']['mean_3d_mm']:.4f} mm (Max: {metrics['unadapted_fixed_path']['max_3d_mm']:.4f} mm)")
    print(f"  - PINN Adaptive Path Error:    {metrics['adaptive_corrected_path']['mean_3d_mm']:.4f} mm (Max: {metrics['adaptive_corrected_path']['max_3d_mm']:.4f} mm)")
    print(f"  - Error Reduction Improvement: {metrics['percentage_improvement']:.2f}%")
    
    # Save output telemetry JSON
    output_path = "digital_twin_results.json"
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)
        
    print(f"\n[SUCCESS] Simulation Results saved to: {os.path.abspath(output_path)}")
    
    # Generate 2D Orthographic SCADA HUD Image
    try:
        from backend.app.simulation.visualizer_2d import OrthographicHUDVisualizer
        vis = OrthographicHUDVisualizer()
        vis.save_hud_image(result, output_path="digital_twin_2d_hud.png")
    except Exception as e:
        print(f"[WARNING] Visualizer generation note: {e}")
        
    print("=" * 72)

if __name__ == '__main__':
    main()
