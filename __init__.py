"""
Skyhook — Cable-suspended payload descent simulation & geometry.

Two concepts:
    Concept 1:  Three equal drones share the load.
    Concept 2:  One central lifter (100% load) + three lateral stabilisers.

Quick API usage::

    from skyhook.geometry import compute_landing_pyramid, compute_landing_concept2

    # Concept 1
    desc = compute_landing_pyramid(initial_height=20, separation_speed=2, descent_speed=5)
    print(desc.summary())

    # Concept 2
    desc2 = compute_landing_concept2(initial_height=20, separation_speed=2, descent_speed=5)
    print(desc2.summary())
"""
