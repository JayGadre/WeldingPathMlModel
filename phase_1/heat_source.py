"""
Heat source model for the welding process.

Encapsulates welding arc parameters (voltage, current, efficiency, speed)
and derived quantities (effective power, heat input per unit length).
"""


class WeldingArc:
    """
    Represents the welding arc as a moving point heat source.

    The effective thermal power delivered to the workpiece is:
        Q = η × V × I

    The heat input per unit length of weld is:
        H = Q / v   [J/m]
    """

    def __init__(self, voltage: float, current: float,
                 efficiency: float, speed: float):
        """
        Initialise the welding arc.

        Args:
            voltage:    Welding voltage [V]
            current:    Welding current [A]
            efficiency: Arc thermal efficiency η ∈ [0, 1]
            speed:      Travel speed [m/s]
        """
        self.voltage = voltage
        self.current = current
        self.efficiency = efficiency
        self.speed = speed

    @property
    def power(self) -> float:
        """Effective heat input power  Q = η·V·I  [W]."""
        return self.efficiency * self.voltage * self.current

    @property
    def heat_input(self) -> float:
        """Heat input per unit weld length  H = Q / v  [J/m]."""
        return self.power / self.speed

    @property
    def gross_power(self) -> float:
        """Gross (electrical) arc power  P = V·I  [W]."""
        return self.voltage * self.current
