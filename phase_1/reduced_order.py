"""CPU-sized seam simulator for the software-only welding demonstration.

This is a reduced-order heat model and a *demonstration* displacement proxy.
It does not model a weld pool, plasticity, or real weld quality.
"""

from dataclasses import dataclass
import math

import numpy as np


@dataclass(frozen=True)
class Settings:
    length_m: float = 0.30
    thickness_m: float = 0.010
    effective_width_m: float = 0.040
    density_kg_m3: float = 7850.0
    heat_capacity_j_kg_k: float = 600.0
    conductivity_w_m_k: float = 40.0
    ambient_c: float = 20.0
    cooling_per_s: float = 0.015
    source_sigma_m: float = 0.010
    temperature_scale_c: float = 200.0
    lateral_scale_mm: float = 1.0
    vertical_scale_mm: float = 0.45
    nx: int = 101
    nt: int = 81
    end_phase: float = 1.20

    @property
    def diffusivity_m2_s(self) -> float:
        return self.conductivity_w_m_k / (self.density_kg_m3 * self.heat_capacity_j_kg_k)

    @property
    def heated_area_m2(self) -> float:
        return self.thickness_m * self.effective_width_m


DEFAULT = Settings()


def gaussian_source(x_m: np.ndarray, center_m: float, settings: Settings = DEFAULT) -> np.ndarray:
    """Discrete Gaussian in 1/m, normalized with the trapezoidal rule."""
    raw = np.exp(-0.5 * ((x_m - center_m) / settings.source_sigma_m) ** 2)
    integral = np.trapezoid(raw, x_m)
    return raw / integral


def displacement_proxy(temperature_c: np.ndarray, x_m: np.ndarray,
                       asymmetry: float, settings: Settings = DEFAULT) -> tuple[np.ndarray, np.ndarray]:
    """Signed seam movement in mm; zero at ambient and at both clamped ends.

    Let H=max(T-T0,0)/200 C and S=sin(pi*x/L).
    u_y = (1 mm) * asymmetry * S * H
    u_z = (0.45 mm) * S * H
    These are illustrative coupling coefficients, not calibrated steel mechanics.
    """
    if not -1.0 <= asymmetry <= 1.0:
        raise ValueError("asymmetry must be in [-1, 1]")
    heat = np.maximum(np.asarray(temperature_c) - settings.ambient_c, 0.0) / settings.temperature_scale_c
    shape = np.sin(np.pi * np.asarray(x_m) / settings.length_m)
    return (settings.lateral_scale_mm * asymmetry * heat * shape,
            settings.vertical_scale_mm * heat * shape)


def simulate(power_w: float, speed_m_s: float, asymmetry: float,
             settings: Settings = DEFAULT) -> dict[str, np.ndarray]:
    """Solve 1D transient heat diffusion with explicit stable substeps.

    dT/dt = alpha*d2T/dx2 + P*g(x-vt)/(rho*c*A) - beta*(T-T0).
    Zero-flux ends use reflected ghost cells. The source turns off after
    the torch crosses L, and the saved interval includes cooldown.
    """
    if not (0.0 < power_w <= 6000.0 and 0.001 <= speed_m_s <= 0.02):
        raise ValueError("power or speed outside the supported demonstration range")
    if settings.nx < 3 or settings.nt < 3:
        raise ValueError("nx and nt must be at least 3")
    x = np.linspace(0.0, settings.length_m, settings.nx, dtype=np.float64)
    traverse_s = settings.length_m / speed_m_s
    t = np.linspace(0.0, settings.end_phase * traverse_s, settings.nt, dtype=np.float64)
    dx = x[1] - x[0]
    max_dt = 0.40 / (2.0 * settings.diffusivity_m2_s / dx**2 + settings.cooling_per_s)
    temperature = np.empty((settings.nt, settings.nx), dtype=np.float64)
    temperature[0] = settings.ambient_c
    current = temperature[0].copy()
    for frame in range(1, settings.nt):
        count = max(1, math.ceil((t[frame] - t[frame - 1]) / max_dt))
        step_s = (t[frame] - t[frame - 1]) / count
        for sub in range(count):
            now = t[frame - 1] + (sub + 0.5) * step_s
            lap = np.empty_like(current)
            lap[1:-1] = (current[2:] - 2 * current[1:-1] + current[:-2]) / dx**2
            lap[0] = 2 * (current[1] - current[0]) / dx**2
            lap[-1] = 2 * (current[-2] - current[-1]) / dx**2
            source = 0.0
            if now < traverse_s:
                source = (power_w / (settings.density_kg_m3 * settings.heat_capacity_j_kg_k * settings.heated_area_m2)
                          * gaussian_source(x, speed_m_s * now, settings))
            current += step_s * (settings.diffusivity_m2_s * lap + source
                                 - settings.cooling_per_s * (current - settings.ambient_c))
        temperature[frame] = current
    uy, uz = displacement_proxy(temperature, x[None, :], asymmetry, settings)
    if not np.isfinite(temperature).all() or temperature.max() >= 1100.0:
        raise ValueError("Reduced-order model left its sub-melting operating range")
    return {"x_m": x.astype("float32"), "t_s": t.astype("float32"),
            "temperature_c": temperature.astype("float32"),
            "u_y_mm": uy.astype("float32"), "u_z_mm": uz.astype("float32")}
