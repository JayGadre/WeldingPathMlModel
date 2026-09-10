"""
PyBullet Workpiece & Weld Joint Module
======================================
Creates metal plate workpiece geometry, joint seam representation, and physical material parameters.
"""

import pybullet as p

class PyBulletWorkpiece:
    def __init__(self, length=0.5, width=0.2, thickness=0.010, base_pos=[0.25, 0.0, 0.0]):
        self.L = length
        self.W = width
        self.H = thickness
        self.base_pos = base_pos
        self.plate_left_id = None
        self.plate_right_id = None
        
    def build_workpiece(self):
        """
        Creates two metallic plates forming a butt-joint weld seam along the center X-axis.
        """
        half_w = self.W / 2.0
        plate_w = half_w - 0.001  # Small gap for seam
        
        # Left Metal Plate
        box_left = p.createCollisionShape(p.GEOM_BOX, halfExtents=[self.L / 2.0, plate_w / 2.0, self.H / 2.0])
        vis_left = p.createVisualShape(p.GEOM_BOX, halfExtents=[self.L / 2.0, plate_w / 2.0, self.H / 2.0], rgbaColor=[0.45, 0.50, 0.55, 1.0])
        
        self.plate_left_id = p.createMultiBody(
            baseMass=0.0,
            baseCollisionShapeIndex=box_left,
            baseVisualShapeIndex=vis_left,
            basePosition=[self.base_pos[0], self.base_pos[1] - plate_w / 2.0 - 0.001, self.base_pos[2] + self.H / 2.0]
        )
        
        # Right Metal Plate
        box_right = p.createCollisionShape(p.GEOM_BOX, halfExtents=[self.L / 2.0, plate_w / 2.0, self.H / 2.0])
        vis_right = p.createVisualShape(p.GEOM_BOX, halfExtents=[self.L / 2.0, plate_w / 2.0, self.H / 2.0], rgbaColor=[0.45, 0.50, 0.55, 1.0])
        
        self.plate_right_id = p.createMultiBody(
            baseMass=0.0,
            baseCollisionShapeIndex=box_right,
            baseVisualShapeIndex=vis_right,
            basePosition=[self.base_pos[0], self.base_pos[1] + plate_w / 2.0 + 0.001, self.base_pos[2] + self.H / 2.0]
        )
