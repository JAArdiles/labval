"""
Linealidad y curva de calibración.

Evalúa la relación lineal entre concentración (x) y señal (y) de un método
analítico, entregando los parámetros que pide ISO/IEC 17025 e ICH Q2(R1):
pendiente, intercepto, coeficiente de determinación (R²), desviación estándar
residual (Sy/x) y errores estándar de los coeficientes.

Linearity / calibration regression for analytical method validation.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class LinearityResult:
    n: int
    slope: float
    intercept: float
    r2: float
    r: float
    syx: float                 # desviación estándar residual (Sy/x)
    slope_se: float
    intercept_se: float
    fitted: np.ndarray = field(repr=False)
    residuals: np.ndarray = field(repr=False)

    def verdict(self, r2_min: float = 0.995) -> str:
        """Criterio de aceptación típico para linealidad."""
        return "ACEPTA" if self.r2 >= r2_min else "REVISAR"


def evaluate_linearity(x, y) -> LinearityResult:
    """Ajuste de mínimos cuadrados ordinarios y métricas de validación.

    Parameters
    ----------
    x : array-like
        Concentraciones (nivel del estándar).
    y : array-like
        Señal instrumental medida.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if x.size != y.size:
        raise ValueError("x e y deben tener la misma longitud.")
    n = x.size
    if n < 3:
        raise ValueError("Se requieren al menos 3 puntos de calibración.")

    mx, my = x.mean(), y.mean()
    sxx = np.sum((x - mx) ** 2)
    sxy = np.sum((x - mx) * (y - my))
    syy = np.sum((y - my) ** 2)

    if sxx == 0:
        raise ValueError("Todas las concentraciones son iguales; no hay rango.")

    slope = sxy / sxx
    intercept = my - slope * mx
    fitted = intercept + slope * x
    residuals = y - fitted

    sse = float(np.sum(residuals ** 2))
    syx = np.sqrt(sse / (n - 2))            # desviación estándar residual
    r2 = 1.0 - sse / syy if syy > 0 else 1.0
    r = np.sign(slope) * np.sqrt(max(r2, 0.0))

    slope_se = syx / np.sqrt(sxx)
    intercept_se = syx * np.sqrt(1.0 / n + mx ** 2 / sxx)

    return LinearityResult(
        n=n,
        slope=float(slope),
        intercept=float(intercept),
        r2=float(r2),
        r=float(r),
        syx=float(syx),
        slope_se=float(slope_se),
        intercept_se=float(intercept_se),
        fitted=fitted,
        residuals=residuals,
    )
