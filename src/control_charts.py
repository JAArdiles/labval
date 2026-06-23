"""
Cartas de control de calidad (Shewhart de valores individuales).

Aplica reglas de Westgard frecuentes en laboratorios para el control continuo
de muestras de control / QC:
  - 1-3s : un punto fuera de +/- 3 SD  (rechazo)
  - 2-2s : dos puntos consecutivos fuera del mismo +/- 2 SD
  - 4-1s : cuatro consecutivos fuera del mismo +/- 1 SD
  - 10x  : diez consecutivos al mismo lado de la media

QC control charts (Shewhart) with common Westgard rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class ControlChart:
    mean: float
    sd: float
    ucl: float                      # +3 SD
    lcl: float                      # -3 SD
    uwl: float                      # +2 SD (warning)
    lwl: float                      # -2 SD
    values: np.ndarray = field(repr=False)
    flags: list[str] = field(default_factory=list, repr=False)

    @property
    def n_flagged(self) -> int:
        return sum(1 for f in self.flags if f)


def build_control_chart(values, mean=None, sd=None) -> ControlChart:
    """Construye la carta y evalúa las reglas de Westgard.

    Si no se entregan `mean` y `sd`, se estiman de los propios datos (modo
    de establecimiento de límites). En producción conviene fijarlos a partir
    de un periodo base validado.
    """
    v = np.asarray(values, dtype=float)
    if v.size < 2:
        raise ValueError("Se requieren al menos 2 mediciones.")

    m = float(v.mean()) if mean is None else float(mean)
    s = float(v.std(ddof=1)) if sd is None else float(sd)

    z = (v - m) / s if s > 0 else np.zeros_like(v)
    flags: list[str] = [""] * v.size

    for i in range(v.size):
        rules = []
        # 1-3s
        if abs(z[i]) > 3:
            rules.append("1-3s")
        # 2-2s
        if i >= 1 and z[i] > 2 and z[i - 1] > 2:
            rules.append("2-2s")
        if i >= 1 and z[i] < -2 and z[i - 1] < -2:
            rules.append("2-2s")
        # 4-1s
        if i >= 3 and all(z[i - k] > 1 for k in range(4)):
            rules.append("4-1s")
        if i >= 3 and all(z[i - k] < -1 for k in range(4)):
            rules.append("4-1s")
        # 10x (mismo lado de la media)
        if i >= 9 and (all(z[i - k] > 0 for k in range(10))
                       or all(z[i - k] < 0 for k in range(10))):
            rules.append("10x")
        flags[i] = ", ".join(rules)

    return ControlChart(
        mean=m, sd=s,
        ucl=m + 3 * s, lcl=m - 3 * s,
        uwl=m + 2 * s, lwl=m - 2 * s,
        values=v, flags=flags,
    )
