"""
skyhook.sim.concept1 — Simulation state for Concept 1 (three equal drones).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List

from ..geometry.primitives import Vec3, initial_payload_y as _init_py
from ..geometry.pyramid import compute_pyramid, compute_landing_pyramid, PyramidDescriptor
from .constants import (
    C1_DRONE_BODY_THICKNESS, C1_DRONE_WINCH_RADIUS,
    PAYLOAD_HEIGHT, INITIAL_FORMATION_RADIUS, INITIAL_CABLE_GAP,
    DRONE_ANGLES_3,
)


@dataclass
class SimStateConcept1:
    """Mutable state for the 3-drone equal-load descent."""

    # User parameters
    initial_height: float = 20.0
    separation_speed: float = 2.0
    descent_speed: float = 5.0

    # Evolving state
    formation_radius: float = INITIAL_FORMATION_RADIUS
    payload_center_y: float = 0.0
    running: bool = False
    elapsed: float = 0.0

    # Derived positions
    drone_positions: List[Vec3] = field(default_factory=list)
    payload_top: Vec3 = (0.0, 0.0, 0.0)
    winch_attach_points: List[Vec3] = field(default_factory=list)

    # -----------------------------------------------------------------
    def reset(
        self,
        initial_height: float | None = None,
        separation_speed: float | None = None,
        descent_speed: float | None = None,
        autostart: bool = True,
    ) -> None:
        if initial_height is not None:
            self.initial_height = max(1.0, initial_height)
        if separation_speed is not None:
            self.separation_speed = max(0.0, separation_speed)
        if descent_speed is not None:
            self.descent_speed = max(0.1, descent_speed)

        self.formation_radius = INITIAL_FORMATION_RADIUS
        self.elapsed = 0.0

        self.payload_center_y = _init_py(
            self.initial_height, PAYLOAD_HEIGHT,
            C1_DRONE_BODY_THICKNESS, C1_DRONE_WINCH_RADIUS,
            INITIAL_CABLE_GAP,
        )
        self._sync_positions()
        self.running = autostart and self.payload_center_y > PAYLOAD_HEIGHT / 2

    # -----------------------------------------------------------------
    def step(self, dt: float) -> None:
        if not self.running:
            return
        self.elapsed += dt
        self.formation_radius += self.separation_speed * dt
        self.payload_center_y -= self.descent_speed * dt

        if self.payload_center_y <= PAYLOAD_HEIGHT / 2.0:
            self.payload_center_y = PAYLOAD_HEIGHT / 2.0
            self.running = False
        self._sync_positions()

    # -----------------------------------------------------------------
    @property
    def payload_landed(self) -> bool:
        return self.payload_center_y <= PAYLOAD_HEIGHT / 2.0 + 1e-6

    def current_pyramid(self) -> PyramidDescriptor:
        apex_y = self.payload_center_y + PAYLOAD_HEIGHT / 2.0
        return compute_pyramid(
            self.initial_height, self.formation_radius, apex_y,
        )

    def landing_pyramid(self) -> PyramidDescriptor:
        return compute_landing_pyramid(
            self.initial_height, self.separation_speed, self.descent_speed,
            initial_formation_radius=INITIAL_FORMATION_RADIUS,
            payload_height=PAYLOAD_HEIGHT,
            initial_cable_gap=INITIAL_CABLE_GAP,
            drone_body_thickness=C1_DRONE_BODY_THICKNESS,
            winch_radius=C1_DRONE_WINCH_RADIUS,
        )

    # -----------------------------------------------------------------
    def _sync_positions(self) -> None:
        R, H = self.formation_radius, self.initial_height
        self.drone_positions = [
            (math.cos(a) * R, H, math.sin(a) * R) for a in DRONE_ANGLES_3
        ]
        self.payload_top = (0.0, self.payload_center_y + PAYLOAD_HEIGHT / 2.0, 0.0)
        winch_dy = -(C1_DRONE_BODY_THICKNESS / 2 + C1_DRONE_WINCH_RADIUS * 2)
        self.winch_attach_points = [
            (math.cos(a) * R, H + winch_dy, math.sin(a) * R) for a in DRONE_ANGLES_3
        ]
