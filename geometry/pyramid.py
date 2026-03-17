"""
skyhook.geometry.pyramid — Inverted triangular pyramid (Concept 1).

Three drones form the base triangle; the payload is the apex below.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple, List

from .primitives import (
    Vec3,
    DRONE_ANGLES_3,
    drone_position,
    equilateral_side_from_circumradius,
    equilateral_inradius,
    equilateral_area,
    landing_time,
    initial_payload_y,
)


@dataclass(frozen=True)
class PyramidDescriptor:
    """
    Complete mathematical description of the inverted triangular pyramid
    at a single instant.

    All lengths share the input unit system.
    Angles stored in both degrees and radians.
    """

    # --- vertices ---
    base_vertices: Tuple[Vec3, Vec3, Vec3]
    apex: Vec3

    # --- base triangle (equilateral) ---
    base_circumradius: float
    base_side_length: float
    base_inradius: float
    base_area: float
    base_perimeter: float

    # --- pyramid overall ---
    pyramid_height: float
    slant_edge_length: float
    lateral_face_area: float
    total_lateral_area: float
    total_surface_area: float
    volume: float

    # --- angles ---
    apex_half_angle_deg: float
    apex_half_angle_rad: float
    base_edge_elevation_deg: float
    base_edge_elevation_rad: float
    dihedral_angle_deg: float
    dihedral_angle_rad: float

    # --- convenience ---
    cable_lengths: Tuple[float, float, float]

    def summary(self) -> str:
        lines = [
            "╔══════════════════════════════════════════════════════╗",
            "║   INVERTED TRIANGULAR PYRAMID — LANDING GEOMETRY    ║",
            "╚══════════════════════════════════════════════════════╝",
            "",
            "Base triangle (drone plane):",
            f"  circumradius (R)     = {self.base_circumradius:12.4f}",
            f"  side length  (a)     = {self.base_side_length:12.4f}",
            f"  inradius     (r)     = {self.base_inradius:12.4f}",
            f"  area                 = {self.base_area:12.4f}",
            f"  perimeter            = {self.base_perimeter:12.4f}",
            "",
            "Pyramid:",
            f"  height (vert.)       = {self.pyramid_height:12.4f}",
            f"  slant edge (cable)   = {self.slant_edge_length:12.4f}",
            f"  volume               = {self.volume:12.4f}",
            f"  lateral face area    = {self.lateral_face_area:12.4f}",
            f"  total surface area   = {self.total_surface_area:12.4f}",
            "",
            "Angles:",
            f"  apex half-angle      = {self.apex_half_angle_deg:8.2f}°",
            f"  base-edge elevation  = {self.base_edge_elevation_deg:8.2f}°",
            f"  dihedral (base edge) = {self.dihedral_angle_deg:8.2f}°",
            "",
            "Vertices (x, y, z):",
        ]
        for label, v in zip(["Drone A", "Drone B", "Drone C"], self.base_vertices):
            lines.append(f"  {label}: ({v[0]:+.4f}, {v[1]:+.4f}, {v[2]:+.4f})")
        lines.append(f"  Apex  : ({self.apex[0]:+.4f}, {self.apex[1]:+.4f}, {self.apex[2]:+.4f})")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "base_vertices": [list(v) for v in self.base_vertices],
            "apex": list(self.apex),
            "base_circumradius": self.base_circumradius,
            "base_side_length": self.base_side_length,
            "base_inradius": self.base_inradius,
            "base_area": self.base_area,
            "base_perimeter": self.base_perimeter,
            "pyramid_height": self.pyramid_height,
            "slant_edge_length": self.slant_edge_length,
            "lateral_face_area": self.lateral_face_area,
            "total_lateral_area": self.total_lateral_area,
            "total_surface_area": self.total_surface_area,
            "volume": self.volume,
            "apex_half_angle_deg": self.apex_half_angle_deg,
            "apex_half_angle_rad": self.apex_half_angle_rad,
            "base_edge_elevation_deg": self.base_edge_elevation_deg,
            "base_edge_elevation_rad": self.base_edge_elevation_rad,
            "dihedral_angle_deg": self.dihedral_angle_deg,
            "dihedral_angle_rad": self.dihedral_angle_rad,
            "cable_lengths": list(self.cable_lengths),
        }


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------
def compute_pyramid(
    drone_height: float,
    formation_circumradius: float,
    apex_y: float,
) -> PyramidDescriptor:
    """
    Build a full PyramidDescriptor for the current instant.

    Parameters
    ----------
    drone_height :            Y coordinate of every drone.
    formation_circumradius :  Circumradius of the equilateral triangle in XZ.
    apex_y :                  Y coordinate of the payload attachment point.
    """
    verts: List[Vec3] = [
        drone_position(a, formation_circumradius, drone_height)
        for a in DRONE_ANGLES_3
    ]
    apex: Vec3 = (0.0, apex_y, 0.0)

    R = formation_circumradius
    a = equilateral_side_from_circumradius(R)
    r = equilateral_inradius(R)
    base_area = equilateral_area(a)
    perimeter = 3.0 * a

    h = drone_height - apex_y
    slant = math.sqrt(R ** 2 + h ** 2)

    lateral_face = (a / 4.0) * math.sqrt(max(0, 4 * slant ** 2 - a ** 2))
    total_lateral = 3.0 * lateral_face
    total_surface = total_lateral + base_area
    volume = (1.0 / 3.0) * base_area * h

    apex_half_rad = math.atan2(R, h) if h > 0 else math.pi / 2
    base_elev_rad = math.atan2(h, R) if R > 0 else math.pi / 2

    # Dihedral along a base edge: tan(dihedral) = h / r
    if r > 0:
        h_face = math.sqrt(max(0, slant ** 2 - (a / 2) ** 2))
        dihedral_rad = math.atan2(h, r) if h_face > 0 else 0.0
    else:
        dihedral_rad = math.pi / 2 if h > 0 else 0.0

    return PyramidDescriptor(
        base_vertices=tuple(verts),  # type: ignore[arg-type]
        apex=apex,
        base_circumradius=R,
        base_side_length=a,
        base_inradius=r,
        base_area=base_area,
        base_perimeter=perimeter,
        pyramid_height=h,
        slant_edge_length=slant,
        lateral_face_area=lateral_face,
        total_lateral_area=total_lateral,
        total_surface_area=total_surface,
        volume=volume,
        apex_half_angle_deg=math.degrees(apex_half_rad),
        apex_half_angle_rad=apex_half_rad,
        base_edge_elevation_deg=math.degrees(base_elev_rad),
        base_edge_elevation_rad=base_elev_rad,
        dihedral_angle_deg=math.degrees(dihedral_rad),
        dihedral_angle_rad=dihedral_rad,
        cable_lengths=(slant, slant, slant),
    )


# ---------------------------------------------------------------------------
# Convenience: compute landing-time pyramid from user parameters
# ---------------------------------------------------------------------------
def compute_landing_pyramid(
    initial_height: float,
    separation_speed: float,
    descent_speed: float,
    initial_formation_radius: float = 1.6,
    payload_height: float = 1.6,
    initial_cable_gap: float = 0.65,
    drone_body_thickness: float = 0.35,
    winch_radius: float = 0.18,
) -> PyramidDescriptor:
    """
    Analytically compute the pyramid at the instant the payload lands.
    """
    init_py = initial_payload_y(
        initial_height, payload_height,
        drone_body_thickness, winch_radius, initial_cable_gap,
    )
    landing_py = payload_height / 2.0
    t_land = landing_time(init_py, landing_py, descent_speed)
    R_land = initial_formation_radius + separation_speed * t_land
    apex_y = landing_py + payload_height / 2.0

    return compute_pyramid(
        drone_height=initial_height,
        formation_circumradius=R_land,
        apex_y=apex_y,
    )
