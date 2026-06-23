"""
Utilidades estadísticas sin dependencias externas.

Implementa la distribución t de Student (CDF, función de supervivencia de dos
colas y cuantil) a partir de la función beta incompleta regularizada, para no
depender de SciPy. Esto mantiene la instalación liviana y portable.

Dependency-free Student's t distribution (CDF, two-sided SF, quantile).
"""

from __future__ import annotations

import math

__all__ = ["betai", "t_cdf", "t_sf_two_sided", "t_ppf"]

_MAXIT = 300
_EPS = 3.0e-14
_FPMIN = 1.0e-300


def _betacf(a: float, b: float, x: float) -> float:
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < _FPMIN:
        d = _FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, _MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < _FPMIN:
            d = _FPMIN
        c = 1.0 + aa / c
        if abs(c) < _FPMIN:
            c = _FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < _FPMIN:
            d = _FPMIN
        c = 1.0 + aa / c
        if abs(c) < _FPMIN:
            c = _FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < _EPS:
            break
    return h


def betai(a: float, b: float, x: float) -> float:
    """Función beta incompleta regularizada I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    bt = math.exp(lbeta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_cdf(t: float, df: float) -> float:
    """Función de distribución acumulada de la t de Student."""
    x = df / (df + t * t)
    half = 0.5 * betai(df / 2.0, 0.5, x)
    return 1.0 - half if t > 0 else half


def t_sf_two_sided(t: float, df: float) -> float:
    """Valor-p de dos colas: P(|T| > |t|)."""
    x = df / (df + t * t)
    return betai(df / 2.0, 0.5, x)


def t_ppf(q: float, df: float) -> float:
    """Cuantil (inversa de la CDF) por bisección. q en (0, 1)."""
    if not 0.0 < q < 1.0:
        raise ValueError("q debe estar en (0, 1).")
    lo, hi = -1.0e4, 1.0e4
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
