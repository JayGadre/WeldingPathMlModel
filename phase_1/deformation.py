"""
Deformation computation based on thermal strain and elastic-plastic approximation.

Computes an analytical approximation of the displacement field (u_x, u_y, u_z) 
and the resulting thermal stress.

This model explicitly uses the integrated thermal strain, applies a 
temperature-dependent yield constraint (perfect plasticity approximation), 
and derives displacements from the resulting strain components.
"""
import numpy as np

def compute_mechanics(x, y, z, t, T, material, T0,
                      weld_speed, plate_length, plate_width,
                      plate_thickness, clamp_width, weld_x):
    """
    Compute stress, strain, and displacement components.

    Args:
        x, y, z:          Spatial coordinates [m].
        t:                Time [s].
        T:                Temperature at this point [K].
        material:         Material class (provides integrated CTE, yield stress, E).
        T0:               Ambient temperature [K].
        weld_speed:       Welding travel speed [m/s].
        plate_length:     Plate length along weld direction [m].
        plate_width:      Plate full width [m].
        plate_thickness:  Plate thickness [m].
        clamp_width:      Width of clamped zone at each end [m].
        weld_x:           Current x-position of the arc [m].

    Returns:
        tuple: (thermal_strain, stress_Pa, u_x, u_y, u_z)
    """
    # ── 1. Thermal Strain ─────────────────────────────────────────────────
    # Use the integrated thermal expansion model (more accurate than constant CTE)
    eps_th = material.integrated_thermal_strain(T)

    # ── 2. Stress with Yield Cap (1D constraint approximation) ────────────
    # In a plate, the heated zone tries to expand but is constrained by the 
    # surrounding cooler material. We assume a partial constraint factor.
    degree_of_constraint = 0.6  
    
    # Unconstrained thermal stress (compressive during heating)
    sigma_unconstrained = -material.E * eps_th * degree_of_constraint

    # Temperature-dependent yield stress
    sy = material.yield_stress(T)

    # Cap the stress at the yield limit (perfect plasticity approximation)
    if sigma_unconstrained > 0:
        stress_Pa = min(sigma_unconstrained, sy)
    else:
        stress_Pa = max(sigma_unconstrained, -sy)

    # ── 3. Strains ────────────────────────────────────────────────────────
    # Elastic strain corresponding to the capped stress
    eps_el = stress_Pa / material.E
    
    # Plastic strain (accumulated due to yielding)
    # eps_total = eps_el + eps_pl + eps_th = 0 (for perfect constraint)
    # For partial constraint:
    eps_pl = -(eps_th * degree_of_constraint) - eps_el

    # ── 4. Displacements (Mechanistic Proxy) ──────────────────────────────
    # We construct a displacement field driven by the localized strains.
    
    half_L = plate_length / 2.0
    half_W = plate_width / 2.0
    
    # Longitudinal displacement u_x (shrinkage)
    # Driven by the integral of strain along x. We approximate this by 
    # scaling the effective plastic+elastic strain by the distance to the clamps.
    x_centered = x - half_L
    constraint_x = 1.0 - (abs(x_centered) / half_L)
    # Shrinkage pulls material towards the weld pool
    u_x = (eps_el + eps_pl) * x_centered * constraint_x
    
    # Transverse displacement u_y
    # Driven by transverse expansion pushing outward
    # Material near the weld (y=0) pushes the rest of the plate out.
    y_sign = np.sign(y) if y != 0 else 1.0
    constraint_y = 1.0 - (abs(y) / half_W)
    u_y = eps_th * y * constraint_y * 0.5  # 0.5 empirical factor for transverse relief
    
    # Out-of-plane displacement u_z (Angular distortion)
    # Driven by through-thickness temperature gradient.
    # Top surface is hotter -> expands more -> plate bends upwards (positive z) at edges.
    z_normalised = (z + plate_thickness) / plate_thickness  # 0 at bottom, 1 at top
    bending_moment = (eps_el + eps_pl) * (z_normalised - 0.5)
    # Deflection scales quadratically with distance from the weld center
    u_z = -bending_moment * (half_W**2 / plate_thickness) * 0.1

    # Bounds check to prevent numerical blowup
    MAX_DISP = 0.050  # 50 mm upper bound
    u_x = np.clip(u_x, -MAX_DISP, MAX_DISP)
    u_y = np.clip(u_y, -MAX_DISP, MAX_DISP)
    u_z = np.clip(u_z, -MAX_DISP, MAX_DISP)

    return eps_th, stress_Pa, u_x, u_y, u_z
