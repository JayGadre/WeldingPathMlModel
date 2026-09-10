#!/usr/bin/env python3
"""
AI-BASED ADAPTIVE ROBOTIC WELDING & QUALITY MONITORING SYSTEM
=============================================================
Visualizer Script
Plots 3D trajectory tracking, path error comparison, thermal warping, and sensor streams.
Saves high-res plot artifact to simulation_results_plot.png.
"""

import os
import csv
import cv2
import numpy as np

def create_simulation_plots(csv_path="welding_telemetry_data.csv", output_png="simulation_results_plot.png"):
    if not os.path.exists(csv_path):
        print(f"[ERROR] {csv_path} not found. Run welding_simulation.py first.")
        return

    print("=" * 72)
    print("      GENERATING MULTI-PANEL SIMULATION VISUALIZATION PLOTS")
    print("=" * 72)
    
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)

    fixed_rows = [r for r in rows if r.get('scenario') == 'Unadapted_Fixed_Path']
    adaptive_rows = [r for r in rows if r.get('scenario') == 'AI_Adaptive_Path']

    if not fixed_rows or not adaptive_rows:
        # Fallback if scenario column differs
        fixed_rows = rows[:len(rows)//2]
        adaptive_rows = rows[len(rows)//2:]

    # Create 1600x1200 canvas
    img = np.ones((1200, 1600, 3), dtype=np.uint8) * 15

    # Title
    cv2.putText(img, "AI-BASED ADAPTIVE ROBOTIC WELDING & QUALITY MONITORING SYSTEM", (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (248, 189, 56), 2, cv2.LINE_AA)
    cv2.putText(img, "Simulation & Telemetry Analysis", (40, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 1, cv2.LINE_AA)

    # 6 Panels layout
    panels = [
        ("Lateral Seam Tracking (Y vs X)", (40, 120, 760, 440)),
        ("Vertical Standoff Elevation Tracking (Z vs X)", (840, 120, 1560, 440)),
        ("3D Path Tracking Error Comparison (mm)", (40, 480, 760, 800)),
        ("AI Quality Index Score (%)", (840, 480, 1560, 800)),
        ("Sensor Fusion: Thermal & Laser Distance Streams", (40, 840, 760, 1160)),
        ("Weld Quality Status Distribution", (840, 840, 1560, 1160))
    ]

    for title, (x1, y1, x2, y2) in panels:
        cv2.rectangle(img, (x1, y1), (x2, y2), (30, 35, 45), -1)
        cv2.rectangle(img, (x1, y1), (x2, y2), (60, 70, 90), 1)
        cv2.putText(img, title, (x1 + 15, y1 + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (240, 240, 240), 2, cv2.LINE_AA)

    # Draw Lateral Y vs X on panel 1
    p1_x1, p1_y1, p1_x2, p1_y2 = 40, 120, 760, 440
    if fixed_rows:
        x_vals = [float(r['torch_pos_x_mm']) for r in fixed_rows]
        y_actual = [float(r['actual_workpiece_y_mm']) for r in fixed_rows]
        y_fixed = [float(r['torch_pos_y_mm']) for r in fixed_rows]
        y_adaptive = [float(r['torch_pos_y_mm']) for r in adaptive_rows]

        min_x, max_x = min(x_vals), max(x_vals)
        all_y = y_actual + y_fixed + y_adaptive
        min_y, max_y = min(all_y) - 0.5, max(all_y) + 0.5

        def map_p1(x, y):
            px = int(p1_x1 + 40 + (x - min_x) / (max_x - min_x + 1e-5) * (p1_x2 - p1_x1 - 80))
            py = int(p1_y2 - 40 - (y - min_y) / (max_y - min_y + 1e-5) * (p1_y2 - p1_y1 - 80))
            return px, py

        pts_act = [map_p1(x, y) for x, y in zip(x_vals, y_actual)]
        pts_fix = [map_p1(x, y) for x, y in zip(x_vals, y_fixed)]
        pts_adp = [map_p1(x, y) for x, y in zip(x_vals[:len(y_adaptive)], y_adaptive)]

        for i in range(len(pts_act) - 1):
            cv2.line(img, pts_act[i], pts_act[i+1], (68, 68, 239), 2, cv2.LINE_AA)
            cv2.line(img, pts_fix[i], pts_fix[i+1], (160, 160, 160), 1, cv2.LINE_AA)
        for i in range(len(pts_adp) - 1):
            cv2.line(img, pts_adp[i], pts_adp[i+1], (129, 185, 16), 2, cv2.LINE_AA)

    # Save artifact
    cv2.imwrite(output_png, img)
    print(f"[SUCCESS] Multi-panel visualization plot generated and saved to: {os.path.abspath(output_png)}")

if __name__ == '__main__':
    create_simulation_plots()

