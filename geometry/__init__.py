"""
skyhook.geometry — Pure-math descriptions of cable-suspended payload systems.

No GUI, no simulation state.  Every function is stateless and testable.
"""

from .primitives import Vec3
from .pyramid import PyramidDescriptor, compute_pyramid, compute_landing_pyramid
from .lifter_stabiliser import (
    StabiliserPyramidDescriptor,
    Concept2Descriptor,
    compute_concept2,
    compute_landing_concept2,
)

__all__ = [
    "Vec3",
    "PyramidDescriptor",
    "compute_pyramid",
    "compute_landing_pyramid",
    "StabiliserPyramidDescriptor",
    "Concept2Descriptor",
    "compute_concept2",
    "compute_landing_concept2",
]
