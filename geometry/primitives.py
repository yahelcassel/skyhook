"""
skyhook.geometry.primitives — Shared low-level helpers.

Vec3 type alias, distance, equilateral-triangle properties,
drone-position generator.
"""

from __future__ import annotations

import math
from typing import Tuple

# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------
Vec3 = Tuple[float, float, float]

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DRONE_ANGLES_3: Tuple[float, ...] = (
    0.0,
    2.0 * math.pi / 3.0,
    4.0 * math.pi / 3.0,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def drone_position(angle: float, circumradius: float, height: float) -> Vec3:
    """Point on a horizontal circle at *height*, radius *circumradius*."""
    return (
        math.cos(angle) * circumradius,
        height,
        math.sin(angle) * circumradius,
    )


def distance_3d(a: Vec3, b: Vec3) -> float:
    return math.sqrt(sum((ai - bi) ** 2 for ai, bi in zip(a, b)))


def equilateral_side_from_circumradius(R: float) -> float:
    """Side length of an equilateral triangle with circumradius R."""
    return R * math.sqrt(3)


def equilateral_inradius(R: float) -> float:
    """Inradius = R / 2 for an equilateral triangle."""
    return R / 2.0


def equilateral_area(side: float) -> float:
    """Area of an equilateral triangle with a given side length."""
    return (math.sqrt(3) / 4.0) * side ** 2


def landing_time(
    initial_payload_y: float,
    landing_payload_y: float,
    descent_speed: float,
) -> float:
    """Seconds until the payload centre reaches *landing_payload_y*."""
    if initial_payload_y <= landing_payload_y:
        return 0.0
    return (initial_payload_y - landing_payload_y) / descent_speed


def initial_payload_y(
    drone_height: float,
    payload_height: float,
    body_thickness: float,
    winch_radius: float,
    cable_gap: float,
) -> float:
    """Compute initial payload-centre Y using the JS reset logic."""
    winch_bottom = drone_height - body_thickness / 2 - winch_radius * 2
    desired_top = winch_bottom - cable_gap
    return max(payload_height / 2, desired_top - payload_height / 2)
