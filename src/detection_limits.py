"""
Límites de detección (LOD) y cuantificación (LOQ).

Estimación a partir de la curva de calibración según ICH Q2(R1):

    LOD = 3.3 * sigma / S
    LOQ = 10  * sigma / S

donde S es la pendiente de la calibración y sigma una estimación de la
dispersión. Aquí se usa la desviación estándar residual (Sy/x) de la regresión,
que es uno de los estimadores aceptados y trazable a la propia curva.

Detection (LOD) and quantification (LOQ) limits from the calibration curve.
"""

from __future__ import annotations

from dataclasses import dataclass

from .linearity import LinearityResult, evaluate_linearity


@dataclass
class DetectionLimits:
    sigma: float        # estimador de dispersión usado (Sy/x)
    slope: float
    lod: float          # en unidades de concentración
    loq: float          # en unidades de concentración


def detection_limits(result: LinearityResult,
                     lod_factor: float = 3.3,
                     loq_factor: float = 10.0) -> DetectionLimits:
    """Calcula LOD y LOQ a partir de un LinearityResult."""
    if result.slope == 0:
        raise ValueError("La pendiente es cero; no se pueden estimar límites.")

    sigma = result.syx
    slope = abs(result.slope)
    lod = lod_factor * sigma / slope
    loq = loq_factor * sigma / slope
    return DetectionLimits(sigma=sigma, slope=slope, lod=lod, loq=loq)


def detection_limits_from_data(x, y, **kwargs) -> DetectionLimits:
    """Atajo: ajusta la calibración y calcula los límites en un paso."""
    return detection_limits(evaluate_linearity(x, y), **kwargs)
