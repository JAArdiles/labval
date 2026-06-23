"""Núcleo de cálculo para validación de métodos analíticos (NCh-ISO/IEC 17025)."""

from .stats_utils import betai, t_cdf, t_sf_two_sided, t_ppf
from .linearity import LinearityResult, evaluate_linearity
from .detection_limits import (
    DetectionLimits, detection_limits, detection_limits_from_data,
)
from .working_range import WorkingRange, working_range
from .precision import (
    RepeatabilityResult, repeatability,
    IntermediatePrecisionResult, intermediate_precision,
)
from .accuracy import AccuracyResult, evaluate_accuracy
from .selectivity import (
    MatrixEffect, matrix_effect,
    InterferenceTest, interference_test,
)
from .robustness import (
    RobustnessResult, factor_effects, lenth_analysis, evaluate_robustness,
)
from .uncertainty import (
    UncertaintyComponent, UncertaintyBudget, combine_uncertainty,
)
from .control_charts import ControlChart, build_control_chart
from .guide import VALIDATION_STEPS, DATA_GUIDE
from .advice import (
    Tip, advise_linearity, advise_detection, advise_accuracy,
    advise_precision, advise_matrix, advise_interference,
    advise_robustness, advise_uncertainty, advise_control,
)
from .report import Section, build_sections, render_pdf

__all__ = [
    "betai", "t_cdf", "t_sf_two_sided", "t_ppf",
    "LinearityResult", "evaluate_linearity",
    "DetectionLimits", "detection_limits", "detection_limits_from_data",
    "WorkingRange", "working_range",
    "RepeatabilityResult", "repeatability",
    "IntermediatePrecisionResult", "intermediate_precision",
    "AccuracyResult", "evaluate_accuracy",
    "MatrixEffect", "matrix_effect",
    "InterferenceTest", "interference_test",
    "RobustnessResult", "factor_effects", "lenth_analysis", "evaluate_robustness",
    "UncertaintyComponent", "UncertaintyBudget", "combine_uncertainty",
    "ControlChart", "build_control_chart",
    "VALIDATION_STEPS", "DATA_GUIDE",
    "Tip", "advise_linearity", "advise_detection", "advise_accuracy",
    "advise_precision", "advise_matrix", "advise_interference",
    "advise_robustness", "advise_uncertainty", "advise_control",
    "Section", "build_sections", "render_pdf",
]
