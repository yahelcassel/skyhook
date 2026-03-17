"""
skyhook.gui.concept1_app — Tkinter + Matplotlib GUI for Concept 1.
"""

from __future__ import annotations

import tkinter as tk

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ..sim.concept1 import SimStateConcept1
from ..sim.constants import (
    PAYLOAD_WIDTH, PAYLOAD_HEIGHT, PAYLOAD_DEPTH,
    C1_DRONE_BODY_RADIUS,
)
from .platform import (
    FONT_FAMILY, MONO_FAMILY,
    BG, PANEL_BG, TEXT_CLR, MUTED, ACCENT, ENTRY_BG, SEP_CLR, FOOTER_CLR,
    C1_DRONE_COLORS, C1_CABLE_COLORS, PAYLOAD_CLR, GROUND_CLR, GRID_CLR,
)
from .drawing import draw_box, draw_disk, draw_ground, style_axes


class Concept1App:
    """Three-drone equal-load descent simulation."""

    ANIM_MS = 33
    SIM_DT = 0.04

    def __init__(self) -> None:
        self.sim = SimStateConcept1()
        self.sim.reset(autostart=False)

        self.root = tk.Tk()
        self.root.title("Skyhook — Concept 1: Three Equal Drones")
        self.root.configure(bg=BG)
        self.root.geometry("1280x800")
        self.root.minsize(900, 600)

        self._build_info_bar()
        self._build_panel()
        self._build_viewport()
        self.root.after(200, self._initial_draw)

    # ---------- info bar (bottom) ----------
    def _build_info_bar(self) -> None:
        self.info_var = tk.StringVar(value="  Ready — press Start to begin.")
        bar = tk.Frame(self.root, bg="#0d1520")
        bar.pack(side="bottom", fill="x")
        tk.Label(bar, textvariable=self.info_var,
                 font=(MONO_FAMILY, 10), fg=MUTED, bg="#0d1520",
                 anchor="w").pack(fill="x", padx=12, pady=4)

    # ---------- panel (left) ----------
    def _build_panel(self) -> None:
        panel = tk.Frame(self.root, bg=PANEL_BG, width=320)
        panel.pack(side="left", fill="y")
        panel.pack_propagate(False)

        inner = tk.Frame(panel, bg=PANEL_BG)
        inner.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(inner, text="Concept 1",
                 font=(FONT_FAMILY, 17, "bold"), fg=TEXT_CLR, bg=PANEL_BG,
                 anchor="w").pack(anchor="w")
        tk.Label(inner, text="Three Equal Drones",
                 font=(FONT_FAMILY, 13, "bold"), fg=ACCENT, bg=PANEL_BG,
                 anchor="w").pack(anchor="w", pady=(0, 8))
        tk.Label(inner,
                 text="Three drones expand outward in an\nequilateral formation while lowering\na shared payload straight down.",
                 font=(FONT_FAMILY, 10), fg=MUTED, bg=PANEL_BG,
                 justify="left").pack(anchor="w", pady=(0, 14))

        tk.Frame(inner, bg=SEP_CLR, height=1).pack(fill="x", pady=(0, 12))

        self.var_height = self._field(inner, "Initial Drones Height", "20")
        self.var_sep = self._field(inner, "Drone Separation Speed", "2",
                                   hint="Horizontal expansion speed in XZ.")
        self.var_desc = self._field(inner, "Payload Descent Speed", "5",
                                    hint="Vertical downward speed along Y.")

        tk.Button(inner, text="▶  Start / Reset Simulation",
                  font=(FONT_FAMILY, 12, "bold"), fg="white", bg="#5b6bff",
                  activebackground="#7b61ff", activeforeground="white",
                  highlightbackground="#5b6bff", cursor="hand2",
                  command=self._on_start).pack(fill="x", ipady=7, pady=(10, 0))
        tk.Button(inner, text="📐  Show Landing Pyramid",
                  font=(FONT_FAMILY, 11), fg=TEXT_CLR, bg=ENTRY_BG,
                  activebackground="#334155", activeforeground=TEXT_CLR,
                  highlightbackground=ENTRY_BG, cursor="hand2",
                  command=self._on_pyramid).pack(fill="x", ipady=5, pady=(8, 0))

        tk.Frame(inner, bg=SEP_CLR, height=1).pack(fill="x", pady=(16, 10))
        tk.Label(inner, text="LEGEND", font=(FONT_FAMILY, 9, "bold"),
                 fg="#556688", bg=PANEL_BG).pack(anchor="w", pady=(0, 4))
        for lbl, clr in [("Drone A", C1_DRONE_COLORS[0]),
                          ("Drone B", C1_DRONE_COLORS[1]),
                          ("Drone C", C1_DRONE_COLORS[2]),
                          ("Payload", PAYLOAD_CLR)]:
            self._legend_row(inner, lbl, clr)

        tk.Label(inner, text="Mouse: drag to orbit, scroll to zoom.",
                 font=(FONT_FAMILY, 9), fg=FOOTER_CLR, bg=PANEL_BG,
                 ).pack(anchor="w", side="bottom")

    # ---------- viewport ----------
    def _build_viewport(self) -> None:
        vp = tk.Frame(self.root, bg=BG)
        vp.pack(side="left", fill="both", expand=True)
        self.fig = plt.Figure(facecolor=BG, dpi=100)
        self.ax = self.fig.add_subplot(111, projection="3d")
        self.canvas = FigureCanvasTkAgg(self.fig, master=vp)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # ---------- widget helpers ----------
    def _field(self, parent, label, default, hint="") -> tk.StringVar:
        frm = tk.Frame(parent, bg=PANEL_BG)
        frm.pack(fill="x", pady=(0, 8))
        tk.Label(frm, text=label, font=(FONT_FAMILY, 11, "bold"),
                 fg="#d9e7ff", bg=PANEL_BG).pack(anchor="w")
        var = tk.StringVar(value=default)
        tk.Entry(frm, textvariable=var, font=(MONO_FAMILY, 13),
                 fg=TEXT_CLR, bg=ENTRY_BG, insertbackground=TEXT_CLR,
                 relief="solid", bd=1, highlightthickness=2,
                 highlightcolor=ACCENT, highlightbackground="#334155",
                 ).pack(fill="x", ipady=5, pady=(4, 0))
        if hint:
            tk.Label(frm, text=hint, font=(FONT_FAMILY, 9),
                     fg="#556688", bg=PANEL_BG).pack(anchor="w", pady=(2, 0))
        return var

    def _legend_row(self, parent, label, color):
        row = tk.Frame(parent, bg=PANEL_BG)
        row.pack(anchor="w", pady=1)
        sw = tk.Canvas(row, width=12, height=12, bg=PANEL_BG,
                       highlightthickness=0, bd=0)
        sw.pack(side="left", padx=(0, 6), pady=2)
        sw.create_rectangle(0, 0, 12, 12, fill=color, outline=color)
        tk.Label(row, text=label, fg=MUTED, bg=PANEL_BG,
                 font=(FONT_FAMILY, 10)).pack(side="left")

    # ---------- callbacks ----------
    def _on_start(self):
        h = self._p(self.var_height, 20.0)
        s = self._p(self.var_sep, 2.0)
        d = self._p(self.var_desc, 5.0)
        self.sim.reset(initial_height=h, separation_speed=s,
                       descent_speed=d, autostart=True)
        self._animate()

    def _on_pyramid(self):
        desc = self.sim.landing_pyramid()
        win = tk.Toplevel(self.root)
        win.title("Concept 1 — Landing Pyramid")
        win.configure(bg="#0d1520")
        win.geometry("540x560")
        t = tk.Text(win, font=(MONO_FAMILY, 11), fg=TEXT_CLR, bg="#0d1520",
                    relief="flat", padx=14, pady=14, wrap="none")
        t.pack(fill="both", expand=True)
        t.insert("1.0", desc.summary())
        t.configure(state="disabled")

    @staticmethod
    def _p(var, fb):
        try: return float(var.get())
        except ValueError: return fb

    # ---------- animation ----------
    def _initial_draw(self):
        self._draw_frame()
        self._update_info()

    def _animate(self):
        if self.sim.running:
            self.sim.step(self.SIM_DT)
            self._draw_frame()
            self._update_info()
            self.root.after(self.ANIM_MS, self._animate)
        else:
            self._draw_frame()
            self._update_info()

    def _update_info(self):
        p = self.sim.current_pyramid()
        st = "LANDED" if self.sim.payload_landed else "DESCENDING"
        self.info_var.set(
            f"  [{st}]  t={self.sim.elapsed:6.2f}s  |  "
            f"R={p.base_circumradius:.2f}  side={p.base_side_length:.2f}  "
            f"cable={p.slant_edge_length:.2f}  h={p.pyramid_height:.2f}  "
            f"vol={p.volume:.1f}  apex={p.apex_half_angle_deg:.1f} deg"
        )

    # ---------- drawing ----------
    def _draw_frame(self):
        ax = self.ax; ax.cla()
        style_axes(ax, BG, GRID_CLR, MUTED)

        sim = self.sim
        lim = max(12, sim.formation_radius * 2.5, sim.initial_height * 0.8)
        draw_ground(ax, lim, GROUND_CLR)

        pcy = sim.payload_center_y
        ptop = sim.payload_top
        draw_box(ax, 0, 0, pcy, PAYLOAD_WIDTH, PAYLOAD_DEPTH, PAYLOAD_HEIGHT,
                 PAYLOAD_CLR, 0.9)

        drones = sim.drone_positions
        winches = sim.winch_attach_points
        for i in range(3):
            dx, dy, dz = drones[i]
            draw_disk(ax, dx, dz, dy, C1_DRONE_BODY_RADIUS, C1_DRONE_COLORS[i])
            wx, wy, wz = winches[i]
            ax.scatter([wx], [wz], [wy], color="white", s=18, zorder=5)
            ax.plot([wx, ptop[0]], [wz, ptop[2]], [wy, ptop[1]],
                    color=C1_CABLE_COLORS[i], linewidth=1.2, alpha=0.9)

        tri_x = [d[0] for d in drones] + [drones[0][0]]
        tri_z = [d[2] for d in drones] + [drones[0][2]]
        tri_y = [d[1] for d in drones] + [drones[0][1]]
        ax.plot(tri_x, tri_z, tri_y, color="white", linewidth=0.6, alpha=0.2)

        for dx, dy, dz in drones:
            ax.scatter([dx], [dz], [0], color="#222", s=25, alpha=0.2, marker="o")

        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_zlim(0, max(sim.initial_height * 1.2, 5))
        self.canvas.draw_idle()

    def run(self):
        self.root.mainloop()
