"""Combined forces per AISC 370-25 Chapter H, and available strength.

Coded: H1.1 doubly symmetric members in flexure and axial force
(Eqs. H1-1a, H1-1b). The C_b increase for concurrent axial tension (H1.2) is
not applied, which is conservative.
"""

from ..typing import FloatLike
from .. import DesignMethod
from .constants import RESISTANCE_FACTOR_LRFD, SAFETY_FACTOR_ASD, LimitStateKind


def calculate_available_strength(
    nominal_strength: FloatLike,
    limit_state_kind: LimitStateKind,
    design_method: DesignMethod = DesignMethod.ASD,
) -> float:
    """Available strength: R_n / Omega (ASD) or phi R_n (LRFD), with the factors of Sections D2, E1, F1, G1."""
    R_n = float(nominal_strength)
    if design_method == DesignMethod.ASD:
        return R_n / SAFETY_FACTOR_ASD[limit_state_kind]
    return R_n * RESISTANCE_FACTOR_LRFD[limit_state_kind]


def calculate_axial_flexure_interaction(
    required_axial_strength: FloatLike,
    available_axial_strength: FloatLike,
    required_flexural_strength_x_axis: FloatLike,
    available_flexural_strength_x_axis: FloatLike,
    required_flexural_strength_y_axis: FloatLike,
    available_flexural_strength_y_axis: FloatLike,
) -> tuple[float, str]:
    """Interaction ratio of Section H1.1 (all terms taken as absolute values):

    P_r/P_c >= 0.2:   P_r/P_c + 8/9 (M_rx/M_cx + M_ry/M_cy) <= 1.0     (Eq. H1-1a)
    P_r/P_c <  0.2:   P_r/(2 P_c) + (M_rx/M_cx + M_ry/M_cy) <= 1.0     (Eq. H1-1b)

    P_c is the available tensile strength when P_r is tension and the
    available compressive strength when it is compression.
    Returns (ratio, equation name).
    """
    P_r, P_c = abs(float(required_axial_strength)), float(available_axial_strength)
    flexure = abs(float(required_flexural_strength_x_axis)) / float(available_flexural_strength_x_axis) + abs(
        float(required_flexural_strength_y_axis)
    ) / float(available_flexural_strength_y_axis)
    if P_r / P_c >= 0.2:
        return P_r / P_c + 8.0 / 9.0 * flexure, "H1-1a"
    return P_r / (2 * P_c) + flexure, "H1-1b"
