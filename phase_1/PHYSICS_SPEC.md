# Phase 1: Physics Specification

This document details the analytical models used to approximate the thermomechanical response of a welded steel plate. While not a full finite element analysis, the chain of physics models generates highly realistic target fields suitable for training a Physics-Informed Neural Network (PINN).

## 1. Transient Temperature Field

We employ the **Rosenthal 3D moving point heat source model**. 
The temperature $T$ at spatial coordinates $(x,y,z)$ and time $t$ is:

$$ T(x,y,z,t) = T_0 + \frac{Q}{2\pi k R} \exp\left( \frac{-v (\xi + R)}{2\alpha} \right) $$

**Where:**
*   $T_0$: Ambient temperature [K]
*   $Q = \eta V I$: Effective thermal power [W]
*   $k$: Thermal conductivity [W/(m·K)]
*   $\alpha = k / (\rho C_p)$: Thermal diffusivity [m²/s]
*   $v$: Welding speed [m/s]
*   $\xi = x - vt$: Position relative to the moving arc
*   $R = \sqrt{\xi^2 + y^2 + z^2}$: Radial distance from the arc

**Constraints:**
*   Before the arc starts ($t \le 0$), $T = T_0$.
*   To prevent mathematical singularities at $R=0$, we clamp $R \ge 10^{-4}$ m.
*   Temperatures exceeding the solidus line are capped at $T_{melt}$ (1500°C), reflecting the physical state of the molten pool.

## 2. Integrated Thermal Strain

Unlike simpler models that use a constant Coefficient of Thermal Expansion (CTE), we account for the fact that mild steel's CTE increases linearly with temperature:

$$ \alpha(T) = a + b(T - T_0) $$

Instead of computing instantaneous strain $\varepsilon_{th} = \alpha(T) \Delta T$, we integrate over the thermal history to find the true total thermal strain:

$$ \varepsilon_{th} = \int_{T_0}^{T} \alpha(T') dT' = a\Delta T + \frac{b}{2}\Delta T^2 $$

This results in significantly more accurate strain approximations near the heat affected zone (HAZ).

## 3. Stress and Yielding (Elastic-Plastic Approximation)

During heating, the material attempts to expand but is mechanically constrained by the surrounding cold plate. This induces compressive thermal stress.

1.  **Unconstrained Stress:** We approximate the plate constraint with an empirical factor $\gamma \approx 0.6$:
    $$ \sigma_{unconstrained} = -E \cdot \varepsilon_{th} \cdot \gamma $$
2.  **Yield Limit:** The yield stress $\sigma_y$ of mild steel degrades dramatically at high temperatures, effectively reaching zero at melting:
    $$ \sigma_y(T) = \sigma_{y,20} \cdot \max\left(0, 1 - \frac{T - T_0}{T_{melt} - T_0}\right) $$
3.  **Perfect Plasticity:** The actual stress is capped by the yield surface:
    $$ \sigma = \min(\sigma_{unconstrained}, \sigma_y(T)) $$
    *(Note: The logic handles compression correctly by capping at $-\sigma_y$)*

From this capped stress, we derive the true elastic strain $\varepsilon_{el} = \sigma / E$ and the resultant plastic strain $\varepsilon_{pl}$.

## 4. Deformation Mapping

The displacement field is mechanistically mapped from the local strains ($\varepsilon_{el}, \varepsilon_{pl}, \varepsilon_{th}$) and structural boundary conditions (clamped edges at $x=0$ and $x=L$).

*   **Longitudinal Shrinkage ($u_x$):** The plastic and elastic strains pull material longitudinally towards the weld line. This shrinkage is maximal near the free regions of the plate and zero at the rigid clamps and symmetry plane.
*   **Transverse Expansion ($u_y$):** Driven by the thermal strain pushing material outward, scaling with lateral distance from the weld line.
*   **Angular Distortion ($u_z$):** The through-thickness temperature gradient causes differential expansion (the top surface is hotter than the bottom). This induces a bending moment proportional to $\varepsilon_{el} + \varepsilon_{pl}$ and $z$, resulting in the classic "butterfly" distortion of welded plates.

By driving the displacement directly from the yield-capped strain components, the resulting deformation field maintains the physical bounds and non-linearities expected in true welding processes.
