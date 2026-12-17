"""Shear per AISC 370-25 Chapter G, for I-shapes.

Pure equation functions; plain floats in, plain float out, in any consistent
unit system (forallpeople quantities are converted with float()).

Coded: G2.1 major-axis shear of webs without tension field action
(Eqs. G2-1 to G2-3), the G2.2 coefficient C_v2 (Eqs. G2-8 to G2-11, used by
G5), and G5 minor-axis shear of doubly symmetric I-shapes (Eq. G5-1).
Not coded: G2.2 tension field action (G2-6, G2-7), G3, G4, G6, G9 torsion.
"""

from math import sqrt

from ..typing import FloatLike

#: Web plate shear buckling coefficient for webs without transverse stiffeners (Section G2.1(b)(2)).
WEB_SHEAR_BUCKLING_COEFFICIENT_UNSTIFFENED: float = 5.34

#: Shear buckling coefficient for the flanges in minor-axis shear (Section G5).
FLANGE_SHEAR_BUCKLING_COEFFICIENT: float = 1.2


def calculate_web_shear_strength_coefficient_cv1(
    web_slenderness: FloatLike,
    yield_stress: FloatLike,
    youngs_modulus: FloatLike,
    shear_buckling_coefficient: FloatLike = WEB_SHEAR_BUCKLING_COEFFICIENT_UNSTIFFENED,
) -> float:
    """Web shear strength coefficient C_v1 (Section G2.1(b)), with k = sqrt(k_v E / F_y):

    lambda <= 0.59 k:   C_v1 = 1.2                          (Eq. G2-2)
    lambda >  0.59 k:   C_v1 = 1.55 k / (0.7 k + lambda)    (Eq. G2-3)
    """
    lam = float(web_slenderness)
    k = sqrt(float(shear_buckling_coefficient) * float(youngs_modulus) / float(yield_stress))
    if lam <= 0.59 * k:
        return 1.2
    return 1.55 * k / (0.7 * k + lam)


def calculate_nominal_shear_strength_major_axis(
    yield_stress: FloatLike,
    web_shear_area: FloatLike,
    web_shear_strength_coefficient: FloatLike,
) -> float:
    """Nominal major-axis shear strength V_n = 0.6 F_y A_w C_v1 (Eq. G2-1), A_w = d t_w."""
    return 0.6 * float(yield_stress) * float(web_shear_area) * float(web_shear_strength_coefficient)


def calculate_shear_buckling_coefficient_cv2(
    slenderness: FloatLike,
    shear_buckling_coefficient: FloatLike,
    yield_stress: FloatLike,
    youngs_modulus: FloatLike,
) -> float:
    """Shear buckling strength coefficient C_v2 (Section G2.2), with k = sqrt(k_v E / F_y):

    lambda <= 0.33 k:           C_v2 = 1.2                                       (Eq. G2-8)
    0.33 k < lambda <= 0.97 k:  C_v2 = 1.2 - 0.62 (lambda / k - 0.33)            (Eq. G2-9)
    0.97 k < lambda <= 2.68 k:  C_v2 = (5.02 k - lambda) / (1.62 k + 3.55 lambda)  (Eq. G2-10)
    lambda > 2.68 k:            C_v2 = 1.51 k_v E / (lambda^2 F_y)               (Eq. G2-11)
    """
    lam, k_v = float(slenderness), float(shear_buckling_coefficient)
    E, F_y = float(youngs_modulus), float(yield_stress)
    k = sqrt(k_v * E / F_y)
    if lam <= 0.33 * k:
        return 1.2
    if lam <= 0.97 * k:
        return 1.2 - 0.62 * (lam / k - 0.33)
    if lam <= 2.68 * k:
        return (5.02 * k - lam) / (1.62 * k + 3.55 * lam)
    return 1.51 * k_v * E / (lam**2 * F_y)


def calculate_nominal_shear_strength_minor_axis(
    yield_stress: FloatLike,
    flange_width: FloatLike,
    flange_thickness: FloatLike,
    youngs_modulus: FloatLike,
    number_of_flanges: int = 2,
) -> tuple[float, float]:
    """Nominal minor-axis shear strength of a doubly symmetric I-shape (Section G5):
    V_n = 0.6 F_y b_f t_f C_v2 per flange (Eq. G5-1), C_v2 with lambda = b_f / (2 t_f)
    and k_v = 1.2. Returns (V_n of all flanges, C_v2)."""
    b_f, t_f = float(flange_width), float(flange_thickness)
    C_v2 = calculate_shear_buckling_coefficient_cv2(b_f / (2 * t_f), FLANGE_SHEAR_BUCKLING_COEFFICIENT, yield_stress,
                                                    youngs_modulus)
    return number_of_flanges * 0.6 * float(yield_stress) * b_f * t_f * C_v2, C_v2
