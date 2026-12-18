"""Calculation tools for notebooks"""

from math import floor, log10

from structural_tools.typing import FloatLike


def _format_check_number(value: FloatLike, sig_figs: int = 3) -> str:
    """LaTeX for a check_value operand: sig_figs significant figures, fixed point for 0.001 <= |v| < 1e6
    (3822 mm, not 3.82e+03 mm), trailing zeros dropped, with any unit set upright after a space."""
    number = abs(float(value))
    if number == 0 or 1e-3 <= number < 1e6:
        decimals = 0 if number == 0 else max(0, sig_figs - 1 - floor(log10(number)))
        spec = f".{decimals}f"
    else:
        spec = f".{sig_figs}g"
    text = format(value, spec)
    number_text, _, unit = text.partition(" ")
    if "." in number_text and "e" not in number_text:
        number_text = number_text.rstrip("0").rstrip(".")  # as .3g would: 1.00 -> 1
    return rf"{number_text}\ \mathrm{{{unit}}}" if unit else number_text


def check_value(value: FloatLike, check_value: FloatLike = 1.0, inequality: str = "leq"):
    pass_latex = r"\textbf{\color{OK}OK}\ {\color{OK}\checkmark}"
    fail_latex = r"\textbf{{\color{NG}NG !}}"
    outcome = fail_latex
    operator = "ERROR"
    match inequality:
        case "leq" | "<=":
            if value <= check_value:
                outcome = pass_latex
                operator = "\\leq"
            else:
                operator = "\\gt"
        case "lt" | "<":
            if value < check_value:
                outcome = pass_latex
                operator = "\\lt"
            else:
                operator = "\\geq"
        case "geq" | ">=":
            if value >= check_value:
                outcome = pass_latex
                operator = "\\geq"
            else:
                operator = "\\lt"
        case "gt" | ">":
            if value > check_value:
                outcome = pass_latex
                operator = "\\gt"
            else:
                operator = "\\leq"
        case "eq" | "=":
            if value == check_value:
                outcome = pass_latex
                operator = "="
            else:
                operator = "\\neq"
    return f"{_format_check_number(value)} {operator} {_format_check_number(check_value)} \\quad {outcome}"


VALID_RETURN_UNITS_FEET = {"feet", "ft"}
VALID_RETURN_UNITS_INCHES = {"inches", "in", "inch"}
VALID_RETURN_UNITS = VALID_RETURN_UNITS_FEET.union(VALID_RETURN_UNITS_INCHES)


def feet_inches(
    feet: float = 0,
    inches: float = 0,
    return_unit: str = "feet",
) -> float:
    if return_unit not in VALID_RETURN_UNITS:
        raise ValueError(f"Invalid return unit {return_unit}. Use one of {VALID_RETURN_UNITS}")

    # Default to calc'ing inches. Then convert to feet if asked to.

    length = (feet * 12) + inches
    if return_unit in {"feet", "ft"}:
        length = length / 12

    return length
