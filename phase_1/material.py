"""
Material properties for Mild Steel (AISI 1018 / S275).

Provides thermomechanical properties needed by the temperature solver,
thermal strain computation, and deformation model.  All values are for
low-carbon structural steel at the reference temperature unless
otherwise noted.

Temperature-dependent properties:
  - Coefficient of thermal expansion  α(T)
  - Yield stress  σ_y(T)
"""


class MildSteel:
    """
    Thermomechanical properties of Mild Steel (AISI 1018 / S275).

    Attributes:
        name:       Human-readable material identifier for dataset export.
        k:          Thermal conductivity [W/(m·K)]
        c_p:        Specific heat capacity [J/(kg·K)]
        rho:        Density [kg/m³]
        T_melt:     Solidus temperature [K]  (~1500 °C)
        T0:         Reference / ambient temperature [K]
        E:          Young's modulus [Pa]
        nu:         Poisson's ratio [-]
        sigma_y_0:  Room-temperature yield stress [Pa]
    """

    name = "mild_steel"

    # ── Thermal properties ────────────────────────────────────────────────
    k = 40.0            # W/(m·K)
    c_p = 600.0         # J/(kg·K)
    rho = 7850.0        # kg/m³
    T_melt = 1773.15    # K  (≈ 1500 °C)
    T0 = 293.15         # K  (≈ 20 °C)

    # ── Mechanical properties ─────────────────────────────────────────────
    E = 200e9           # Pa  (200 GPa)
    nu = 0.3            # Poisson's ratio
    sigma_y_0 = 275e6   # Pa  (275 MPa — S275 grade)

    # ── CTE model coefficients ────────────────────────────────────────────
    # α(T) = _cte_a + _cte_b × (T − T₀)   [1/K]
    _cte_a = 1.2e-5     # base CTE at room temperature
    _cte_b = 0.5e-8     # linear increase with temperature

    @staticmethod
    def alpha():
        """Thermal diffusivity  α = k / (ρ · Cₚ)  [m²/s]."""
        return MildSteel.k / (MildSteel.rho * MildSteel.c_p)

    @staticmethod
    def cte(T):
        """
        Instantaneous coefficient of thermal expansion at temperature T  [1/K].

            α(T) = 1.2×10⁻⁵ + 0.5×10⁻⁸ × (T − T₀)

        Gives ~12 µε/K at room temperature, ~19 µε/K near melting.
        """
        return MildSteel._cte_a + MildSteel._cte_b * (T - MildSteel.T0)

    @staticmethod
    def integrated_thermal_strain(T):
        """
        Thermal strain computed by integrating α(T) over the temperature
        rise from T₀ to T:

            ε_th = ∫_{T₀}^{T} α(T') dT'
                 = a·ΔT + (b/2)·ΔT²

        This is more accurate than ε = α(T)·ΔT, especially at high
        temperatures where α varies significantly.

        Args:
            T: Temperature [K].

        Returns:
            Integrated thermal strain [-] (dimensionless).
        """
        delta_T = max(T - MildSteel.T0, 0.0)
        a = MildSteel._cte_a
        b = MildSteel._cte_b
        return a * delta_T + (b / 2.0) * delta_T ** 2

    @staticmethod
    def yield_stress(T):
        """
        Temperature-dependent yield stress [Pa].

        Linear reduction from σ_y₀ at room temperature to zero at T_melt.
        This captures the key behaviour: steel softens dramatically above
        ~600 °C and has near-zero strength at the solidus.

            σ_y(T) = σ_y₀ × max(0,  1 − (T − T₀) / (T_melt − T₀))

        Args:
            T: Temperature [K].

        Returns:
            Yield stress [Pa].
        """
        if T >= MildSteel.T_melt:
            return 0.0
        ratio = max(0.0, 1.0 - (T - MildSteel.T0) / (MildSteel.T_melt - MildSteel.T0))
        return MildSteel.sigma_y_0 * ratio

    # Keep backward-compatible alias
    beta = cte
