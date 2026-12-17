"""Tension and compression members per AISC 370-25 Chapters D and E.

Pure equation functions; plain floats in, plain float out, in any consistent
unit system (forallpeople quantities are converted with float()).

Coded: D2(a) tensile yielding; E3 flexural buckling (Eqs. E3-1 to E3-4,
Table E3.1 curves); E4(a) torsional buckling of doubly symmetric members
(Eq. E4-2, curve A). Not coded: D2(b) rupture, E4(b)/(c), E7 slender
elements (members with slender elements must be checked separately).

Eq. E3-3 is F_n = 1.2 beta_1^((F_y/F_e)^alpha) F_y. Its form was recovered from
the PDF text, where the operators are lost, and checked for continuity with
E3-2 at F_y/F_e = (beta_0/pi)^2 and with E3-4 at F_y/F_e = 3.20 (see
tests/test_stainless_aisc370.py).
"""

from math import inf, pi

from ..typing import FloatLike
from .constants import BUCKLING_CURVE_COEFFICIENTS, BucklingCurve


def calculate_tensile_yielding_strength(yield_stress: FloatLike, gross_area: FloatLike) -> float:
    """Nominal tensile strength for tensile yielding, P_n = F_y A_g (Eq. D2-1)."""
    return float(yield_stress) * float(gross_area)


def calculate_euler_buckling_stress(
    effective_length: FloatLike,
    radius_of_gyration: FloatLike,
    youngs_modulus: FloatLike,
) -> float:
    """Elastic flexural buckling stress, F_e = pi^2 E / (L_c / r)^2 (Eq. E3-5 form). Returns inf for L_c = 0."""
    L_c = float(effective_length)
    if L_c <= 0:
        return inf
    return pi**2 * float(youngs_modulus) / (L_c / float(radius_of_gyration)) ** 2


def calculate_torsional_buckling_stress(
    torsional_effective_length: FloatLike,
    warping_constant: FloatLike,
    torsional_constant: FloatLike,
    second_moment_of_area_x_axis: FloatLike,
    second_moment_of_area_y_axis: FloatLike,
    youngs_modulus: FloatLike,
    shear_modulus: FloatLike,
) -> float:
    """Torsional elastic buckling stress of a doubly symmetric member,
    F_e = (pi^2 E C_w / L_cz^2 + G J) / (I_x + I_y) (Eq. E4-2)."""
    L_cz = float(torsional_effective_length)
    warping_term = pi**2 * float(youngs_modulus) * float(warping_constant) / L_cz**2 if L_cz > 0 else inf
    return (warping_term + float(shear_modulus) * float(torsional_constant)) / (
        float(second_moment_of_area_x_axis) + float(second_moment_of_area_y_axis)
    )


def calculate_nominal_buckling_stress(
    yield_stress: FloatLike,
    elastic_buckling_stress: FloatLike,
    buckling_curve: BucklingCurve,
) -> float:
    """Nominal stress F_n for flexural (E3) or torsional (E4) buckling.

    F_y/F_e <= (beta_0/pi)^2:          F_n = F_y                                  (Eq. E3-2)
    (beta_0/pi)^2 < F_y/F_e <= 3.20:   F_n = 1.2 beta_1^((F_y/F_e)^alpha) F_y     (Eq. E3-3)
    F_y/F_e > 3.20:                    F_n = beta_2 F_e                           (Eq. E3-4)
    """
    alpha, beta_0, beta_1, beta_2 = BUCKLING_CURVE_COEFFICIENTS[buckling_curve]
    F_y, F_e = float(yield_stress), float(elastic_buckling_stress)
    ratio = F_y / F_e
    if ratio <= (beta_0 / pi) ** 2:
        return F_y
    if ratio <= 3.20:
        return 1.2 * beta_1 ** (ratio**alpha) * F_y
    return beta_2 * F_e


def calculate_nominal_compressive_strength_doubly_symmetric_i(
    yield_stress: FloatLike,
    gross_area: FloatLike,
    effective_length_x_axis: FloatLike,
    effective_length_y_axis: FloatLike,
    torsional_effective_length: FloatLike,
    radius_of_gyration_x_axis: FloatLike,
    radius_of_gyration_y_axis: FloatLike,
    warping_constant: FloatLike,
    torsional_constant: FloatLike,
    second_moment_of_area_x_axis: FloatLike,
    second_moment_of_area_y_axis: FloatLike,
    youngs_modulus: FloatLike,
    shear_modulus: FloatLike,
    major_axis_curve: BucklingCurve = BucklingCurve.B,
    minor_axis_curve: BucklingCurve = BucklingCurve.A,
) -> tuple[float, dict[str, float]]:
    """Nominal compressive strength P_n = F_n A_g (Eqs. E3-1, E4-1) of a doubly
    symmetric I-member without slender elements: the least of major-axis and
    minor-axis flexural buckling and torsional buckling (curve A, Section E4).

    The default curves are for welded I-sections (Table E3.1): curve B for the
    major axis and curve A for the minor axis. Confirm them for other shapes.

    Returns (P_n, {limit state: P_n}).
    """
    F_y, A_g, E = float(yield_stress), float(gross_area), float(youngs_modulus)
    F_ex = calculate_euler_buckling_stress(effective_length_x_axis, radius_of_gyration_x_axis, E)
    F_ey = calculate_euler_buckling_stress(effective_length_y_axis, radius_of_gyration_y_axis, E)
    F_ez = calculate_torsional_buckling_stress(
        torsional_effective_length, warping_constant, torsional_constant,
        second_moment_of_area_x_axis, second_moment_of_area_y_axis, E, shear_modulus,
    )
    parts = {
        f"E3 major axis (curve {major_axis_curve.value})": calculate_nominal_buckling_stress(F_y, F_ex, major_axis_curve) * A_g,
        f"E3 minor axis (curve {minor_axis_curve.value})": calculate_nominal_buckling_stress(F_y, F_ey, minor_axis_curve) * A_g,
        "E4 torsional (curve A)": calculate_nominal_buckling_stress(F_y, F_ez, BucklingCurve.A) * A_g,
    }
    return min(parts.values()), parts
