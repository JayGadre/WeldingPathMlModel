"""
PyBullet Simulation Environment Setup
====================================
Manages physics server client connection, gravity, plane, and render modes.
"""

import pybullet as p
import pybullet_data
from backend.app.simulation.robot import PyBulletRobotArm
from backend.app.simulation.workpiece import PyBulletWorkpiece

class PyBulletEnvironment:
    def __init__(self, use_gui=False):
        self.use_gui = use_gui
        self.client_id = None
        self.robot = None
        self.workpiece = None

    def initialize(self):
        """
        Initializes PyBullet physics engine session.
        """
        mode = p.GUI if self.use_gui else p.DIRECT
        self.client_id = p.connect(mode)
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -9.81)
        
        # Load Ground Plane
        p.loadURDF("plane.urdf", [0, 0, 0])
        
        # Load Robot & Workpiece
        self.robot = PyBulletRobotArm(self.client_id)
        self.robot.load_robot()
        
        self.workpiece = PyBulletWorkpiece()
        self.workpiece.build_workpiece()

    def close(self):
        """
        Disconnects PyBullet physics server.
        """
        if self.client_id is not None:
            p.disconnect(self.client_id)
            self.client_id = None
