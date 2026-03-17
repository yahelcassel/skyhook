"""
skyhook.gui — Tkinter + Matplotlib front-ends.

Imports are deferred so the package is importable headlessly
(e.g. for geometry-only usage on a server without tkinter).
Use the entry points run_concept1.py / run_concept2.py,
or import the app classes directly::

    from skyhook.gui.concept1_app import Concept1App
    from skyhook.gui.concept2_app import Concept2App
"""

__all__ = ["Concept1App", "Concept2App"]


def __getattr__(name):
    if name == "Concept1App":
        from .concept1_app import Concept1App
        return Concept1App
    if name == "Concept2App":
        from .concept2_app import Concept2App
        return Concept2App
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
