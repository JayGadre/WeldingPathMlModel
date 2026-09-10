"""
2D Orthographic Seam & Trajectory HUD Visualizer
=================================================
Renders 2D top-down workpiece diagram & 4-trajectory tracking visualization
inspired by industrial SCADA monitors and digital twin reference architecture.

Standard Color Map:
  - YELLOW (BGR: [0, 220, 255]): Planned Trajectory (P_plan)
  - RED    (BGR: [30, 30, 220]): Actual Deformed Seam (P_actual)
  - BLUE   (BGR: [235, 140, 30]): PINN Predicted Seam (P_predicted)
  - GREEN  (BGR: [40, 190, 40]): Adaptive Corrected Trajectory (P_corrected)
"""

import os
import math
import cv2
import numpy as np

class OrthographicHUDVisualizer:
    def __init__(self, img_size=800, margin=140, box_size=520):
        """
        :param img_size: Resolution of 2D canvas (pixels square)
        :param margin: Canvas margin around metal workpiece box
        :param box_size: Size of metal workpiece box in pixels
        """
        self.img_size = img_size
        self.margin = margin
        self.box_size = box_size
        self.window_name = "Digital Twin - 2D Seam Trajectory SCADA HUD"

    def _world_to_canvas(self, x_m, y_m, seam_length_m, y_max_span_m=0.015):
        """
        Maps physical world coordinates (x_m, y_m) to 2D orthographic canvas pixels (px, py).
        - Y seam traversal (x_m from 0 to L) maps vertically from top to bottom of workpiece box.
        - X lateral offset (y_m) maps horizontally centered across box.
        """
        # Vertical mapping (py)
        norm_y = x_m / max(1e-5, seam_length_m)
        py = int(self.margin + norm_y * self.box_size)
        
        # Horizontal mapping (px) centered at box midpoint
        box_center_x = self.margin + self.box_size / 2.0
        # Exaggerate lateral offset scale (y_m in meters) for clear visual feedback on seam deviation
        px = int(box_center_x + (y_m / max(1e-5, y_max_span_m)) * (self.box_size / 2.5))
        return px, py

    def render_hud(self, telemetry, metrics, config, current_step=None):
        """
        Renders top-down 2D HUD image canvas.
        """
        canvas = np.ones((self.img_size, self.img_size, 3), dtype=np.uint8) * 255
        
        # 0. Draw Header Banner
        cv2.rectangle(canvas, (0, 0), (self.img_size, 60), (28, 25, 23), thickness=-1)
        cv2.putText(
            canvas,
            "AI-BASED ADAPTIVE ROBOTIC WELDING DIGITAL TWIN",
            (25, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )
        cv2.putText(
            canvas,
            "2D SEAM TRACKING & ADAPTIVE COMPENSATION HUD",
            (self.img_size - 380, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (56, 189, 248),
            1,
            cv2.LINE_AA
        )
        
        # 1. Draw Workpiece Plate Box (Heavy dark border)
        box_left = self.margin
        box_top = self.margin
        box_right = self.margin + self.box_size
        box_bottom = self.margin + self.box_size
        
        # Light steel plate fill background
        cv2.rectangle(canvas, (box_left, box_top), (box_right, box_bottom), (242, 244, 245), thickness=-1)
        # Heavy border line
        cv2.rectangle(canvas, (box_left, box_top), (box_right, box_bottom), (30, 30, 30), thickness=4)
        
        # Plate grid lines
        grid_steps = 5
        for i in range(1, grid_steps):
            gy = int(box_top + i * (self.box_size / grid_steps))
            gx = int(box_left + i * (self.box_size / grid_steps))
            cv2.line(canvas, (box_left, gy), (box_right, gy), (215, 220, 222), 1, cv2.LINE_AA)
            cv2.line(canvas, (gx, box_top), (gx, box_bottom), (215, 220, 222), 1, cv2.LINE_AA)

        seam_length = config.get("seam_length_m", 0.5)
        
        # Determine subset of points up to current_step if animating
        pts = telemetry if current_step is None else telemetry[:current_step + 1]
        
        if len(pts) > 1:
            # Extract 2D canvas trajectories
            planned_2d = [self._world_to_canvas(p["x_m"], p["planned"][1], seam_length) for p in pts]
            actual_2d = [self._world_to_canvas(p["x_m"], p["actual"][1], seam_length) for p in pts]
            pinn_2d = [self._world_to_canvas(p["x_m"], p["pinn_predicted"][1], seam_length) for p in pts]
            corr_2d = [self._world_to_canvas(p["x_m"], p["adaptive_corrected"][1], seam_length) for p in pts]
            
            # 2. Draw Yellow Planned Nominal Trajectory (straight reference)
            for i in range(len(planned_2d) - 1):
                cv2.line(canvas, planned_2d[i], planned_2d[i+1], (0, 210, 255), thickness=3, lineType=cv2.LINE_AA)
                
            # 3. Draw Blue PINN Predicted Seam Trajectory
            for i in range(len(pinn_2d) - 1):
                cv2.line(canvas, pinn_2d[i], pinn_2d[i+1], (235, 140, 30), thickness=2, lineType=cv2.LINE_AA)
                
            # 4. Draw Red Actual Deformed Workpiece Seam Trajectory
            for i in range(len(actual_2d) - 1):
                cv2.line(canvas, actual_2d[i], actual_2d[i+1], (30, 30, 220), thickness=3, lineType=cv2.LINE_AA)
                
            # 5. Draw Green Adaptive Corrected Trajectory
            for i in range(len(corr_2d) - 1):
                cv2.line(canvas, corr_2d[i], corr_2d[i+1], (40, 190, 40), thickness=3, lineType=cv2.LINE_AA)
                
            # TCP Torch Head Indicator (current position dot)
            tcp_curr = actual_2d[-1]
            cv2.circle(canvas, tcp_curr, 8, (16, 185, 129), -1, cv2.LINE_AA)
            cv2.circle(canvas, tcp_curr, 12, (255, 255, 255), 2, cv2.LINE_AA)

        # 6. Workpiece Label & Arrow (Bottom Right of box)
        arrow_start = (box_right + 75, box_bottom - 20)
        arrow_end = (box_right + 15, box_bottom - 20)
        cv2.arrowedLine(canvas, arrow_start, arrow_end, (20, 20, 20), 2, tipLength=0.25)
        cv2.putText(canvas, "Metal Workpiece", (box_right + 10, box_bottom + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 2, cv2.LINE_AA)
        
        # 7. Trajectory Legend Box (Top Right Margin)
        leg_x = self.img_size - 220
        leg_y = 80
        cv2.rectangle(canvas, (leg_x - 10, leg_y - 10), (self.img_size - 15, leg_y + 140), (255, 255, 255), -1)
        cv2.rectangle(canvas, (leg_x - 10, leg_y - 10), (self.img_size - 15, leg_y + 140), (200, 205, 210), 1)
        
        legend_items = [
            ("Planned (P_plan)", (0, 210, 255)),
            ("Actual (P_actual)", (30, 30, 220)),
            ("PINN (P_predicted)", (235, 140, 30)),
            ("Adaptive (P_corr)", (40, 190, 40))
        ]
        
        for idx, (label, bgr_color) in enumerate(legend_items):
            iy = leg_y + idx * 32
            cv2.rectangle(canvas, (leg_x, iy), (leg_x + 22, iy + 16), bgr_color, -1)
            cv2.rectangle(canvas, (leg_x, iy), (leg_x + 22, iy + 16), (40, 40, 40), 1)
            cv2.putText(canvas, label, (leg_x + 30, iy + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (20, 20, 20), 1, cv2.LINE_AA)

        # 8. Industrial Metrics Telemetry Box (Bottom Margin)
        unadapted = metrics.get("unadapted_fixed_path", {})
        adaptive = metrics.get("adaptive_corrected_path", {})
        pinn_err = metrics.get("pinn_prediction_error", {})
        pct_imp = metrics.get("percentage_improvement", 0.0)
        
        met_box_top = self.img_size - 110
        cv2.rectangle(canvas, (20, met_box_top), (self.img_size - 20, self.img_size - 15), (248, 250, 252), -1)
        cv2.rectangle(canvas, (20, met_box_top), (self.img_size - 20, self.img_size - 15), (203, 213, 225), 2)
        
        col1_x = 40
        col2_x = 290
        col3_x = 540
        
        # Column 1: Unadapted Fixed Path Error
        cv2.putText(canvas, "UNADAPTED FIXED PATH ERROR", (col1_x, met_box_top + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 30, 30), 2, cv2.LINE_AA)
        cv2.putText(canvas, f"Mean 3D : {unadapted.get('mean_3d_mm', 0.0):.3f} mm", (col1_x, met_box_top + 48), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)
        cv2.putText(canvas, f"Max 3D  : {unadapted.get('max_3d_mm', 0.0):.3f} mm", (col1_x, met_box_top + 68), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)
        cv2.putText(canvas, f"RMS Error: {unadapted.get('rms_3d_mm', 0.0):.3f} mm", (col1_x, met_box_top + 88), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)

        # Column 2: PINN Adaptive Path Error
        cv2.putText(canvas, "PINN ADAPTIVE CORRECTED ERROR", (col2_x, met_box_top + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (40, 180, 40), 2, cv2.LINE_AA)
        cv2.putText(canvas, f"Mean 3D : {adaptive.get('mean_3d_mm', 0.0):.3f} mm", (col2_x, met_box_top + 48), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)
        cv2.putText(canvas, f"Max 3D  : {adaptive.get('max_3d_mm', 0.0):.3f} mm", (col2_x, met_box_top + 68), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)
        cv2.putText(canvas, f"RMS Error: {adaptive.get('rms_3d_mm', 0.0):.3f} mm", (col2_x, met_box_top + 88), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)

        # Column 3: PINN Prediction Accuracy & % Improvement
        cv2.putText(canvas, "AI SYSTEM PERFORMANCE", (col3_x, met_box_top + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (3, 105, 161), 2, cv2.LINE_AA)
        cv2.putText(canvas, f"PINN Residual: {pinn_err.get('mean_3d_mm', 0.0):.3f} mm", (col3_x, met_box_top + 48), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)
        cv2.putText(canvas, f"Error Reduction: {pct_imp:.2f} %", (col3_x, met_box_top + 75), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (16, 185, 129), 2, cv2.LINE_AA)
        
        return canvas

    def save_hud_image(self, simulation_results, output_path="digital_twin_2d_hud.png"):
        """
        Renders full simulation HUD canvas and saves it to output PNG.
        """
        telemetry = simulation_results.get("telemetry", [])
        metrics = simulation_results.get("metrics", {})
        config = simulation_results.get("config", {})
        
        canvas = self.render_hud(telemetry, metrics, config)
        cv2.imwrite(output_path, canvas)
        print(f"[SUCCESS] 2D Orthographic SCADA HUD saved to: {os.path.abspath(output_path)}")
        return output_path
