"""Doubly symmetric welded (built-up) stainless I-section made of three plates.

Geometry is defined by the flange centroid spacing h_o, which equals the
flange midsurface spacing of a shell model, so the properties here match a
shell model of the same girder (with the web taken between the flanges).

All properties are plain floats in the units of the inputs (e.g. mm in,
mm^2, mm^4 out). forallpeople quantities are converted with float(), which
gives SI base units (m), so pass either all floats or all quantities.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

from ..typing import FloatLike


@dataclass(frozen=True)
class WeldedISection:
    """Doubly symmetric welded I-section.

    Args:
        flange_width: b_f
        flange_thickness: t_f
        flange_centroid_distance: h_o, distance between the flange centroids
        web_thickness: t_w
    """

    flange_width: float
    flange_thickness: float
    flange_centroid_distance: float
    web_thickness: float

    @classmethod
    def from_plates(
        cls,
        flange_width: FloatLike,
        flange_thickness: FloatLike,
        flange_centroid_distance: FloatLike,
        web_thickness: FloatLike,
    ) -> WeldedISection:
        """Build from plate dimensions given as floats or forallpeople quantities."""
        return cls(float(flange_width), float(flange_thickness), float(flange_centroid_distance), float(web_thickness))

    # ---- geometry -------------------------------------------------------
    @property
    def depth(self) -> float:
        """Overall depth d = h_o + t_f."""
        return self.flange_centroid_distance + self.flange_thickness

    @property
    def clear_web_height(self) -> float:
        """Clear distance between flanges h = h_o - t_f (Table B4.1, Section G2.1, welded sections)."""
        return self.flange_centroid_distance - self.flange_thickness

    @property
    def flange_area(self) -> float:
        """Area of one flange A_f = b_f t_f."""
        return self.flange_width * self.flange_thickness

    @property
    def web_shear_area(self) -> float:
        """Web area for shear A_w = d t_w (Section G2.1: overall depth times web thickness)."""
        return self.depth * self.web_thickness

    # ---- section properties ----------------------------------------------
    @property
    def area(self) -> float:
        """Gross area A_g = 2 b_f t_f + h t_w."""
        return 2 * self.flange_area + self.clear_web_height * self.web_thickness

    @property
    def second_moment_of_area_x_axis(self) -> float:
        """Major-axis second moment of area I_x."""
        b_f, t_f, h_o, t_w, h = (self.flange_width, self.flange_thickness, self.flange_centroid_distance,
                                 self.web_thickness, self.clear_web_height)
        return 2 * (b_f * t_f**3 / 12 + b_f * t_f * (h_o / 2) ** 2) + t_w * h**3 / 12

    @property
    def second_moment_of_area_y_axis(self) -> float:
        """Minor-axis second moment of area I_y."""
        return 2 * self.flange_thickness * self.flange_width**3 / 12 + self.clear_web_height * self.web_thickness**3 / 12

    @property
    def elastic_section_modulus_x_axis(self) -> float:
        """S_x = I_x / (d/2)."""
        return self.second_moment_of_area_x_axis / (self.depth / 2)

    @property
    def elastic_section_modulus_y_axis(self) -> float:
        """S_y = I_y / (b_f/2)."""
        return self.second_moment_of_area_y_axis / (self.flange_width / 2)

    @property
    def plastic_section_modulus_x_axis(self) -> float:
        """Z_x = A_f h_o + t_w h^2 / 4."""
        return self.flange_area * self.flange_centroid_distance + self.web_thickness * self.clear_web_height**2 / 4

    @property
    def plastic_section_modulus_y_axis(self) -> float:
        """Z_y = t_f b_f^2 / 2 + h t_w^2 / 4."""
        return self.flange_thickness * self.flange_width**2 / 2 + self.clear_web_height * self.web_thickness**2 / 4

    @property
    def torsional_constant(self) -> float:
        """St Venant torsional constant J of the open thick-plate section,
        J = sum (b t^3 / 3)(1 - 0.63 t / b). The plain sum of b t^3 / 3
        overestimates J noticeably for thick flanges."""
        b_f, t_f, t_w, h = self.flange_width, self.flange_thickness, self.web_thickness, self.clear_web_height
        return (2 * b_f * t_f**3 * (1 - 0.63 * t_f / b_f) + h * t_w**3 * (1 - 0.63 * t_w / h)) / 3

    @property
    def warping_constant(self) -> float:
        """C_w = I_y h_o^2 / 4 for a doubly symmetric I-shape (Section F2 user note)."""
        return self.second_moment_of_area_y_axis * self.flange_centroid_distance**2 / 4

    @property
    def radius_of_gyration_x_axis(self) -> float:
        """r_x = sqrt(I_x / A_g)."""
        return sqrt(self.second_moment_of_area_x_axis / self.area)

    @property
    def radius_of_gyration_y_axis(self) -> float:
        """r_y = sqrt(I_y / A_g)."""
        return sqrt(self.second_moment_of_area_y_axis / self.area)

    @property
    def effective_radius_of_gyration(self) -> float:
        """r_ts = sqrt(sqrt(I_y C_w) / S_x) (Eq. F2-10)."""
        return sqrt(sqrt(self.second_moment_of_area_y_axis * self.warping_constant) / self.elastic_section_modulus_x_axis)

    # ---- slenderness (Table B4.1a / B4.1b) -------------------------------
    @property
    def flange_slenderness(self) -> float:
        """lambda_f = b / t with b = b_f / 2 (Table B4.1a case 1, Table B4.1b case 4)."""
        return self.flange_width / 2 / self.flange_thickness

    @property
    def web_slenderness(self) -> float:
        """lambda_w = h / t_w (Table B4.1a case 2, Table B4.1b case 5)."""
        return self.clear_web_height / self.web_thickness
