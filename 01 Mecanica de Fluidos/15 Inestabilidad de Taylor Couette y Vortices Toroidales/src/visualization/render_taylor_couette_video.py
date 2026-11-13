"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Taylor-Couette
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_taylor_couette_video.py

Production Standards:
  - Theme: THEME_OCEANIC (Abisal Navy, Bioluminescent Aquamarine, Electric Azure, Coral)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire Taylor-Couette annulus & toroidal cells in Y in [380, 1490]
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

from src.physics.taylor_couette_sim import TaylorCouetteSim, TaylorCouetteParameters
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterTaylorCouetteRenderer:
    """
    Publication-grade 60 FPS vertical UHD renderer for Taylor-Couette flow and toroidal vortex instabilities.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = TaylorCouetteSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Palette BGR colors
        self.c_teal = hex_to_bgr(self.theme.primary_accent_hex)       # #2DD4BF
        self.c_azure = hex_to_bgr(self.theme.secondary_accent_hex)     # #38BDF8
        self.c_coral = (94, 63, 244)                                   # #F43F5E BGR
        self.c_white = (255, 255, 255)
        self.c_dim = (160, 150, 140)

        # -------------------------------------------------------------
        # Geometry of Left Panel: Meridional Section (r, z)
        # -------------------------------------------------------------
        # Bounding box for meridional plane:
        self.sec_x0 = 85.0
        self.sec_x1 = 490.0
        self.sec_w = self.sec_x1 - self.sec_x0
        self.sec_y0 = 430.0
        self.sec_y1 = 1460.0
        self.sec_h = self.sec_y1 - self.sec_y0

        # Physical scales:
        # Radial gap d = 15.0 mm -> mapped to width sec_w = 405 px => ~ 27,000 px/m
        # Axial height H = 180.0 mm -> mapped to height sec_h = 1030 px => ~ 5,722 px/m
        # We display 4 vortex pairs (8 rolls) for maximum visual clarity
        self.displayed_pairs = 4
        self.z_max_disp = self.displayed_pairs * self.sim.lambda_z  # 0.120 m

        # Precomputed vectorized grid for instant vorticity field rendering
        self.grid_nx = 48
        self.grid_nz = 96
        r_arr = np.linspace(self.sim.r1, self.sim.r2, self.grid_nx, dtype=np.float32)
        z_arr = np.linspace(0.0, self.z_max_disp, self.grid_nz, dtype=np.float32)
        self.mesh_r, self.mesh_z = np.meshgrid(r_arr, z_arr)
        self.mesh_xi = (self.mesh_r - self.sim.r1) / self.sim.d
        self.sin_pi_xi = np.sin(np.pi * self.mesh_xi).astype(np.float32)
        self.cos_pi_xi = np.cos(np.pi * self.mesh_xi).astype(np.float32)

        # -------------------------------------------------------------
        # Geometry of Right Panel: 3D Perspective Annular View
        # -------------------------------------------------------------
        self.p3d_cx = 780.0
        self.p3d_y0 = 450.0
        self.p3d_y1 = 1440.0
        self.p3d_r_inner = 70.0    # px
        self.p3d_r_outer = 175.0   # px
        self.p3d_tilt = 0.28       # Perspective foreshortening ratio

        # Dynamic Lagrangian particles for meridional vortices
        rng = np.random.default_rng(2026)
        self.num_particles_2d = 180
        self.particles_2d = []
        for _ in range(self.num_particles_2d):
            self.particles_2d.append({
                "xi": float(rng.uniform(0.08, 0.92)),
                "z": float(rng.uniform(0.0, self.z_max_disp)),
                "size": float(rng.uniform(1.6, 2.8)),
                "alpha": float(rng.uniform(0.45, 0.95)),
                "speed": float(rng.uniform(0.85, 1.25))
            })

        # 3D Orbiting tracer particles
        self.num_particles_3d = 140
        self.particles_3d = []
        for _ in range(self.num_particles_3d):
            self.particles_3d.append({
                "r_norm": float(rng.uniform(0.1, 0.9)),
                "theta": float(rng.uniform(0.0, 2.0 * math.pi)),
                "z": float(rng.uniform(0.0, self.z_max_disp)),
                "size": float(rng.uniform(1.5, 2.5)),
                "alpha": float(rng.uniform(0.4, 0.9))
            })

        # Ambient floating dust
        self.bg_dust = []
        for _ in range(60):
            self.bg_dust.append({
                "x": float(rng.uniform(50, self.width - 50)),
                "y": float(rng.uniform(80, self.height - 80)),
                "alpha": float(rng.uniform(0.10, 0.30)),
                "radius": float(rng.uniform(1.2, 2.2)),
                "speed": float(rng.uniform(8.0, 20.0))
            })

    def _render_meridional_section(self, frame: np.ndarray, t: float):
        """
        Renders the meridional plane (r, z) showing the stacked counter-rotating Taylor rolls,
        inflow/outflow jets, vorticity heatmap, and Lagrangian streamlines.
        """
        # 1. Base card container
        card_x = int(self.sec_x0 - 15)
        card_y = int(self.sec_y0 - 30)
        card_w = int(self.sec_w + 30)
        card_h = int(self.sec_h + 58)
        draw_frosted_card(frame, card_x, card_y, card_w, card_h, corner_radius=16, border_color_hex=self.theme.card_border_hex, opacity=0.88)

        # Header of Left Panel
        title_text = "Seccion Meridional (r, z)" if self.lang == "ES" else "Meridional Plane (r, z)"
        cv2.putText(frame, title_text, (int(self.sec_x0 + 10), int(self.sec_y0 - 10)),
                    cv2.FONT_HERSHEY_DUPLEX, 0.52, self.c_teal, 1, cv2.LINE_AA)

        # 2. Render vorticity colormap within the annular slice (vectorized)
        z_eff = self.mesh_z - self.sim.p.wavy_amplitude * math.cos(- self.sim.omega_wave * t)
        dur_dz = ((self.sim.kz ** 2) / self.mesh_r) * self.sim.psi_0 * self.sin_pi_xi * np.cos(self.sim.kz * z_eff)
        term1 = - (np.pi / self.sim.d) * self.sin_pi_xi / self.mesh_r
        term2 = - self.cos_pi_xi / (self.mesh_r ** 2)
        duz_dr = np.cos(self.sim.kz * z_eff) * (self.sim.psi_0 * np.pi / self.sim.d) * (term1 + term2)
        vort_map = dur_dz - duz_dr

        max_v = max(float(np.max(np.abs(vort_map))), 1.0)
        vort_norm = np.clip(vort_map / max_v, -1.0, 1.0)

        # Generate RGB color field: positive (teal/cyan), negative (azure/indigo)
        field_bgr = np.zeros((self.grid_nz, self.grid_nx, 3), dtype=np.uint8)
        # Positive vorticity (counter-clockwise roll): Teal
        pos_mask = vort_norm > 0
        neg_mask = vort_norm <= 0

        # Smooth color mapping
        pos_val = np.maximum(0.0, vort_norm)
        neg_val = np.maximum(0.0, - vort_norm)

        field_bgr[pos_mask, 0] = (self.c_teal[0] * pos_val[pos_mask] * 0.75).astype(np.uint8)
        field_bgr[pos_mask, 1] = (self.c_teal[1] * pos_val[pos_mask] * 0.75).astype(np.uint8)
        field_bgr[pos_mask, 2] = (self.c_teal[2] * pos_val[pos_mask] * 0.75).astype(np.uint8)

        field_bgr[neg_mask, 0] = (self.c_coral[0] * neg_val[neg_mask] * 0.65).astype(np.uint8)
        field_bgr[neg_mask, 1] = (self.c_coral[1] * neg_val[neg_mask] * 0.65).astype(np.uint8)
        field_bgr[neg_mask, 2] = (self.c_coral[2] * neg_val[neg_mask] * 0.65).astype(np.uint8)

        # Resize to pixel dimensions and blend into frame
        field_resized = cv2.resize(field_bgr, (int(self.sec_w), int(self.sec_h)), interpolation=cv2.INTER_LINEAR)
        y_start, y_end = int(self.sec_y0), int(self.sec_y1)
        x_start, x_end = int(self.sec_x0), int(self.sec_x1)

        roi = frame[y_start:y_end, x_start:x_end]
        blended = cv2.addWeighted(roi, 0.45, field_resized, 0.55, 0)
        frame[y_start:y_end, x_start:x_end] = blended

        # 3. Inner & Outer Cylinder Walls
        # Inner Wall (Rotating R1): animated vertical dashes / chevron notches
        cv2.line(frame, (x_start, y_start), (x_start, y_end), self.c_teal, 3)
        # Outer Wall (Stationary R2): solid silver line
        cv2.line(frame, (x_end, y_start), (x_end, y_end), (200, 210, 220), 3)

        # Wall Labels
        inner_lbl = r"$R_1\ (\mathrm{Rotor})$" if self.lang == "ES" else r"$R_1\ (\mathrm{Rotor})$"
        outer_lbl = r"$R_2\ (\mathrm{Fijo})$" if self.lang == "ES" else r"$R_2\ (\mathrm{Stator})$"
        draw_latex(frame, inner_lbl, x_start + 8, y_end + 14, fontsize=12, color="#2DD4BF", anchor="mid_left")
        draw_latex(frame, outer_lbl, x_end - 8, y_end + 14, fontsize=12, color="#CBD5E1", anchor="mid_right")

        # 4. Streamlines & Vortex Contour Ellipses
        # For each cell, draw concentric closed streamloops
        roll_h_px = self.sec_h / (self.displayed_pairs * 2.0)  # Each roll is half a pair
        for roll_idx in range(self.displayed_pairs * 2):
            cy_roll = y_start + (roll_idx + 0.5) * roll_h_px
            cx_roll = (x_start + x_end) * 0.5

            # Alternating rotation sense
            is_clockwise = (roll_idx % 2 == 1)
            stroke_col = self.c_coral if is_clockwise else self.c_teal

            # Draw concentric ellipses representing closed streamlines
            for rad_factor in [0.35, 0.65, 0.90]:
                ew = int((self.sec_w * 0.44) * rad_factor)
                eh = int((roll_h_px * 0.44) * rad_factor)
                cv2.ellipse(frame, (int(cx_roll), int(cy_roll)), (ew, eh), 0, 0, 360, stroke_col, 1, cv2.LINE_AA)

            # Center eye
            cv2.circle(frame, (int(cx_roll), int(cy_roll)), 3, stroke_col, -1, cv2.LINE_AA)

        # 5. Inflow / Outflow Jet Annotations
        # Outflow occurs at junctions where fluid moves toward outer wall (x_start -> x_end)
        for p_idx in range(self.displayed_pairs):
            # Outflow junction: z = (p_idx + 0.5)*lambda_z
            y_outflow = y_start + (p_idx * 2 + 1) * roll_h_px
            # Jet arrows pointing right
            arr_x1 = int(x_start + self.sec_w * 0.3)
            arr_x2 = int(x_start + self.sec_w * 0.75)
            cv2.arrowedLine(frame, (arr_x1, int(y_outflow)), (arr_x2, int(y_outflow)), (60, 60, 255), 2, cv2.LINE_AA, tipLength=0.25)
            if p_idx == 0:
                txt_out = "Chorro Saliente (Outflow)" if self.lang == "ES" else "Outflow Boundary Jet"
                cv2.putText(frame, txt_out, (arr_x1, int(y_outflow - 7)), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (140, 140, 255), 1, cv2.LINE_AA)

            # Inflow junction: z = (p_idx + 1.0)*lambda_z
            if p_idx < self.displayed_pairs - 1:
                y_inflow = y_start + (p_idx * 2 + 2) * roll_h_px
                # Jet arrows pointing left
                cv2.arrowedLine(frame, (arr_x2, int(y_inflow)), (arr_x1, int(y_inflow)), (255, 220, 80), 2, cv2.LINE_AA, tipLength=0.25)
                if p_idx == 0:
                    txt_in = "Retorno Entrante (Inflow)" if self.lang == "ES" else "Inflow Boundary Jet"
                    cv2.putText(frame, txt_in, (arr_x1, int(y_inflow - 7)), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (255, 230, 120), 1, cv2.LINE_AA)

        # 6. Lagrangian Tracer Particles along toroidal streamlines
        dt = 1.0 / self.fps
        for pt in self.particles_2d:
            # Advance particle along its toroidal cell
            r_phys = self.sim.r1 + pt["xi"] * self.sim.d
            ur, utheta, uz = self.sim.velocity_components(r_phys, pt["z"], t=t)

            # Integrate position
            pt["xi"] += (ur / self.sim.d) * dt * pt["speed"] * 2.5
            pt["z"] += uz * dt * pt["speed"] * 2.5

            # Boundary wrapping within displayed range
            pt["xi"] = float(np.clip(pt["xi"], 0.05, 0.95))
            if pt["z"] < 0.0:
                pt["z"] += self.z_max_disp
            elif pt["z"] >= self.z_max_disp:
                pt["z"] -= self.z_max_disp

            # Map to screen pixels
            px = int(x_start + pt["xi"] * self.sec_w)
            pz = int(y_start + (pt["z"] / self.z_max_disp) * self.sec_h)

            color = self.c_teal if uz >= 0 else self.c_azure
            alpha = pt["alpha"]
            sz = int(pt["size"])
            cv2.circle(frame, (px, pz), sz, color, -1, cv2.LINE_AA)

    def _render_3d_annular_view(self, frame: np.ndarray, t: float):
        """
        Renders the 3D isometric cutaway cylinder showing the inner rotating core,
        the annular gap, and the 3D wavy toroidal vortex bands (m = 4).
        """
        # 1. Base card container
        card_x = int(self.p3d_cx - self.p3d_r_outer - 25)
        card_y = int(self.sec_y0 - 30)
        card_w = int(self.p3d_r_outer * 2 + 50)
        card_h = int(self.sec_h + 58)
        draw_frosted_card(frame, card_x, card_y, card_w, card_h, corner_radius=16, border_color_hex=self.theme.card_border_hex, opacity=0.88)

        # Header of Right Panel
        title_text = "Vista 3D Anular (Wavy Vortex)" if self.lang == "ES" else "3D Annular Wavy Vortex"
        cv2.putText(frame, title_text, (card_x + 15, int(self.sec_y0 - 10)),
                    cv2.FONT_HERSHEY_DUPLEX, 0.52, self.c_azure, 1, cv2.LINE_AA)

        y_top = int(self.sec_y0 + 75)
        y_bot = int(self.sec_y1 - 25)
        h_3d = y_bot - y_top

        # 2. Outer Glass Cylinder Contour
        # Outer ellipse top and bottom
        cx = int(self.p3d_cx)
        r_out = int(self.p3d_r_outer)
        r_out_b = int(r_out * self.p3d_tilt)

        # Cylinder glass side outlines
        cv2.line(frame, (cx - r_out, y_top), (cx - r_out, y_bot), (100, 130, 160), 1, cv2.LINE_AA)
        cv2.line(frame, (cx + r_out, y_top), (cx + r_out, y_bot), (100, 130, 160), 1, cv2.LINE_AA)

        # 3. Stacked Toroidal Vortex Rings in 3D
        roll_h = h_3d / (self.displayed_pairs * 2.0)
        for roll_idx in range(self.displayed_pairs * 2):
            cy_mid = y_top + (roll_idx + 0.5) * roll_h
            is_clockwise = (roll_idx % 2 == 1)
            stroke_col = self.c_coral if is_clockwise else self.c_teal

            # Wavy modulation in azimuthal direction (m = 4 waves)
            # Draw front half of the toroidal ring with undulating ripples
            angles = np.linspace(0.0, math.pi, 48)
            ring_pts = []
            for ang in angles:
                # Wavy height perturbation:
                wave_pert = 6.0 * math.sin(4 * ang - self.sim.omega_wave * t)
                rx = cx + (r_out + self.p3d_r_inner) * 0.5 * math.cos(ang)
                ry = cy_mid + (r_out + self.p3d_r_inner) * 0.5 * self.p3d_tilt * math.sin(ang) + wave_pert
                ring_pts.append((int(rx), int(ry)))

            for i in range(len(ring_pts) - 1):
                cv2.line(frame, ring_pts[i], ring_pts[i + 1], stroke_col, 2, cv2.LINE_AA)

        # 4. Inner Rotating Rotor Cylinder (Center Shaft)
        r_in = int(self.p3d_r_inner)
        r_in_b = int(r_in * self.p3d_tilt)

        # Inner cylinder body gradient / shading
        for x_off in range(-r_in, r_in + 1, 2):
            # Cylindrical cosine illumination
            illum = math.sqrt(max(0.0, 1.0 - (x_off / r_in) ** 2))
            col_val = int(25 + 75 * illum)
            col_bgr = (int(col_val * 1.1), int(col_val * 1.2), int(col_val * 1.0))
            cv2.line(frame, (cx + x_off, y_top), (cx + x_off, y_bot), col_bgr, 2)

        # Rotor rotation chevron indicators
        rot_phase = (self.sim.omega1 * t) % (2.0 * math.pi)
        for k in range(5):
            y_chev = int(y_top + (k + 0.5) * (h_3d / 5.0))
            chev_x = cx + int(r_in * 0.6 * math.cos(rot_phase + k * 1.2))
            chev_y = y_chev + int(r_in_b * 0.6 * math.sin(rot_phase + k * 1.2))
            cv2.arrowedLine(frame, (chev_x - 12, chev_y), (chev_x + 12, chev_y), self.c_teal, 2, cv2.LINE_AA, tipLength=0.35)

        # Rotor Top Cap Ellipse
        cv2.ellipse(frame, (cx, y_top), (r_in, r_in_b), 0, 0, 360, self.c_teal, 2, cv2.LINE_AA)
        cv2.ellipse(frame, (cx, y_bot), (r_in, r_in_b), 0, 0, 360, (50, 60, 70), 2, cv2.LINE_AA)

        # Outer Cylinder Top Glass Ellipse
        cv2.ellipse(frame, (cx, y_top), (r_out, r_out_b), 0, 0, 360, (140, 170, 200), 2, cv2.LINE_AA)
        cv2.ellipse(frame, (cx, y_bot), (r_out, r_out_b), 0, 0, 180, (100, 120, 140), 1, cv2.LINE_AA)

        # 5. 3D Lagrangian Orbiting Particles
        dt = 1.0 / self.fps
        for pt in self.particles_3d:
            # Advance particle around annulus
            r_phys = self.sim.r1 + pt["r_norm"] * self.sim.d
            ur, utheta, uz = self.sim.velocity_components(r_phys, pt["z"], t=t, theta=pt["theta"])

            pt["theta"] += (utheta / r_phys) * dt
            pt["z"] += uz * dt * 2.0

            if pt["z"] < 0.0:
                pt["z"] += self.z_max_disp
            elif pt["z"] >= self.z_max_disp:
                pt["z"] -= self.z_max_disp

            # 3D project:
            r_px = self.p3d_r_inner + pt["r_norm"] * (self.p3d_r_outer - self.p3d_r_inner)
            px = cx + r_px * math.cos(pt["theta"])
            py = y_top + (pt["z"] / self.z_max_disp) * h_3d + r_px * self.p3d_tilt * math.sin(pt["theta"])

            # Only render front half (sin(theta) >= -0.2) or dim background
            is_front = (math.sin(pt["theta"]) >= -0.15)
            alpha = pt["alpha"] if is_front else pt["alpha"] * 0.35
            col = self.c_teal if is_front else (80, 110, 120)
            sz = int(pt["size"] if is_front else 1)
            cv2.circle(frame, (int(px), int(py)), sz, col, -1, cv2.LINE_AA)

        # Overlay labels on 3D view
        draw_latex(frame, r"\text{Modo Ondulado:}\ m = 4\ \text{(WVF)}", card_x + 20, y_bot + 14, fontsize=12, color="#38BDF8", anchor="mid_left")

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renders a single 60 FPS vertical UHD frame (1080x1920).
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Atmospheric Studio Background with Radial Vignette
        draw_cinematic_background(frame, self.theme)

        # 2. Ambient Dust Particles
        for dust in self.bg_dust:
            dust["y"] = (dust["y"] - dust["speed"] / self.fps) % (self.height - 100) + 50
            cv2.circle(frame, (int(dust["x"]), int(dust["y"])), int(dust["radius"]), (120, 160, 180), -1, cv2.LINE_AA)

        # 3. Hero Hook Header (Top Safe Zone Y in [75, 170])
        if self.lang == "ES":
            hook_line1 = "¿Por qué un fluido giratorio forma"
            hook_line2 = "DONUTS PERFECTOS? | Taylor-Couette"
        else:
            hook_line1 = "Why Does a Rotating Fluid Form"
            hook_line2 = "PERFECT DONUTS? | Taylor-Couette"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=hook_line1,
            line2=hook_line2,
            accent_color_hex=self.theme.primary_accent_hex,
            top_y=75,
            max_w=940
        )

        # 4. Telemetry Cards (Frosted Glass with Pure LaTeX Formulas)
        # Left Card: Operación y Bifurcación
        left_metrics = [
            (r"$Ta$", r"4{,}142\ \text{(Supercrítico)}"),
            (r"$Ta_c$", r"1{,}708\ \text{(Bifurcación)}"),
            (r"$\eta$", r"0.850\ (R_1 / R_2)"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=180,
            width=460,
            height=155,
            title="Parámetros de Taylor (1923)" if self.lang == "ES" else "Taylor Parameters (1923)",
            metrics=left_metrics,
            accent_color_hex=self.theme.primary_accent_hex
        )

        # Right Card: Estabilidad Centrífuga de Rayleigh
        right_metrics = [
            (r"$\Phi(r)$", r"\frac{d}{dr}(r v_\theta)^2 < 0\ \text{(Inestable)}"),
            (r"$\lambda_z$", r"30.0\ \mathrm{mm}\ (2d)"),
            (r"$\Omega_1$", r"38.0\ \mathrm{rad/s}\ \text{(363 RPM)}"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=560,
            y=180,
            width=460,
            height=155,
            title="Inestabilidad de Rayleigh" if self.lang == "ES" else "Rayleigh Instability",
            metrics=right_metrics,
            accent_color_hex=self.theme.secondary_accent_hex
        )

        # 5. Hero Physical Canvas: Meridional Section & 3D Annular View
        self._render_meridional_section(frame, t)
        self._render_3d_annular_view(frame, t)

        # 6. Scientific Insight Subtitle Card (Bottom Active Zone Y in [1520, 1720])
        if self.lang == "ES":
            sub_title = "Bifurcación Centrífuga y Vórtices Toroidales de Taylor"
            sub_body = (
                "Al superar el número crítico Ta_c = 1708, el gradiente radial de presión no puede "
                "contener la aceleración centrífuga del cilindro interior. El flujo laminar colapsa "
                "espontáneamente en pares de vórtices toroidales contrarrotantes apilados en el espacio anular."
            )
        else:
            sub_title = "Centrifugal Bifurcation & Taylor Toroidal Vortices"
            sub_body = (
                "Above critical Taylor number Ta_c = 1708, the radial pressure gradient fails to balance "
                "inner cylinder centrifugal acceleration. Laminar shear spontaneously breaks into stacked "
                "counter-rotating toroidal vortex rings pumping momentum across the gap."
            )

        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=sub_title,
            explanation=sub_body,
            accent_color_hex=self.theme.primary_accent_hex,
            box_y1=1520,
            box_y2=1700
        )

        return frame

    def export_video(
        self,
        output_mp4: str,
        audio_wav: Optional[str] = None,
        duration: float = 16.0,
        verify_layout: bool = True
    ):
        """
        Renders and encodes the complete 60 FPS vertical video with FFmpeg rawvideo pipe.
        """
        total_frames = int(duration * self.fps)
        os.makedirs(os.path.dirname(output_mp4), exist_ok=True)

        print(f"\n[*] Renderizando Video Cinemático: {os.path.basename(output_mp4)}")
        print(f"    - Resolución: {self.width}x{self.height} @ {self.fps} FPS")
        print(f"    - Duración:   {duration:.1f} s ({total_frames} frames)")
        print(f"    - Idioma:     {self.lang}")

        # 1. Verify frame layout on hero sample
        if verify_layout:
            hero_frame = self.render_frame(t=4.0)
            cards = [
                (60, 180, 460, 155),
                (560, 180, 460, 155),
                (60, 1520, 960, 185)
            ]
            assert_frame_layout(hero_frame, name=f"TaylorCouette_{self.lang}", cards=cards)
            print("[OK] Layout verificado exitosamente mediante visión artificial (Zero overflow)")

        # 2. Build FFmpeg command with rawvideo pipe
        ffmpeg_cmd = [
            "ffmpeg",
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "bgr24",
            "-r", str(self.fps),
            "-i", "-",
        ]

        if audio_wav and os.path.exists(audio_wav):
            ffmpeg_cmd.extend([
                "-i", audio_wav,
                "-c:a", "aac",
                "-b:a", "256k",
            ])

        ffmpeg_cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            output_mp4
        ])

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        t_start = time.time()
        for frame_idx in range(total_frames):
            t_curr = frame_idx / self.fps
            frame = self.render_frame(t=t_curr)
            proc.stdin.write(frame.tobytes())

            if (frame_idx + 1) % 120 == 0 or frame_idx == total_frames - 1:
                elapsed = time.time() - t_start
                fps_render = (frame_idx + 1) / max(0.01, elapsed)
                pct = ((frame_idx + 1) / total_frames) * 100.0
                print(f"    [{pct:5.1f}%] Frame {frame_idx + 1}/{total_frames} ({fps_render:.1f} fps)", end="\r")

        proc.stdin.close()
        proc.wait()

        total_time = time.time() - t_start
        if proc.returncode != 0:
            print(f"\n[X] Error en FFmpeg (code {proc.returncode})")
            raise RuntimeError(f"FFmpeg render failed with code {proc.returncode}")

        print(f"\n[OK] Video completado en {total_time:.1f}s ({total_frames / total_time:.1f} FPS): {output_mp4}")


if __name__ == "__main__":
    renderer = MasterTaylorCouetteRenderer(lang="ES")
    hero = renderer.render_frame(t=4.0)
    cv2.imwrite("taylor_hero_test.png", hero)
    print("Test frame exported.")
