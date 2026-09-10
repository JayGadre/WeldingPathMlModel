#!/usr/bin/env python3
"""
AI-BASED ADAPTIVE ROBOTIC WELDING & QUALITY MONITORING SYSTEM
=============================================================
Core Python Physics, Robotics, CV, Thermal Warping, and Sensor Fusion Simulator.
Based on VENTEK Automation & Robotics Problem Statements.

Key Components:
1. Weld Seam & 6-DOF Robotic Torch Kinematics
2. Transient Thermo-Mechanical Workpiece Warping Model
3. Computer Vision Seam Tracking Sensor (with glare/noise simulation)
4. Multi-Modal Sensor Fusion (Laser distance, IR temp, MEMS vibration, Arc V/I)
5. Closed-Loop Adaptive Path Planner (CV + Laser Sensor Feedback)
6. Machine Learning Weld Quality Evaluator & Anomaly Detector
7. Multi-run CSV Telemetry Exporter
"""

import os
import math
import random
import csv
import numpy as np
import pandas as pd

class WeldingCellSimulator:
    def __init__(self, mode='adaptive', seed=42):
        """
        Initialize the Robotic Welding Cell Simulator.
        
        Parameters:
        - mode: 'fixed' (unadapted baseline) or 'adaptive' (AI CV feedback path correction)
        - seed: Random seed for reproducible sensor noise & warping profiles
        """
        self.mode = mode
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)
        
        # Process Parameters
        self.seam_length = 500.0        # mm (Workpiece length along X-axis)
        self.weld_speed = 5.0           # mm/s (Robot torch traversal speed)
        self.dt = 0.05                  # seconds per step (20 Hz sampling rate)
        self.total_time = self.seam_length / self.weld_speed  # 100 seconds
        self.total_steps = int(self.total_time / self.dt)     # 2000 steps
        
        # Nominal Torch & Process Target Setup
        self.nominal_standoff = 15.0    # mm (Ideal torch standoff distance)
        self.nominal_arc_voltage = 20.0 # Volts
        self.nominal_arc_current = 180.0# Amperes
        self.nominal_weld_temp = 1450.0 # Celsius
        
        # Workpiece Thermal Warping Parameters
        self.warp_max_y = 4.2           # mm (Max lateral warping offset)
        self.warp_max_z = 2.5           # mm (Max vertical thermal buckling)
        self.warp_time_constant = 30.0  # seconds (Thermal lag)
        
        # Adaptive Feedback Controller Gains (PID)
        self.kp_y = 0.70
        self.ki_y = 0.15
        self.kd_y = 0.08
        
        self.kp_z = 0.75
        self.ki_z = 0.15
        self.kd_z = 0.08
        
        # Controller State Accumulators
        self.int_err_y = 0.0
        self.prev_err_y = 0.0
        self.int_err_z = 0.0
        self.prev_err_z = 0.0

    def get_workpiece_warping(self, x, t):
        """
        Calculates thermal expansion deformation of the workpiece seam at coordinate X and time t.
        """
        thermal_accumulation = 1.0 - math.exp(-t / self.warp_time_constant)
        
        # Lateral S-curve thermal displacement
        warp_y = self.warp_max_y * math.sin(math.pi * (x / self.seam_length)) * thermal_accumulation
        warp_y += 0.3 * math.sin(3.0 * math.pi * (x / self.seam_length)) * thermal_accumulation
        
        # Vertical angular distortion (buckling upward)
        warp_z = self.warp_max_z * ((x / self.seam_length) ** 1.6) * thermal_accumulation
        
        actual_y = 0.0 + warp_y
        actual_z = 0.0 + warp_z
        return actual_y, actual_z, warp_y, warp_z

    def simulate_cv_camera(self, actual_y, actual_z):
        """
        Simulates CV camera seam tracking with measurement noise & glare reflections.
        """
        cv_noise_y = np.random.normal(0, 0.12)
        cv_noise_z = np.random.normal(0, 0.08)
        
        glare_spike = 0.0
        if random.random() < 0.04:  # 4% chance of glare reflection
            glare_spike = np.random.uniform(-0.6, 0.6)
            
        detected_y = actual_y + cv_noise_y + glare_spike
        detected_z = actual_z + cv_noise_z + (glare_spike * 0.4)
        return detected_y, detected_z, glare_spike

    def simulate_sensors(self, torch_z, torch_y, actual_y, actual_z, t, glare_spike):
        """
        Simulates multi-modal sensors: Laser Standoff, IR Temp, MEMS Vibration, Arc V/I.
        """
        actual_standoff = torch_z - actual_z
        laser_distance = actual_standoff + np.random.normal(0, 0.06)
        
        path_err_y = abs(torch_y - actual_y)
        path_err_z = abs(actual_standoff - self.nominal_standoff)
        
        # Temperature increases as heat accumulates, drops if standoff is excessive
        temp_delta = 0.6 * t - 18.0 * (actual_standoff - self.nominal_standoff)
        weld_temp = self.nominal_weld_temp + temp_delta + np.random.normal(0, 6.0)
        
        # Vibration increases with tracking error and mechanical motion
        base_vibe = 0.06 + 0.04 * (path_err_y ** 1.2) + 0.03 * (path_err_z ** 1.2)
        vibration_g = max(0.02, base_vibe + abs(glare_spike * 0.1) + np.random.normal(0, 0.015))
        
        # Arc Voltage fluctuates linearly with arc standoff length (V = V0 + k * standoff_err)
        arc_voltage = self.nominal_arc_voltage + 0.70 * (actual_standoff - self.nominal_standoff) + np.random.normal(0, 0.10)
        
        # Arc Current fluctuates inversely with arc length
        arc_current = self.nominal_arc_current - 1.40 * (actual_standoff - self.nominal_standoff) + np.random.normal(0, 0.8)
        
        return laser_distance, weld_temp, vibration_g, arc_voltage, arc_current, actual_standoff

    def compute_adaptive_step(self, current_torch_y, current_torch_z, detected_y, laser_distance):
        """
        AI Feedback Controller: Updates torch position step-by-step to compensate for lateral shift & standoff change.
        """
        # 1. Lateral Error: difference between CV detected joint Y and current torch Y
        err_y = detected_y - current_torch_y
        self.int_err_y = max(-3.0, min(3.0, self.int_err_y + err_y * self.dt))
        deriv_y = (err_y - self.prev_err_y) / self.dt
        self.prev_err_y = err_y
        
        step_y = (self.kp_y * err_y) + (self.ki_y * self.int_err_y) + (self.kd_y * deriv_y)
        step_y = max(-0.8, min(0.8, step_y))  # Physical actuator velocity limits
        
        # 2. Vertical Standoff Error: target 15.0mm minus laser reading
        # If laser reading is 13.0mm (workpiece rose up), err_z = +2.0mm -> Torch must step UP (+Z)
        err_z = self.nominal_standoff - laser_distance
        self.int_err_z = max(-3.0, min(3.0, self.int_err_z + err_z * self.dt))
        deriv_z = (err_z - self.prev_err_z) / self.dt
        self.prev_err_z = err_z
        
        step_z = (self.kp_z * err_z) + (self.ki_z * self.int_err_z) + (self.kd_z * deriv_z)
        step_z = max(-0.8, min(0.8, step_z))
        
        new_torch_y = current_torch_y + step_y
        new_torch_z = current_torch_z + step_z
        
        return new_torch_y, new_torch_z, step_y, step_z

    def evaluate_quality(self, path_error_3d, arc_voltage, weld_temp, vibration_g):
        """
        Evaluates real-time weld quality index and status classification.
        """
        # Deductions
        err_penalty = path_error_3d * 35.0
        volt_penalty = abs(arc_voltage - self.nominal_arc_voltage) * 10.0
        vibe_penalty = max(0.0, vibration_g - 0.10) * 90.0
        
        score = max(0.0, min(100.0, 100.0 - err_penalty - volt_penalty - vibe_penalty))
        
        if path_error_3d < 0.40 and score >= 85.0:
            status = "OPTIMAL_WELD"
            code = 0
        elif path_error_3d < 0.90 and score >= 68.0:
            status = "ADAPTIVE_CORRECTED"
            code = 1
        elif path_error_3d < 1.70 or score >= 45.0:
            status = "WARPING_WARNING"
            code = 2
        else:
            status = "CRITICAL_PATH_DEFECT"
            code = 3
            
        return score, status, code

    def run_simulation(self):
        """
        Executes complete welding cycle and logs full multi-modal telemetry.
        """
        records = []
        
        torch_x = 0.0
        torch_y = 0.0
        torch_z = self.nominal_standoff
        
        for step in range(self.total_steps):
            t = step * self.dt
            torch_x = step * self.weld_speed * self.dt
            
            # Programmed baseline trajectory (Fixed X motion, Y=0, Z=15.0)
            prog_x = torch_x
            prog_y = 0.0
            prog_z = self.nominal_standoff
            
            # Deformed Workpiece Position
            actual_y, actual_z, warp_y, warp_z = self.get_workpiece_warping(torch_x, t)
            
            # Computer Vision Detection
            detected_y, detected_z, glare_spike = self.simulate_cv_camera(actual_y, actual_z)
            
            # Sensor Feedback before step correction
            laser_distance, weld_temp, vibration_g, arc_voltage, arc_current, actual_standoff = self.simulate_sensors(
                torch_z, torch_y, actual_y, actual_z, t, glare_spike
            )
            
            # Torch Control Execution
            if self.mode == 'adaptive':
                torch_y, torch_z, step_y, step_z = self.compute_adaptive_step(
                    torch_y, torch_z, detected_y, laser_distance
                )
                ai_active = 1
            else:
                torch_y = prog_y
                torch_z = prog_z
                ai_active = 0
                step_y = 0.0
                step_z = 0.0
                
            # Path Error Metrics
            # Target torch position relative to workpiece: torch_y = actual_y, torch_z = actual_z + nominal_standoff
            path_err_y = torch_y - actual_y
            path_err_z = torch_z - (actual_z + self.nominal_standoff)
            path_err_3d = math.sqrt(path_err_y**2 + path_err_z**2)
            
            # ML Quality Scoring
            quality_score, quality_status, defect_code = self.evaluate_quality(
                path_err_3d, arc_voltage, weld_temp, vibration_g
            )
            
            record = {
                'step': step,
                'time_s': round(t, 2),
                'mode': self.mode,
                'programmed_x_mm': round(prog_x, 2),
                'programmed_y_mm': round(prog_y, 2),
                'programmed_z_mm': round(prog_z, 2),
                'actual_workpiece_y_mm': round(actual_y, 4),
                'actual_workpiece_z_mm': round(actual_z, 4),
                'thermal_warp_y_mm': round(warp_y, 4),
                'thermal_warp_z_mm': round(warp_z, 4),
                'cv_detected_joint_y_mm': round(detected_y, 4),
                'cv_detected_joint_z_mm': round(detected_z, 4),
                'cv_glare_flag': 1 if abs(glare_spike) > 0.3 else 0,
                'torch_pos_x_mm': round(torch_x, 2),
                'torch_pos_y_mm': round(torch_y, 4),
                'torch_pos_z_mm': round(torch_z, 4),
                'ai_correction_active': ai_active,
                'laser_distance_mm': round(laser_distance, 4),
                'actual_standoff_mm': round(actual_standoff, 4),
                'weld_temp_celsius': round(weld_temp, 2),
                'vibration_g': round(vibration_g, 4),
                'arc_voltage_v': round(arc_voltage, 2),
                'arc_current_a': round(arc_current, 2),
                'path_error_y_mm': round(path_err_y, 4),
                'path_error_z_mm': round(path_err_z, 4),
                'path_error_3d_mm': round(path_err_3d, 4),
                'quality_score_pct': round(quality_score, 2),
                'quality_status': quality_status,
                'defect_code': defect_code
            }
            records.append(record)
            
        return pd.DataFrame(records)


def export_simulations_to_csv(output_path="welding_telemetry_data.csv"):
    """
    Simulates Unadapted Fixed Path vs AI Adaptive Path Planning scenarios
    and exports extracted telemetry dataset to CSV.
    """
    print("=" * 72)
    print("   AI-BASED ADAPTIVE ROBOTIC WELDING CELL SIMULATION PIPELINE")
    print("=" * 72)
    
    print("\n[STEP 1/2] Running Fixed Path Simulation (Unadapted Baseline)...")
    sim_fixed = WeldingCellSimulator(mode='fixed', seed=2024)
    df_fixed = sim_fixed.run_simulation()
    
    print("[STEP 2/2] Running AI Adaptive Path Simulation (CV + Sensor Fusion)...")
    sim_adaptive = WeldingCellSimulator(mode='adaptive', seed=2024)
    df_adaptive = sim_adaptive.run_simulation()
    
    df_fixed['scenario'] = 'Unadapted_Fixed_Path'
    df_adaptive['scenario'] = 'AI_Adaptive_Path'
    
    df_combined = pd.concat([df_fixed, df_adaptive], ignore_index=True)
    cols = ['scenario'] + [c for c in df_combined.columns if c != 'scenario']
    df_combined = df_combined[cols]
    
    # Save CSV
    df_combined.to_csv(output_path, index=False)
    print(f"\n[SUCCESS] Extracted Telemetry Dataset: {len(df_combined)} rows x {len(cols)} columns.")
    print(f"[SUCCESS] CSV Saved to: {os.path.abspath(output_path)}")
    
    # Performance Summary Table
    print("\n" + "=" * 72)
    print("               SIMULATION PERFORMANCE COMPARISON SUMMARY")
    print("=" * 72)
    summary = df_combined.groupby('scenario').agg(
        Mean_3D_Path_Error_mm=('path_error_3d_mm', 'mean'),
        Max_3D_Path_Error_mm=('path_error_3d_mm', 'max'),
        Mean_Quality_Score_Pct=('quality_score_pct', 'mean'),
        Optimal_Weld_Steps=('quality_status', lambda x: (x == 'OPTIMAL_WELD').sum()),
        Adaptive_Corrected_Steps=('quality_status', lambda x: (x == 'ADAPTIVE_CORRECTED').sum()),
        Warping_Warning_Steps=('quality_status', lambda x: (x == 'WARPING_WARNING').sum()),
        Critical_Defect_Steps=('quality_status', lambda x: (x == 'CRITICAL_PATH_DEFECT').sum())
    )
    print(summary.to_string())
    print("=" * 72)
    
    return df_combined


if __name__ == '__main__':
    export_simulations_to_csv()
