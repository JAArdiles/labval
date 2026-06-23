"""
Robustez (clause 7.2.2).

Se introducen variaciones deliberadas y pequeñas en factores del método
(temperatura, pH, flujo, etc.) según un diseño de dos niveles codificado en
-1 / +1. Para cada factor se estima el efecto:

    efecto_j = media(respuestas con factor en +1) - media(respuestas en -1)

Como los diseños de robustez suelen ser no replicados, la significación se
evalúa con el método de Lenth (pseudo-error estándar PSE y margen de error ME),
que no requiere réplicas.

Robustness via two-level factor effects and Lenth's method.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .stats_utils import t_ppf


@dataclass
class RobustnessResult:
    effects: dict[str, float]
    pse: float                          # pseudo-error estándar de Lenth
    margin_error: float                 # ME (significación individual)
    sim_margin_error: float             # SME (significación simultánea)
    significant: dict[str, bool] = field(default_factory=dict)

    def ranked(self) -> list[tuple[str, float]]:
        """Factores ordenados por magnitud del efecto (descendente)."""
        return sorted(self.effects.items(), key=lambda kv: abs(kv[1]), reverse=True)


def factor_effects(factors: dict[str, list], response) -> dict[str, float]:
    """Calcula el efecto de cada factor en un diseño codificado -1/+1."""
    y = np.asarray(response, dtype=float)
    effects: dict[str, float] = {}
    for name, levels in factors.items():
        lv = np.asarray(levels, dtype=float)
        hi = y[lv > 0]
        lo = y[lv < 0]
        if hi.size == 0 or lo.size == 0:
            raise ValueError(f"El factor '{name}' debe tener niveles +1 y -1.")
        effects[name] = float(hi.mean() - lo.mean())
    return effects


def lenth_analysis(effects: dict[str, float], alpha: float = 0.05) -> RobustnessResult:
    """Aplica el método de Lenth para significación de efectos."""
    names = list(effects.keys())
    vals = np.array([effects[k] for k in names], dtype=float)
    m = vals.size
    if m < 3:
        raise ValueError("Se requieren al menos 3 efectos para el método de Lenth.")

    abs_e = np.abs(vals)
    s0 = 1.5 * float(np.median(abs_e))
    kept = abs_e[abs_e < 2.5 * s0]
    pse = 1.5 * float(np.median(kept)) if kept.size > 0 else 1.5 * float(np.median(abs_e))

    d = m / 3.0
    me = float(t_ppf(1.0 - alpha / 2.0, d) * pse)
    gamma = (1.0 + (1.0 - alpha) ** (1.0 / m)) / 2.0
    sme = float(t_ppf(gamma, d) * pse)

    sig = {k: bool(abs(effects[k]) > me) for k in names}
    return RobustnessResult(effects=dict(effects), pse=float(pse),
                            margin_error=float(me), sim_margin_error=float(sme),
                            significant=sig)


def evaluate_robustness(factors: dict[str, list], response,
                        alpha: float = 0.05) -> RobustnessResult:
    """Atajo: efectos + análisis de Lenth en un paso."""
    return lenth_analysis(factor_effects(factors, response), alpha=alpha)
