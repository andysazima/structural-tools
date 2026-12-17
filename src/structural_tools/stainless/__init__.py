"""Structural stainless steel design tools per AISC 370-25.

ANSI/AISC 370-25, "Specification for Structural Stainless Steel Buildings"
(December 8, 2025). Equation functions map 1:1 to the Specification and take
plain floats (forallpeople quantities are converted with float(), which gives
SI base units), so use one consistent unit system throughout.

Public API is re-exported here so callers use `structural_tools.stainless`
without depending on the internal module layout.
"""

from .classification import (
    ElementClass,
    classify_for_flexure,
    flange_limit_compression,
    flange_limits_flexure,
    is_slender_for_compression,
    web_limit_compression,
    web_limits_flexure,
)
from .compression import (
    calculate_euler_buckling_stress,
    calculate_nominal_buckling_stress,
    calculate_nominal_compressive_strength_doubly_symmetric_i,
    calculate_tensile_yielding_strength,
    calculate_torsional_buckling_stress,
)
from .constants import (
    BUCKLING_CURVE_COEFFICIENTS,
    LATERAL_TORSIONAL_BUCKLING_COEFFICIENTS,
    MAXIMUM_LATERAL_TORSIONAL_BUCKLING_MODIFICATION_FACTOR,
    RESISTANCE_FACTOR_LRFD,
    SAFETY_FACTOR_ASD,
    SHEAR_MODULUS_KSI,
    SHEAR_MODULUS_MPA,
    YOUNGS_MODULUS_KSI,
    YOUNGS_MODULUS_MPA,
    AlloyFamily,
    BucklingCurve,
    LimitStateKind,
)
from .flexure import (
    calculate_lateral_torsional_buckling_modification_factor,
    calculate_lateral_torsional_buckling_modification_factor_from_diagram,
    calculate_limiting_lengths,
    calculate_nominal_flexural_strength_major_axis,
    calculate_nominal_flexural_strength_minor_axis,
)
from .interaction import calculate_available_strength, calculate_axial_flexure_interaction
from .section import WeldedISection
from .shear import (
    FLANGE_SHEAR_BUCKLING_COEFFICIENT,
    WEB_SHEAR_BUCKLING_COEFFICIENT_UNSTIFFENED,
    calculate_nominal_shear_strength_major_axis,
    calculate_nominal_shear_strength_minor_axis,
    calculate_shear_buckling_coefficient_cv2,
    calculate_web_shear_strength_coefficient_cv1,
)

__all__ = [
    "AlloyFamily",
    "BucklingCurve",
    "ElementClass",
    "LimitStateKind",
    "WeldedISection",
    "BUCKLING_CURVE_COEFFICIENTS",
    "FLANGE_SHEAR_BUCKLING_COEFFICIENT",
    "LATERAL_TORSIONAL_BUCKLING_COEFFICIENTS",
    "MAXIMUM_LATERAL_TORSIONAL_BUCKLING_MODIFICATION_FACTOR",
    "RESISTANCE_FACTOR_LRFD",
    "SAFETY_FACTOR_ASD",
    "SHEAR_MODULUS_KSI",
    "SHEAR_MODULUS_MPA",
    "WEB_SHEAR_BUCKLING_COEFFICIENT_UNSTIFFENED",
    "YOUNGS_MODULUS_KSI",
    "YOUNGS_MODULUS_MPA",
    "calculate_available_strength",
    "calculate_axial_flexure_interaction",
    "calculate_euler_buckling_stress",
    "calculate_lateral_torsional_buckling_modification_factor",
    "calculate_lateral_torsional_buckling_modification_factor_from_diagram",
    "calculate_limiting_lengths",
    "calculate_nominal_buckling_stress",
    "calculate_nominal_compressive_strength_doubly_symmetric_i",
    "calculate_nominal_flexural_strength_major_axis",
    "calculate_nominal_flexural_strength_minor_axis",
    "calculate_nominal_shear_strength_major_axis",
    "calculate_nominal_shear_strength_minor_axis",
    "calculate_shear_buckling_coefficient_cv2",
    "calculate_tensile_yielding_strength",
    "calculate_torsional_buckling_stress",
    "calculate_web_shear_strength_coefficient_cv1",
    "classify_for_flexure",
    "flange_limit_compression",
    "flange_limits_flexure",
    "is_slender_for_compression",
    "web_limit_compression",
    "web_limits_flexure",
]
