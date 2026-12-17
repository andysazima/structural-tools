"""Constants for structural stainless steel design per AISC 370-25.

Values are from ANSI/AISC 370-25, "Specification for Structural Stainless Steel
Buildings" (December 8, 2025). Section, table and equation numbers are given
with each value.

Moduli are given in both ksi and MPa. The equation functions in this package
take plain floats (or forallpeople quantities, which they convert with float()),
so the caller must use one consistent unit system.
"""

from enum import Enum


class AlloyFamily(Enum):
    """Stainless steel alloy family (AISC 370-25 Section A3.1)."""

    AUSTENITIC = "austenitic"
    DUPLEX = "duplex"
    PRECIPITATION_HARDENING = "precipitation_hardening"


class BucklingCurve(Enum):
    """Column buckling curve of Table E3.1."""

    A = "A"
    B = "B"
    C = "C"


class LimitStateKind(Enum):
    """Kind of limit state, for the safety and resistance factors."""

    TENSION = "tension"
    COMPRESSION = "compression"
    FLEXURE = "flexure"
    SHEAR = "shear"


#: Modulus of elasticity E (Table User Note A3.1), ksi.
YOUNGS_MODULUS_KSI: dict[AlloyFamily, float] = {
    AlloyFamily.AUSTENITIC: 28000.0,
    AlloyFamily.DUPLEX: 29000.0,
    AlloyFamily.PRECIPITATION_HARDENING: 28500.0,
}

#: Modulus of elasticity E (Table User Note A3.1), MPa.
YOUNGS_MODULUS_MPA: dict[AlloyFamily, float] = {
    AlloyFamily.AUSTENITIC: 193000.0,
    AlloyFamily.DUPLEX: 200000.0,
    AlloyFamily.PRECIPITATION_HARDENING: 197000.0,
}

#: Shear modulus of elasticity G (Table User Note A3.1), ksi.
SHEAR_MODULUS_KSI: dict[AlloyFamily, float] = {
    AlloyFamily.AUSTENITIC: 10800.0,
    AlloyFamily.DUPLEX: 11200.0,
    AlloyFamily.PRECIPITATION_HARDENING: 11000.0,
}

#: Shear modulus of elasticity G (Table User Note A3.1), MPa.
SHEAR_MODULUS_MPA: dict[AlloyFamily, float] = {
    AlloyFamily.AUSTENITIC: 74500.0,
    AlloyFamily.DUPLEX: 77200.0,
    AlloyFamily.PRECIPITATION_HARDENING: 75800.0,
}

#: Safety factors for ASD (Sections D2, E1, F1, G1).
SAFETY_FACTOR_ASD: dict[LimitStateKind, float] = {
    LimitStateKind.TENSION: 1.67,  # D2(a), tensile yielding
    LimitStateKind.COMPRESSION: 1.67,  # E1
    LimitStateKind.FLEXURE: 1.67,  # F1
    LimitStateKind.SHEAR: 1.67,  # G1
}

#: Resistance factors for LRFD (Sections D2, E1, F1, G1).
RESISTANCE_FACTOR_LRFD: dict[LimitStateKind, float] = {
    LimitStateKind.TENSION: 0.90,
    LimitStateKind.COMPRESSION: 0.90,
    LimitStateKind.FLEXURE: 0.90,
    LimitStateKind.SHEAR: 0.90,
}

#: Table E3.1 buckling curve coefficients: (alpha, beta_0, beta_1, beta_2).
BUCKLING_CURVE_COEFFICIENTS: dict[BucklingCurve, tuple[float, float, float, float]] = {
    BucklingCurve.A: (0.56, 0.76, 0.41, 0.69),
    BucklingCurve.B: (0.58, 0.89, 0.46, 0.82),
    BucklingCurve.C: (0.69, 1.20, 0.50, 0.82),
}

#: Table F2.1 lateral-torsional buckling coefficients: (beta_LT, beta_p,LT, beta_y,LT).
LATERAL_TORSIONAL_BUCKLING_COEFFICIENTS: dict[AlloyFamily, tuple[float, float, float]] = {
    AlloyFamily.AUSTENITIC: (0.82, 0.90, 0.40),
    AlloyFamily.DUPLEX: (0.86, 1.10, 0.50),
}

#: Upper limit of the lateral-torsional buckling modification factor C_b (Eq. F1-1).
#: Note this is 1.67 in AISC 370-25, not the 3.0 of AISC 360-22.
MAXIMUM_LATERAL_TORSIONAL_BUCKLING_MODIFICATION_FACTOR: float = 1.67
