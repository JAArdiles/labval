"""
Rango de trabajo (clause 7.2.2).

El rango de trabajo validado se define combinando:
  - Extremo inferior: el límite de cuantificación (LOQ).
  - Extremo superior: el nivel de calibración más alto evaluado, siempre que
    la linealidad se mantenga (R^2 por sobre el criterio de aceptación).

Working range derived from calibration linearity and LOQ.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .linearity import evaluate_linearity
from .detection_limits import detection_limits


@dataclass
class WorkingRange:
    lower: float        # = LOQ
    upper: float        # nivel máximo evaluado
    r2: float
    linear_ok: bool
    loq: float

    def verdict(self) -> str:
        return "RANGO VÁLIDO" if self.linear_ok else "LINEALIDAD INSUFICIENTE"


def working_range(x, y, r2_min: float = 0.995) -> WorkingRange:
    """Determina el rango de trabajo a partir de datos de calibración."""
    res = evaluate_linearity(x, y)
    lim = detection_limits(res)
    upper = float(np.max(np.asarray(x, dtype=float)))
    return WorkingRange(
        lower=lim.loq,
        upper=upper,
        r2=res.r2,
        linear_ok=res.r2 >= r2_min,
        loq=lim.loq,
    )
