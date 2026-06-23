# 🧪 ValidaLab — Analytical Method Validation Toolkit
> 🔗 **Demo en vivo:** https://validalab.streamlit.app — pruébala con los datos de ejemplo, sin instalar nada.

A small, focused web app that automates the statistics behind **analytical
method validation** in testing laboratories: selectivity, linearity & range,
LOD/LOQ, accuracy/bias, precision, robustness, measurement uncertainty and QC
control charts — plus automatic recommendations and a one-click PDF report.
Built in Python by a chemist, for chemists — and aligned with **ISO/IEC
17025:2017** (NCh-ISO/IEC 17025 in Chile), **ICH Q2(R1)** and **Eurachem**.

> Una app web que automatiza la estadística de la **validación de métodos
> analíticos** de laboratorio: linealidad, LOD/LOQ, precisión y cartas de
> control de calidad. Hecha en Python, alineada con NCh-ISO/IEC 17025:2017.

---

## ✨ Features / Funcionalidades

| Module | What it does | ISO/IEC 17025 link |
|---|---|---|
| **Validation guide** | Recommended data-collection sequence: what to gather and in which order | 7.2 / 7.6 / 7.7 |
| **Selectivity** | Matrix effect (slope comparison) and paired interference t-test | 7.2.2 |
| **Linearity & range** | OLS calibration fit, R², residual plot, validated working range | 7.2.2 |
| **LOD / LOQ** | Detection & quantification limits from the calibration curve (3.3σ/S, 10σ/S) | 7.2.2 |
| **Accuracy / bias** | Recovery %, bias, one-sample t-test vs. a reference value, CI | 7.2.2 |
| **Precision** | Repeatability (RSD%) and intermediate precision via one-way ANOVA | 7.2.2 |
| **Robustness** | Two-level factor effects + Lenth's method (significance without replicates) | 7.2.2 |
| **Measurement uncertainty** | GUM / Eurachem budget, combined & expanded uncertainty, contributions | 7.6 |
| **QC control charts** | Shewhart individuals chart with Westgard rules (1-3s, 2-2s, 4-1s, 10x) | 7.7 |
| **Auto recommendations** | Each module flags irregularities and suggests concrete next steps | — |
| **PDF validation report** | One-click dossier across all modules with verdicts and advice | 7.5 / 7.8 |

**Single-file data input:** load one Excel workbook (`plantilla_validalab.xlsx`)
with a sheet per module — no more juggling separate CSVs. Each module reads its
sheet automatically; bundled examples are used until you upload your own.

## 🚀 Quick start

```bash
git clone https://github.com/<your-user>/labval.git
cd labval
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
PYTHONPATH=. pytest          # or: PYTHONPATH=. python tests/test_core.py
```

**Loading your data:** in the sidebar, download `plantilla_validalab.xlsx` and
fill one sheet per module. The template is built for first-time users: a **Guía**
sheet explains how to produce, interpret and judge each dataset; every column
header carries a hover **comment** with its meaning; and **dropdown validations**
(distribution type, ±1 robustness levels) prevent invalid entries. Upload it back
and each module reads its sheet automatically. In-app, every module has a
"¿Cómo obtener estos datos?" panel with the same guidance. Until you upload,
the app runs on the bundled example data.

## 📁 Structure

```
labval/
├── app.py                 # Streamlit web app (modern lab UI, 8-step nav + guide)
├── src/                   # Pure calculation core (testable, UI-free)
│   ├── stats_utils.py     # dependency-free Student's t (no SciPy)
│   ├── linearity.py
│   ├── detection_limits.py
│   ├── working_range.py
│   ├── precision.py
│   ├── accuracy.py
│   ├── selectivity.py
│   ├── robustness.py      # factor effects + Lenth's method
│   ├── uncertainty.py     # GUM / Eurachem budget
│   ├── control_charts.py
│   ├── advice.py          # automatic recommendations per module
│   ├── report.py          # PDF validation report (fpdf2)
│   └── guide.py           # validation sequence content
├── data/                  # Example CSVs + plantilla_validalab.xlsx (workbook)
├── tests/                 # Unit tests (14, all passing)
└── requirements.txt
```

The calculation core is deliberately separated from the UI: every formula lives
in `src/` as a pure function and is covered by unit tests, so the results are
auditable and the logic can be reused (CLI, API, notebooks).

## 🧮 Methods / Métodos

- **Linearity** — ordinary least squares; reports slope, intercept, R²,
  residual standard deviation (Sy/x) and coefficient standard errors.
- **LOD/LOQ** — `LOD = 3.3·σ/S`, `LOQ = 10·σ/S`, with σ = residual standard
  deviation of the calibration (ICH Q2(R1)).
- **Precision** — repeatability and intermediate precision estimated from
  one-way ANOVA variance components (within / between groups), per ISO 5725 /
  Eurachem logic.
- **Control charts** — Shewhart individuals chart; limits should be fixed from a
  validated baseline period, then Westgard rules flag out-of-control points.
- **Accuracy / bias** — recovery %, bias and relative bias, with a one-sample
  t-test (dependency-free Student's t) and confidence interval vs. a reference.
- **Working range** — lower bound = LOQ, upper bound = highest validated level,
  confirmed by the linearity criterion.
- **Selectivity** — matrix effect from the slope ratio of solvent vs. matrix
  calibrations; paired t-test for interference.
- **Robustness** — main effects of a two-level (±1) design; significance via
  Lenth's pseudo-standard-error and margin of error (no replicates needed).
- **Measurement uncertainty** — GUM/Eurachem budget: each source converted to a
  standard uncertainty by its distribution divisor, combined in quadrature,
  expanded by a coverage factor `k`.

> Statistics use a small, dependency-free Student's t implementation
> (`src/stats_utils.py`, validated against SciPy to 1e-6), so no SciPy/compiler
> is required — keeping installation light on recent Python versions.

## 🎯 Scope & alignment with NCh-ISO/IEC 17025:2017

This tool deliberately targets the **quantitative / statistical clauses** of the
standard — the parts that are genuinely data analysis — and not the management
system. ISO/IEC 17025 is mostly a quality management system (impartiality,
document control, internal audits, corrective actions, etc.), which is handled
by the laboratory's QMS, not by code. The statistical surface of the standard
is essentially:

| Clause | Topic | Status in this tool |
|---|---|---|
| 7.2.2 | Method validation — performance characteristics | Covered (see below) |
| 7.6 | Evaluation of measurement uncertainty | Covered (GUM budget) |
| 7.7 | Assurance of the validity of results (QC, control charts, PT) | Covered (control charts) |
| 7.5 / 7.8 | Technical records / reporting of results | Covered (PDF report) |

**Performance characteristics of a validation (clause 7.2.2.2):**

| Characteristic | Status |
|---|---|
| Linearity | ✅ |
| Limit of detection / quantification | ✅ |
| Repeatability / intermediate precision | ✅ |
| Validity assurance (control charts) | ✅ |
| Accuracy / trueness & bias | ✅ |
| Working range | ✅ |
| Selectivity / interferences | ✅ |
| Robustness | ✅ |
| Measurement uncertainty | ✅ |

Out of scope by design (management system, clauses 4, 5, 6.2–6.4, 7.1, 7.4,
7.9–7.11, 8): these belong to procedures and records, not to a data-analysis
tool.

## 🗺️ Roadmap

Completed in this version — the quantitative validation characteristics of
clause 7.2.2 plus uncertainty (7.6):

- [x] Accuracy / trueness module — recovery %, bias, one-sample t-test (7.2.2)
- [x] Working range — from linearity bounds + LOQ (7.2.2)
- [x] Selectivity / interferences — matrix effect + paired interference test (7.2.2)
- [x] Robustness — two-level factor effects + Lenth's method (7.2.2)
- [x] Measurement uncertainty budget — GUM / Eurachem, k-factor (7.6)
- [x] In-app validation guide — recommended data-collection sequence
- [x] Automatic recommendations from irregularities in each module
- [x] Single-file Excel workbook input (one sheet per module)
- [x] PDF validation report tying results to validation records (7.5 / 7.8)

Next:

- [ ] Sample LIMS dataset analysis module (EDA, data integrity — 7.11)
- [ ] Deploy to Streamlit Community Cloud for a live demo link

## ⚠️ Disclaimer

Support tool for data analysis. Formal validation and accreditation must be
documented according to the laboratory's management system and the INN's
*Manual de Evaluación de la Acreditación (MEA)*.

## 👤 Author

**Juan Ardiles Ardiles** — Industrial Chemical Engineer, 6+ years in analytical
laboratories and LIMS (ISO 9001 / ISO/IEC 17025, QA/QC, ICP-OES, AAS).
Transitioning into data analysis.
📍 La Serena, Chile · [LinkedIn](https://linkedin.com/in/juan-ardiles-ba535b373)

## 📄 License

MIT — see [LICENSE](LICENSE).
