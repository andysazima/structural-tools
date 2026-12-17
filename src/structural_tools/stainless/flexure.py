"""Flexure per AISC 370-25 Chapter F, for doubly symmetric I-shapes.

Pure equation functions; plain floats in, plain float out, in any consistent
unit system (forallpeople quantities are converted with float()).

Coded: F1-1 (C_b, capped at 1.67); F2 compact I-shapes bent about the major
axis: yielding (F2-1) and lateral-torsional buckling (F2-2 to F2-10, Table
F2.1); F3 noncompact flanges (F3-1); F6 minor-axis yielding and flange local
buckling (F6-1, F6-2). Not coded: F3 slender flanges, F4/F5 noncompact or
slender webs (they raise NotImplementedError).

Recovered equation forms were checked for continuity (see
tests/test_stainless_aisc370.py): F2-3 at L_b = L_y gives M_y, and F2-3 at
L_b = L_r gives 0.30 M_y.
"""

from __future__ import annotations

from collections.abc import Sequence
from math import pi, sqrt

from ..typing import FloatLike
from .classification import ElementClass
from .constants import (
    LATERAL_TORSIONAL_BUCKLING_COEFFICIENTS,
    MAXIMUM_LATERAL_TORSIONAL_BUCKLING_MODIFICATION_FACTOR,
    AlloyFamily,
)


def calculate_lateral_torsional_buckling_modification_factor(
    maximum_moment: FloatLike,
    quarter_point_moment: FloatLike,
    centerline_moment: FloatLike,
    three_quarter_point_moment: FloatLike,
) -> float:
    """C_b = 12.5 M_max / (2.5 M_max + 3 M_A + 4 M_B + 3 M_C) <= 1.67 (Eq. F1-1).

    All moments are absolute values within the unbraced segment. Both ends
    of the segment must be braced. For cantilevers with warping prevented at
    the support and an unbraced free end, use C_b = 1.0 (Section F1(c)).
    """
    M_max, M_A, M_B, M_C = (abs(float(m)) for m in (maximum_moment, quarter_point_moment, centerline_moment,
                                                     three_quarter_point_moment))
    if M_max == 0:
        return 1.0
    C_b = 12.5 * M_max / (2.5 * M_max + 3 * M_A + 4 * M_B + 3 * M_C)
    return min(C_b, MAXIMUM_LATERAL_TORSIONAL_BUCKLING_MODIFICATION_FACTOR)


def calculate_lateral_torsional_buckling_modification_factor_from_diagram(
    positions: Sequence[FloatLike],
    moments: Sequence[FloatLike],
    segment_start: FloatLike,
    segment_end: FloatLike,
) -> float:
    """C_b (Eq. F1-1) of one unbraced segment from a sampled moment diagram.

    M_max is the largest |M| at the sample points inside the segment, and
    M_A, M_B, M_C are |M| interpolated linearly at the quarter points (the
    end values are held outside the samples).
    """
    z = [float(p) for p in positions]
    m = [abs(float(v)) for v in moments]
    order = sorted(range(len(z)), key=z.__getitem__)
    z, m = [z[i] for i in order], [m[i] for i in order]
    a, b = float(segment_start), float(segment_end)

    def at(zq: float) -> float:
        if zq <= z[0]:
            return m[0]
        if zq >= z[-1]:
            return m[-1]
        for i in range(1, len(z)):
            if zq <= z[i]:
                return m[i - 1] + (zq - z[i - 1]) / (z[i] - z[i - 1]) * (m[i] - m[i - 1])
        return m[-1]

    inside = [mi for zi, mi in zip(z, m) if a <= zi <= b]
    M_max = max(inside) if inside else max(at(a), at(b))
    return calculate_lateral_torsional_buckling_modification_factor(
        M_max, at(a + 0.25 * (b - a)), at(a + 0.5 * (b - a)), at(a + 0.75 * (b - a))
    )


def calculate_limiting_lengths(
    yield_stress: FloatLike,
    effective_radius_of_gyration: FloatLike,
    torsional_constant: FloatLike,
    elastic_section_modulus_x_axis: FloatLike,
    flange_centroid_distance: FloatLike,
    youngs_modulus: FloatLike,
    alloy_family: AlloyFamily = AlloyFamily.AUSTENITIC,
    torsional_coefficient: FloatLike = 1.0,
) -> tuple[float, float, float]:
    """Limiting unbraced lengths (L_p, L_y, L_r) for lateral-torsional buckling.

    L_p = beta_p,LT r_ts sqrt(E/F_y)                                                         (Eq. F2-7)
    L_r = 1.95 r_ts beta_LT E / (0.30 F_y) sqrt(Jc/(S_x h_o) + sqrt((Jc/(S_x h_o))^2
          + 6.76 (0.30 F_y / (beta_LT E))^2))                                                 (Eq. F2-8)
    L_y = 1.95 beta_y,LT r_ts beta_LT E / F_y sqrt(Jc/(S_x h_o) + sqrt((Jc/(S_x h_o))^2
          + 6.76 (F_y / (beta_LT E))^2))                                                      (Eq. F2-9)
    c = 1.0 for doubly symmetric I-shapes (Eq. F2-11a).
    """
    beta_LT, beta_p, beta_y = LATERAL_TORSIONAL_BUCKLING_COEFFICIENTS[alloy_family]
    F_y, r_ts, E = float(yield_stress), float(effective_radius_of_gyration), float(youngs_modulus)
    jc = float(torsional_constant) * float(torsional_coefficient) / (
        float(elastic_section_modulus_x_axis) * float(flange_centroid_distance)
    )
    L_p = beta_p * r_ts * sqrt(E / F_y)
    L_r = 1.95 * r_ts * beta_LT * E / (0.30 * F_y) * sqrt(jc + sqrt(jc**2 + 6.76 * (0.30 * F_y / (beta_LT * E)) ** 2))
    L_y = 1.95 * beta_y * r_ts * beta_LT * E / F_y * sqrt(jc + sqrt(jc**2 + 6.76 * (F_y / (beta_LT * E)) ** 2))
    return L_p, L_y, L_r


def calculate_nominal_flexural_strength_major_axis(
    yield_stress: FloatLike,
    plastic_section_modulus_x_axis: FloatLike,
    elastic_section_modulus_x_axis: FloatLike,
    unbraced_length: FloatLike,
    limiting_lengths: tuple[FloatLike, FloatLike, FloatLike],
    effective_radius_of_gyration: FloatLike,
    torsional_constant: FloatLike,
    flange_centroid_distance: FloatLike,
    youngs_modulus: FloatLike,
    flange_class: ElementClass,
    web_class: ElementClass,
    flange_slenderness: FloatLike = 0.0,
    lateral_torsional_buckling_modification_factor: FloatLike = 1.0,
    alloy_family: AlloyFamily = AlloyFamily.AUSTENITIC,
    torsional_coefficient: FloatLike = 1.0,
) -> tuple[float, dict[str, float]]:
    """Nominal major-axis flexural strength M_n of a doubly symmetric I-shape
    with a compact web (Sections F2, F3). The least of:

    yielding (compact flange):       M_n = M_p = F_y Z_x                                       (Eq. F2-1)
    LTB, L_p < L_b <= L_y:           M_n = C_b [M_p - (M_p - M_y)(L_b - L_p)/(L_y - L_p)] <= M_p   (Eq. F2-2)
    LTB, L_y < L_b <= L_r:           M_n = C_b [M_y - (M_y - 0.30 M_y)((L_b - L_y)/(L_r - L_y))^alpha_LT]
                                     <= M_p, alpha_LT = 0.60 - 0.40 (L_b - L_y)/(L_r - L_y)   (Eqs. F2-3, F2-6)
    LTB, L_b > L_r:                  M_n = beta_LT F_cr S_x <= M_p                              (Eq. F2-4)
                                     F_cr = C_b pi^2 E / (L_b/r_ts)^2 sqrt(1 + 0.078 Jc/(S_x h_o) (L_b/r_ts)^2)  (Eq. F2-5)
    FLB, noncompact flange:          M_n = M_p - (M_p - F_y S_x)(lambda - lambda_p)/(lambda_r - lambda_p)  (Eq. F3-1)

    with M_y = F_y S_x. Returns (M_n, {limit state: M_n}).
    """
    if web_class != ElementClass.COMPACT:
        raise NotImplementedError("noncompact or slender web: Sections F4/F5 are not coded")
    F_y, S_x, E = float(yield_stress), float(elastic_section_modulus_x_axis), float(youngs_modulus)
    M_p = F_y * float(plastic_section_modulus_x_axis)
    M_y = F_y * S_x
    L_b = float(unbraced_length)
    L_p, L_y, L_r = (float(x) for x in limiting_lengths)
    C_b = float(lateral_torsional_buckling_modification_factor)
    beta_LT = LATERAL_TORSIONAL_BUCKLING_COEFFICIENTS[alloy_family][0]

    parts: dict[str, float] = {}
    if flange_class == ElementClass.COMPACT:
        parts["F2.1 yielding"] = M_p
    if L_p < L_b <= L_y:
        parts["F2.2 lateral-torsional buckling"] = min(C_b * (M_p - (M_p - M_y) * (L_b - L_p) / (L_y - L_p)), M_p)
    elif L_y < L_b <= L_r:
        alpha_LT = 0.60 - 0.40 * (L_b - L_y) / (L_r - L_y)
        parts["F2.2 lateral-torsional buckling"] = min(
            C_b * (M_y - (M_y - 0.30 * M_y) * ((L_b - L_y) / (L_r - L_y)) ** alpha_LT), M_p
        )
    elif L_b > L_r:
        r_ts = float(effective_radius_of_gyration)
        jc = float(torsional_constant) * float(torsional_coefficient) / (S_x * float(flange_centroid_distance))
        F_cr = C_b * pi**2 * E / (L_b / r_ts) ** 2 * sqrt(1 + 0.078 * jc * (L_b / r_ts) ** 2)
        parts["F2.2 lateral-torsional buckling"] = min(beta_LT * F_cr * S_x, M_p)
    if flange_class == ElementClass.NONCOMPACT:
        r = sqrt(E / F_y)
        lam_p, lam_r = 0.33 * r, 0.41 * r
        lam = float(flange_slenderness)
        parts["F3.2 flange local buckling"] = M_p - (M_p - F_y * S_x) * (lam - lam_p) / (lam_r - lam_p)
    elif flange_class == ElementClass.SLENDER:
        raise NotImplementedError("slender flange: Section F3 slender case is not coded")
    return min(parts.values()), parts


def calculate_nominal_flexural_strength_minor_axis(
    yield_stress: FloatLike,
    plastic_section_modulus_y_axis: FloatLike,
    elastic_section_modulus_y_axis: FloatLike,
    youngs_modulus: FloatLike,
    flange_class: ElementClass,
    flange_slenderness: FloatLike = 0.0,
) -> tuple[float, dict[str, float]]:
    """Nominal minor-axis flexural strength M_n of an I-shape (Section F6):

    yielding:                   M_n = M_p = F_y Z_y                                          (Eq. F6-1)
    FLB, noncompact flange:     M_n = M_p - (M_p - F_y S_y)(lambda - lambda_p)/(lambda_r - lambda_p)  (Eq. F6-2)

    Returns (M_n, {limit state: M_n}).
    """
    F_y = float(yield_stress)
    M_p = F_y * float(plastic_section_modulus_y_axis)
    parts = {"F6.1 yielding": M_p}
    if flange_class == ElementClass.NONCOMPACT:
        r = sqrt(float(youngs_modulus) / F_y)
        lam_p, lam_r = 0.33 * r, 0.41 * r
        parts["F6.2 flange local buckling"] = M_p - (M_p - F_y * float(elastic_section_modulus_y_axis)) * (
            float(flange_slenderness) - lam_p
        ) / (lam_r - lam_p)
    elif flange_class == ElementClass.SLENDER:
        raise NotImplementedError("slender flange: Eq. F6-3 is not coded")
    return min(parts.values()), parts
