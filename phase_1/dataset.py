"""
Dataset generation pipeline for welding simulation.

Orchestrates the simulation loop: for each sample, randomises welding
parameters, evaluates the temperature and deformation fields on a
spatial–temporal grid, and assembles a PINN-ready CSV.
"""
import numpy as np
import pandas as pd

from config import (
    PLATE_LENGTH, PLATE_WIDTH, PLATE_THICKNESS,
    AMBIENT_TEMP, CLAMP_WIDTH,
    NX, NY, NZ, NT,
)
from material import MildSteel
from heat_source import WeldingArc
from temperature import compute_temperature
from deformation import compute_mechanics


# ── Grid construction ─────────────────────────────────────────────────────────

def _build_y_grid(ny, half_width):
    """
    Build a non-uniform y-grid that is denser near the weld line (y = 0).
    """
    eta = np.linspace(-1.0, 1.0, ny)
    cluster_factor = 2.0
    y = half_width * np.tanh(cluster_factor * eta) / np.tanh(cluster_factor)
    return np.sort(np.unique(np.round(y, 6)))


def _build_z_grid(nz, thickness):
    """
    Build a z-grid through the plate thickness.
    """
    return np.linspace(-thickness, 0.0, nz)


# ── Boundary / clamp flag helpers ─────────────────────────────────────────────

def _is_boundary(x, y, z, plate_length, half_width, thickness):
    tol = 1e-6
    on_x = (abs(x) < tol) or (abs(x - plate_length) < tol)
    on_y = (abs(y - half_width) < tol) or (abs(y + half_width) < tol)
    on_z = (abs(z) < tol) or (abs(z + thickness) < tol)
    return 1 if (on_x or on_y or on_z) else 0


def _is_clamped(x, plate_length, clamp_width):
    return 1 if (x <= clamp_width or x >= plate_length - clamp_width) else 0


# ── Single-sample generator ──────────────────────────────────────────────────

def generate_sample(sample_id, seed=None):
    if seed is not None:
        np.random.seed(seed)

    voltage    = np.random.uniform(20.0, 30.0)       # V
    current    = np.random.uniform(150.0, 250.0)      # A
    efficiency = np.random.uniform(0.70, 0.85)        # −
    speed      = np.random.uniform(0.003, 0.008)      # m/s

    arc = WeldingArc(voltage, current, efficiency, speed)
    mat = MildSteel()

    xs = np.linspace(0.0, PLATE_LENGTH, NX)
    ys = _build_y_grid(NY, PLATE_WIDTH / 2.0)
    zs = _build_z_grid(NZ, PLATE_THICKNESS)

    total_time = PLATE_LENGTH / speed
    ts = np.linspace(total_time / NT, total_time, NT)

    half_w = PLATE_WIDTH / 2.0
    rows = []

    for t in ts:
        weld_x = speed * t

        for x in xs:
            for y in ys:
                for z in zs:
                    T_K = compute_temperature(x, y, z, t, arc, mat, AMBIENT_TEMP)
                    T_C = T_K - 273.15

                    # Deformation and Stress (mechanics model)
                    eps_th, stress_Pa, u_x, u_y, u_z = compute_mechanics(
                        x, y, z, t, T_K, mat, AMBIENT_TEMP,
                        speed, PLATE_LENGTH, PLATE_WIDTH,
                        PLATE_THICKNESS, CLAMP_WIDTH, weld_x
                    )

                    u_x_mm = u_x * 1000.0
                    u_y_mm = u_y * 1000.0
                    u_z_mm = u_z * 1000.0
                    disp_mag = np.sqrt(u_x_mm**2 + u_y_mm**2 + u_z_mm**2)

                    stress_mpa = stress_Pa / 1e6

                    # Add simulated sensor noise to separate true vs observed
                    T_C_obs = T_C + np.random.normal(0, 2.0)
                    u_x_obs = u_x_mm + np.random.normal(0, 0.05)
                    u_y_obs = u_y_mm + np.random.normal(0, 0.05)
                    u_z_obs = u_z_mm + np.random.normal(0, 0.05)

                    xi = x - weld_x
                    dist_to_arc = np.sqrt(xi**2 + y**2 + z**2)
                    dist_to_weld = np.sqrt(y**2 + z**2)

                    bnd = _is_boundary(x, y, z, PLATE_LENGTH, half_w, PLATE_THICKNESS)
                    clmp = _is_clamped(x, PLATE_LENGTH, CLAMP_WIDTH)

                    rows.append({
                        "sample_id":                sample_id,
                        "x":                        round(x, 6),
                        "y":                        round(y, 6),
                        "z":                        round(z, 6),
                        "t":                        round(t, 6),
                        "voltage":                  round(voltage, 4),
                        "current":                  round(current, 4),
                        "efficiency":               round(efficiency, 4),
                        "weld_speed":               round(speed, 6),
                        "power":                    round(arc.power, 4),
                        "heat_input":               round(arc.heat_input, 4),
                        "material":                 mat.name,
                        "thermal_conductivity":      mat.k,
                        "specific_heat":            mat.c_p,
                        "density":                  mat.rho,
                        "youngs_modulus":            mat.E,
                        "thermal_expansion_coeff":  round(mat.cte(T_K), 10),
                        "plate_length":             PLATE_LENGTH,
                        "plate_width":              PLATE_WIDTH,
                        "plate_thickness":          PLATE_THICKNESS,
                        "weld_x_position":          round(weld_x, 6),
                        "dist_to_weld":             round(dist_to_weld, 6),
                        "dist_to_arc":              round(dist_to_arc, 6),
                        # True physics fields
                        "temperature":              round(T_C, 4),
                        "thermal_strain":           round(eps_th, 8),
                        "stress_approx":            round(stress_mpa, 4),
                        "u_x":                      round(u_x_mm, 6),
                        "u_y":                      round(u_y_mm, 6),
                        "u_z":                      round(u_z_mm, 6),
                        "displacement_magnitude":   round(disp_mag, 6),
                        # Noisy / observed fields
                        "temperature_obs":          round(T_C_obs, 4),
                        "u_x_obs":                  round(u_x_obs, 6),
                        "u_y_obs":                  round(u_y_obs, 6),
                        "u_z_obs":                  round(u_z_obs, 6),
                        # Flags
                        "is_boundary":              bnd,
                        "is_clamped":               clmp,
                    })

    return pd.DataFrame(rows)


# ── Single verification row ───────────────────────────────────────────────────

def generate_verification_row():
    # Fixed welding parameters
    voltage    = 25.0    # V
    current    = 200.0   # A
    efficiency = 0.80    # −
    speed      = 0.005   # m/s

    arc = WeldingArc(voltage, current, efficiency, speed)
    mat = MildSteel()

    # Choose a point further from the weld line so temperature isn't capped
    # 10 mm off weld line
    x = PLATE_LENGTH / 2.0   
    y = 0.010                
    z = 0.0                  

    t = x / speed            
    weld_x = speed * t       

    T_K = compute_temperature(x, y, z, t, arc, mat, AMBIENT_TEMP)
    T_C = T_K - 273.15

    eps_th, stress_Pa, u_x, u_y, u_z = compute_mechanics(
        x, y, z, t, T_K, mat, AMBIENT_TEMP,
        speed, PLATE_LENGTH, PLATE_WIDTH,
        PLATE_THICKNESS, CLAMP_WIDTH, weld_x
    )
    
    u_x_mm = u_x * 1000.0
    u_y_mm = u_y * 1000.0
    u_z_mm = u_z * 1000.0
    disp_mag = np.sqrt(u_x_mm**2 + u_y_mm**2 + u_z_mm**2)

    stress_mpa = stress_Pa / 1e6
    
    np.random.seed(42) # deterministic noise for verification
    T_C_obs = T_C + np.random.normal(0, 2.0)
    u_x_obs = u_x_mm + np.random.normal(0, 0.05)
    u_y_obs = u_y_mm + np.random.normal(0, 0.05)
    u_z_obs = u_z_mm + np.random.normal(0, 0.05)

    xi = x - weld_x
    dist_to_arc = np.sqrt(xi**2 + y**2 + z**2)
    dist_to_weld = np.sqrt(y**2 + z**2)

    half_w = PLATE_WIDTH / 2.0
    bnd = _is_boundary(x, y, z, PLATE_LENGTH, half_w, PLATE_THICKNESS)
    clmp = _is_clamped(x, PLATE_LENGTH, CLAMP_WIDTH)

    row = {
        "sample_id":                0,
        "x":                        round(x, 6),
        "y":                        round(y, 6),
        "z":                        round(z, 6),
        "t":                        round(t, 6),
        "voltage":                  voltage,
        "current":                  current,
        "efficiency":               efficiency,
        "weld_speed":               speed,
        "power":                    round(arc.power, 4),
        "heat_input":               round(arc.heat_input, 4),
        "material":                 mat.name,
        "thermal_conductivity":     mat.k,
        "specific_heat":            mat.c_p,
        "density":                  mat.rho,
        "youngs_modulus":           mat.E,
        "thermal_expansion_coeff":  round(mat.cte(T_K), 10),
        "plate_length":             PLATE_LENGTH,
        "plate_width":              PLATE_WIDTH,
        "plate_thickness":          PLATE_THICKNESS,
        "weld_x_position":          round(weld_x, 6),
        "dist_to_weld":             round(dist_to_weld, 6),
        "dist_to_arc":              round(dist_to_arc, 6),
        "temperature":              round(T_C, 4),
        "thermal_strain":           round(eps_th, 8),
        "stress_approx":            round(stress_mpa, 4),
        "u_x":                      round(u_x_mm, 6),
        "u_y":                      round(u_y_mm, 6),
        "u_z":                      round(u_z_mm, 6),
        "displacement_magnitude":   round(disp_mag, 6),
        "temperature_obs":          round(T_C_obs, 4),
        "u_x_obs":                  round(u_x_obs, 6),
        "u_y_obs":                  round(u_y_obs, 6),
        "u_z_obs":                  round(u_z_obs, 6),
        "is_boundary":              bnd,
        "is_clamped":               clmp,
    }
    return pd.DataFrame([row])


def generate_dataset(num_samples, output_path):
    dfs = []
    for i in range(num_samples):
        print(f"  Generating sample {i + 1}/{num_samples} ...")
        df = generate_sample(i, seed=42 + i)
        dfs.append(df)

    final_df = pd.concat(dfs, ignore_index=True)
    final_df.to_csv(output_path, index=False)
    return final_df
