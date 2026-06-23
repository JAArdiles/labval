"""
Precisión: repetibilidad y precisión intermedia.

- Repetibilidad: dispersión de réplicas medidas en condiciones idénticas
  (mismo día, mismo analista, mismo equipo).
- Precisión intermedia: incorpora la variación entre grupos (p. ej. días),
  estimada con un ANOVA de un factor y componentes de varianza, en línea con
  el enfoque de ISO 5725 / Eurachem.

Precision (repeatability and intermediate precision) for method validation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class RepeatabilityResult:
    n: int
    mean: float
    sd: float
    rsd_pct: float


def repeatability(values) -> RepeatabilityResult:
    """RSD% de un conjunto de réplicas (condiciones de repetibilidad)."""
    v = np.asarray(values, dtype=float)
    if v.size < 2:
        raise ValueError("Se requieren al menos 2 réplicas.")
    mean = float(v.mean())
    sd = float(v.std(ddof=1))
    rsd = 100.0 * sd / mean if mean != 0 else float("nan")
    return RepeatabilityResult(n=v.size, mean=mean, sd=sd, rsd_pct=rsd)


@dataclass
class IntermediatePrecisionResult:
    grand_mean: float
    s_repeatability: float          # s_r  (within-group)
    s_between: float                # componente entre grupos (s_L)
    s_intermediate: float           # s_IP = sqrt(s_r^2 + s_L^2)
    rsd_repeatability_pct: float
    rsd_intermediate_pct: float
    n_groups: int
    n_total: int


def intermediate_precision(groups: dict[str, list[float]]) -> IntermediatePrecisionResult:
    """ANOVA de un factor + componentes de varianza.

    Parameters
    ----------
    groups : dict
        Diccionario {grupo: [valores]} (p. ej. {"Dia 1": [...], "Dia 2": [...]}).
    """
    labels = [k for k, v in groups.items() if len(v) > 0]
    data = [np.asarray(groups[k], dtype=float) for k in labels]

    g = len(data)
    if g < 2:
        raise ValueError("Se requieren al menos 2 grupos.")

    n_total = int(sum(d.size for d in data))
    all_values = np.concatenate(data)
    grand_mean = float(all_values.mean())

    group_means = np.array([d.mean() for d in data])
    group_sizes = np.array([d.size for d in data], dtype=float)

    ss_between = float(np.sum(group_sizes * (group_means - grand_mean) ** 2))
    ss_within = float(sum(np.sum((d - d.mean()) ** 2) for d in data))

    ms_between = ss_between / (g - 1)
    ms_within = ss_within / (n_total - g) if n_total > g else 0.0

    # n0: tamaño efectivo de grupo (corrige desbalance)
    n0 = (n_total - np.sum(group_sizes ** 2) / n_total) / (g - 1)

    var_within = ms_within
    var_between = max((ms_between - ms_within) / n0, 0.0) if n0 > 0 else 0.0

    s_r = np.sqrt(var_within)
    s_l = np.sqrt(var_between)
    s_ip = np.sqrt(var_within + var_between)

    rsd_r = 100.0 * s_r / grand_mean if grand_mean else float("nan")
    rsd_ip = 100.0 * s_ip / grand_mean if grand_mean else float("nan")

    return IntermediatePrecisionResult(
        grand_mean=grand_mean,
        s_repeatability=float(s_r),
        s_between=float(s_l),
        s_intermediate=float(s_ip),
        rsd_repeatability_pct=float(rsd_r),
        rsd_intermediate_pct=float(rsd_ip),
        n_groups=g,
        n_total=n_total,
    )
