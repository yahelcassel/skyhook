"""
skyhook.gui.drawing — Shared Matplotlib 3D drawing helpers.
"""

from __future__ import annotations

import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def draw_box(ax, cx, cy, cz, w, h, d, color, alpha=0.85):
    """Draw an axis-aligned box centred at (cx, cy, cz).

    Note: Matplotlib 3D uses (x, y, z) where we map our Y-up world as
    ax-x = world-x,  ax-y = world-z,  ax-z = world-y.
    The caller is responsible for the coordinate mapping.
    """
    hw, hh, hd = w / 2, h / 2, d / 2
    corners = np.array([
        [cx - hw, cy - hh, cz - hd],
        [cx + hw, cy - hh, cz - hd],
        [cx + hw, cy + hh, cz - hd],
        [cx - hw, cy + hh, cz - hd],
        [cx - hw, cy - hh, cz + hd],
        [cx + hw, cy - hh, cz + hd],
        [cx + hw, cy + hh, cz + hd],
        [cx - hw, cy + hh, cz + hd],
    ])
    faces = [
        [corners[j] for j in idx]
        for idx in (
            [0, 1, 2, 3], [4, 5, 6, 7],
            [0, 1, 5, 4], [2, 3, 7, 6],
            [1, 2, 6, 5], [0, 3, 7, 4],
        )
    ]
    ax.add_collection3d(Poly3DCollection(
        faces, alpha=alpha, facecolor=color, edgecolor=color, linewidth=0.3,
    ))


def draw_disk(ax, cx, cy, cz, radius, color, n=24):
    """Draw a filled horizontal disk (drone body).

    In our matplotlib mapping:  ax-x = world-x,  ax-y = world-z,  ax-z = world-y (up).
    The caller passes (world_x, world_z, world_y).
    A horizontal disk sweeps ax-x and ax-y, holding ax-z constant.
    """
    theta = np.linspace(0, 2 * np.pi, n)
    xs = cx + radius * np.cos(theta)
    ys = cy + radius * np.sin(theta)
    zs = np.full_like(xs, cz)
    verts = [list(zip(xs, ys, zs))]
    ax.add_collection3d(Poly3DCollection(
        verts, alpha=0.85, facecolor=color, edgecolor=color, linewidth=0.5,
    ))


def draw_ground(ax, lim, color, alpha=0.25, n=16):
    """Draw a flat ground plane at Y=0."""
    g = np.linspace(-lim, lim, n)
    gx, gz = np.meshgrid(g, g)
    gy = np.zeros_like(gx)
    ax.plot_surface(gx, gz, gy, color=color, alpha=alpha, zorder=0)


def style_axes(ax, bg, grid_clr, muted):
    """Apply dark-theme styling to a 3D axes."""
    ax.set_facecolor(bg)
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor(grid_clr)
    ax.yaxis.pane.set_edgecolor(grid_clr)
    ax.zaxis.pane.set_edgecolor(grid_clr)
    ax.tick_params(colors=muted, labelsize=7)
    ax.set_xlabel("X", color=muted, fontsize=8)
    ax.set_ylabel("Z", color=muted, fontsize=8)
    ax.set_zlabel("Y (up)", color=muted, fontsize=8)
