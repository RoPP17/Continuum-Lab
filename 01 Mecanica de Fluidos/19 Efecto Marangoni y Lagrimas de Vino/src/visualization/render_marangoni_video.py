"""
Continuum Lab // 01 Mecanica de Fluidos
19 Efecto Marangoni y Lagrimas de Vino
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_marangoni_video.py

Production Standards:
  - Theme: THEME_SOLAR & Cabernet Crimson Hybrid (Deep Wine Obsidian, Ruby Rose, Radiant Amber)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok / Reels / Shorts)
  - Full Physical Framing: Entire Wine Glass & Meniscus in Y in [380, 1500], X in [80, 1000]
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

from src.physics.marangoni_sim import MarangoniSim, MarangoniParameters
from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterMarangoniRenderer:
    """
    Publication-grade 60 FPS vertical UHD renderer for the solutocapillary
    Marangoni effect and tears of wine phenomenon.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = MarangoniSim()
        self.m = self.sim.get_summary_metrics()
        self.theme = THEME_SOLAR
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Palette colors (BGR)
        self.c_ruby = (50, 20, 180)        # #B41432 Deep Ruby BGR
        self.c_crimson = (70, 30, 225)     # #E11D46 Bright Crimson
        self.c_amber = (28, 159, 255)      # #FF9F1C Radiant Amber
        self.c_gold = (36, 191, 251)       # #FBBF24 Golden Accent
        self.c_cyan = (248, 189, 56)       # #38BDF8 Vapor Cyan
        self.c_glass = (190, 205, 225)     # Crystal glass reflection
        self.c_white = (255, 255, 255)
        self.c_dim = (148, 163, 184)

        # Glass Center & Geometry inside Mobile Safe Zone (Y: 380 - 1500 px)
        self.cx = 540
        self.cy = 930

        # Construct true Bordeaux wine goblet silhouette
        self.rim_y = 570
        self.bowl_bot_y = 1240
        self.stem_bot_y = 1430
        self.rim_rx = 180
        self.rim_ry = 15

        self.n_pts = 100
        self.pts_left = []
        self.pts_right = []
        y_vals = np.linspace(self.rim_y, self.bowl_bot_y, self.n_pts)
        for yp in y_vals:
            norm_y = (yp - self.rim_y) / (self.bowl_bot_y - self.rim_y)
            # Parametric goblet profile: slight taper near rim, bulging belly at norm_y ~ 0.70
            if norm_y < 0.25:
                # Slight inward taper from rim
                w_half = self.rim_rx - 15.0 * np.sin(norm_y / 0.25 * (np.pi / 2))
            elif norm_y < 0.70:
                # Expanding belly
                t_belly = (norm_y - 0.25) / 0.45
                w_half = (self.rim_rx - 15.0) + 95.0 * np.sin(t_belly * (np.pi / 2))
            else:
                # Rounding bottom bowl toward stem
                t_bot = (norm_y - 0.70) / 0.30
                w_half = (self.rim_rx + 80.0) * np.cos(t_bot * (np.pi / 2)) + 12.0

            xl = int(self.cx - w_half)
            xr = int(self.cx + w_half)
            self.pts_left.append((xl, int(yp)))
            self.pts_right.append((xr, int(yp)))

        self.meniscus_y = 1040
        self.ridge_y = 690

        # Lagrangian Particles for Evaporation Vapor (140 particles)
        rng = np.random.default_rng(2026)
        self.n_vapor = 140
        self.vapor_x = rng.uniform(self.cx - 140, self.cx + 140, self.n_vapor)
        self.vapor_y = rng.uniform(self.rim_y - 40, self.meniscus_y, self.n_vapor)
        self.vapor_vy = rng.uniform(25.0, 65.0, self.n_vapor)
        self.vapor_phase = rng.uniform(0.0, 2.0 * np.pi, self.n_vapor)

        # Climbing Film Streamline Particles (160 particles)
        self.n_climb = 160
        self.climb_side = rng.choice([-1, 1], self.n_climb)
        self.climb_prog = rng.uniform(0.0, 1.0, self.n_climb)
        self.climb_speed = rng.uniform(0.08, 0.22, self.n_climb)

        # Weeping Tears Droplets (6 distinct tear tracks)
        self.n_tears = 6
        self.tear_x_rel = np.array([-140, -85, -30, 30, 85, 140])
        self.tear_phase = np.array([0.0, 2.8, 5.2, 1.4, 4.0, 6.5])  # Staggered lifecycle

    def _draw_background_wine_ambience(self, canvas_bgr: np.ndarray):
        draw_cinematic_background(canvas_bgr, theme=self.theme, center_y_ratio=0.50)
        # Deep burgundy vignette glow around apparatus
        h, w = canvas_bgr.shape[:2]
        cv2.circle(canvas_bgr, (self.cx, self.cy), 440, (30, 12, 45), -1)
        canvas_bgr[:] = cv2.GaussianBlur(canvas_bgr, (51, 51), 0)

    def _draw_wine_glass_and_reservoir(self, canvas_bgr: np.ndarray, t: float):
        # 1. Stem and Foot of Crystal Wine Glass
        cv2.line(canvas_bgr, (self.cx, self.bowl_bot_y), (self.cx, self.stem_bot_y), (130, 145, 168), 5, cv2.LINE_AA)
        cv2.line(canvas_bgr, (self.cx - 2, self.bowl_bot_y), (self.cx - 2, self.stem_bot_y), (210, 225, 245), 2, cv2.LINE_AA)
        cv2.ellipse(canvas_bgr, (self.cx, self.stem_bot_y), (155, 22), 0, 0, 360, (140, 155, 178), 3, cv2.LINE_AA)
        cv2.ellipse(canvas_bgr, (self.cx, self.stem_bot_y), (150, 18), 0, 0, 360, (75, 88, 108), -1)

        # 2. Bulk Wine Reservoir (Bottom bowl from meniscus_y to bowl_bot_y)
        wine_poly = []
        for pt in self.pts_left:
            if pt[1] >= self.meniscus_y:
                wine_poly.append(pt)
        for pt in reversed(self.pts_right):
            if pt[1] >= self.meniscus_y:
                wine_poly.append(pt)

        if wine_poly:
            pts_arr = np.array(wine_poly, dtype=np.int32)
            cv2.fillPoly(canvas_bgr, [pts_arr], (40, 18, 135))  # Rich Ruby BGR

        # Meniscus curved elliptical surface with slight dynamic breathing
        wave_h = 1.2 * np.sin(2.0 * np.pi * 0.4 * t)
        # Find width at meniscus_y
        m_idx = min(range(len(self.pts_left)), key=lambda i: abs(self.pts_left[i][1] - self.meniscus_y))
        wine_radius_x = int((self.pts_right[m_idx][0] - self.pts_left[m_idx][0]) / 2.0)
        cv2.ellipse(canvas_bgr, (self.cx, self.meniscus_y), (wine_radius_x, int(20 + wave_h)), 0, 0, 360, (60, 28, 190), -1)
        cv2.ellipse(canvas_bgr, (self.cx, self.meniscus_y), (wine_radius_x, int(20 + wave_h)), 0, 0, 360, (160, 100, 255), 2, cv2.LINE_AA)

        # 3. Crystal Glass Wall Reflections & Top Rim
        pts_l = np.array(self.pts_left, dtype=np.int32)
        pts_r = np.array(self.pts_right, dtype=np.int32)
        cv2.polylines(canvas_bgr, [pts_l], False, (170, 185, 205), 2, cv2.LINE_AA)
        cv2.polylines(canvas_bgr, [pts_r], False, (170, 185, 205), 2, cv2.LINE_AA)

        # Top Rim Ellipse (Gives genuine 3D perspective to goblet)
        cv2.ellipse(canvas_bgr, (self.cx, self.rim_y), (self.rim_rx, self.rim_ry), 0, 0, 360, (190, 205, 225), 2, cv2.LINE_AA)

        # Outer soft glow along glass walls
        glass_glow = np.zeros_like(canvas_bgr)
        cv2.polylines(glass_glow, [pts_l], False, (220, 235, 255), 4, cv2.LINE_AA)
        cv2.polylines(glass_glow, [pts_r], False, (220, 235, 255), 4, cv2.LINE_AA)
        cv2.ellipse(glass_glow, (self.cx, self.rim_y), (self.rim_rx, self.rim_ry), 0, 0, 360, (220, 235, 255), 3, cv2.LINE_AA)
        cv2.GaussianBlur(glass_glow, (15, 15), 0, dst=glass_glow)
        cv2.add(canvas_bgr, glass_glow, dst=canvas_bgr)

    def _draw_climbing_film_and_ridge(self, canvas_bgr: np.ndarray, t: float):
        """Draws the solutocapillary climbing film along both walls and the upper contact ridge."""
        # Find index range between meniscus and ridge
        idx_meniscus = min(range(len(self.pts_left)), key=lambda i: abs(self.pts_left[i][1] - self.meniscus_y))
        idx_ridge = min(range(len(self.pts_left)), key=lambda i: abs(self.pts_left[i][1] - self.ridge_y))

        climb_pts_l = self.pts_left[idx_ridge:idx_meniscus]
        climb_pts_r = self.pts_right[idx_ridge:idx_meniscus]

        # Draw climbing liquid film (7 px wide glowing ruby strip)
        for pts, inward in [(climb_pts_l, 1), (climb_pts_r, -1)]:
            film_poly = []
            for pt in pts:
                film_poly.append(pt)
            for pt in reversed(pts):
                film_poly.append((pt[0] + inward * 7, pt[1]))
            if film_poly:
                cv2.fillPoly(canvas_bgr, [np.array(film_poly, dtype=np.int32)], (65, 30, 220))

        # Upper contact ridge (Accumulated liquid bead at y = ridge_y)
        r_w = int((self.pts_right[idx_ridge][0] - self.pts_left[idx_ridge][0]) / 2.0)
        cv2.ellipse(canvas_bgr, (self.cx, self.ridge_y), (r_w, 12), 0, 0, 360, (75, 35, 230), -1)
        cv2.ellipse(canvas_bgr, (self.cx, self.ridge_y), (r_w, 12), 0, 0, 360, (255, 160, 210), 2, cv2.LINE_AA)

        # Dynamic Marangoni Traction Arrows pointing UP (3 arrows on each side)
        arrow_ys = [self.meniscus_y - 60, self.meniscus_y - 160, self.meniscus_y - 260]
        for y_arr in arrow_ys:
            a_idx = min(range(len(self.pts_left)), key=lambda i: abs(self.pts_left[i][1] - y_arr))
            xl_arr = self.pts_left[a_idx][0] + 16
            xr_arr = self.pts_right[a_idx][0] - 16
            cv2.arrowedLine(canvas_bgr, (xl_arr, y_arr + 22), (xl_arr, y_arr - 18), self.c_amber, 2, tipLength=0.35)
            cv2.arrowedLine(canvas_bgr, (xr_arr, y_arr + 22), (xr_arr, y_arr - 18), self.c_amber, 2, tipLength=0.35)

    def _update_and_draw_particles(self, canvas_bgr: np.ndarray, dt: float, t: float):
        """Animates climbing fluid streamlines, evaporating ethanol vapor, and falling tears."""
        # 1. Climbing Streamlines
        for i in range(self.n_climb):
            self.climb_prog[i] = (self.climb_prog[i] + self.climb_speed[i] * dt) % 1.0
            py = int(self.meniscus_y - self.climb_prog[i] * (self.meniscus_y - self.ridge_y))
            side = self.climb_side[i]
            p_idx = min(range(len(self.pts_left)), key=lambda k: abs(self.pts_left[k][1] - py))
            wall_x = self.pts_right[p_idx][0] if side == 1 else self.pts_left[p_idx][0]
            px = int(wall_x - side * 4)

            alpha = np.sin(self.climb_prog[i] * np.pi)
            color = (int(self.c_amber[0] * alpha + self.c_crimson[0] * (1 - alpha)),
                     int(self.c_amber[1] * alpha + self.c_crimson[1] * (1 - alpha)),
                     int(self.c_amber[2] * alpha + self.c_crimson[2] * (1 - alpha)))
            cv2.circle(canvas_bgr, (px, py), 2, color, -1)

        # 2. Evaporating Ethanol Vapor Molecules (Cyan-white floating mist)
        for i in range(self.n_vapor):
            self.vapor_y[i] -= self.vapor_vy[i] * dt
            self.vapor_x[i] += 12.0 * np.sin(t * 1.5 + self.vapor_phase[i]) * dt
            if self.vapor_y[i] < self.rim_y - 60:
                self.vapor_y[i] = self.meniscus_y - np.random.uniform(0, 40)
                self.vapor_x[i] = self.cx + np.random.uniform(-140, 140)

            vx, vy = int(self.vapor_x[i]), int(self.vapor_y[i])
            if 0 <= vx < self.width and 0 <= vy < self.height:
                cv2.circle(canvas_bgr, (vx, vy), 2, self.c_cyan, -1)

        # 3. Weeping Tears Droplets (Descending from the ridge)
        for i in range(self.n_tears):
            cycle_t = (t + self.tear_phase[i]) % 4.0
            tx = int(self.cx + self.tear_x_rel[i])

            if cycle_t < 1.4:
                # Stage 1: Droplet bead accumulation at ridge
                r_bead = int(3 + 5 * (cycle_t / 1.4))
                cv2.circle(canvas_bgr, (tx, self.ridge_y + 4), r_bead, (75, 30, 230), -1)
                cv2.circle(canvas_bgr, (tx, self.ridge_y + 4), r_bead + 1, self.c_gold, 1, cv2.LINE_AA)
            elif cycle_t < 3.4:
                # Stage 2: Droplet pinch-off and rapid fall down to meniscus
                fall_prog = (cycle_t - 1.4) / 2.0
                ty = int(self.ridge_y + 8 + (self.meniscus_y - self.ridge_y - 12) * (fall_prog**1.4))
                
                # Falling tear track / rivulet behind it
                cv2.line(canvas_bgr, (tx, self.ridge_y + 4), (tx, ty), (60, 25, 190), 2, cv2.LINE_AA)

                # Tear droplet with glistening refraction highlight
                cv2.circle(canvas_bgr, (tx, ty), 6, (85, 35, 240), -1)
                cv2.circle(canvas_bgr, (tx, ty), 7, (240, 220, 255), 1, cv2.LINE_AA)
                cv2.circle(canvas_bgr, (tx - 2, ty - 2), 2, (255, 255, 255), -1)
            else:
                # Stage 3: Ripple on reservoir surface
                ripple_prog = (cycle_t - 3.4) / 0.6
                r_rip = int(4 + 18 * ripple_prog)
                cv2.ellipse(canvas_bgr, (tx, self.meniscus_y), (r_rip, int(r_rip * 0.35)), 0, 0, 360, self.c_gold, 1, cv2.LINE_AA)

    def _draw_insets_and_callouts(self, canvas_bgr: np.ndarray):
        """Draws floating magnified callouts with frosted backplates and TeX typography."""
        # Callout 1: Marangoni climbing velocity profile u(y) (Left inset at X: 95, Y: 800)
        c1_x, c1_y, c1_w, c1_h = 85, 790, 270, 160
        draw_frosted_card(
            canvas_bgr, x=c1_x, y=c1_y, width=c1_w, height=c1_h,
            corner_radius=10, border_color_hex="#FF9F1C", border_width=1, opacity=0.92,
            card_bg_rgb=(16, 10, 18)
        )
        title_u = r"$\mathbf{Perfil\ u(y)\ en\ Film}$" if self.lang == "ES" else r"$\mathbf{Velocity\ Profile\ u(y)}$"
        draw_latex(canvas_bgr, title_u, c1_x + 15, c1_y + 18, fontsize=12, color="#FF9F1C", anchor="mid_left", max_width=c1_w - 30)
        draw_latex(canvas_bgr, r"$\left.\mu \frac{\partial u}{\partial y}\right|_{y=h} = \tau_M$", c1_x + 15, c1_y + 52, fontsize=11, color="#FFFFFF", anchor="mid_left", max_width=c1_w - 30)
        draw_latex(canvas_bgr, r"$u_{\mathrm{surf}} = 14.3\ \mathrm{mm/s}$", c1_x + 15, c1_y + 88, fontsize=11, color="#38BDF8", anchor="mid_left", max_width=c1_w - 30)
        draw_latex(canvas_bgr, r"$h_0 < h_c \Rightarrow q > 0$", c1_x + 15, c1_y + 124, fontsize=11, color="#FBBF24", anchor="mid_left", max_width=c1_w - 30)
        
        # Indicator line to left wall film
        c1_idx = min(range(len(self.pts_left)), key=lambda k: abs(self.pts_left[k][1] - (c1_y + 80)))
        wx_left = self.pts_left[c1_idx][0]
        cv2.line(canvas_bgr, (c1_x + c1_w, c1_y + 80), (wx_left, c1_y + 80), (255, 200, 100), 1, cv2.LINE_AA)
        cv2.circle(canvas_bgr, (wx_left, c1_y + 80), 3, (255, 255, 255), -1)

        # Callout 2: Capillary Tear Instability (Right inset at X: 725, Y: 790)
        c2_x, c2_y, c2_w, c2_h = 725, 790, 270, 160
        draw_frosted_card(
            canvas_bgr, x=c2_x, y=c2_y, width=c2_w, height=c2_h,
            corner_radius=10, border_color_hex="#FB7185", border_width=1, opacity=0.92,
            card_bg_rgb=(16, 10, 18)
        )
        title_tear = r"$\mathbf{L\acute{a}grima\ Capilar}$" if self.lang == "ES" else r"$\mathbf{Capillary\ Tear}$"
        draw_latex(canvas_bgr, title_tear, c2_x + 15, c2_y + 18, fontsize=12, color="#FB7185", anchor="mid_left", max_width=c2_w - 30)
        draw_latex(canvas_bgr, r"$\lambda_c = 2\pi \sqrt{\frac{\gamma h_0}{3\tau_M}} = 6.4\ \mathrm{mm}$", c2_x + 15, c2_y + 52, fontsize=10, color="#FFFFFF", anchor="mid_left", max_width=c2_w - 30)
        draw_latex(canvas_bgr, r"$v_{\mathrm{tear}} = 22.5\ \mathrm{mm/s}$", c2_x + 15, c2_y + 88, fontsize=11, color="#38BDF8", anchor="mid_left", max_width=c2_w - 30)
        draw_latex(canvas_bgr, r"$N_{\mathrm{tears}} \approx 32\ \mathrm{gotas}$", c2_x + 15, c2_y + 124, fontsize=11, color="#FFD166", anchor="mid_left", max_width=c2_w - 30)
        
        # Indicator line to right wall
        c2_idx = min(range(len(self.pts_right)), key=lambda k: abs(self.pts_right[k][1] - (c2_y + 80)))
        wx_right = self.pts_right[c2_idx][0]
        cv2.line(canvas_bgr, (c2_x, c2_y + 80), (wx_right, c2_y + 80), (255, 140, 180), 1, cv2.LINE_AA)
        cv2.circle(canvas_bgr, (wx_right, c2_y + 80), 3, (255, 255, 255), -1)

        # Center Floating Label: Ethanol Evaporation Pill at Top Rim
        lbl_evap = r"$\mathbf{Evaporaci\acute{o}n\ R\acute{a}pida\ de\ Etanol}\ J_e(C_2H_5OH)$" if self.lang == "ES" else r"$\mathbf{Preferential\ Ethanol\ Evaporation}\ J_e(C_2H_5OH)$"
        draw_frosted_card(
            canvas_bgr, x=self.cx - 215, y=self.rim_y - 48, width=430, height=40,
            corner_radius=10, border_color_hex="#38BDF8", border_width=1, opacity=0.92,
            card_bg_rgb=(12, 14, 22)
        )
        draw_latex(canvas_bgr, lbl_evap, self.cx, self.rim_y - 28, fontsize=11, color="#38BDF8", anchor="center", max_width=410)

    def _draw_hud_telemetry_cards(self, canvas_bgr: np.ndarray):
        """Draws the two top telemetry cards adhering to safe zones and TeX standards."""
        # Card Left: Marangoni Stress & Concentration Gradient (X: 60 to 470, Y: 180 to 365)
        title_l = "GRADIENTE MARANGONI" if self.lang == "ES" else "MARANGONI GRADIENT"
        metrics_l = [
            (r"\tau_M", rf"{self.m['tau_marangoni_pa']:.3f}\ \mathrm{{Pa}}"),
            (r"\Delta \gamma", rf"{self.m['delta_gamma_mn_m']:.2f}\ \mathrm{{mN/m}}"),
            (r"Ma", rf"{4850:,}"),
            (r"\Delta c", rf"{self.m['ethanol_abv_pct'] - 5.8:.1f}\ \%")
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=canvas_bgr,
            x=60,
            y=180,
            width=410,
            height=185,
            title=title_l,
            metrics=metrics_l,
            accent_color_hex="#FF9F1C"
        )

        # Card Right: Capillary Dynamics & Tear Kinematics (X: 610 to 1020, Y: 180 to 365)
        title_r = "DINÁMICA CAPILAR" if self.lang == "ES" else "CAPILLARY DYNAMICS"
        metrics_r = [
            (r"u_{\mathrm{surf}}", rf"{14.3:.1f}\ \mathrm{{mm/s}}"),
            (r"\lambda_c", rf"{self.m['lambda_capillary_mm']:.1f}\ \mathrm{{mm}}"),
            (r"h_c", rf"{self.m['h_crit_um']:.1f}\ \mu\mathrm{{m}}"),
            (r"v_{\mathrm{tear}}", rf"{self.m['v_tear_descent_mm_s']:.1f}\ \mathrm{{mm/s}}")
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=canvas_bgr,
            x=610,
            y=180,
            width=410,
            height=185,
            title=title_r,
            metrics=metrics_r,
            accent_color_hex="#FB7185"
        )

    def _draw_subtitles(self, canvas_bgr: np.ndarray, t: float):
        """Phase-timed educational subtitle explanation in bottom frosted card."""
        sub_card_x = 80
        sub_card_y = 1525
        sub_card_w = 920
        sub_card_h = 185

        if self.lang == "ES":
            if t < 4.0:
                sub_title = "FASE 1: EVAPORACIÓN DIFERENCIAL DE ALCOHOL"
                sub_text = (
                    "Al mover el vino, se adhiere una delgada película al vidrio. "
                    "El etanol es mucho más volátil que el agua y se evapora a gran velocidad en la pared."
                )
            elif t < 8.0:
                sub_title = "FASE 2: GRADIENTE DE TENSIÓN Y ASCENSO MARANGONI"
                sub_text = (
                    "El agua tiene mayor tensión superficial que el alcohol (72.8 vs 22.3 mN/m). "
                    "Este gradiente Δγ crea un esfuerzo cortante τM que jala líquido HACIA ARRIBA desafiando la gravedad."
                )
            elif t < 12.0:
                sub_title = "FASE 3: CRESTA DE CHOQUE Y LÍMITE CRÍTICO hc"
                sub_text = (
                    "En el borde superior, la masa se acumula en una cresta gruesa. Cuando su espesor supera el límite crítico "
                    "hc = 3τM/(2ρg), la gravedad vence a la tensión superficial."
                )
            else:
                sub_title = "FASE 4: INESTABILIDAD CAPILAR Y LÁGRIMAS DESCENDENTES"
                sub_text = (
                    "La cresta sufre inestabilidad de Rayleigh con longitud λc = 6.4 mm, estrangulando gotas pesadas "
                    "que ruedan al fondo como 'lágrimas de vino' en un ciclo perpetuo."
                )
        else:
            if t < 4.0:
                sub_title = "PHASE 1: PREFERENTIAL ETHANOL EVAPORATION"
                sub_text = (
                    "Swirling coats the crystal wall with a microscopic liquid film. "
                    "Ethanol is far more volatile than water and evaporates rapidly from the thin meniscus."
                )
            elif t < 8.0:
                sub_title = "PHASE 2: SURFACE TENSION GRADIENT & MARANGONI CLIMB"
                sub_text = (
                    "Pure water has higher surface tension than alcohol (72.8 vs 22.3 mN/m). "
                    "This gradient Δγ produces a Marangoni shear stress τM that drags liquid UP the wall against gravity."
                )
            elif t < 12.0:
                sub_title = "PHASE 3: SHOCK RIDGE & CRITICAL THICKNESS hc"
                sub_text = (
                    "At the top contact line, fluid accumulates into a thick ridge. Once thickness exceeds critical hc = 3τM/(2ρg), "
                    "gravitational body force overpowers surface tension."
                )
            else:
                sub_title = "PHASE 4: CAPILLARY FINGERING & WEEPING TEARS"
                sub_text = (
                    "Rayleigh instability with wavelength λc = 6.4 mm pinches the ridge into heavy droplets "
                    "that weep back down into the wine bowl in a continuous thermodynamic cycle."
                )

        self.hud.draw_subtitle_card(
            canvas_bgr=canvas_bgr,
            headline=sub_title,
            explanation=sub_text,
            accent_color_hex="#FB7185",
            box_y1=1520,
            box_y2=1700
        )

    def render_frame(self, t: float, dt: float) -> np.ndarray:
        """Renders one complete 1080x1920 frame at time t."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Background
        self._draw_background_wine_ambience(frame)

        # 2. Wine Glass and Bulk Liquid
        self._draw_wine_glass_and_reservoir(frame, t)

        # 3. Climbing Film & Contact Ridge
        self._draw_climbing_film_and_ridge(frame, t)

        # 4. Animated Flow & Vapor Particles & Tears
        self._update_and_draw_particles(frame, dt, t)

        # 5. Floating Callouts & Inset Diagrams
        self._draw_insets_and_callouts(frame)

        # 6. Hero Hook Header (Top Safe-Zone)
        if self.lang == "ES":
            self.hud.draw_hero_hook(
                canvas_bgr=frame,
                line1="¿POR QUÉ EL VINO LLORA EN LA COPA?",
                line2="EL EFECTO MARANGONI Y TENSIÓN SOLUTAL",
                accent_color_hex="#FB7185",
                top_y=80
            )
        else:
            self.hud.draw_hero_hook(
                canvas_bgr=frame,
                line1="WHY DOES WINE WEEP ON GLASS WALLS?",
                line2="THE MARANGONI EFFECT & SOLUTAL TENSION",
                accent_color_hex="#FB7185",
                top_y=80
            )

        # 7. Telemetry HUD Cards
        self._draw_hud_telemetry_cards(frame)

        # 8. Educational Subtitles
        self._draw_subtitles(frame, t)

        return frame

    def render_video(self, output_video_path: str, audio_path: Optional[str] = None, duration: float = 16.0):
        """Executes full piped FFmpeg rendering of 960 frames (16.0 s @ 60 FPS)."""
        n_frames = int(duration * self.fps)
        dt = 1.0 / self.fps

        print(f"\n[*] Iniciando renderizado de video {self.lang} (1080x1920 @ 60 FPS, {n_frames} frames)...")
        Path(output_video_path).parent.mkdir(parents=True, exist_ok=True)

        # Verify layout integrity on first frame
        first_frame = self.render_frame(0.0, dt)
        assert_frame_layout(first_frame, name="marangoni_frame_0")
        print("[OK] Certificación de Layout Visual (visual_qa): Cero brechas de margen y cero solapamientos.")

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "bgr24",
            "-r", str(self.fps),
            "-i", "-",
        ]

        if audio_path and os.path.exists(audio_path):
            cmd.extend([
                "-i", str(audio_path),
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                output_video_path
            ])
        else:
            cmd.extend([
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
                output_video_path
            ])

        process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        t0 = time.time()

        for idx in range(n_frames):
            t_curr = idx * dt
            frame = self.render_frame(t_curr, dt)
            process.stdin.write(frame.tobytes())

            if (idx + 1) % 120 == 0 or idx == n_frames - 1:
                elapsed = time.time() - t0
                fps_actual = (idx + 1) / max(elapsed, 0.001)
                pct = ((idx + 1) / n_frames) * 100.0
                print(f"    Frame {idx + 1:03d}/{n_frames:03d} [{pct:5.1f}%] - {fps_actual:5.1f} FPS (Transcurrido: {elapsed:4.1f}s)")

        process.stdin.close()
        process.wait()

        total_time = time.time() - t0
        print(f"[OK] Video master {self.lang} exportado exitosamente en {total_time:.1f} s: {output_video_path}")


if __name__ == "__main__":
    renderer = MasterMarangoniRenderer(lang="ES")
    test_frame = renderer.render_frame(2.0, 1.0 / 60.0)
    cv2.imwrite("test_marangoni_frame.png", test_frame)
    print("Frame de prueba guardado.")
    if os.path.exists("test_marangoni_frame.png"):
        os.remove("test_marangoni_frame.png")
