"""
ValidaLab - Validación de métodos analíticos (NCh-ISO/IEC 17025:2017)
Aplicación web en Streamlit. Ejecutar:  python3 -m streamlit run app.py
"""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import (
    evaluate_linearity, detection_limits, working_range,
    repeatability, intermediate_precision, evaluate_accuracy,
    matrix_effect, interference_test, evaluate_robustness,
    UncertaintyComponent, combine_uncertainty, build_control_chart,
    VALIDATION_STEPS, DATA_GUIDE,
    advise_linearity, advise_detection, advise_accuracy, advise_precision,
    advise_matrix, advise_interference, advise_robustness, advise_uncertainty,
    advise_control, build_sections, render_pdf,
)

DATA_DIR = Path(__file__).parent / "data"
TEMPLATE = DATA_DIR / "plantilla_validalab.xlsx"

SHEET_FALLBACK = {
    "calibracion": "ejemplo_calibracion.csv",
    "exactitud": "ejemplo_exactitud.csv",
    "precision": "ejemplo_precision.csv",
    "selectividad": "ejemplo_selectividad.csv",
    "interferencia": "ejemplo_interferencia.csv",
    "robustez": "ejemplo_robustez.csv",
    "incertidumbre": "ejemplo_incertidumbre.csv",
    "qc": "ejemplo_qc.csv",
}

st.set_page_config(page_title="ValidaLab", page_icon="⚗️", layout="wide")

TEAL, TEAL2, INK, GRID = "#0E7C75", "#14B8A6", "#13233B", "#E8EEF0"

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], [data-testid="stAppViewContainer"], [data-testid="stSidebar"],
button, input, select, textarea, p, h1, h2, h3, label {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}
[data-testid="stIconMaterial"], .material-symbols-rounded, .material-symbols-outlined {
  font-family: 'Material Symbols Rounded', 'Material Symbols Outlined' !important;
}
.block-container { padding-top: 2.2rem; }

.vl-band{ background:#0E7C75; border-radius:16px; padding:16px 20px; margin-bottom:16px; color:#EAFBF8;}
.vl-band .b{ display:inline-block; background:rgba(255,255,255,.18); color:#EAFBF8;
  font-size:12px; padding:3px 11px; border-radius:999px;}
.vl-band .t{ font-size:21px; font-weight:700; color:#fff; margin:8px 0 0;}
.vl-band .s{ color:#C7EFE9; font-size:13.5px; margin-top:3px;}

.vl-mcg{ display:grid; grid-template-columns:repeat(auto-fit,minmax(148px,1fr)); gap:12px; margin:2px 0 12px;}
.vl-mc{ background:#fff; border:1px solid #E9EEF5; border-radius:16px; padding:14px 16px;}
.vl-mc-l{ font-size:12px; color:#647693;}
.vl-mc-v{ font-size:25px; font-weight:700; color:#13233B; margin-top:4px; line-height:1.15;}

.vl-ok{ background:#E1F5EE; color:#04342C; border:1px solid #9FE1CB; padding:7px 14px;
  border-radius:999px; font-weight:600; display:inline-block;}
.vl-bad{ background:#FCEBEB; color:#501313; border:1px solid #F09595; padding:7px 14px;
  border-radius:999px; font-weight:600; display:inline-block;}
.vl-warn{ background:#FAEEDA; color:#412402; border:1px solid #FAC775; padding:7px 14px;
  border-radius:999px; font-weight:600; display:inline-block;}

.vl-brand{ display:flex; align-items:center; gap:10px; padding:2px 0 6px;}
.vl-brand .em{ font-size:26px; line-height:1;}
.vl-brand .nm{ font-weight:700; font-size:20px; color:#13233B;}
.vl-brand .tg{ color:#647693; font-size:12px;}
section[data-testid="stSidebar"] div[role="radiogroup"]{ gap:3px; }
section[data-testid="stSidebar"] div[role="radiogroup"] label{
  display:flex; align-items:center; width:100%; padding:9px 12px; border-radius:12px;
  font-size:13.5px; color:#52617A; cursor:pointer; margin:0; transition:background .12s;}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{ background:#F1F5F9; }
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){
  background:#0E7C75; color:#fff; font-weight:600;}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child{ display:none; }

/* Bloque de datos: botones como píldoras teal con contorno */
section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button,
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button{
  background:#fff; color:#0E7C75; border:1.5px solid #BFE0DB; border-radius:12px;
  font-weight:600; width:100%; padding:9px 14px; transition:all .12s;
  display:flex; align-items:center; justify-content:center; gap:8px;}
section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:hover,
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button:hover{
  background:#0E7C75; color:#fff; border-color:#0E7C75;}
/* Compacta la zona de carga y oculta el texto por defecto en inglés */
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]{
  background:transparent; border:none; padding:0; min-height:0;}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"]{ display:none; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button{ font-size:0; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button::after{
  content:"Examinar archivo"; font-size:13px;}

.vl-step{ border:1px solid #E9EEF5; border-left:4px solid #0E7C75; border-radius:14px;
  padding:14px 16px; background:#fff; margin-bottom:10px;}
.vl-step .h{ font-weight:700; color:#13233B; font-size:15px;}
.vl-step .c{ color:#085041; font-weight:600; font-size:11.5px; background:#E1F1EF;
  padding:1px 8px; border-radius:999px; margin-left:6px;}
.vl-step .lbl{ color:#0E7C75; font-weight:600; font-size:12px;}
.vl-step .d{ color:#475569; font-size:13.5px; margin-top:3px;}
.vl-num{ display:inline-flex; align-items:center; justify-content:center; width:25px;height:25px;
  border-radius:50%; background:#0E7C75; color:#fff; font-size:13px; font-weight:700; margin-right:8px;}
.vl-foot{ color:#94A3B8; font-size:12px; margin-top:6px;}
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def page_header(clause, title, subtitle):
    st.markdown(
        f'<div class="vl-band"><span class="b">NCh-ISO/IEC 17025 · {clause}</span>'
        f'<div class="t">{title}</div><div class="s">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )


def metric_cards(items):
    cards = "".join(
        f'<div class="vl-mc"><div class="vl-mc-l">{lab}</div>'
        f'<div class="vl-mc-v">{val}</div></div>'
        for lab, val in items
    )
    st.markdown(f'<div class="vl-mcg">{cards}</div>', unsafe_allow_html=True)


def chip(text, kind="ok"):
    cls = {"ok": "vl-ok", "bad": "vl-bad", "warn": "vl-warn"}[kind]
    st.markdown(f'<span class="{cls}">{text}</span>', unsafe_allow_html=True)


def render_tips(tips):
    if not tips:
        return
    st.markdown("**Recomendaciones**")
    fn = {"ok": st.success, "info": st.info, "warn": st.warning, "bad": st.error}
    for t in tips:
        fn.get(t.level, st.info)(t.text)


def data_help(key):
    g = DATA_GUIDE.get(key)
    if not g:
        return
    with st.expander("¿Cómo obtener estos datos?"):
        st.markdown(f"**Cómo producirlos.** {g['como_producir']}")
        st.markdown(f"**Cómo interpretarlos.** {g['como_interpretar']}")
        st.markdown(f"**Criterio.** {g['criterio']}")
        if g.get("columnas"):
            cols = " · ".join(f"`{k}`: {v}" for k, v in g["columnas"].items())
            st.caption("Columnas — " + cols)


def style_fig(fig, height=380, title=None):
    fig.update_layout(
        template="simple_white", height=height, title=title,
        margin=dict(l=10, r=10, t=44 if title else 12, b=10),
        font=dict(family="Inter, sans-serif", color=INK, size=13),
        colorway=[TEAL, TEAL2, "#2563EB", "#D97706"],
        plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def get_df(key):
    sheets = st.session_state.get("sheets")
    if sheets and key in sheets and sheets[key] is not None and not sheets[key].empty:
        return sheets[key], f"libro · hoja «{key}»"
    return pd.read_csv(DATA_DIR / SHEET_FALLBACK[key]), "datos de ejemplo"


def current_sheets():
    sheets = st.session_state.get("sheets")
    if sheets:
        return sheets, st.session_state.get("params", {})
    return {k: pd.read_csv(DATA_DIR / v) for k, v in SHEET_FALLBACK.items()}, {}


def source_caption(src):
    st.caption(f"Fuente: {src}")


# --------------------------------------------------------------------------- #
# Páginas
# --------------------------------------------------------------------------- #
def page_guia():
    page_header(
        "7.2 · 7.6 · 7.7", "Guía de validación",
        "Secuencia recomendada: en qué orden obtener cada característica y qué "
        "recolectar en cada paso. Cada paso alimenta al siguiente.",
    )
    for s in VALIDATION_STEPS:
        st.markdown(
            f"""
<div class="vl-step">
  <div class="h"><span class="vl-num">{s['n']}</span>{s['titulo']}
      <span class="c">{s['clausula']}</span></div>
  <div class="d"><span class="lbl">Qué recolectar:</span> {s['recolectar']}</div>
  <div class="d"><span class="lbl">Criterio típico:</span> {s['criterio']}</div>
  <div class="d"><span class="lbl">Por qué aquí:</span> {s['porque_primero']}</div>
</div>
""",
            unsafe_allow_html=True,
        )


def page_selectividad():
    page_header("7.2.2", "Selectividad / interferencias",
                "Confirma que el método responde al analito y no a otra cosa.")
    modo = st.radio("Enfoque", ["Efecto matriz (2 calibraciones)", "Interferencia (pareado)"],
                    horizontal=True, label_visibility="collapsed")
    if modo.startswith("Efecto"):
        data_help("selectividad")
        df, src = get_df("selectividad")
        source_caption(src)
        cols = list(df.columns)
        c1, c2, c3 = st.columns(3)
        xc = c1.selectbox("Concentración", cols, index=0)
        sc = c2.selectbox("Señal disolvente", cols, index=min(1, len(cols) - 1))
        mc = c3.selectbox("Señal matriz", cols, index=min(2, len(cols) - 1))
        try:
            me = matrix_effect(df[xc], df[sc], df[mc])
            metric_cards([
                ("Efecto matriz", f"{me.matrix_effect_pct:+.2f} %"),
                ("Pendiente disolvente", f"{me.slope_solvent:.4g}"),
                ("Pendiente matriz", f"{me.slope_matrix:.4g}"),
            ])
            ok = abs(me.matrix_effect_pct) <= 5.0
            chip("Sin efecto matriz relevante (≤ 5 %)" if ok
                 else "Efecto matriz: usar calibración matrizada", "ok" if ok else "warn")
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df[xc], y=df[sc], mode="markers+lines", name="Disolvente"))
            fig.add_trace(go.Scatter(x=df[xc], y=df[mc], mode="markers+lines", name="Matriz"))
            st.plotly_chart(style_fig(fig, title="Calibración: disolvente vs. matriz"),
                            use_container_width=True)
            render_tips(advise_matrix(me))
        except Exception as e:  # noqa: BLE001
            st.error(f"No se pudo procesar: {e}")
    else:
        data_help("interferencia")
        df, src = get_df("interferencia")
        source_caption(src)
        cols = list(df.columns)
        c1, c2 = st.columns(2)
        wc = c1.selectbox("Sin interferente", cols, index=0)
        ic = c2.selectbox("Con interferente", cols, index=min(1, len(cols) - 1))
        try:
            it = interference_test(df[wc], df[ic])
            metric_cards([
                ("Cambio medio", f"{it.mean_change_pct:+.2f} %"),
                ("t", f"{it.t_stat:.3f}"),
                ("valor-p", f"{it.p_value:.4f}"),
            ])
            chip("Interferencia significativa" if it.significant()
                 else "Sin interferencia significativa",
                 "bad" if it.significant() else "ok")
            render_tips(advise_interference(it))
        except Exception as e:  # noqa: BLE001
            st.error(f"No se pudo procesar: {e}")


def page_linealidad():
    page_header("7.2.2", "Linealidad y rango de trabajo",
                "Curva de calibración y rango validado (LOQ hasta el nivel máximo).")
    data_help("calibracion")
    df, src = get_df("calibracion")
    source_caption(src)
    cols = list(df.columns)
    c1, c2 = st.columns(2)
    xc = c1.selectbox("Concentración (x)", cols, index=0)
    yc = c2.selectbox("Señal (y)", cols, index=min(1, len(cols) - 1))
    try:
        res = evaluate_linearity(df[xc], df[yc])
        wr = working_range(df[xc], df[yc])
        metric_cards([
            ("R²", f"{res.r2:.5f}"),
            ("Pendiente", f"{res.slope:.4g}"),
            ("Intercepto", f"{res.intercept:.4g}"),
            ("Rango de trabajo", f"{wr.lower:.3g} – {wr.upper:.3g}"),
        ])
        chip("Linealidad aceptable (R² ≥ 0.995)" if res.r2 >= 0.995
             else "Revisar linealidad (R² < 0.995)",
             "ok" if res.r2 >= 0.995 else "warn")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df[xc], y=df[yc], mode="markers", name="Datos"))
        xs = np.linspace(df[xc].min(), df[xc].max(), 100)
        fig.add_trace(go.Scatter(x=xs, y=res.intercept + res.slope * xs,
                                 mode="lines", name="Ajuste"))
        st.plotly_chart(style_fig(fig, title="Curva de calibración"), use_container_width=True)
        rfig = go.Figure()
        rfig.add_trace(go.Scatter(x=df[xc], y=res.residuals, mode="markers", name="Residuos"))
        rfig.add_hline(y=0, line_dash="dash", line_color=TEAL2)
        st.plotly_chart(style_fig(rfig, height=300, title="Gráfico de residuos"),
                        use_container_width=True)
        render_tips(advise_linearity(res, df[xc]))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_lod_loq():
    page_header("7.2.2", "Límite de detección y cuantificación",
                "Estimados desde la curva de calibración (ICH Q2): 3.3·σ/S y 10·σ/S.")
    data_help("lod_loq")
    df, src = get_df("calibracion")
    source_caption(src)
    cols = list(df.columns)
    c1, c2 = st.columns(2)
    xc = c1.selectbox("Concentración (x)", cols, index=0)
    yc = c2.selectbox("Señal (y)", cols, index=min(1, len(cols) - 1))
    try:
        res = evaluate_linearity(df[xc], df[yc])
        lim = detection_limits(res)
        metric_cards([
            ("LOD (3.3·σ/S)", f"{lim.lod:.4g}"),
            ("LOQ (10·σ/S)", f"{lim.loq:.4g}"),
            ("σ (DE residual)", f"{lim.sigma:.4g}"),
        ])
        st.caption("σ = desviación estándar residual de la calibración; S = pendiente.")
        render_tips(advise_detection(lim, df[xc]))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_exactitud():
    page_header("7.2.2", "Exactitud / veracidad y sesgo",
                "Compara réplicas de un material de referencia contra un valor conocido.")
    data_help("exactitud")
    df, src = get_df("exactitud")
    source_caption(src)
    params = st.session_state.get("params", {})
    cols = list(df.columns)
    c1, c2, c3 = st.columns(3)
    vc = c1.selectbox("Columna de valores", cols, index=0)
    ref = c2.number_input("Valor de referencia",
                          value=float(params.get("referencia_exactitud", 50.0)),
                          step=0.1, format="%.4f")
    alpha = c3.selectbox("Significación α", [0.05, 0.01, 0.10], index=0)
    try:
        r = evaluate_accuracy(df[vc], ref, alpha=alpha)
        metric_cards([
            ("Recuperación", f"{r.recovery_pct:.2f} %"),
            ("Sesgo", f"{r.bias:+.4g}"),
            ("Sesgo relativo", f"{r.bias_pct:+.2f} %"),
            ("valor-p", f"{r.p_value:.4f}"),
        ])
        chip("Sesgo significativo" if r.significant_bias() else "Sin sesgo significativo",
             "bad" if r.significant_bias() else "ok")
        st.caption(f"IC {int((1-alpha)*100)} % de la media: [{r.ci_low:.4g}, {r.ci_high:.4g}]")
        v = df[vc].astype(float)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(range(1, len(v) + 1)), y=v, mode="markers", name="Réplicas"))
        fig.add_hline(y=ref, line_dash="dash", line_color="#2563EB", annotation_text="Referencia")
        fig.add_hline(y=r.mean, line_color=TEAL, annotation_text="Media")
        st.plotly_chart(style_fig(fig, title="Réplicas vs. valor de referencia"),
                        use_container_width=True)
        render_tips(advise_accuracy(r))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_precision():
    page_header("7.2.2", "Precisión",
                "Repetibilidad y precisión intermedia (ANOVA de componentes de varianza).")
    data_help("precision")
    df, src = get_df("precision")
    source_caption(src)
    cols = list(df.columns)
    c1, c2 = st.columns(2)
    gc = c1.selectbox("Grupo", cols, index=0)
    vc = c2.selectbox("Valor", cols, index=min(1, len(cols) - 1))
    try:
        groups = {str(k): sub[vc].tolist() for k, sub in df.groupby(gc)}
        rep = repeatability(df[vc])
        ip = intermediate_precision(groups)
        metric_cards([
            ("RSD repetibilidad", f"{ip.rsd_repeatability_pct:.2f} %"),
            ("RSD prec. intermedia", f"{ip.rsd_intermediate_pct:.2f} %"),
            ("Media global", f"{ip.grand_mean:.4g}"),
        ])
        st.caption(f"s_r = {ip.s_repeatability:.4g} · s_L = {ip.s_between:.4g} · "
                   f"s_IP = {ip.s_intermediate:.4g} · RSD global = {rep.rsd_pct:.2f} %")
        fig = go.Figure()
        for name, vals in groups.items():
            fig.add_trace(go.Box(y=vals, name=name, boxpoints="all"))
        st.plotly_chart(style_fig(fig, title="Dispersión por grupo"), use_container_width=True)
        render_tips(advise_precision(ip))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_robustez():
    page_header("7.2.2", "Robustez",
                "Efectos de factores en un diseño -1/+1 y significación por el método de Lenth.")
    data_help("robustez")
    df, src = get_df("robustez")
    source_caption(src)
    cols = list(df.columns)
    resp_col = st.selectbox("Columna de respuesta", cols, index=len(cols) - 1)
    factor_cols = st.multiselect("Columnas de factores (-1/+1)",
                                 [c for c in cols if c != resp_col],
                                 default=[c for c in cols if c != resp_col])
    if len(factor_cols) < 3:
        st.info("Selecciona al menos 3 factores (requisito del método de Lenth).")
        return
    try:
        factors = {c: df[c].tolist() for c in factor_cols}
        res = evaluate_robustness(factors, df[resp_col])
        sig_factors = [k for k, v in res.significant.items() if v]
        metric_cards([
            ("Factores", f"{len(factor_cols)}"),
            ("PSE (Lenth)", f"{res.pse:.4g}"),
            ("Margen ME", f"{res.margin_error:.4g}"),
        ])
        chip("Ningún factor significativo: método robusto" if not sig_factors
             else f"Factores significativos: {', '.join(sig_factors)}",
             "ok" if not sig_factors else "warn")
        ranked = res.ranked()
        names = [k for k, _ in ranked]
        vals = [abs(v) for _, v in ranked]
        colors = ["#D97706" if res.significant[k] else TEAL for k in names]
        fig = go.Figure(go.Bar(x=names, y=vals, marker_color=colors))
        fig.add_hline(y=res.margin_error, line_dash="dash", line_color="#B91C1C",
                      annotation_text="ME")
        st.plotly_chart(style_fig(fig, title="Efectos absolutos por factor (Pareto)"),
                        use_container_width=True)
        tbl = pd.DataFrame({"Factor": names, "Efecto": [v for _, v in ranked],
                            "Significativo": [res.significant[k] for k in names]})
        st.dataframe(tbl, use_container_width=True, hide_index=True)
        render_tips(advise_robustness(res))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_incertidumbre():
    page_header("7.6", "Incertidumbre de medición",
                "Presupuesto tipo GUM/Eurachem: cada fuente se combina en cuadratura.")
    data_help("incertidumbre")
    base, src = get_df("incertidumbre")
    source_caption(src)
    st.write("Edita las fuentes de incertidumbre (puedes agregar o quitar filas):")
    edited = st.data_editor(
        base, num_rows="dynamic", use_container_width=True, hide_index=True,
        column_config={
            "fuente": st.column_config.TextColumn("Fuente"),
            "valor": st.column_config.NumberColumn("Valor", format="%.4f", min_value=0.0),
            "distribucion": st.column_config.SelectboxColumn(
                "Distribución",
                options=["normal", "normal_k2", "rectangular", "triangular"]),
            "sensibilidad": st.column_config.NumberColumn("Sensibilidad c", format="%.3f"),
        },
    )
    params = st.session_state.get("params", {})
    k = st.number_input("Factor de cobertura k",
                        value=float(params.get("k_cobertura", 2.0)), min_value=1.0, step=0.5)
    try:
        comps = []
        for _, row in edited.iterrows():
            if pd.isna(row.get("fuente")) or pd.isna(row.get("valor")):
                continue
            comps.append(UncertaintyComponent(
                name=str(row["fuente"]), value=float(row["valor"]),
                distribution=str(row["distribucion"]),
                sensitivity=float(row.get("sensibilidad", 1.0)),
            ))
        if not comps:
            st.info("Agrega al menos una fuente con valor.")
            return
        bud = combine_uncertainty(comps, k=k)
        metric_cards([
            ("u combinada (uc)", f"{bud.u_combined:.4g}"),
            (f"U expandida (k={k:g})", f"{bud.u_expanded:.4g}"),
            ("Fuentes", f"{len(comps)}"),
        ])
        contrib = sorted(bud.contributions.items(), key=lambda kv: kv[1], reverse=True)
        fig = go.Figure(go.Bar(x=[v for _, v in contrib], y=[n for n, _ in contrib],
                               orientation="h", marker_color=TEAL))
        fig.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(style_fig(fig, title="Contribución a la incertidumbre (%)"),
                        use_container_width=True)
        render_tips(advise_uncertainty(bud))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_control():
    page_header("7.7", "Aseguramiento de validez · cartas de control",
                "Monitoreo de una muestra de control (Shewhart + reglas de Westgard).")
    data_help("qc")
    df, src = get_df("qc")
    source_caption(src)
    cols = list(df.columns)
    c1, c2 = st.columns(2)
    tc = c1.selectbox("Fecha / orden", cols, index=0)
    vc = c2.selectbox("Valor", cols, index=min(1, len(cols) - 1))
    try:
        cc = build_control_chart(df[vc])
        x = df[tc].astype(str).tolist()
        y = cc.values
        fx = [x[i] for i, f in enumerate(cc.flags) if f]
        fy = [y[i] for i, f in enumerate(cc.flags) if f]
        metric_cards([
            ("Media", f"{cc.mean:.4g}"),
            ("± 3 SD", f"{cc.lcl:.3g} / {cc.ucl:.3g}"),
            ("Alertas", f"{cc.n_flagged}"),
        ])
        chip("Proceso bajo control" if cc.n_flagged == 0
             else f"{cc.n_flagged} punto(s) fuera de control",
             "ok" if cc.n_flagged == 0 else "bad")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines+markers", name="QC"))
        if fx:
            fig.add_trace(go.Scatter(x=fx, y=fy, mode="markers", name="Alerta",
                                     marker=dict(size=11, symbol="x", color="#B91C1C")))
        for lvl, dash, lab in [(cc.mean, "solid", "Media"),
                               (cc.ucl, "dash", "+3SD"), (cc.lcl, "dash", "-3SD"),
                               (cc.uwl, "dot", "+2SD"), (cc.lwl, "dot", "-2SD")]:
            fig.add_hline(y=lvl, line_dash=dash, annotation_text=lab, annotation_position="right")
        st.plotly_chart(style_fig(fig, height=440, title="Carta de control"),
                        use_container_width=True)
        render_tips(advise_control(cc))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo procesar: {e}")


def page_informe():
    page_header("7.5 · 7.8", "Informe de validación",
                "Compila los resultados de todos los módulos con datos en un PDF "
                "con recomendaciones, listo para el expediente de validación.")
    st.write("**Datos del método** (se incluyen en la portada del informe):")
    c1, c2, c3 = st.columns(3)
    metodo = c1.text_input("Método", value="")
    analito = c2.text_input("Analito", value="")
    matriz = c3.text_input("Matriz", value="")
    c4, c5, c6 = st.columns(3)
    analista = c4.text_input("Analista", value="")
    lab = c5.text_input("Laboratorio", value="")
    fecha = c6.date_input("Fecha", value=date.today())

    sheets, params = current_sheets()
    try:
        sections = build_sections(sheets, params)
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudieron preparar las secciones: {e}")
        return

    st.divider()
    st.write(f"**Vista previa** — {len(sections)} característica(s) con datos:")
    for s in sections:
        v = f" · {s.veredicto[1]}" if s.veredicto else ""
        st.markdown(f"- **{s.titulo}** _( {s.clausula} )_{v}")

    metadata = {
        "metodo": metodo, "analito": analito, "matriz": matriz,
        "analista": analista, "laboratorio": lab, "fecha": fecha.isoformat(),
    }
    try:
        pdf_bytes = render_pdf(metadata, sections)
        st.download_button(
            "Descargar informe PDF", data=pdf_bytes,
            file_name="informe_validacion.pdf", mime="application/pdf",
            type="primary", icon=":material/download:",
        )
    except RuntimeError as e:
        st.error(str(e))
    except Exception as e:  # noqa: BLE001
        st.error(f"No se pudo generar el PDF: {e}")


# --------------------------------------------------------------------------- #
# Navegación
# --------------------------------------------------------------------------- #
PAGES = {
    ":material/menu_book: Guía de validación": page_guia,
    ":material/filter_alt: Selectividad / interferencias": page_selectividad,
    ":material/show_chart: Linealidad y rango": page_linealidad,
    ":material/vertical_align_bottom: LOD / LOQ": page_lod_loq,
    ":material/adjust: Exactitud / sesgo": page_exactitud,
    ":material/center_focus_strong: Precisión": page_precision,
    ":material/tune: Robustez": page_robustez,
    ":material/percent: Incertidumbre": page_incertidumbre,
    ":material/monitoring: Cartas de control": page_control,
    ":material/description: Informe de validación": page_informe,
}

with st.sidebar:
    st.markdown(
        '<div class="vl-brand"><span class="em">⚗️</span>'
        '<div><div class="nm">ValidaLab</div>'
        '<div class="tg">Validación de métodos</div></div></div>',
        unsafe_allow_html=True,
    )
    st.divider()
    choice = st.radio("Navegación", list(PAGES.keys()), label_visibility="collapsed")
    st.divider()

    st.markdown(":material/database: **Datos**")
    if TEMPLATE.exists():
        st.download_button("Plantilla Excel", data=TEMPLATE.read_bytes(),
                           file_name="plantilla_validalab.xlsx",
                           icon=":material/table:",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    up = st.file_uploader("Cargar libro de datos (.xlsx)", type=["xlsx"], key="wb_upload")
    if up is not None:
        try:
            book = pd.read_excel(up, sheet_name=None)
            st.session_state["sheets"] = book
            params = {}
            if "parametros" in book and book["parametros"].shape[1] >= 2:
                p = book["parametros"]
                params = {str(k): float(v) for k, v in
                          zip(p.iloc[:, 0], p.iloc[:, 1]) if pd.notna(k)}
            st.session_state["params"] = params
            st.caption("Cargado: " + ", ".join(
                k for k in book if k.lower() not in ("instrucciones", "guía")))
        except Exception as e:  # noqa: BLE001
            st.error(f"No se pudo leer el libro: {e}")
    else:
        st.session_state.pop("sheets", None)
        st.session_state.pop("params", None)
        st.caption("Usando datos de ejemplo. Descarga la plantilla, complétala y cárgala.")

    st.divider()
    st.markdown(
        '<div class="vl-foot">Herramienta de apoyo. La validación formal se '
        'documenta según el sistema de gestión del laboratorio y el MEA del INN.</div>',
        unsafe_allow_html=True,
    )

PAGES[choice]()
