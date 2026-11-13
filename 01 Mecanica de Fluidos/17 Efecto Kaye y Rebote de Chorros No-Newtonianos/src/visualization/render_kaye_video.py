"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Kaye y Rebote de Chorros No-Newtonianos
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_kaye_video.py

Production Standards:
  - Theme: THEME_SOLAR (Obsidiana Cálida, Ámbar Radiante, Plasma Rosa, Oro Supernova)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire nozzle, stream, leaping arc and puddle in Y in [380, 1480]
  - Piped FFmpeg 60 FPS UHD rendering with seamless loop
"""

import os
import sys
import time
import math
import subprocess
from pathlib import Path
from typing import Optional, List, Tuple, Dict, Any
import numpy as np
import cv2

current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.kaye_sim import KayeSim, KayeParameters
from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterKayeRenderer:
    """
    Publication-grade 60 FPS vertical UHD renderer for the Kaye Effect & Leaping Liquid Stream.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = KayeSim()
        self.theme = THEME_SOLAR
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Palette BGR colors (Solar Incandescent)
        self.c_amber = hex_to_bgr(self.theme.primary_accent_hex)       # #FF9F1C -> BGR
        self.c_plasma = hex_to_bgr(self.theme.secondary_accent_hex)     # #FF3366 -> BGR
        self.c_gold = (36, 191, 251)                                   # #FBBF24 BGR
        self.c_light_gold = (138, 230, 253)                            # #FDE68A BGR
        self.c_white = (255, 255, 255)
        self.c_dim = (140, 130, 150)

        # -------------------------------------------------------------
        # Physical Geometry & Coordinates (Mobile Safe-Zone Y: 380 - 1480 px)
        # -------------------------------------------------------------
        self.nozzle_x = 380.0        # X of extrusion nozzle
        self.nozzle_y = 410.0        # Y top of nozzle
        self.nozzle_r = 18.0         # Visual radius of nozzle lip
        self.impact_x = 380.0        # X of dimple / impact point
        self.impact_y = 1260.0       # Y of liquid pool surface
        self.dish_bot = 1380.0       # Y of dish bottom

        # Dish container geometry
        self.dish_cx = 540.0
        self.dish_w = 420.0          # Half-width of dish (840 px wide)
        self.dish_h = 120.0

        # Kaye Leaping Arc geometry (Analytical Parabola)
        # Launches from (395, 1255), peaks at (630, 810), lands at (865, 1255)
        self.launch_x = 395.0
        self.launch_y = 1255.0
        self.apex_x = 630.0
        self.apex_y = 810.0          # Peak height: ~445 px above pool, nicely below telemetry
        self.land_x = 865.0
        self.land_y = 1255.0

        # Parabolic fit: Y(X) = launch_y - 4*H_peak * ( (X - launch_x) / W ) * (1 - (X - launch_x) / W )
        self.arc_w = self.land_x - self.launch_x   # 470 px
        self.arc_h = self.launch_y - self.apex_y   # 445 px

        # Lagrangian Tracer Particles (Falling stream and leaping arc)
        rng = np.random.default_rng(2026)
        self.num_falling = 80
        self.falling_particles = []
        for _ in range(self.num_falling):
            self.falling_particles.append({
                "z": rng.uniform(0.0, 1.0),
                "speed": rng.uniform(0.85, 1.15),
                "radius": rng.uniform(2.5, 4.5),
                "alpha": rng.uniform(0.6, 0.95),
            })

        self.num_leaping = 100
        self.leaping_particles = []
        for _ in range(self.num_leaping):
            self.leaping_particles.append({
                "s": rng.uniform(0.0, 1.0),
                "speed": rng.uniform(0.80, 1.20),
                "radius": rng.uniform(3.0, 5.0),
                "alpha": rng.uniform(0.7, 1.0),
            })

        # Subtle background ambient dust
        self.bg_dust = []
        for _ in range(40):
            self.bg_dust.append({
                "x": rng.uniform(80, 1000),
                "y": rng.uniform(100, 1800),
                "radius": rng.uniform(1.0, 2.5),
                "speed": rng.uniform(15.0, 35.0),
                "alpha": rng.uniform(0.12, 0.35)
            })

    def _arc_point(self, s: float) -> Tuple[float, float]:
        """Calculates coordinates on the leaping parabolic arc for parameter s in [0, 1]."""
        x = self.launch_x + s * self.arc_w
        # Parabolic height: h(s) = 4 * arc_h * s * (1 - s)
        y = self.launch_y - 4.0 * self.arc_h * s * (1.0 - s)
        return x, y

    def _render_ambient_dust(self, frame: np.ndarray, dt: float):
        """Renders subtle floating ambient dust particles for depth."""
        for d in self.bg_dust:
            d["y"] -= d["speed"] * dt
            if d["y"] < 80:
                d["y"] = self.height - 90
            c_val = int(255 * d["alpha"])
            cv2.circle(frame, (int(d["x"]), int(d["y"])), int(d["radius"]), (c_val, c_val, c_val), -1)

    def _render_apparatus(self, frame: np.ndarray, t: float):
        """
        Renders the physical extrusion nozzle, falling non-Newtonian stream,
        molten fluid dish with dimple, and the radiant Kaye leaping jet.
        """
        # Periodic pulsation / life breathing (seamless over 16s)
        cycle_pulse = math.sin(2.0 * math.pi * t / 4.0)
        dimple_depth = 22.0 + 4.0 * cycle_pulse

        # -------------------------------------------------------------
        # 1. Molten Viscous Pool & Laboratory Container Dish (Y: 1250 - 1380)
        # -------------------------------------------------------------
        dish_left = int(self.dish_cx - self.dish_w)
        dish_right = int(self.dish_cx + self.dish_w)
        dish_top = int(self.impact_y)
        dish_bot = int(self.dish_bot)

        # Outer pedestal / dish contour with sleek glass edge
        dish_poly = np.array([
            [dish_left, dish_top],
            [dish_left + 40, dish_bot],
            [dish_right - 40, dish_bot],
            [dish_right, dish_top]
        ], dtype=np.int32)

        # Draw dark frosted pedestal base
        cv2.fillPoly(frame, [dish_poly], (22, 18, 30))
        cv2.polylines(frame, [dish_poly], False, (60, 50, 75), 2, cv2.LINE_AA)

        # Draw viscous pool body with gradient
        pool_overlay = frame.copy()
        for y_scan in range(dish_top, dish_bot):
            frac = (y_scan - dish_top) / float(dish_bot - dish_top)
            w_scan = int(self.dish_w - 40 * frac)
            x1 = int(self.dish_cx - w_scan)
            x2 = int(self.dish_cx + w_scan)
            # Amber to deep mahogany gradient
            c_b = int(18 + 15 * (1.0 - frac))
            c_g = int(60 + 80 * (1.0 - frac))
            c_r = int(160 + 90 * (1.0 - frac))
            cv2.line(pool_overlay, (x1, y_scan), (x2, y_scan), (c_b, c_g, c_r), 1)

        cv2.addWeighted(pool_overlay, 0.85, frame, 0.15, 0, frame)

        # Draw wavy liquid surface line with dimple depression
        surf_points = []
        for x_i in range(dish_left, dish_right + 1, 4):
            # Dimple at impact_x
            dx_imp = abs(x_i - self.impact_x)
            dimple_dep = dimple_depth * math.exp(- (dx_imp / 35.0) ** 2)

            # Re-impact mound / ripple at land_x
            dx_land = abs(x_i - self.land_x)
            land_ripple = 6.0 * math.exp(- (dx_land / 45.0) ** 2) * math.cos(0.12 * dx_land - 6.0 * t)

            # Ambient undulating ripples
            ambient_wave = 2.5 * math.sin(0.03 * x_i + 3.0 * t)
            y_i = self.impact_y + dimple_dep - land_ripple + ambient_wave
            surf_points.append([x_i, int(y_i)])

        pts_surf = np.array(surf_points, dtype=np.int32)
        cv2.polylines(frame, [pts_surf], False, (70, 190, 255), 3, cv2.LINE_AA)
        cv2.polylines(frame, [pts_surf], False, (255, 255, 255), 1, cv2.LINE_AA)

        # -------------------------------------------------------------
        # 2. Extrusion Nozzle (Y: 395 - 435)
        # -------------------------------------------------------------
        nx = int(self.nozzle_x)
        ny = int(self.nozzle_y)
        nr = int(self.nozzle_r)

        # Metal supply cylinder
        cv2.rectangle(frame, (nx - nr - 6, ny - 25), (nx + nr + 6, ny), (50, 45, 60), -1)
        cv2.rectangle(frame, (nx - nr - 6, ny - 25), (nx + nr + 6, ny), (120, 110, 140), 2, cv2.LINE_AA)

        # Beveled nozzle tip
        nozzle_tip = np.array([
            [nx - nr - 6, ny],
            [nx - nr, ny + 20],
            [nx + nr, ny + 20],
            [nx + nr + 6, ny]
        ], dtype=np.int32)
        cv2.fillPoly(frame, [nozzle_tip], (80, 75, 95))
        cv2.polylines(frame, [nozzle_tip], True, (190, 180, 210), 2, cv2.LINE_AA)

        # Molten core glow inside nozzle orifice
        cv2.ellipse(frame, (nx, ny + 20), (nr - 2, 4), 0, 0, 360, (40, 160, 255), -1)
        cv2.ellipse(frame, (nx, ny + 20), (nr - 6, 2), 0, 0, 360, (255, 255, 255), -1)

        # -------------------------------------------------------------
        # 3. Falling Vertical Stream (Y: 430 - 1260)
        # -------------------------------------------------------------
        # Gravitational thinning: width w(z) = w_0 * (v_0 / v(z))**0.5
        fall_y_steps = np.linspace(ny + 20, self.impact_y + dimple_depth - 2, 80)
        left_pts = []
        right_pts = []

        for y_f in fall_y_steps:
            z_norm = (y_f - (ny + 20)) / (self.impact_y - (ny + 20))
            # Thinning function from r_0 down to r_impact
            w_local = (nr - 3) * (0.45 + 0.55 / math.sqrt(1.0 + 8.5 * z_norm))
            # Slight wavy wiggle of the thin thread
            wiggle = 1.2 * math.sin(0.04 * y_f - 12.0 * t) * z_norm
            left_pts.append([int(nx - w_local + wiggle), int(y_f)])
            right_pts.append([int(nx + w_local + wiggle), int(y_f)])

        stream_poly = np.array(left_pts + right_pts[::-1], dtype=np.int32)

        # Luminous glow halo behind falling stream
        glow_overlay = frame.copy()
        cv2.fillPoly(glow_overlay, [stream_poly], (30, 140, 255))
        cv2.addWeighted(glow_overlay, 0.45, frame, 0.55, 0, frame)

        # Dense stream body with bright core
        cv2.fillPoly(frame, [stream_poly], (25, 120, 245))
        # Inner specular reflection line
        center_pts = []
        for lp, rp in zip(left_pts, right_pts):
            center_pts.append([(lp[0] + rp[0]) // 2, lp[1]])
        pts_core = np.array(center_pts, dtype=np.int32)
        cv2.polylines(frame, [pts_core], False, (140, 230, 255), 2, cv2.LINE_AA)
        cv2.polylines(frame, [pts_core], False, (255, 255, 255), 1, cv2.LINE_AA)

        # -------------------------------------------------------------
        # 4. Impact Dimple Crater & Micro-Air Film Glow (Y ~ 1260)
        # -------------------------------------------------------------
        ix = int(self.impact_x)
        iy = int(self.impact_y + dimple_depth)

        # Concentric glowing impact rings
        for ring_r in [14, 28, 46]:
            pulse_r = ring_r + int(6.0 * math.sin(0.15 * ring_r - 8.0 * t))
            cv2.ellipse(frame, (ix, iy), (pulse_r, int(pulse_r * 0.35)), 0, 0, 360, (50, 160, 255), 1, cv2.LINE_AA)

        # -------------------------------------------------------------
        # 5. THE STAR: The Kaye Leaping Parabolic Jet (Ascent & Flight)
        # -------------------------------------------------------------
        # Sample points along the analytical parabola
        arc_samples = 120
        arc_pts_left = []
        arc_pts_right = []
        arc_center_pts = []

        for step in range(arc_samples):
            s = step / float(arc_samples - 1)
            x_c, y_c = self._arc_point(s)

            # Arc thickness: tapers slightly from launch (8 px) to apex (5.5 px)
            r_arc = 4.2 - 1.0 * math.sin(math.pi * s)

            # Tangent direction vector for perpendicular thickness
            ds = 0.005
            s_ahead = min(1.0, s + ds)
            s_behind = max(0.0, s - ds)
            xa, ya = self._arc_point(s_ahead)
            xb, yb = self._arc_point(s_behind)
            dx = xa - xb
            dy = ya - yb
            norm = math.hypot(dx, dy)
            if norm > 1e-4:
                nx_a = -dy / norm
                ny_a = dx / norm
            else:
                nx_a, ny_a = 0.0, 1.0

            # Subtle high-speed fluid ripple
            ripple_jet = 0.8 * math.sin(18.0 * s - 16.0 * t)
            px_l = int(x_c + (r_arc + ripple_jet) * nx_a)
            py_l = int(y_c + (r_arc + ripple_jet) * ny_a)
            px_r = int(x_c - (r_arc + ripple_jet) * nx_a)
            py_r = int(y_c - (r_arc + ripple_jet) * ny_a)

            arc_pts_left.append([px_l, py_l])
            arc_pts_right.append([px_r, py_r])
            arc_center_pts.append([int(x_c), int(y_c)])

        jet_poly = np.array(arc_pts_left + arc_pts_right[::-1], dtype=np.int32)

        # Outer high-energy plasma/amber glow halo
        jet_glow = frame.copy()
        cv2.fillPoly(jet_glow, [jet_poly], (50, 90, 255))  # Plasma orange
        cv2.polylines(jet_glow, [np.array(arc_center_pts, dtype=np.int32)], False, (80, 180, 255), 14, cv2.LINE_AA)
        cv2.addWeighted(jet_glow, 0.50, frame, 0.50, 0, frame)

        # Intense luminous core of the leaping jet
        cv2.fillPoly(frame, [jet_poly], (30, 150, 255))
        pts_jet_core = np.array(arc_center_pts, dtype=np.int32)
        cv2.polylines(frame, [pts_jet_core], False, (120, 230, 255), 3, cv2.LINE_AA)
        cv2.polylines(frame, [pts_jet_core], False, (255, 255, 255), 1, cv2.LINE_AA)

        # Velocity arrow at launch point showing direction of ejection
        launch_pt = (int(self.launch_x), int(self.launch_y))
        arrow_len = 55
        th_rad = math.radians(self.sim.p.leap_angle_deg)
        arrow_end = (int(self.launch_x + arrow_len * math.cos(th_rad)), int(self.launch_y - arrow_len * math.sin(th_rad)))
        cv2.arrowedLine(frame, launch_pt, arrow_end, (80, 210, 255), 3, cv2.LINE_AA, tipLength=0.28)

        # Dynamic apex sparkle
        apex_sparkle = int(6.0 * (1.0 + math.sin(10.0 * t)))
        cv2.circle(frame, (int(self.apex_x), int(self.apex_y)), apex_sparkle + 4, (40, 180, 255), 1, cv2.LINE_AA)
        cv2.circle(frame, (int(self.apex_x), int(self.apex_y)), 3, (255, 255, 255), -1)

    def _render_tracer_particles(self, frame: np.ndarray, dt: float, t: float):
        """Animates Lagrangian tracer particles down the falling stream and along the leaping arc."""
        # 1. Falling stream particles (z in [0, 1])
        ny = self.nozzle_y + 20
        h_span = self.impact_y - ny
        for p in self.falling_particles:
            # Advance particle with gravitational acceleration: z increases
            # z_speed accelerates from top to bottom
            accel = 0.8 + 1.6 * p["z"]
            p["z"] = (p["z"] + 0.65 * p["speed"] * accel * dt) % 1.0

            py = ny + p["z"] * h_span
            px = self.nozzle_x + 1.2 * math.sin(0.04 * py - 12.0 * t) * p["z"]
            
            p_r = int(p["radius"])
            p_col = (
                int(30 * p["alpha"]),
                int(160 * p["alpha"]),
                int(255 * p["alpha"])
            )
            cv2.circle(frame, (int(px), int(py)), p_r, p_col, -1)
            cv2.circle(frame, (int(px), int(py)), max(1, p_r - 2), (255, 255, 255), -1)

        # 2. Leaping jet particles (s in [0, 1])
        for lp in self.leaping_particles:
            lp["s"] = (lp["s"] + 0.75 * lp["speed"] * dt) % 1.0
            lx, ly = self._arc_point(lp["s"])
            lp_r = int(lp["radius"])
            lp_col = (
                int(50 * lp["alpha"]),
                int(190 * lp["alpha"]),
                int(255 * lp["alpha"])
            )
            cv2.circle(frame, (int(lx), int(ly)), lp_r, lp_col, -1)
            cv2.circle(frame, (int(lx), int(ly)), max(1, lp_r - 2), (255, 255, 255), -1)

    def _draw_hud(self, frame: np.ndarray, t: float):
        """Renders standardized mobile HUD with LaTeX math typography and zero raw underscores."""
        m = self.sim.get_summary_metrics()

        # 1. Top Hook Banner (Y in [70, 160])
        if self.lang == "ES":
            hook_l1 = "¿POR QUÉ ESTE LÍQUIDO SALTA AL CAER?"
            hook_l2 = "EFECTO KAYE // CATAPULTA DE FRICCIÓN NO-NEWTONIANA"
        else:
            hook_l1 = "WHY DOES POURING LIQUID JUMP BACK UP?"
            hook_l2 = "THE KAYE EFFECT // NON-NEWTONIAN SLIP CATAPULT"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=hook_l1,
            line2=hook_l2,
            accent_color_hex="#FF9F1C",
            top_y=75,
            max_w=940
        )

        # 2. Telemetry Card Left: Non-Newtonian Rheology (X: 60, Y: 175, W: 390, H: 190)
        title_l = "REOLOGÍA DE POTENCIA" if self.lang == "ES" else "POWER-LAW RHEOLOGY"
        metrics_l = [
            (r"n", rf"{m['flow_index_n']:.2f}\ (n < 1)"),
            (r"\eta_0", rf"{m['eta_0_pa_s']:.2f}\ \mathrm{{Pa\cdot s}}"),
            (r"\dot{\gamma}_{\mathrm{slip}}", rf"{m['gamma_dot_s_inv']:,.0f}\ \mathrm{{s^{{-1}}}}"),
            (r"\eta_{\mathrm{slip}}", rf"{m['eta_slip_pa_s']:.3f}\ \mathrm{{Pa\cdot s}}")
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=175,
            width=390,
            height=190,
            title=title_l,
            metrics=metrics_l,
            accent_color_hex="#FF9F1C"
        )

        # 3. Telemetry Card Right: Leaping Jet Kinematics (X: 630, Y: 175, W: 390, H: 190)
        title_r = "CINEMÁTICA DE EYECCIÓN" if self.lang == "ES" else "EJECTION KINEMATICS"
        metrics_r = [
            (r"v_{\mathrm{impact}}", rf"{m['v_impact_m_s']:.2f}\ \mathrm{{m/s}}"),
            (r"v_{\mathrm{leap}}", rf"{m['v_leap_m_s']:.2f}\ \mathrm{{m/s}}"),
            (r"\theta_{\mathrm{leap}}", rf"{m['leap_angle_deg']:.1f}^\circ"),
            (r"h_{\mathrm{leap}}", rf"{m['h_leap_mm']:.0f}\ \mathrm{{mm}}")
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=630,
            y=175,
            width=390,
            height=190,
            title=title_r,
            metrics=metrics_r,
            accent_color_hex="#FBBF24"
        )

        # 4. In-Scene Callout Cards (Publication-grade TeX, zero clipping)
        # Left Callout: Micro Air Lubrication Film (X: 75, Y: 1120, W: 250, H: 70)
        draw_frosted_card(
            frame, x=75, y=1120, width=250, height=70,
            corner_radius=8, border_color_hex="#FF9F1C", border_width=1, opacity=0.92, card_bg_rgb=(24, 16, 30)
        )
        lbl_air1 = r"\mathbf{Pel\acute{\imath}cula\ de\ Aire}" if self.lang == "ES" else r"\mathbf{Air\ Lubrication\ Film}"
        lbl_air2 = rf"\delta_{{\mathrm{{air}}}} = {m['delta_air_um']:.1f}\ \mu\mathrm{{m}}"
        draw_latex(frame, latex_str=lbl_air1, x=87, y=1138, fontsize=12, color="#FF9F1C", anchor="mid_left", max_width=230)
        draw_latex(frame, latex_str=lbl_air2, x=87, y=1166, fontsize=11, color="#FFFFFF", anchor="mid_left", max_width=230)
        cv2.line(frame, (325, 1155), (370, 1245), (255, 159, 28), 2, cv2.LINE_AA)
        cv2.circle(frame, (370, 1245), 3, (255, 255, 255), -1)

        # Right Callout: Frictionless Parabolic Launch (X: 740, Y: 720, W: 270, H: 70)
        draw_frosted_card(
            frame, x=740, y=720, width=270, height=70,
            corner_radius=8, border_color_hex="#FBBF24", border_width=1, opacity=0.92, card_bg_rgb=(24, 16, 30)
        )
        lbl_cat1 = r"\mathbf{Catapulta\ Bal\acute{\imath}stica}" if self.lang == "ES" else r"\mathbf{Ballistic\ Catapult}"
        lbl_cat2 = rf"v = {m['v_leap_m_s']:.2f}\ \mathrm{{m/s}}"
        draw_latex(frame, latex_str=lbl_cat1, x=752, y=738, fontsize=12, color="#FBBF24", anchor="mid_left", max_width=245)
        draw_latex(frame, latex_str=lbl_cat2, x=752, y=766, fontsize=11, color="#FFFFFF", anchor="mid_left", max_width=245)
        cv2.line(frame, (740, 755), (645, 805), (251, 191, 36), 2, cv2.LINE_AA)
        cv2.circle(frame, (645, 805), 3, (255, 255, 255), -1)

        # 5. Bottom Subtitle Card (Y in [1520, 1700])
        # Rotates narrative progression across 4 phases (t in [0, 4.0], [4.0, 8.0], [8.0, 12.0], [12.0, 16.0])
        phase_idx = int(t / 4.0) % 4
        if phase_idx == 0:
            if self.lang == "ES":
                sub_title = "El Misterio del Chorro que Salta hacia Arriba"
                sub_body = (
                    "Al verter un líquido como champú o polímeros sobre sí mismo, un chorro fino se dispara "
                    "espontáneamente en el aire en una parábola perfecta, desafiando la gravedad y la intuición."
                )
            else:
                sub_title = "The Mystery of the Leaping Liquid Jet"
                sub_body = (
                    "When pouring a liquid like shampoo or polymer solution onto a pool of itself, a thin jet "
                    "spontaneously shoots upward into the air in a perfect parabola, defying everyday intuition."
                )
        elif phase_idx == 1:
            if self.lang == "ES":
                sub_title = "Colchón de Aire y Adelgazamiento por Cizalla Extrema"
                sub_body = (
                    "El chorro que cae arrastra una micro-película de aire de 1.4 micras que impide la mezcla. "
                    "La tasa de cizalla supera los 48,000 s⁻¹, desplomando la viscosidad en más de 100 veces."
                )
            else:
                sub_title = "Entrained Air Cushion & Extreme Shear Thinning"
                sub_body = (
                    "The falling jet drags a 1.4-micron air film preventing coalescence. "
                    "The shear rate exceeds 48,000 s⁻¹, causing apparent viscosity to collapse by over 100x."
                )
        elif phase_idx == 2:
            if self.lang == "ES":
                sub_title = "Catapulta Hidrodinámica sin Fricción"
                sub_body = (
                    "Esta capa ultrafina actúa como una rampa de despegue casi sin fricción: la inercia del fluido "
                    "se desvía a 54 grados y es catapultada hacia arriba a casi 2 metros por segundo."
                )
            else:
                sub_title = "Frictionless Hydrodynamic Launch Ramp"
                sub_body = (
                    "This lubricated trough acts as a frictionless ski jump: the jet's momentum is smoothly "
                    "deflected at 54 degrees and catapulted into the air at nearly 2 meters per second."
                )
        else:
            if self.lang == "ES":
                sub_title = "Cohesión Elástica y Bucle Infinito"
                sub_body = (
                    "A diferencia del agua que se fragmentaría en gotas, la alta viscosidad elongacional mantiene "
                    "el filamento continuo y estable, completando el ciclo del Efecto Kaye (Nature 2006)."
                )
            else:
                sub_title = "Elastic Cohesion & Continuous Jet Stability"
                sub_body = (
                    "Unlike water that disintegrates into droplets, high extensional viscosity keeps the filament "
                    "coherent and continuous, completing the Kaye Effect cycle (Versluis et al. Nature 2006)."
                )

        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=sub_title,
            explanation=sub_body,
            accent_color_hex="#FF9F1C",
            box_y1=1520,
            box_y2=1700
        )

    def render_single_frame(self, t: float, dt: float) -> np.ndarray:
        """Renders one complete 1080x1920 @ 60 FPS frame."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        draw_cinematic_background(frame, theme=self.theme, center_y_ratio=0.55)

        self._render_ambient_dust(frame, dt)
        self._render_apparatus(frame, t)
        self._render_tracer_particles(frame, dt, t)
        self._draw_hud(frame, t)

        return frame

    def render_video(self, output_path: str, duration: float = 16.0, audio_path: Optional[str] = None):
        """Renders full 60 FPS vertical video piped directly to FFmpeg with AAC audio encoding."""
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        total_frames = int(duration * self.fps)
        dt = 1.0 / self.fps

        print(f"\n[*] Renderizando Video Vertical 9:16 ({self.width}x{self.height} @ {self.fps} FPS, {duration}s, {total_frames} frames)...")
        print(f"    - Idioma: {self.lang}")
        print(f"    - Destino: {out_p}")

        # Pre-flight QA on test frame
        test_frame = self.render_single_frame(t=4.0, dt=dt)
        assert_frame_layout(test_frame)

        # Build FFmpeg command
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "bgr24",
            "-r", str(self.fps),
            "-i", "-",  # Piped input
        ]

        if audio_path and os.path.exists(audio_path):
            ffmpeg_cmd.extend(["-i", str(audio_path), "-c:a", "aac", "-b:a", "192k"])

        ffmpeg_cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(out_p)
        ])

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        t_start = time.time()
        for i in range(total_frames):
            sim_t = i * dt
            frame = self.render_single_frame(t=sim_t, dt=dt)
            proc.stdin.write(frame.tobytes())

            if i % 120 == 0 or i == total_frames - 1:
                pct = (i + 1) / total_frames * 100.0
                elapsed = time.time() - t_start
                fps_act = (i + 1) / elapsed if elapsed > 0 else 0
                print(f"    -> Frame {i+1}/{total_frames} [{pct:.1f}%] - {fps_act:.1f} FPS")

        proc.stdin.close()
        proc.wait()

        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg process exited with code {proc.returncode}")

        print(f"[OK] Video exportado exitosamente en {time.time() - t_start:.1f}s: {out_p}")
        return str(out_p)

    export_video = render_video
