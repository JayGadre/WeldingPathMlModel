#!/usr/bin/env python3
"""
PHYSICS-INFORMED AI DIGITAL TWIN FOR ADAPTIVE ROBOTIC WELDING
=============================================================
Standalone PyBullet 3D Robotic Arm Simulation Visualizer
Runs the PyBullet GUI 3D simulation showing the KUKA iiwa 6-DOF robot arm,
welding torch TCP tip, metal workpiece plates, and planned vs adaptive trajectories.
"""

import time
import math
import numpy as np
import pybullet as p
import pybullet_data

from backend.app.physics.thermo_model import ThermoMechanicalModel
from backend.app.pinn.predict import PINNPredictor
from backend.app.control.adaptive_controller import AdaptiveController

def run_pybullet_3d_gui_simulation(scenario="THERMAL_WARPING", heat_input=2500.0, speed=0.005):
    print("=" * 72)
    print("      PYBULLET 3D ROBOTIC WELDING CELL SIMULATION VISUALIZER")
    print("=" * 72)
    
    # 1. Connect to PyBullet GUI session
    physicsClient = p.connect(p.GUI)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)
    
    p.resetDebugVisualizerCamera(
        cameraDistance=0.8,
        cameraYaw=45,
        cameraPitch=-30,
        cameraTargetPosition=[0.25, 0.0, 0.05]
    )
    
    # Load Ground Plane
    p.loadURDF("plane.urdf", [0, 0, 0])
    
    # Load KUKA iiwa Robot Arm
    robot_id = p.loadURDF("kuka_iiwa/model.urdf", [0, -0.2, 0], p.getQuaternionFromEuler([0, 0, math.pi / 2]), useFixedBase=True)
    num_joints = p.getNumJoints(robot_id)
    
    # Load Metal Workpiece Plates
    plate_left = p.createMultiBody(
        baseMass=0.0,
        baseCollisionShapeIndex=p.createCollisionShape(p.GEOM_BOX, halfExtents=[0.25, 0.06, 0.005]),
        baseVisualShapeIndex=p.createVisualShape(p.GEOM_BOX, halfExtents=[0.25, 0.06, 0.005], rgbaColor=[0.4, 0.45, 0.5, 1.0]),
        basePosition=[0.25, -0.062, 0.005]
    )
    plate_right = p.createMultiBody(
        baseMass=0.0,
        baseCollisionShapeIndex=p.createCollisionShape(p.GEOM_BOX, halfExtents=[0.25, 0.06, 0.005]),
        baseVisualShapeIndex=p.createVisualShape(p.GEOM_BOX, halfExtents=[0.25, 0.06, 0.005], rgbaColor=[0.35, 0.4, 0.45, 1.0]),
        basePosition=[0.25, 0.062, 0.005]
    )
    
    # 2. Physics & Trajectory Setup
    thermo = ThermoMechanicalModel(seam_length=0.5, num_points=100)
    t_grid, T_field = thermo.solve_temperature_field(heat_input=heat_input, speed=speed)
    u_y_gt, u_z_gt = thermo.compute_deformation_field(T_field, scenario=scenario)
    
    predictor = PINNPredictor(model_path="models/pinn_best.pt")
    t_last = np.full(100, t_grid[-1])
    _, u_y_pinn, u_z_pinn = predictor.predict_trajectory(thermo.x_grid, t_last, heat_input=heat_input, speed=speed)
    
    controller = AdaptiveController()
    planned_y = np.zeros(100)
    planned_z = np.full(100, 0.015)
    corr_y, corr_z, _, _ = controller.compute_corrected_trajectory(planned_y, planned_z, u_y_pinn, u_z_pinn)
    
    # Render Trajectory Lines in 3D PyBullet Environment
    for i in range(99):
        # YELLOW = Planned Trajectory
        p.addUserDebugLine(
            [thermo.x_grid[i], 0, 0.015],
            [thermo.x_grid[i+1], 0, 0.015],
            lineColorRGB=[1.0, 0.9, 0.1],
            lineWidth=3
        )
        # RED = Actual Deformed Seam
        p.addUserDebugLine(
            [thermo.x_grid[i], u_y_gt[-1, i], 0.015 + u_z_gt[-1, i]],
            [thermo.x_grid[i+1], u_y_gt[-1, i+1], 0.015 + u_z_gt[-1, i+1]],
            lineColorRGB=[1.0, 0.2, 0.2],
            lineWidth=3
        )
        # GREEN = Adaptive Corrected Path
        p.addUserDebugLine(
            [thermo.x_grid[i], corr_y[i], corr_z[i]],
            [thermo.x_grid[i+1], corr_y[i+1], corr_z[i+1]],
            lineColorRGB=[0.1, 0.9, 0.4],
            lineWidth=3
        )
        
    print("[INFO] Trajectories Rendered:")
    print("  - YELLOW: Planned Reference Trajectory")
    print("  - RED:    Actual Deformed Workpiece Seam (Ground Truth Physics)")
    print("  - GREEN:  Adaptive Corrected Trajectory (PINN Torch Compensation)")
    print("\n[INFO] Animating Robotic Arm TCP along the seam trajectory...")
    
    # 3. Animate Robot TCP Motion along Seam Trajectory
    for step in range(100):
        target_pos = [thermo.x_grid[step], corr_y[step], corr_z[step]]
        target_orn = p.getQuaternionFromEuler([math.pi, 0, 0])
        
        joint_poses = p.calculateInverseKinematics(
            robot_id, 6, target_pos, target_orn, maxNumIterations=50
        )
        
        for j in range(min(num_joints, len(joint_poses))):
            p.setJointMotorControl2(robot_id, j, p.POSITION_CONTROL, targetPosition=joint_poses[j])
            
        p.stepSimulation()
        time.sleep(0.04)
        
    print("[SUCCESS] PyBullet 3D Simulation complete!")
    time.sleep(2.0)
    p.disconnect()

if __name__ == '__main__':
    run_pybullet_3d_gui_simulation()
