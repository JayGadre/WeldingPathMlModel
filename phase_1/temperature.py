"""
Transient temperature solver using the Rosenthal equation.

Implements the quasi-steady-state Rosenthal analytical solution for
a moving point heat source on a semi-infinite solid.  The solution
gives the temperature at any point (x, y, z) at time t as the
welding arc moves along the x-axis.

Reference:
    Rosenthal, D. (1946). "The Theory of Moving Sources of Heat and
    Its Application to Metal Treatments." Transactions of the ASME, 68.
"""
import numpy as np


def compute_temperature(x, y, z, t, arc, material, T0):
    """
    Compute the transient temperature at a point using the Rosenthal
    moving-point-heat-source solution.

    The Rosenthal equation (quasi-steady, 3-D):

        T(x,y,z,t) = T₀ + Q / (2π k R) · exp[ −v (ξ + R) / (2α) ]

    where:
        ξ = x − v·t          (position relative to moving source)
        R = √(ξ² + y² + z²)  (radial distance from source)
        Q = η·V·I             (effective thermal power)
        k = thermal conductivity
        α = thermal diffusivity
        v = welding speed

    Args:
        x, y, z:  Spatial coordinates [m].
        t:        Time since weld start [s].
        arc:      WeldingArc instance providing Q and v.
        material: Material class providing k, alpha, T_melt.
        T0:       Ambient / initial temperature [K].

    Returns:
        Temperature at the given point and time [K], capped at T_melt.
    """
    # Before the arc is ignited, the plate is at ambient temperature.
    if t <= 0.0:
        return T0

    Q = arc.power          # W
    v = arc.speed          # m/s
    alpha = material.alpha()  # m²/s
    k = material.k         # W/(m·K)

    # Position relative to the moving heat source
    xi = x - v * t

    # Radial distance from the instantaneous source position.
    # A small epsilon prevents the 1/R singularity at the exact
    # source location — physically, the arc has a finite radius
    # (~2-3 mm), so R < epsilon is inside the weld pool anyway.
    R = np.sqrt(xi**2 + y**2 + z**2)
    R = np.maximum(R, 1e-4)  # clamp to 0.1 mm minimum

    # Rosenthal equation
    exponent = -v * (xi + R) / (2.0 * alpha)
    # Guard against overflow in exp for very large negative exponents
    exponent = np.clip(exponent, -500.0, 500.0)

    T = T0 + (Q / (2.0 * np.pi * k * R)) * np.exp(exponent)

    # Cap at melting temperature — above T_melt the material is molten
    # and the Rosenthal model is no longer valid.
    T = np.minimum(T, material.T_melt)

    return T
