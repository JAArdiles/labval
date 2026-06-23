"""
Recomendaciones automáticas según los resultados de cada módulo.

Cada función recibe el/los objeto(s) de resultado y devuelve una lista de
consejos (Tip) con un nivel: "ok", "info", "warn" o "bad". La interfaz los
muestra como avisos de color; el informe PDF los incorpora por característica.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

__all__ = [
    "Tip", "advise_linearity", "advise_detection", "advise_accuracy",
    "advise_precision", "advise_matrix", "advise_interference",
    "advise_robustness", "advise_uncertainty", "advise_control",
]


@dataclass
class Tip:
    level: str   # "ok" | "info" | "warn" | "bad"
    text: str


def advise_linearity(res, x=None) -> list[Tip]:
    tips: list[Tip] = []
    if res.r2 >= 0.999:
        tips.append(Tip("ok", "Excelente linealidad (R² ≥ 0.999)."))
    elif res.r2 >= 0.995:
        tips.append(Tip("ok", "Linealidad aceptable (R² ≥ 0.995)."))
    else:
        tips.append(Tip("bad",
            "R² < 0.995: revisa valores atípicos, curvatura en los extremos "
            "del rango o considera regresión ponderada o acotar el rango."))
    # Patrón de curvatura en los residuos
    if x is not None:
        xv = np.asarray(x, dtype=float)
        r = np.asarray(res.residuals, dtype=float)
        if xv.size >= 5 and np.std(r) > 0:
            z = (xv - xv.mean()) ** 2
            if np.std(z) > 0:
                corr = float(np.corrcoef(z, r)[0, 1])
                if abs(corr) > 0.6:
                    tips.append(Tip("warn",
                        "Los residuos muestran un patrón sistemático (posible "
                        "curvatura): evalúa un modelo cuadrático o reduce el rango."))
    return tips


def advise_detection(lim, x=None) -> list[Tip]:
    tips: list[Tip] = []
    if x is not None:
        xv = np.asarray(x, dtype=float)
        nz = xv[xv > 0]
        if nz.size and lim.loq > nz.min():
            tips.append(Tip("warn",
                "El LOQ queda por sobre tu nivel de calibración más bajo: "
                "agrega estándares por debajo para cubrir el LOQ."))
        else:
            tips.append(Tip("ok", "El LOQ está cubierto por el rango de calibración."))
    if lim.loq <= 0 or lim.lod <= 0:
        tips.append(Tip("bad", "LOD/LOQ no válidos: revisa la pendiente y la dispersión."))
    return tips


def advise_accuracy(r) -> list[Tip]:
    tips: list[Tip] = []
    if r.significant_bias():
        tips.append(Tip("bad",
            "Sesgo estadísticamente significativo (p < α): verifica la "
            "calibración y el estándar, usa material matrizado o aplica un "
            "factor de recuperación documentado."))
    else:
        tips.append(Tip("ok", "Sin sesgo significativo frente a la referencia."))
    if r.recovery_pct < 90 or r.recovery_pct > 110:
        direccion = "baja" if r.recovery_pct < 100 else "alta"
        tips.append(Tip("warn",
            f"Recuperación {direccion} ({r.recovery_pct:.1f} %): revisa "
            "preparación de muestra, pérdidas/contaminación o efecto matriz."))
    return tips


def advise_precision(ip) -> list[Tip]:
    tips: list[Tip] = []
    if ip.s_between > ip.s_repeatability and ip.s_repeatability > 0:
        tips.append(Tip("warn",
            "La variación entre días/series supera la repetibilidad: investiga "
            "deriva del equipo, recalibración diaria, analista o lote de reactivos."))
    else:
        tips.append(Tip("ok",
            "La repetibilidad domina sobre la variación entre series (esperable)."))
    if ip.rsd_intermediate_pct > 0 and ip.rsd_intermediate_pct > 2 * max(ip.rsd_repeatability_pct, 1e-9):
        tips.append(Tip("info",
            "La precisión intermedia duplica a la repetibilidad: hay una fuente "
            "de variación día/serie que conviene caracterizar."))
    return tips


def advise_matrix(me, tol_pct: float = 5.0) -> list[Tip]:
    if abs(me.matrix_effect_pct) <= tol_pct:
        return [Tip("ok", f"Efecto matriz dentro de tolerancia (±{tol_pct:g} %).")]
    return [Tip("warn",
        f"Efecto matriz de {me.matrix_effect_pct:+.1f} %: usa calibración "
        "matrizada o adición de estándar para corregirlo.")]


def advise_interference(it) -> list[Tip]:
    if it.significant():
        return [Tip("bad",
            "Interferencia significativa: mejora la limpieza/separación de la "
            "muestra o ajusta las condiciones del método.")]
    return [Tip("ok", "Sin interferencia significativa detectada.")]


def advise_robustness(res) -> list[Tip]:
    sig = [k for k, v in res.significant.items() if v]
    if not sig:
        return [Tip("ok",
            "Método robusto frente a las variaciones evaluadas.")]
    return [Tip("warn",
        "Factores con efecto significativo: " + ", ".join(sig) +
        ". Defínelos con tolerancias estrictas en el procedimiento y "
        "especifica sus rangos operativos.")]


def advise_uncertainty(budget) -> list[Tip]:
    tips: list[Tip] = []
    if budget.contributions:
        top, pct = max(budget.contributions.items(), key=lambda kv: kv[1])
        if pct >= 50:
            tips.append(Tip("info",
                f"La fuente «{top}» domina el presupuesto ({pct:.0f} %): "
                "enfoca cualquier mejora ahí; el resto aporta poco."))
        else:
            tips.append(Tip("ok",
                "Ninguna fuente domina en exceso; el presupuesto está balanceado."))
    return tips


def advise_control(cc) -> list[Tip]:
    tips: list[Tip] = []
    rules = {f for f in cc.flags if f}
    if not rules:
        tips.append(Tip("ok", "Proceso bajo control: sin alarmas de Westgard."))
        return tips
    if any("1_3s" in r or "1-3s" in r for r in rules):
        tips.append(Tip("bad",
            "Regla 1-3s: punto fuera de ±3 SD (error aleatorio grande): "
            "repite el control y revisa la corrida."))
    if any("2_2s" in r or "2-2s" in r or "4_1s" in r or "4-1s" in r for r in rules):
        tips.append(Tip("warn",
            "Patrón sistemático (2-2s / 4-1s): sugiere sesgo o deriva; revisa "
            "calibración, reactivos o el estándar de control."))
    if any("10" in r for r in rules):
        tips.append(Tip("warn",
            "Tendencia (10x al mismo lado): deriva progresiva; programa "
            "recalibración o cambio de reactivo."))
    return tips
