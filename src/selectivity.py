"""
Selectividad / interferencias (clause 7.2.2).

Dos enfoques habituales:

1. Efecto matriz: se comparan las pendientes de una calibración en disolvente
   y otra en matriz. Efecto matriz (%) = 100 * (S_matriz - S_disolvente) / S_disolvente.

2. Prueba de interferencia: mediciones pareadas con y sin interferente; se
   evalúa el cambio porcentual y una prueba t pareada.

Selectivity / interference evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .linearity import evaluate_linearity
from .stats_utils import t_ppf, t_sf_two_sided


@dataclass
class MatrixEffect:
    slope_solvent: float
    slope_matrix: float
    matrix_effect_pct: float

    def verdict(self, tol_pct: float = 5.0) -> str:
        return "SIN EFECTO MATRIZ" if abs(self.matrix_effect_pct) <= tol_pct else "EFECTO MATRIZ"


def matrix_effect(x, y_solvent, y_matrix) -> MatrixEffect:
    """Compara pendientes de calibración en disolvente vs. matriz."""
    s_sol = evaluate_linearity(x, y_solvent).slope
    s_mat = evaluate_linearity(x, y_matrix).slope
    if s_sol == 0:
        raise ValueError("La pendiente en disolvente es cero.")
    me = 100.0 * (s_mat - s_sol) / s_sol
    return MatrixEffect(slope_solvent=float(s_sol), slope_matrix=float(s_mat),
                        matrix_effect_pct=float(me))


@dataclass
class InterferenceTest:
    n: int
    mean_change_pct: float
    t_stat: float
    p_value: float
    alpha: float

    def significant(self) -> bool:
        return self.p_value < self.alpha

    def verdict(self) -> str:
        return "INTERFERENCIA SIGNIFICATIVA" if self.significant() else "SIN INTERFERENCIA SIGNIFICATIVA"


def interference_test(without, with_interferent, alpha: float = 0.05) -> InterferenceTest:
    """Prueba t pareada sobre mediciones con y sin interferente."""
    a = np.asarray(without, dtype=float)
    b = np.asarray(with_interferent, dtype=float)
    if a.size != b.size:
        raise ValueError("Las series pareadas deben tener igual longitud.")
    if a.size < 2:
        raise ValueError("Se requieren al menos 2 pares.")

    diff = b - a
    n = a.size
    mean_d = float(diff.mean())
    sd_d = float(diff.std(ddof=1))
    se = sd_d / np.sqrt(n)
    t_stat = mean_d / se if se > 0 else 0.0
    p = t_sf_two_sided(t_stat, n - 1) if se > 0 else 1.0
    mean_change = 100.0 * mean_d / a.mean() if a.mean() != 0 else float("nan")

    return InterferenceTest(n=n, mean_change_pct=float(mean_change),
                            t_stat=float(t_stat), p_value=float(p), alpha=alpha)
