"""Checks of structural_tools.stainless (AISC 370-25).

Continuity of the equation forms recovered from the PDF text, and a worked
example: the PSS radial beam girder (welded 316L plate I, Andy Sazima's PSS
project, 2026-12-17), whose values were checked against an independent script
(pss/scripts/aisc370.py). Units: N, mm, MPa.
"""

from math import pi, sqrt

import pytest

from structural_tools import DesignMethod
from structural_tools.stainless import (
    BUCKLING_CURVE_COEFFICIENTS,
    AlloyFamily,
    BucklingCurve,
    ElementClass,
    LimitStateKind,
    WeldedISection,
    calculate_available_strength,
    calculate_axial_flexure_interaction,
    calculate_lateral_torsional_buckling_modification_factor,
    calculate_lateral_torsional_buckling_modification_factor_from_diagram,
    calculate_limiting_lengths,
    calculate_nominal_buckling_stress,
    calculate_nominal_compressive_strength_doubly_symmetric_i,
    calculate_nominal_flexural_strength_major_axis,
    calculate_nominal_flexural_strength_minor_axis,
    calculate_nominal_shear_strength_major_axis,
    calculate_nominal_shear_strength_minor_axis,
    calculate_shear_buckling_coefficient_cv2,
    calculate_web_shear_strength_coefficient_cv1,
    classify_for_flexure,
    flange_limits_flexure,
    web_limits_flexure,
)

E = 193000.0
G = 74500.0
FY = 170.0


@pytest.mark.parametrize("curve", [BucklingCurve.A, BucklingCurve.B])
def test_e3_3_is_continuous_with_e3_2_and_e3_4(curve):
    alpha, beta_0, beta_1, beta_2 = BUCKLING_CURVE_COEFFICIENTS[curve]
    x0 = (beta_0 / pi) ** 2
    assert 1.2 * beta_1 ** (x0**alpha) == pytest.approx(1.0, abs=0.01)
    assert 1.2 * beta_1 ** (3.2**alpha) == pytest.approx(beta_2 / 3.2, rel=0.03)


def test_cv1_and_cv2_are_continuous():
    k = 1.0
    assert 1.55 * k / (0.7 * k + 0.59 * k) == pytest.approx(1.2, abs=0.005)
    assert 1.2 - 0.62 * (0.97 - 0.33) == pytest.approx((5.02 - 0.97) / (1.62 + 3.55 * 0.97), abs=0.01)
    assert (5.02 - 2.68) / (1.62 + 3.55 * 2.68) == pytest.approx(1.51 / 2.68**2, abs=0.005)


def test_cb_cases():
    assert calculate_lateral_torsional_buckling_modification_factor(1, 1, 1, 1) == pytest.approx(1.0)
    # one end moment zero, linear diagram: 12.5 / 7.5 = 1.667 ("1.67" in the F1 user note)
    assert calculate_lateral_torsional_buckling_modification_factor(1, 0.25, 0.5, 0.75) == pytest.approx(12.5 / 7.5)
    # the cap: a diagram peaking only at midspan would exceed 1.67
    assert calculate_lateral_torsional_buckling_modification_factor(1, 0.0, 1.0, 0.0) == pytest.approx(1.67)
    # parabola (simply supported, uniform load): 1.136
    z = [i / 100 for i in range(101)]
    m = [4 * x * (1 - x) for x in z]
    assert calculate_lateral_torsional_buckling_modification_factor_from_diagram(z, m, 0, 1) == pytest.approx(1.136, abs=0.002)


def test_radial_beam_girder():
    s = WeldedISection.from_plates(447.0, 88.9, 953.1, 50.8)
    lam_p, lam_r = flange_limits_flexure(FY, E)
    assert classify_for_flexure(s.flange_slenderness, lam_p, lam_r) == ElementClass.COMPACT
    assert classify_for_flexure(s.web_slenderness, *web_limits_flexure(FY, E)) == ElementClass.COMPACT
    L_p, L_y, L_r = calculate_limiting_lengths(FY, s.effective_radius_of_gyration, s.torsional_constant,
                                               s.elastic_section_modulus_x_axis, s.flange_centroid_distance, E)
    assert (L_p, L_y, L_r) == pytest.approx((3822, 10092, 82063), abs=1)
    M_n, _ = calculate_nominal_flexural_strength_major_axis(
        FY, s.plastic_section_modulus_x_axis, s.elastic_section_modulus_x_axis, 9326.2, (L_p, L_y, L_r),
        s.effective_radius_of_gyration, s.torsional_constant, s.flange_centroid_distance, E,
        ElementClass.COMPACT, ElementClass.COMPACT)
    assert calculate_available_strength(M_n, LimitStateKind.FLEXURE, DesignMethod.ASD) / 1e6 == pytest.approx(4162, abs=1)
    P_n, _ = calculate_nominal_compressive_strength_doubly_symmetric_i(
        FY, s.area, 9326.2, 9326.2, 9326.2, s.radius_of_gyration_x_axis, s.radius_of_gyration_y_axis,
        s.warping_constant, s.torsional_constant, s.second_moment_of_area_x_axis, s.second_moment_of_area_y_axis, E, G)
    assert P_n / 1.67 / 1e3 == pytest.approx(7184, rel=0.002)
    C_v1 = calculate_web_shear_strength_coefficient_cv1(s.web_slenderness, FY, E)
    assert calculate_nominal_shear_strength_major_axis(FY, s.web_shear_area, C_v1) / 1.67 / 1e3 == pytest.approx(3880, abs=1)
    V_n, _ = calculate_nominal_shear_strength_minor_axis(FY, s.flange_width, s.flange_thickness, E)
    assert V_n / 1.67 / 1e3 == pytest.approx(5825, abs=1)
    M_ny, _ = calculate_nominal_flexural_strength_minor_axis(FY, s.plastic_section_modulus_y_axis,
                                                             s.elastic_section_modulus_y_axis, E, ElementClass.COMPACT)
    assert M_ny / 1.6