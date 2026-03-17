"""
skyhook.sim.constants — Physical dimensions shared across concepts.
"""

from __future__ import annotations

import math
from typing import Tuple

# ---------------------------------------------------------------------------
# Drone body dimensions
# ---------------------------------------------------------------------------
# Concept 1: three equal drones
C1_DRONE_BODY_RADIUS: float = 0.95
C1_DRONE_BODY_THICKNESS: float = 0.35
C1_DRONE_WINCH_RADIUS: float = 0.18

# Concept 2: central lifter (large) + stabilisers (small)
LIFTER_BODY_RADIUS: float = 1.8
LIFTER_BODY_THICKNESS: float = 0.50
LIFTER_WINCH_RADIUS: float = 0.25

STAB_BODY_RADIUS: float = 0.55
STAB_BODY_THICKNESS: float = 0.22
STAB_WINCH_RADIUS: float = 0.12

# ---------------------------------------------------------------------------
# Payload
# ---------------------------------------------------------------------------
PAYLOAD_WIDTH: float = 2.1
PAYLOAD_HEIGHT: float = 1.6
PAYLOAD_DEPTH: float = 2.1

# ---------------------------------------------------------------------------
# Formation
# ---------------------------------------------------------------------------
INITIAL_FORMATION_RADIUS: float = 1.6
INITIAL_CABLE_GAP: float = 0.65
GROUND_Y: float = 0.0

DRONE_ANGLES_3: Tuple[float, ...] = (
    0.0,
    2.0 * math.pi / 3.0,
    4.0 * math.pi / 3.0,
)
