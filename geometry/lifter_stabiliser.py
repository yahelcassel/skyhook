"""
skyhook.geometry.lifter_stabiliser — Central lifter + 3 stabiliser drones (Concept 2).

The lifter bears 100% of the payload weight on a vertical cable.
The stabilisers form an inverted pyramid providing lateral tension only.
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


# ---------------------------------------------------------------------------
# Stabiliser sub-pyramid
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class StabiliserPyramidDescriptor:
    """Geometry of the inverted pyramid formed by the 3 stabilisers + apex."""

    base_vertices: Tuple[Vec3, Vec3, Vec3]
    apex: Vec3

    base_circumradius: float
    base_side_length: float
    base_inradius: float
    base_area: float
    base_perimeter: float

    pyramid_height: float
    slant_edge_length: float
    lateral_face_area: float
    total_lateral_area: float
    total_surface_area: float
    volume: float

    apex_half_angle_deg: float
    apex_half_angle_rad: float
    base_edge_elevation_deg: float
    base_edge_elevation_rad: float

    stabiliser_cable_lengths: Tuple[float, float, float]


def _build_stab_pyramid(
    stab_height: float,
    circumradius: float,
    apex_y: float,
) -> StabiliserPyramidDescriptor:
    verts: List[Vec3] = [
        drone_position(a, circumradius, stab_height) for a in DRONE_ANGLES_3
    ]
    apex: Vec3 = (0.0, apex_y, 0.0)

    R = circumradius
    a = equilateral_side_from_circumradius(R)
    r = equilateral_inradius(R)
    base_area = equilateral_area(a)
    perimeter = 3.0 * a

    h = stab_height - apex_y
    slant = math.sqrt(R ** 2 + h ** 2)

    lateral_face = (a / 4.0) * math.sqrt(max(0, 4 * slant ** 2 - a ** 2))
    total_lateral = 3.0 * lateral_face
    total_surface = total_lateral + base_area
    volume = (1.0 / 3.0) * base_area * h

    apex_half_rad = math.atan2(R, h) if h > 0 else math.pi / 2
    base_elev_rad = math.atan2(h, R) if R > 0 else math.pi / 2

    return StabiliserPyramidDescriptor(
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
        stabiliser_cable_lengths=(slant, slant, slant),
    )


# ---------------------------------------------------------------------------
# Full system descriptor
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Concept2Descriptor:
    """
    Complete description of the Concept 2 system at one instant.
    Wraps the stabiliser pyramid AND the central lifter geometry.
    """

    lifter_position: Vec3
    lifter_cable_length: float
    lifter_cable_vertical: bool

    stabiliser_pyramid: StabiliserPyramidDescriptor
    payload_top: Vec3

    lifter_load_fraction: float         # 1.0
    stabiliser_load_fraction: float     # 0.0

    stab_cable_depression_deg: float
    stab_cable_depression_rad: float

    total_cable_count: int              # 4

    def summary(self) -> str:
        sp = self.stabiliser_pyramid
        lines = [
            "╔══════════════════════════════════════════════════════╗",
            "║  CONCEPT 2 — CENTRAL LIFTER + 3 STABILISERS        ║",
            "╚══════════════════════════════════════════════════════╝",
            "",
            "Central lifter drone:",
            f"  position             = ({self.lifter_position[0]:+.4f}, "
            f"{self.lifter_position[1]:+.4f}, {self.lifter_position[2]:+.4f})",
            f"  cable length (vert.) = {self.lifter_cable_length:12.4f}",
            f"  load fraction        = {self.lifter_load_fraction:12.1%}",
            "",
            "Stabiliser triangle (drone plane):",
            f"  circumradius (R)     = {sp.base_circumradius:12.4f}",
            f"  side length  (a)     = {sp.base_side_length:12.4f}",
            f"  inradius     (r)     = {sp.base_inradius:12.4f}",
            f"  area                 = {sp.base_area:12.4f}",
            "",
            "Stabiliser cables:",
            f"  cable length (slant) = {sp.slant_edge_length:12.4f}",
            f"  depression angle     = {self.stab_cable_depression_deg:8.2f}°  (below horiz.)",
            f"  load fraction (each) = {self.stabiliser_load_fraction:12.1%}  (lateral only)",
            "",
            "Inverted pyramid (stabilisers → payload):",
            f"  height (vert.)       = {sp.pyramid_height:12.4f}",
            f"  volume               = {sp.volume:12.4f}",
            f"  apex half-angle      = {sp.apex_half_angle_deg:8.2f}°",
            "",
            "Vertices (x, y, z):",
            f"  Lifter : ({self.lifter_position[0]:+.4f}, "
            f"{self.lifter_position[1]:+.4f}, {self.lifter_position[2]:+.4f})",
        ]
        for label, v in zip(["Stab A", "Stab B", "Stab C"], sp.base_vertices):
            lines.append(f"  {label} : ({v[0]:+.4f}, {v[1]:+.4f}, {v[2]:+.4f})")
        lines.append(
            f"  Apex   : ({sp.apex[0]:+.4f}, {sp.apex[1]:+.4f}, {sp.apex[2]:+.4f})"
        )
        return "\n".join(lines)

    def to_dict(self) -> dict:
        sp = self.stabiliser_pyramid
        return {
            "lifter_position": list(self.lifter_position),
            "lifter_cable_length": self.lifter_cable_length,
            "lifter_load_fraction": self.lifter_load_fraction,
            "stabiliser_load_fraction": self.stabiliser_load_fraction,
            "stab_cable_depression_deg": self.stab_cable_depression_deg,
            "total_cable_count": self.total_cable_count,
            "payload_top": list(self.payload_top),
            "stabiliser_pyramid": {
                "base_vertices": [list(v) for v in sp.base_vertices],
                "apex": list(sp.apex),
                "base_circumradius": sp.base_circumradius,
                "base_side_length": sp.base_side_length,
                "base_inradius": sp.base_inradius,
                "base_area": sp.base_area,
                "pyramid_height": sp.pyramid_height,
                "slant_edge_length": sp.slant_edge_length,
                "volume": sp.volume,
                "apex_half_angle_deg": sp.apex_half_angle_deg,
                "stabiliser_cable_lengths": list(sp.stabiliser_cable_lengths),
            },
        }


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------
def compute_concept2(
    drone_height: float,
    formation_circumradius: float,
    apex_y: float,
) -> Concept2Descriptor:
    lifter_pos: Vec3 = (0.0, drone_height, 0.0)
    payload_top: Vec3 = (0.0, apex_y, 0.0)
    lifter_cable = drone_height - apex_y

    sp = _build_stab_pyramid(drone_height, formation_circumradius, apex_y)

    R = formation_circumradius
    h = drone_height - apex_y
    depression_rad = math.atan2(h, R) if R > 0 else math.pi / 2

    return Concept2Descriptor(
        lifter_position=lifter_pos,
        lifter_cable_length=lifter_cable,
        lifter_cable_vertical=True,
        stabiliser_pyramid=sp,
        payload_top=payload_top,
        lifter_load_fraction=1.0,
        stabiliser_load_fraction=0.0,
        stab_cable_depression_deg=math.degrees(depression_rad),
        stab_cable_depression_rad=depression_rad,
        total_cable_count=4,
    )


def compute_landing_concept2(
    initial_height: float,
    separation_speed: float,
    descent_speed: float,
    initial_formation_radius: float = 1.6,
    payload_height: float = 1.6,
    initial_cable_gap: float = 0.65,
    drone_body_thickness: float = 0.35,
    winch_radius: float = 0.18,
) -> Concept2Descriptor:
    init_py = initial_payload_y(
        initial_height, payload_height,
        drone_body_thickness, winch_radius, initial_cable_gap,
    )
    landing_py = payload_height / 2.0
    t_land = landing_time(init_py, landing_py, descent_speed)
    R_land = initial_formation_radius + separation_speed * t_land
    apex_y = landing_py + payload_height / 2.0

    return compute_concept2(
        drone_height=initial_height,
        formation_circumradius=R_land,
        apex_y=apex_y,
    )
