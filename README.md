# Skyhook

Cable-suspended payload descent simulation and geometry analysis.

Two drone configurations for lowering a payload to the ground,
with full mathematical descriptions of the cable geometry at any instant.

## Concepts

| | Concept 1 | Concept 2 |
|---|---|---|
| **Architecture** | 3 equal drones | 1 central lifter + 3 stabilisers |
| **Vertical load** | Shared equally | 100% on lifter |
| **Lateral stability** | Implicit (cable geometry) | Explicit (stabiliser tension) |
| **Cables** | 3 load-bearing | 1 vertical + 3 diagonal (tension only) |
| **Descent control** | Coordinated 3-winch | Single central winch |

## Project structure

```
skyhook/
├── run_concept1.py              ← python run_concept1.py
├── run_concept2.py              ← python run_concept2.py
├── requirements.txt
│
└── skyhook/
    ├── geometry/                 ← Pure math, no dependencies
    │   ├── primitives.py        ← Vec3, triangle helpers, shared utils
    │   ├── pyramid.py           ← PyramidDescriptor (Concept 1)
    │   └── lifter_stabiliser.py ← Concept2Descriptor (Concept 2)
    │
    ├── sim/                     ← State machines, no rendering
    │   ├── constants.py         ← Physical dims (drone radii, payload, etc.)
    │   ├── concept1.py          ← SimStateConcept1
    │   └── concept2.py          ← SimStateConcept2
    │
    └── gui/                     ← Tkinter + Matplotlib (lazy-loaded)
        ├── platform.py          ← Cross-platform fonts, colour palette
        ├── drawing.py           ← Shared 3D drawing helpers
        ├── concept1_app.py      ← Concept1App
        └── concept2_app.py      ← Concept2App
```

**Dependency flow** (always inward):

```
gui  →  sim  →  geometry  →  (nothing)
```

External code that only needs math never touches `gui` or `sim`.

## Running the simulations

```bash
pip install -r requirements.txt   # numpy, matplotlib
python run_concept1.py
python run_concept2.py
```

Controls: Initial Drones Height, Drone Separation Speed, Payload Descent Speed.

## Using the geometry API (no GUI needed)

```python
from skyhook.geometry import compute_landing_pyramid, compute_landing_concept2

# Concept 1 — inverted triangular pyramid at landing
p = compute_landing_pyramid(initial_height=20, separation_speed=2, descent_speed=5)
print(p.summary())           # human-readable report
print(p.to_dict())           # machine-readable dict
print(p.base_side_length)    # 14.698
print(p.slant_edge_length)   # 20.263  (cable length)
print(p.volume)              # 573.75

# Concept 2 — lifter + stabiliser geometry at landing
d = compute_landing_concept2(initial_height=20, separation_speed=2, descent_speed=5)
print(d.summary())
print(d.lifter_cable_length)                       # 18.4
print(d.stabiliser_pyramid.slant_edge_length)      # 20.263
print(d.stab_cable_depression_deg)                 # 65.24°
```

## Requirements

- Python 3.10+
- numpy
- matplotlib (only for GUI; geometry and sim work without it)
