"""
Incertidumbre de medición (clause 7.6).

Presupuesto de incertidumbre tipo GUM / Eurachem (enfoque "bottom-up"):
cada fuente se convierte a incertidumbre estándar según su distribución y se
combinan en cuadratura. La incertidumbre expandida es U = k * u_c.

Distribuciones y divisores:
  - normal      : el valor entregado YA es u estándar (divisor 1)
  - normal_k2   : el valor es U expandida con k=2 (divisor 2)
  - rectangular : divisor sqrt(3)
  - triangular  : divisor sqrt(6)

Measurement uncertainty budget (GUM / Eurachem, bottom-up).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import sqrt

_DIVISORS = {
    "normal": 1.0,
    "normal_k2": 2.0,
    "rectangular": sqrt(3.0),
    "triangular": sqrt(6.0),
}


@dataclass
class UncertaintyComponent:
    name: str
    value: float            # magnitud de la fuente (semi-rango o u, según dist.)
    distribution: str       # clave de _DIVISORS
    sensitivity: float = 1.0  # coeficiente de sensibilidad c_i

    def standard_uncertainty(self) -> float:
        dist = self.distribution.lower()
        if dist not in _DIVISORS:
            raise ValueError(f"Distribución no reconocida: {self.distribution}")
        return abs(self.sensitivity) * self.value / _DIVISORS[dist]


@dataclass
class UncertaintyBudget:
    components: list[UncertaintyComponent]
    u_combined: float
    k: float
    u_expanded: float
    contributions: dict[str, float] = field(default_factory=dict)  # % por fuente

    def verdict(self) -> str:
        return f"U = {self.u_expanded:.4g} (k = {self.k:g})"


def combine_uncertainty(components: list[UncertaintyComponent],
                        k: float = 2.0) -> UncertaintyBudget:
    """Combina componentes en cuadratura y calcula U expandida."""
    if not components:
        raise ValueError("Se requiere al menos una componente.")

    u_each = {c.name: c.standard_uncertainty() for c in components}
    u_c = sqrt(sum(u ** 2 for u in u_each.values()))
    contributions = (
        {name: 100.0 * (u ** 2) / (u_c ** 2) for name, u in u_each.items()}
        if u_c > 0 else {name: 0.0 for name in u_each}
    )
    return UncertaintyBudget(
        components=list(components),
        u_combined=u_c,
        k=k,
        u_expanded=k * u_c,
        contributions=contributions,
    )
