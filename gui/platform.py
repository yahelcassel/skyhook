"""
skyhook.gui.platform — Cross-platform font detection and colour palette.
"""

from __future__ import annotations

import sys

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
if sys.platform == "darwin":
    FONT_FAMILY = "Helvetica Neue"
    MONO_FAMILY = "Menlo"
elif sys.platform == "win32":
    FONT_FAMILY = "Segoe UI"
    MONO_FAMILY = "Consolas"
else:
    FONT_FAMILY = "DejaVu Sans"
    MONO_FAMILY = "DejaVu Sans Mono"

# ---------------------------------------------------------------------------
# Dark-theme colour palette
# ---------------------------------------------------------------------------
BG         = "#0a0f18"
PANEL_BG   = "#111927"
TEXT_CLR    = "#eef4ff"
MUTED      = "#8899bb"
ACCENT     = "#58a6ff"
ENTRY_BG   = "#1e293b"
SEP_CLR    = "#334155"
FOOTER_CLR = "#445566"

# ---------------------------------------------------------------------------
# Actor colours
# ---------------------------------------------------------------------------
# Concept 1 — three equal drones
C1_DRONE_COLORS = ["#7dd3fc", "#a78bfa", "#34d399"]
C1_CABLE_COLORS = ["#7dd3fc", "#a78bfa", "#34d399"]

# Concept 2
LIFTER_CLR   = "#f472b6"
LIFTER_CABLE = "#f9a8d4"
STAB_COLORS  = ["#7dd3fc", "#a78bfa", "#34d399"]
STAB_CABLES  = ["#7dd3fc", "#a78bfa", "#34d399"]

# Shared
PAYLOAD_CLR = "#f59e0b"
GROUND_CLR  = "#1a2535"
GRID_CLR    = "#24344f"
