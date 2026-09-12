"""
PyBullet Robotic Arm Manipulator Module
======================================
Manages PyBullet robotic arm (KUKA iiwa 7-DOF manipulator) and TCP torch tool center point.
Calculates Inverse Kinematics (IK) to position the torch tip along planned & corrected 3D waypoints.
"""

import math
import numpy as np
import pybullet as p
import pybullet_data

class PyBulletRobotArm:
    def __init__(self, physics_client_id=None, base_position=[0, -0.2, 0]):
        self.client_id = physics_client_id
        self.base_pos = base_position
        self.base_orn = p.getQuaternionFromEuler([0, 0, math.pi / 2])
        self.robot_id = None
        self.end_effector_index = 6  # TCP link for KUKA iiwa
        self.num_joints = 0
        
    def load_robot(self):
        """
        Loads the robotic arm model (kuka_iiwa/model.urdf) into the PyBullet physics simulation.
        """
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        try:
            self.robot_id = p.loadURDF(
                "kuka_iiwa/model.urdf",
                self.base_pos,
                self.base_orn,
                useFixedBase=True
            )
        except Exception:
            # Fallback to simple urdf if kuka is missing
            self.robot_id = p.loadURDF("plane.urdf", [0, 0, -0.5])
            
        self.num_joints = p.getNumJoints(self.robot_id)
        
        # Reset joint positions to neutral pose
        for j in range(self.num_joints):
            p.resetJointState(self.robot_id, j, 0.0)

    def set_tcp_position(self, target_pos, target_orn=None):
        """
        Solves Inverse Kinematics (IK) to position the robotic torch TCP tip at target_pos [x, y, z].
        
        Parameters:
        - target_pos: [x, y, z] target TCP position in meters
        - target_orn: Target orientation quaternion (pointing downward towards workpiece)
        """
        if target_orn is None:
            # Orientation pointing torch straight down towards workpiece (-Z direction)
            target_orn = p.getQuaternionFromEuler([math.pi, 0, 0])
            
        if self.robot_id is not None and self.num_joints > 0:
            ee_idx = self.end_effector_index if self.end_effector_index < self.num_joints else self.num_joints - 1
            joint_poses = p.calculateInverseKinematics(
                self.robot_id,
                ee_idx,
                target_pos,
                target_orn,
                maxNumIterations=50,
                residualThreshold=0.001
            )
            
            for j in range(min(self.num_joints, len(joint_poses))):
                p.setJointMotorControl2(
                    self.robot_id,
                    j,
                    p.POSITION_CONTROL,
                    targetPosition=joint_poses[j],
                    force=200.0
                )
