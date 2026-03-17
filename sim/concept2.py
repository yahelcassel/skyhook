"""
skyhook.sim.concept2 — Simulation state for Concept 2 (lifter + stabilisers).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List

from ..geometry.primitives import Vec3, initial_payload_y as _init_py
from ..geometry.lifter_stabiliser import (
    compute_concept2, compute_landing_concept2, Concept2Descriptor,
)
from .constants import (
    LIFTER_BODY_THICKNESS, LIFTER_WINCH_RADIUS,
    STAB_BODY_THICKNESS, STAB_WINCH_RADIUS,
    PAYLOAD_HEIGHT, INITIAL_FORMATION_RADIUS, INITIAL_CABLE_GAP,
    DRONE_ANGLES_3,
)


@dataclass
class SimStateConcept2:
    """Mutable state for the central-lifter + 3-stabiliser descent."""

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
    lifter_position: Vec3 = (0.0, 0.0, 0.0)
    lifter_winch_point: Vec3 = (0.0, 0.0, 0.0)
    stab_positions: List[Vec3] = field(default_factory=list)
    stab_winch_points: List[Vec3] = field(default_factory=list)
    payload_top: Vec3 = (0.0, 0.0, 0.0)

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
            LIFTER_BODY_THICKNESS, LIFTER_WINCH_RADIUS,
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

    def current_descriptor(self) -> Concept2Descriptor:
        apex_y = self.payload_center_y + PAYLOAD_HEIGHT / 2.0
        return compute_concept2(
            self.initial_height, self.formation_radius, apex_y,
        )

    def landing_descriptor(self) -> Concept2Descriptor:
        return compute_landing_concept2(
            self.initial_height, self.separation_speed, self.descent_speed,
            initial_formation_radius=INITIAL_FORMATION_RADIUS,
            payload_height=PAYLOAD_HEIGHT,
            initial_cable_gap=INITIAL_CABLE_GAP,
            drone_body_thickness=LIFTER_BODY_THICKNESS,
            winch_radius=LIFTER_WINCH_RADIUS,
        )

    # -----------------------------------------------------------------
    def _sync_positions(self) -> None:
        H, R = self.initial_height, self.formation_radius

        self.lifter_position = (0.0, H, 0.0)
        lifter_wdy = -(LIFTER_BODY_THICKNESS / 2 + LIFTER_WINCH_RADIUS * 2)
        self.lifter_winch_point = (0.0, H + lifter_wdy, 0.0)

        self.stab_positions = [
            (math.cos(a) * R, H, math.sin(a) * R) for a in DRONE_ANGLES_3
        ]
        stab_wdy = -(STAB_BODY_THICKNESS / 2 + STAB_WINCH_RADIUS * 2)
        self.stab_winch_points = [
            (math.cos(a) * R, H + stab_wdy, math.sin(a) * R) for a in DRONE_ANGLES_3
        ]

        self.payload_top = (0.0, self.payload_center_y + PAYLOAD_HEIGHT / 2.0, 0.0)