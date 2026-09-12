"""
Thermo-Mechanical Physics Model
===============================
Reduced-order physical simulator modeling transient heat conduction and thermal expansion deformation
along a 3D weld joint.

Equations:
  - Heat Equation: dT/dt = alpha * d^2T/dx^2 + Q(x,t)/(rho * c) - h_cool * (T - T_ambient)
  - Thermal Strain: epsilon = alpha_T * (T - T_ambient)
  - Lateral Displacement: u_y(x,t) = A_y * sin(pi * x / L) * integral(epsilon)
  - Vertical Displacement: u_z(x,t) = A_z * (x / L)^1.8 * integral(epsilon)
"""

import math
import numpy as np

class ThermoMechanicalModel:
    def __init__(
        self,
        seam_length=0.5,           # m (500 mm)
        num_points=100,            # spatial grid resolution
        thermal_diffusivity=1.2e-5,# m^2/s (steel approx)
        density=7850.0,            # kg/m^3
        specific_heat=490.0,       # J/(kg*K)
        thermal_expansion=1.2e-5,  # 1/K
        ambient_temp=20.0,         # deg C
        cooling_coeff=0.08,        # 1/s
        flexibility_y=0.0035,      # mechanical lateral scale
        flexibility_z=0.0022       # mechanical vertical scale
    ):
        self.L = seam_length
        self.N = max(2, int(num_points))
        self.dx = self.L / (self.N - 1)
        self.x_grid = np.linspace(0, self.L, self.N)
        
        self.alpha = thermal_diffusivity
        self.rho = density
        self.c = specific_heat
        self.alpha_T = thermal_expansion
        self.T_amb = ambient_temp
        self.h_cool = cooling_coeff
        
        self.A_y = flexibility_y
        self.A_z = flexibility_z

    def solve_temperature_field(self, heat_input=2500.0, speed=0.005, total_time=100.0, num_timesteps=100):
        """
        Solves the transient 1D heat equation with a moving Gaussian heat source.
        
        Parameters:
        - heat_input Q: Effective heat energy (W)
        - speed v: Torch velocity along seam (m/s)
        
        Returns:
        - t_grid: Array of time steps (seconds)
        - T_field: 2D array of shape (num_timesteps, N) containing T(x,t)
        """
        if num_timesteps <= 1:
            t_grid = np.linspace(0, total_time, max(1, num_timesteps))
            T_field = np.zeros((max(0, num_timesteps), self.N)) + self.T_amb
            return t_grid, T_field

        t_grid = np.linspace(0, total_time, num_timesteps)
        dt = total_time / (num_timesteps - 1)
        
        # Stability bound for explicit finite difference: dt_sub <= 0.45 * dx^2 / alpha
        dt_max = 0.45 * (self.dx ** 2) / (self.alpha + 1e-12)
        n_sub = max(1, int(math.ceil(dt / dt_max)))
        dt_sub = dt / n_sub

        T_field = np.zeros((num_timesteps, self.N)) + self.T_amb
        
        # Finite difference simulation loop with adaptive sub-stepping
        T_curr = np.full(self.N, self.T_amb)
        sigma_q = 0.025  # 25 mm beam waist radius
        
        for k in range(1, num_timesteps):
            t_start = t_grid[k - 1]
            
            for sub in range(1, n_sub + 1):
                t_sub = t_start + sub * dt_sub
                torch_x = speed * t_sub
                
                # Heat source Gaussian distribution Q(x, t)
                Q_dist = (heat_input / (self.rho * self.c)) * np.exp(-((self.x_grid - torch_x)**2) / (2 * sigma_q**2))
                
                # Spatial 2nd derivative d^2T/dx^2
                d2T_dx2 = np.zeros(self.N)
                d2T_dx2[1:-1] = (T_curr[2:] - 2 * T_curr[1:-1] + T_curr[:-2]) / (self.dx**2)
                d2T_dx2[0] = d2T_dx2[1]   # Neumann boundary condition dT/dx = 0 at ends
                d2T_dx2[-1] = d2T_dx2[-2]
                
                # Time derivative dT/dt
                dT_dt = self.alpha * d2T_dx2 + Q_dist - self.h_cool * (T_curr - self.T_amb)
                
                # Euler sub-step
                T_curr = T_curr + dt_sub * dT_dt
                T_curr = np.maximum(self.T_amb, T_curr)
                
            T_field[k, :] = T_curr
            
        return t_grid, T_field

    def compute_deformation_field(self, T_field, scenario="THERMAL_WARPING", rigid_dy=0.003, rigid_dz=0.0015):
        """
        Computes ground-truth structural displacement fields u_y(x,t) and u_z(x,t) from T_field.
        
        Scenarios:
        - NOMINAL: No deformation
        - RIGID_DISPLACEMENT: Constant translation offset
        - THERMAL_WARPING: Reduced-order thermal expansion deformation
        - STRONG_WARPING: Enhanced deformation factor (high heat input)
        - PARAMETER_VARIATION: Custom variation
        """
        num_timesteps, N = T_field.shape
        u_y = np.zeros((num_timesteps, N))
        u_z = np.zeros((num_timesteps, N))
        
        if scenario == "NOMINAL":
            return u_y, u_z
            
        elif scenario == "RIGID_DISPLACEMENT":
            u_y[:, :] = rigid_dy
            u_z[:, :] = rigid_dz
            return u_y, u_z
            
        scale_mult = 1.0
        if scenario == "STRONG_WARPING":
            scale_mult = 2.2
        elif scenario == "PARAMETER_VARIATION":
            scale_mult = 1.4
            
        for k in range(num_timesteps):
            delta_T = T_field[k, :] - self.T_amb
            thermal_strain = self.alpha_T * delta_T
            
            # Cumulative integrated thermal expansion along seam
            integrated_expansion = np.cumsum(thermal_strain) * self.dx
            
            # Lateral S-curve displacement u_y(x,t)
            shape_y = np.sin(np.pi * (self.x_grid / self.L)) + 0.25 * np.sin(3.0 * np.pi * (self.x_grid / self.L))
            u_y[k, :] = scale_mult * self.A_y * shape_y * (1.0 + integrated_expansion * 500.0)
            
            # Vertical angular bowing displacement u_z(x,t)
            shape_z = (self.x_grid / self.L)**1.8
            u_z[k, :] = scale_mult * self.A_z * shape_z * (1.0 + integrated_expansion * 400.0)
            
        return u_y, u_z
