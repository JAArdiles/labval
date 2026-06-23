"""Pruebas del núcleo de cálculo (no requieren Streamlit)."""

import numpy as np

from src import (
    evaluate_linearity,
    detection_limits,
    repeatability,
    intermediate_precision,
    build_control_chart,
)


def test_linealidad_perfecta():
    x = [0, 1, 2, 3, 4, 5]
    y = [1, 3, 5, 7, 9, 11]          # y = 2x + 1
    res = evaluate_linearity(x, y)
    assert abs(res.slope - 2.0) < 1e-9
    assert abs(res.intercept - 1.0) < 1e-9
    assert res.r2 > 0.9999
    assert res.verdict() == "ACEPTA"


def test_lod_loq_positivos_y_ordenados():
    x = [0, 0.5, 1, 2, 5, 10]
    y = [0.01, 0.12, 0.24, 0.47, 1.20, 2.40]
    lim = detection_limits(evaluate_linearity(x, y))
    assert lim.lod > 0
    assert lim.loq > lim.lod
    assert abs(lim.loq / lim.lod - 10 / 3.3) < 1e-6


def test_repetibilidad_rsd():
    rep = repeatability([100, 101, 99, 100, 100])
    assert abs(rep.mean - 100) < 1e-9
    assert 0 < rep.rsd_pct < 2


def test_precision_intermedia_componentes():
    groups = {
        "d1": [10.0, 10.1, 9.9],
        "d2": [10.5, 10.6, 10.4],
        "d3": [9.5, 9.6, 9.4],
    }
    ip = intermediate_precision(groups)
    # con medias de grupo muy separadas, s_IP > s_r
    assert ip.s_intermediate >= ip.s_repeatability
    assert ip.n_groups == 3
    assert ip.n_total == 9


def test_carta_detecta_outlier():
    # Los límites se fijan desde una base validada (uso correcto): si se
    # estiman incluyendo el outlier, este queda enmascarado.
    baseline = [50, 50, 51, 49, 50, 50, 49, 51, 50, 50]
    cc_base = build_control_chart(baseline)
    serie = baseline + [80]                              # 80 = fuera de control
    cc = build_control_chart(serie, mean=cc_base.mean, sd=cc_base.sd)
    assert "1-3s" in cc.flags[-1]
    assert cc.n_flagged >= 1


# --- Módulos nuevos -------------------------------------------------------- #

def test_exactitud_detecta_sesgo():
    from src import evaluate_accuracy
    # media claramente distinta de la referencia
    r = evaluate_accuracy([52.0, 52.1, 51.9, 52.2, 52.0], reference=50.0)
    assert r.recovery_pct > 100
    assert r.bias > 0
    assert r.significant_bias() is True


def test_exactitud_sin_sesgo():
    from src import evaluate_accuracy
    r = evaluate_accuracy([50.1, 49.9, 50.0, 50.2, 49.8], reference=50.0)
    assert r.significant_bias() is False
    assert 99 < r.recovery_pct < 101


def test_rango_trabajo():
    from src import working_range
    x = [0, 0.5, 1, 2, 5, 10]
    y = [0.01, 0.12, 0.24, 0.47, 1.20, 2.40]
    wr = working_range(x, y)
    assert wr.linear_ok is True
    assert wr.upper == 10
    assert wr.lower > 0


def test_efecto_matriz():
    from src import matrix_effect
    x = [1, 2, 3, 4, 5]
    y_sol = [1, 2, 3, 4, 5]          # pendiente 1
    y_mat = [1.2, 2.4, 3.6, 4.8, 6.0]  # pendiente 1.2 -> +20%
    me = matrix_effect(x, y_sol, y_mat)
    assert abs(me.matrix_effect_pct - 20.0) < 1e-6


def test_robustez_lenth():
    from src import evaluate_robustness
    factors = {
        "A": [-1, 1, -1, 1, -1, 1, -1, 1],
        "B": [-1, -1, 1, 1, -1, -1, 1, 1],
        "C": [-1, -1, -1, -1, 1, 1, 1, 1],
        "D": [-1, 1, 1, -1, 1, -1, -1, 1],
    }
    # respuesta dominada por A
    y = [94.6, 105.0, 96.0, 105.6, 94.4, 104.0, 95.0, 105.4]
    res = evaluate_robustness(factors, y)
    assert res.ranked()[0][0] == "A"
    assert res.significant["A"] is True


def test_incertidumbre_combina():
    from src import UncertaintyComponent, combine_uncertainty
    comps = [
        UncertaintyComponent("Repetibilidad", 0.30, "normal"),
        UncertaintyComponent("Calibracion", 0.20, "normal_k2"),
        UncertaintyComponent("Volumetrico", 0.10, "rectangular"),
    ]
    b = combine_uncertainty(comps, k=2.0)
    # u_c = sqrt(0.30^2 + 0.10^2 + (0.10/sqrt3)^2)
    import math
    expected = math.sqrt(0.30**2 + 0.10**2 + (0.10/math.sqrt(3))**2)
    assert abs(b.u_combined - expected) < 1e-9
    assert abs(b.u_expanded - 2*expected) < 1e-9
    assert abs(sum(b.contributions.values()) - 100.0) < 1e-6


# --- Consejos e informe ---------------------------------------------------- #

def test_advice_niveles_validos():
    from src import (evaluate_linearity, advise_linearity,
                     evaluate_accuracy, advise_accuracy)
    x = [0, 1, 2, 5, 10]; y = [0.01, 0.25, 0.5, 1.25, 2.5]
    tips = advise_linearity(evaluate_linearity(x, y), x)
    assert tips and all(t.level in {"ok", "info", "warn", "bad"} for t in tips)
    r = evaluate_accuracy([52, 52.1, 51.9, 52, 52.2], 50.0)
    at = advise_accuracy(r)
    assert any(t.level == "bad" for t in at)  # sesgo significativo


def test_build_sections_desde_csv():
    import pandas as pd
    from pathlib import Path
    from src import build_sections
    d = Path(__file__).resolve().parent.parent / "data"
    sheets = {
        "calibracion": pd.read_csv(d / "ejemplo_calibracion.csv"),
        "exactitud": pd.read_csv(d / "ejemplo_exactitud.csv"),
        "precision": pd.read_csv(d / "ejemplo_precision.csv"),
        "robustez": pd.read_csv(d / "ejemplo_robustez.csv"),
        "incertidumbre": pd.read_csv(d / "ejemplo_incertidumbre.csv"),
        "qc": pd.read_csv(d / "ejemplo_qc.csv"),
    }
    secs = build_sections(sheets, {"referencia_exactitud": 50})
    assert len(secs) >= 6
    assert all(s.titulo and s.clausula for s in secs)


def test_render_pdf_guarda_o_pide_fpdf():
    from src import build_sections, render_pdf
    secs = build_sections({}, {})  # sin datos -> lista vacía
    try:
        out = render_pdf({"metodo": "X"}, secs)
        assert isinstance(out, (bytes, bytearray)) and len(out) > 100
    except RuntimeError as e:
        assert "fpdf2" in str(e)  # entorno sin fpdf2: mensaje claro


if __name__ == "__main__":
    import sys
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as e:
                failures += 1
                print(f"FAIL {name}: {e}")
            except Exception as e:  # noqa: BLE001
                failures += 1
                print(f"ERROR {name}: {e!r}")
    print(f"\n{'TODO OK' if not failures else str(failures)+' fallo(s)'}")
    sys.exit(1 if failures else 0)
