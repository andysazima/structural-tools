"""Width-to-thickness classification of I-section elements per AISC 370-25 Section B4.1.

Tables B4.1a (members in axial compression) and B4.1b (members in flexure), for
the flanges and web of doubly symmetric I-shapes. Limits are multiples of
sqrt(E / F_y).
"""

from enum import Enum
from math import sqrt

from ..typing import FloatLike


class ElementClass(Enum):
    """Element classification for flexure (Table B4.1b)."""

    COMPACT = "compact"
    NONCOMPACT = "noncompact"
    SLENDER = "slender"


def flange_limits_flexure(yield_stress: FloatLike, youngs_modulus: FloatLike) -> tuple[float, float]:
    """Flange of an I-shape in flexure (Table B4.1b case 4): (lambda_p, lambda_r) = (0.33, 0.41) sqrt(E/F_y)."""
    r = sqrt(float(youngs_modulus) / float(yield_stress))
    return 0.33 * r, 0.41 * r


def web_limits_flexure(yield_stress: FloatLike, youngs_modulus: FloatLike) -> tuple[float, float]:
    """Web of a doubly symmetric I-shape in flexure (Table B4.1b case 5):
    (lambda_p, lambda_r) = (2.54, 3.01) sqrt(E/F_y)."""
    r = sqrt(float(youngs_modulus) / float(yield_stress))
    return 2.54 * r, 3.01 * r


def flange_limit_compression(yield_stress: FloatLike, youngs_modulus: FloatLike) -> float:
    """Flange of an I-shape in axial compression (Table B4.1a case 1): lambda_r = 0.41 sqrt(E/F_y)."""
    return 0.41 * sqrt(float(youngs_modulus) / float(yield_stress))


def web_limit_compression(yield_stress: FloatLike, youngs_modulus: FloatLike) -> float:
    """Web of a doubly symmetric I-shape in axial compression (Table B4.1a case 2): lambda_r = 1.24 sqrt(E/F_y)."""
    return 1.24 * sqrt(float(youngs_modulus) / float(yield_stress))


def classify_for_flexure(slenderness: FloatLike, limit_compact: FloatLike, limit_noncompact: FloatLike) -> ElementClass:
    """Compact if lambda <= lambda_p, noncompact if lambda <= lambda_r, else slender (Section B4.1b)."""
    lam = float(slenderness)
    if lam <= float(limit_compact):
        return ElementClass.COMPACT
    if lam <= float(limit_noncompact):
        return ElementClass.NONCOMPACT
    return ElementClass.SLENDER


def is_slender_for_compression(slenderness: FloatLike, limit: FloatLike) -> bool:
    """An element is slender in axial compression if lambda > lambda_r (Section B4.1a)."""
    return float(slenderness) > float(limit)
