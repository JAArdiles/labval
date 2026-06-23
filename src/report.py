"""
Informe de validación (clauses 7.5 registros técnicos / 7.8 informe).

`build_sections` ejecuta todos los módulos para los que haya datos y arma el
contenido del informe (función pura, sin dependencias de PDF). `render_pdf`
toma ese contenido y produce el PDF con fpdf2 (importado de forma diferida).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import (
    evaluate_linearity, detection_limits, working_range,
    repeatability, intermediate_precision, evaluate_accuracy,
    matrix_effect, interference_test, evaluate_robustness,
    UncertaintyComponent, combine_uncertainty, build_control_chart,
)
from .advice import (
    Tip, advise_linearity, advise_detection, advise_accuracy,
    advise_precision, advise_matrix, advise_interference,
    advise_robustness, advise_uncertainty, advise_control,
)

__all__ = ["Section", "build_sections", "render_pdf"]


@dataclass
class Section:
    titulo: str
    clausula: str
    filas: list[tuple[str, str]] = field(default_factory=list)
    veredicto: tuple[str, str] | None = None   # (level, text)
    tips: list[Tip] = field(default_factory=list)


def _g(sheets, *names):
    """Devuelve la primera hoja que exista (DataFrame) o None."""
    for n in names:
        if n in sheets and sheets[n] is not None and not sheets[n].empty:
            return sheets[n]
    return None


def build_sections(sheets: dict, params: dict | None = None) -> list[Section]:
    """Construye las secciones del informe a partir de las hojas disponibles."""
    params = params or {}
    ref = float(params.get("referencia_exactitud", 50.0))
    alpha = float(params.get("alpha", 0.05))
    kcov = float(params.get("k_cobertura", 2.0))
    r2_min = float(params.get("r2_min", 0.995))

    sections: list[Section] = []

    # Linealidad y rango
    df = _g(sheets, "calibracion")
    if df is not None and df.shape[1] >= 2:
        x, y = df.iloc[:, 0], df.iloc[:, 1]
        res = evaluate_linearity(x, y)
        wr = working_range(x, y, r2_min=r2_min)
        sections.append(Section(
            "Linealidad y rango de trabajo", "7.2.2",
            [("R²", f"{res.r2:.5f}"), ("Pendiente", f"{res.slope:.4g}"),
             ("Intercepto", f"{res.intercept:.4g}"),
             ("Rango", f"{wr.lower:.3g} a {wr.upper:.3g}")],
            ("ok" if res.r2 >= r2_min else "warn", res.verdict(r2_min)),
            advise_linearity(res, x),
        ))
        lim = detection_limits(res)
        sections.append(Section(
            "Límite de detección y cuantificación", "7.2.2",
            [("LOD", f"{lim.lod:.4g}"), ("LOQ", f"{lim.loq:.4g}"),
             ("sigma residual", f"{lim.sigma:.4g}")],
            None, advise_detection(lim, x),
        ))

    # Exactitud
    df = _g(sheets, "exactitud")
    if df is not None and df.shape[1] >= 1:
        r = evaluate_accuracy(df.iloc[:, 0], ref, alpha=alpha)
        sections.append(Section(
            "Exactitud / veracidad y sesgo", "7.2.2",
            [("Referencia", f"{ref:.4g}"), ("Recuperación", f"{r.recovery_pct:.2f} %"),
             ("Sesgo", f"{r.bias:+.4g}"), ("Sesgo relativo", f"{r.bias_pct:+.2f} %"),
             ("valor-p", f"{r.p_value:.4f}")],
            ("bad" if r.significant_bias() else "ok", r.verdict()),
            advise_accuracy(r),
        ))

    # Precisión
    df = _g(sheets, "precision")
    if df is not None and df.shape[1] >= 2:
        gc, vc = df.columns[0], df.columns[1]
        groups = {str(k): sub[vc].tolist() for k, sub in df.groupby(gc)}
        ip = intermediate_precision(groups)
        sections.append(Section(
            "Precisión", "7.2.2",
            [("RSD repetibilidad", f"{ip.rsd_repeatability_pct:.2f} %"),
             ("RSD prec. intermedia", f"{ip.rsd_intermediate_pct:.2f} %"),
             ("s_r", f"{ip.s_repeatability:.4g}"), ("s_L", f"{ip.s_between:.4g}")],
            None, advise_precision(ip),
        ))

    # Selectividad (efecto matriz)
    df = _g(sheets, "selectividad")
    if df is not None and df.shape[1] >= 3:
        me = matrix_effect(df.iloc[:, 0], df.iloc[:, 1], df.iloc[:, 2])
        sections.append(Section(
            "Selectividad - efecto matriz", "7.2.2",
            [("Pendiente disolvente", f"{me.slope_solvent:.4g}"),
             ("Pendiente matriz", f"{me.slope_matrix:.4g}"),
             ("Efecto matriz", f"{me.matrix_effect_pct:+.2f} %")],
            None, advise_matrix(me),
        ))

    # Interferencia
    df = _g(sheets, "interferencia")
    if df is not None and df.shape[1] >= 2:
        it = interference_test(df.iloc[:, 0], df.iloc[:, 1])
        sections.append(Section(
            "Selectividad - interferencia", "7.2.2",
            [("Cambio medio", f"{it.mean_change_pct:+.2f} %"),
             ("valor-p", f"{it.p_value:.4f}")],
            ("bad" if it.significant() else "ok", it.verdict()),
            advise_interference(it),
        ))

    # Robustez
    df = _g(sheets, "robustez")
    if df is not None and df.shape[1] >= 4:
        resp = df.columns[-1]
        facs = {c: df[c].tolist() for c in df.columns[:-1]}
        rr = evaluate_robustness(facs, df[resp])
        filas = [(k, f"{v:+.4g}") for k, v in rr.ranked()]
        filas.append(("Margen ME", f"{rr.margin_error:.4g}"))
        sections.append(Section(
            "Robustez (efectos de factores)", "7.2.2", filas,
            None, advise_robustness(rr),
        ))

    # Incertidumbre
    df = _g(sheets, "incertidumbre")
    if df is not None and df.shape[1] >= 3:
        comps = []
        for _, row in df.iterrows():
            try:
                comps.append(UncertaintyComponent(
                    name=str(row.iloc[0]), value=float(row.iloc[1]),
                    distribution=str(row.iloc[2]),
                    sensitivity=float(row.iloc[3]) if df.shape[1] >= 4 else 1.0,
                ))
            except (ValueError, TypeError):
                continue
        if comps:
            bud = combine_uncertainty(comps, k=kcov)
            filas = [("u combinada", f"{bud.u_combined:.4g}"),
                     (f"U expandida (k={kcov:g})", f"{bud.u_expanded:.4g}")]
            sections.append(Section(
                "Incertidumbre de medición", "7.6", filas,
                None, advise_uncertainty(bud),
            ))

    # Control de calidad
    df = _g(sheets, "qc")
    if df is not None:
        vcol = df.columns[1] if df.shape[1] >= 2 else df.columns[0]
        cc = build_control_chart(df[vcol])
        sections.append(Section(
            "Aseguramiento de validez (cartas de control)", "7.7",
            [("Media", f"{cc.mean:.4g}"), ("±3 SD", f"{cc.lcl:.3g} / {cc.ucl:.3g}"),
             ("Alertas", f"{cc.n_flagged}")],
            ("ok" if cc.n_flagged == 0 else "bad",
             "BAJO CONTROL" if cc.n_flagged == 0 else "FUERA DE CONTROL"),
            advise_control(cc),
        ))

    return sections


# --------------------------------------------------------------------------- #
# Render PDF (requiere fpdf2)
# --------------------------------------------------------------------------- #
_REPL = {
    "²": "2", "–": "-", "—": "-", "≥": ">=", "≤": "<=", "·": "-",
    "σ": "sigma", "α": "alpha", "µ": "u", "→": "->", "✓": "", "⚗️": "", "📋": "",
}


def _s(text: str) -> str:
    text = str(text)
    for a, b in _REPL.items():
        text = text.replace(a, b)
    return text.encode("latin-1", "replace").decode("latin-1")


_LEVEL_RGB = {
    "ok": (4, 120, 87), "info": (37, 99, 235),
    "warn": (180, 83, 9), "bad": (185, 28, 28),
}
_LEVEL_LABEL = {"ok": "OK", "info": "Nota", "warn": "Atención", "bad": "Alerta"}


def render_pdf(metadata: dict, sections: list[Section]) -> bytes:
    """Genera el informe PDF y devuelve los bytes. Requiere fpdf2."""
    try:
        from fpdf import FPDF
        from fpdf.enums import XPos, YPos
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Falta el paquete 'fpdf2'. Instálalo con: pip install fpdf2"
        ) from exc

    TEAL = (14, 110, 107)

    class PDF(FPDF):
        def footer(self):
            self.set_y(-15)
            self.set_font("Helvetica", "I", 7)
            self.set_text_color(150, 150, 150)
            self.multi_cell(
                0, 4,
                _s("Generado con ValidaLab. Herramienta de apoyo: la validación "
                   "formal se documenta según el sistema de gestión del laboratorio "
                   "y el MEA del INN.  Página " + str(self.page_no())),
                align="C",
            )

    pdf = PDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    def line(txt, h=6, size=10, style="", color=(15, 23, 42)):
        pdf.set_font("Helvetica", style, size)
        pdf.set_text_color(*color)
        pdf.multi_cell(0, h, _s(txt), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # Encabezado
    pdf.set_fill_color(*TEAL)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(0, 12, _s("Informe de validación de método"),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 7, _s("Características cuantitativas - NCh-ISO/IEC 17025:2017"),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
    pdf.ln(4)

    # Metadatos
    meta_rows = [
        ("Método", metadata.get("metodo", "")),
        ("Analito", metadata.get("analito", "")),
        ("Matriz", metadata.get("matriz", "")),
        ("Analista", metadata.get("analista", "")),
        ("Laboratorio", metadata.get("laboratorio", "")),
        ("Fecha", metadata.get("fecha", "")),
    ]
    pdf.set_draw_color(225, 232, 240)
    for k, v in meta_rows:
        if not v:
            continue
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(35, 6, _s(k), border=0)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 6, _s(v), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    if not sections:
        line("No hay datos suficientes para generar el informe.", size=10, color=(185, 28, 28))
        return bytes(pdf.output())

    for sec in sections:
        # Barra de título de sección
        pdf.set_fill_color(230, 246, 244)
        pdf.set_text_color(*TEAL)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, _s(f"  {sec.titulo}   [{sec.clausula}]"),
                 new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        pdf.ln(1)
        # Filas de resultados
        for k, v in sec.filas:
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(60, 5.5, _s(k), border=0)
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(15, 23, 42)
            pdf.cell(0, 5.5, _s(v), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        # Veredicto
        if sec.veredicto:
            lvl, txt = sec.veredicto
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(*_LEVEL_RGB.get(lvl, (15, 23, 42)))
            pdf.cell(0, 6, _s(f"Veredicto: {txt}"),
                     new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        # Recomendaciones
        for tip in sec.tips:
            pdf.set_font("Helvetica", "B", 8)
            pdf.set_text_color(*_LEVEL_RGB.get(tip.level, (15, 23, 42)))
            label = _LEVEL_LABEL.get(tip.level, "")
            pdf.cell(20, 5, _s(f"  {label}"), border=0)
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(51, 65, 85)
            pdf.multi_cell(0, 5, _s(tip.text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(3)

    return bytes(pdf.output())
