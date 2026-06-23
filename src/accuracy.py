"""
Exactitud / veracidad y sesgo (clause 7.2.2).

Compara la media de mediciones de un material de referencia (o muestra
fortificada) contra un valor de referencia conocido:
  - Recuperación (%) = 100 * media / referencia
  - Sesgo = media - referencia ; sesgo relativo (%)
  - Prueba t de una muestra: ¿el sesgo es estadísticamente significativo?
  - Intervalo de confianza de la media.

Accuracy / trueness and bias for method validation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .stats_utils import t_ppf, t_sf_two_sided


@dataclass
class AccuracyResult:
    n: int
    mean: float
    sd: float
    reference: float
    bias: float
    bias_pct: float
    recovery_pct: float
    t_stat: float
    p_value: float
    ci_low: float
    ci_high: float
    alpha: float

    def significant_bias(self) -> bool:
        """True si el sesgo es estadísticamente significativo."""
        return self.p_value < self.alpha

    def verdict(self) -> str:
        return "SESGO SIGNIFICATIVO" if self.significant_bias() else "SIN SESGO SIGNIFICATIVO"


def evaluate_accuracy(values, reference: float, alpha: float = 0.05) -> AccuracyResult:
    """Evalúa exactitud frente a un valor de referencia.

    Parameters
    ----------
    values : array-like
        Réplicas medidas del material de referencia / muestra fortificada.
    reference : float
        Valor de referencia certificado o valor verdadero.
    alpha : float
        Nivel de significación de la prueba t (por defecto 0.05).
    """
    v = np.asarray(values, dtype=float)
    if v.size < 2:
        raise ValueError("Se requieren al menos 2 réplicas.")
    if reference == 0:
        raise ValueError("El valor de referencia no puede ser cero.")

    n = v.size
    mean = float(v.mean())
    sd = float(v.std(ddof=1))
    se = sd / np.sqrt(n)

    bias = mean - reference
    bias_pct = 100.0 * bias / reference
    recovery_pct = 100.0 * mean / reference

    t_stat = bias / se if se > 0 else 0.0
    p_value = t_sf_two_sided(t_stat, n - 1) if se > 0 else 1.0
    tcrit = t_ppf(1.0 - alpha / 2.0, n - 1)
    ci_low = mean - tcrit * se
    ci_high = mean + tcrit * se

    return AccuracyResult(
        n=n, mean=mean, sd=sd, reference=float(reference),
        bias=bias, bias_pct=bias_pct, recovery_pct=recovery_pct,
        t_stat=float(t_stat), p_value=float(p_value),
        ci_low=float(ci_low), ci_high=float(ci_high), alpha=alpha,
    )
