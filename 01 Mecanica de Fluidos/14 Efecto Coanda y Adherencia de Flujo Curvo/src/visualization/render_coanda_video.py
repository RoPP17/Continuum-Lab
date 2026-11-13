"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Coandă y Adherencia de Flujo Curvo
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_coanda_video.py

Enforces Continuum Lab Master Production Standards:
  - Theme: THEME_SOLAR (Warm Obsidian, Radiant Amber, Plasma Pink, Solar Flare)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Cylinder obstacle, nozzle & deflected jet contained within Y in [375, 1490]
  - Visual Layout Inspection via assert_frame_layout
  - High-performance piped FFmpeg rendering (<60s)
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

from src.physics.coanda_sim import CoandaSim, CoandaParameters
from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterCoandaRenderer:
    """
    Publication-grade 60 FPS renderer for the Coandă Effect & Curved Wall Jet Deflection.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = CoandaSim()
        self.theme = THEME_SOLAR
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Geometric Centers & Physical Projection
        self.cx = 530.0          # Pixel center of cylinder
        self.cy = 930.0          # Pixel center of cylinder in active zone Y in [375, 1490]
        self.cyl_radius_px = 175.0  # Cylinder radius in pixels
        # Scale: R = 0.120 m -> 175 px => scale = 175 / 0.120 = 1458.33 px/m
        self.scale_m_to_px = self.cyl_radius_px / self.sim.r
        self.slot_height_px = self.sim.b_0 * self.scale_m_to_px  # ~ 21.8 px

        # Precompute pressure grid for fast vectorised rendering
        self.grid_res = 120
        gx = np.linspace(-0.25, 0.28, self.grid_res, dtype=np.float32)
        gy = np.linspace(-0.15, 0.25, self.grid_res, dtype=np.float32)
        self.mesh_x, self.mesh_y = np.meshgrid(gx, gy)

        # Dynamic Streamline Tracer Particles
        rng = np.random.default_rng(2026)
        self.num_particles = 160
        self.particles = []
        for _ in range(self.num_particles):
            self.particles.append({
                "s_prog": float(rng.uniform(0.0, 1.0)),  # Normalized path progress [0, 1]
                "n_norm": float(rng.uniform(0.08, 0.95)), # Normalized jet thickness offset [0, 1]
                "size": float(rng.uniform(1.6, 2.8)),
                "alpha": float(rng.uniform(0.45, 0.95)),
                "speed_mult": float(rng.uniform(0.85, 1.15))
            })

        # Background ambient floating dust particles
        self.bg_particles = []
        for _ in range(60):
            self.bg_particles.append({
                "x": float(rng.uniform(50, self.width - 50)),
                "y": float(rng.uniform(70, self.height - 70)),
                "alpha": float(rng.uniform(0.12, 0.35)),
                "radius": float(rng.uniform(1.2, 2.2)),
                "speed": float(rng.uniform(12.0, 24.0))
            })

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renders a single 1080x1920 video frame at time t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Atmospheric Cinematic Studio Background with Radial Vignette
        draw_cinematic_background(frame, self.theme, center_y_ratio=0.48)

        # 2. Ambient Floating Dust
        c_dust = hex_to_bgr(self.theme.primary_accent_hex)
        for p in self.bg_particles:
            cur_y = int((p["y"] - t * p["speed"]) % (self.height - 160)) + 80
            cur_x = int(p["x"] + 8.0 * math.sin(t * 1.5 + p["y"]))
            cv2.circle(frame, (cur_x, cur_y), int(p["radius"]), c_dust, -1, lineType=cv2.LINE_AA)

        # 3. Physical State at Time t
        state = self.sim.get_state_at_time(t, period=16.0)
        theta_rad = state["theta_rad"]
        theta_deg = state["theta_deg"]
        f_lift = state["f_lift"]
        f_drag = state["f_drag"]
        dp_peak = state["delta_p_peak"]

        # 4. Draw Subambient Suction Pocket Pressure Heatmap
        self._draw_suction_pressure_pocket(frame, theta_rad, dp_peak)

        # 5. Draw Solid Cylinder Obstacle & Precision Inflow Nozzle
        self._draw_solid_geometry(frame, t)

        # 6. Draw Streamlines & Jet Contour
        self._draw_curved_jet_streamlines(frame, t, theta_rad)

        # 7. Draw Dynamic Flow Tracer Particles
        self._draw_tracer_particles(frame, t, theta_rad)

        # 8. Draw Reaction Aerodynamic Force Vectors (Lift & Suction)
        self._draw_force_vectors(frame, state)

        # 9. Cinematic HUD: Hero Hook (Top Safe Zone: Y in [70, 165])
        acc_primary = self.theme.primary_accent_hex
        if self.lang == "ES":
            h1 = "¿POR QUÉ EL AGUA SE ADHIERE A SUPERFICIES CURVAS?"
            h2 = "EL EFECTO COANDĂ Y LA GENERACIÓN DE SUSTENTACIÓN"
        else:
            h1 = "WHY DOES FLUID CLING TO CURVED SURFACES?"
            h2 = "THE COANDĂ EFFECT & AERODYNAMIC JET DEFLECTION"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=h1,
            line2=h2,
            accent_color_hex=acc_primary,
            top_y=82,
            max_w=940
        )

        # 10. Frosted Glass Telemetry Cards (Y in [185, 350])
        # Left Card: Jet Inflow & Curvature Mechanics
        if self.lang == "ES":
            card_l_title = "Inyección y Curvatura"
            u_label = r"$U_0$"
            r_label = r"$R_{\mathrm{cilindro}}$"
            re_label = r"$\mathrm{Re}_{b0}$"
        else:
            card_l_title = "Inflow & Wall Curvature"
            u_label = r"$U_0$"
            r_label = r"$R_{\mathrm{cylinder}}$"
            re_label = r"$\mathrm{Re}_{b0}$"

        left_metrics = [
            (u_label, f"{state['u_0']:.1f}\\ \\mathrm{{m/s}}"),
            (r_label, f"{self.sim.r * 1e3:.0f}\\ \\mathrm{{mm}}"),
            (re_label, f"{state['re_b0']:.0f}"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=185,
            width=460,
            height=165,
            title=card_l_title,
            metrics=left_metrics,
            accent_color_hex=acc_primary
        )

        # Right Card: Suction Depression & Reaction Lift
        if self.lang == "ES":
            card_r_title = "Succión y Sustentación"
            dp_label = r"$\Delta p_{\mathrm{pared}}$"
            th_label = r"$\theta_{\mathrm{desv}}$"
            fl_label = r"$F_L\ \mathrm{(Reacción)}$"
        else:
            card_r_title = "Suction & Reaction Lift"
            dp_label = r"$\Delta p_{\mathrm{wall}}$"
            th_label = r"$\theta_{\mathrm{def}}$"
            fl_label = r"$F_L\ \mathrm{(Reaction)}$"

        right_metrics = [
            (dp_label, f"{dp_peak:.0f}\\ \\mathrm{{Pa}}"),
            (th_label, f"{theta_deg:.1f}^\\circ"),
            (fl_label, f"{f_lift:.1f}\\ \\mathrm{{N/m}}"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=560,
            y=185,
            width=460,
            height=165,
            title=card_r_title,
            metrics=right_metrics,
            accent_color_hex=self.theme.secondary_accent_hex
        )

        # 11. Subtitle Card (Bottom Safe Zone: Y in [1520, 1700])
        headline, explanation = self._get_subtitle_for_time(t)
        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=headline,
            explanation=explanation,
            accent_color_hex=acc_primary,
            box_y1=1520,
            box_y2=1700
        )

        return frame

    def _draw_suction_pressure_pocket(self, frame: np.ndarray, theta_rad: float, dp_peak: float):
        """
        Renders the glowing crimson-plasma subambient suction depression pocket between cylinder and jet.
        """
        # Vectorised pressure grid computation
        p_grid = self.sim.compute_pressure_field_grid(self.mesh_x, self.mesh_y, theta_rad)
        # Normalize suction depression: [dp_peak, 0] -> [1.0, 0.0]
        norm_p = np.clip(p_grid / min(dp_peak, -1.0), 0.0, 1.0)

        # Color mapping: Subambient suction glow (Plasma Crimson to Warm Violet)
        c_low = np.array([22, 18, 28], dtype=np.float32)      # Obsidian
        c_high = np.array([102, 51, 255], dtype=np.float32)   # Radiant Plasma Pink (BGR: 102, 51, 255)

        h_g, w_g = norm_p.shape
        heat_bgr = np.zeros((h_g, w_g, 3), dtype=np.uint8)
        for ch in range(3):
            heat_bgr[:, :, ch] = (c_low[ch] + (c_high[ch] - c_low[ch]) * (norm_p ** 1.3)).astype(np.uint8)

        # Scale and blend into active physical zone
        phys_x1 = int(self.cx - 0.25 * self.scale_m_to_px)
        phys_x2 = int(self.cx + 0.28 * self.scale_m_to_px)
        phys_y1 = int(self.cy - 0.25 * self.scale_m_to_px)
        phys_y2 = int(self.cy + 0.15 * self.scale_m_to_px)

        box_w = phys_x2 - phys_x1
        box_h = phys_y2 - phys_y1

        heat_resized = cv2.resize(heat_bgr, (box_w, box_h), interpolation=cv2.INTER_LINEAR)
        alpha_mask = cv2.resize(norm_p, (box_w, box_h), interpolation=cv2.INTER_LINEAR) * 0.72

        roi = frame[phys_y1:phys_y2, phys_x1:phys_x2].astype(np.float32)
        for ch in range(3):
            roi[:, :, ch] = roi[:, :, ch] * (1.0 - alpha_mask) + heat_resized[:, :, ch].astype(np.float32) * alpha_mask
        frame[phys_y1:phys_y2, phys_x1:phys_x2] = np.clip(roi, 0, 255).astype(np.uint8)

    def _draw_solid_geometry(self, frame: np.ndarray, t: float):
        """
        Draws the central circular cylinder obstacle and precision injection nozzle slot.
        """
        icx = int(self.cx)
        icy = int(self.cy)
        irad = int(self.cyl_radius_px)

        # 1. Cylinder Outer Shading & Rim Glow
        cv2.circle(frame, (icx, icy), irad + 6, (36, 42, 56), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy), irad + 6, (80, 95, 120), 1, lineType=cv2.LINE_AA)

        # 2. Cylinder Body with High-Contrast Metallic Gradient & Specular Ridge
        cv2.circle(frame, (icx, icy), irad, (20, 24, 32), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy), irad - 14, (28, 34, 46), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy), irad - 40, (38, 46, 62), -1, lineType=cv2.LINE_AA)

        # Cylinder perimeter boundary line
        cv2.circle(frame, (icx, icy), irad, (255, 159, 28), 2, lineType=cv2.LINE_AA)

        # Central mechanical axle hub
        cv2.circle(frame, (icx, icy), 28, (48, 58, 76), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy), 28, (255, 159, 28), 2, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy), 10, (12, 16, 22), -1, lineType=cv2.LINE_AA)

        # 3. Precision Tangential Injection Nozzle (Left side feeding apex)
        # Nozzle slot top: y = cy - irad - slot_height_px
        # Nozzle slot bottom: y = cy - irad
        noz_x_right = int(self.cx - 15)
        noz_x_left = int(self.cx - 260)
        noz_y_bot = int(self.cy - irad)
        noz_y_top = int(noz_y_bot - self.slot_height_px)

        # Nozzle upper block
        noz_pts_top = np.array([
            [noz_x_left, noz_y_top - 45],
            [noz_x_right, noz_y_top - 18],
            [noz_x_right, noz_y_top],
            [noz_x_left, noz_y_top]
        ], dtype=np.int32)
        cv2.fillPoly(frame, [noz_pts_top], (30, 36, 48), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [noz_pts_top], True, (70, 85, 110), 2, lineType=cv2.LINE_AA)

        # Nozzle lower block
        noz_pts_bot = np.array([
            [noz_x_left, noz_y_bot],
            [noz_x_right, noz_y_bot],
            [noz_x_right, noz_y_bot + 45],
            [noz_x_left, noz_y_bot + 45]
        ], dtype=np.int32)
        cv2.fillPoly(frame, [noz_pts_bot], (24, 28, 38), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [noz_pts_bot], True, (60, 75, 95), 2, lineType=cv2.LINE_AA)

        # Glowing nozzle exit rim
        cv2.line(frame, (noz_x_right, noz_y_top), (noz_x_right, noz_y_bot), (28, 159, 255), 3, lineType=cv2.LINE_AA)

    def _draw_curved_jet_streamlines(self, frame: np.ndarray, t: float, theta_rad: float):
        """
        Draws the glowing boundary streamlines enclosing the wall jet as it wraps around the cylinder.
        """
        # Outer streamline (jet upper free boundary)
        pts_outer = self.sim.compute_streamline(self.sim.b_0 * 1.05, theta_rad, num_pts=80)
        # Inner streamline (wall boundary offset slightly)
        pts_inner = self.sim.compute_streamline(self.sim.b_0 * 0.05, theta_rad, num_pts=80)
        # Core center streamline
        pts_core = self.sim.compute_streamline(self.sim.b_0 * 0.45, theta_rad, num_pts=80)

        # Convert to screen pixels
        def to_screen(pt):
            # pt: (x_m, y_m) where (0, 0) is cylinder center
            sx = int(self.cx + pt[0] * self.scale_m_to_px)
            sy = int(self.cy - pt[1] * self.scale_m_to_px)
            return (sx, sy)

        screen_outer = [to_screen(p) for p in pts_outer]
        screen_inner = [to_screen(p) for p in pts_inner]
        screen_core = [to_screen(p) for p in pts_core]

        # Draw semi-transparent fluid jet ribbon
        poly_pts = screen_outer + screen_inner[::-1]
        ribbon_arr = np.array(poly_pts, dtype=np.int32)
        overlay = frame.copy()
        cv2.fillPoly(overlay, [ribbon_arr], (28, 110, 240), lineType=cv2.LINE_AA)  # Warm amber-orange
        cv2.addWeighted(overlay, 0.32, frame, 0.68, 0, frame)

        # Draw bounding streamlines
        for i in range(len(screen_outer) - 1):
            cv2.line(frame, screen_outer[i], screen_outer[i + 1], (36, 175, 255), 2, lineType=cv2.LINE_AA)
            cv2.line(frame, screen_inner[i], screen_inner[i + 1], (255, 120, 36), 2, lineType=cv2.LINE_AA)
            cv2.line(frame, screen_core[i], screen_core[i + 1], (255, 220, 100), 1, lineType=cv2.LINE_AA)

    def _draw_tracer_particles(self, frame: np.ndarray, t: float, theta_rad: float):
        """
        Draws dynamic glowing fluid particles streaming along the curvilinear coordinates.
        """
        for p in self.particles:
            # Advance particle progress along trajectory
            prog = (p["s_prog"] + t * 0.65 * p["speed_mult"]) % 1.0
            n_offset = p["n_norm"] * self.sim.b_0

            # Path sections:
            # s in [0, 0.30]: Inflow straight section
            # s in [0.30, 0.75]: Curved attached section
            # s in [0.75, 1.0]: Exhaust jet
            if prog < 0.30:
                xi = prog / 0.30
                x_m = -0.32 * (1.0 - xi)
                y_m = self.sim.r + n_offset
            elif prog < 0.75:
                xi = (prog - 0.30) / 0.45
                th = xi * theta_rad
                r_curr = self.sim.r + n_offset
                x_m = r_curr * math.sin(th)
                y_m = r_curr * math.cos(th)
            else:
                xi = (prog - 0.75) / 0.25
                r_curr = self.sim.r + n_offset
                detach_x = r_curr * math.sin(theta_rad)
                detach_y = r_curr * math.cos(theta_rad)
                tangent_x = math.cos(theta_rad)
                tangent_y = -math.sin(theta_rad)
                dist = xi * 0.26
                x_m = detach_x + dist * tangent_x
                y_m = detach_y + dist * tangent_y

            px = int(self.cx + x_m * self.scale_m_to_px)
            py = int(self.cy - y_m * self.scale_m_to_px)

            # High-contrast golden/amber spark with radiant bloom
            c_spark = (100, 215, 255) if prog < 0.75 else (50, 160, 255)
            cv2.circle(frame, (px, py), int(p["size"] + 2), (20, 80, 180), -1, lineType=cv2.LINE_AA)
            cv2.circle(frame, (px, py), int(p["size"]), c_spark, -1, lineType=cv2.LINE_AA)

    def _draw_force_vectors(self, frame: np.ndarray, state: Dict[str, Any]):
        """
        Draws dynamic reaction aerodynamic force vectors (Lift FL and Drag FD) acting on the cylinder.
        """
        icx = int(self.cx)
        icy = int(self.cy)

        # Scale force for clear visualization: 1 N/m -> 2.4 px
        f_scale = 2.5
        fl_px = int(state["f_lift"] * f_scale)
        fd_px = int(state["f_drag"] * f_scale)

        # Reaction Lift Vector FL (Points UPWARDS on cylinder center)
        tip_lift_x = icx
        tip_lift_y = icy - fl_px
        cv2.arrowedLine(frame, (icx, icy), (tip_lift_x, tip_lift_y), (45, 212, 191), 3, tipLength=0.25, line_type=cv2.LINE_AA)
        draw_latex(frame, r"\vec{F}_L", tip_lift_x + 14, tip_lift_y + 10, fontsize=20, color="#2DD4BF")

        # Reaction Drag Vector FD (Points RIGHTWARDS on cylinder center)
        tip_drag_x = icx + fd_px
        tip_drag_y = icy
        cv2.arrowedLine(frame, (icx, icy), (tip_drag_x, tip_drag_y), (255, 51, 102), 3, tipLength=0.25, line_type=cv2.LINE_AA)
        draw_latex(frame, r"\vec{F}_D", tip_drag_x + 8, tip_drag_y + 22, fontsize=20, color="#FF3366")

        # Centrifugal Normal Force Callout on Curved Jet: dp/dn = rho*u^2/R
        theta_mid = state["theta_rad"] * 0.50
        call_r = self.sim.r + self.sim.b_0 * 0.5
        cx_mid = int(self.cx + call_r * math.sin(theta_mid) * self.scale_m_to_px)
        cy_mid = int(self.cy - call_r * math.cos(theta_mid) * self.scale_m_to_px)

        # Centrifugal arrow pointing inwards towards cylinder center (suction pull)
        norm_in_x = -math.sin(theta_mid)
        norm_in_y = math.cos(theta_mid)
        arrow_len = 55
        tip_suct_x = int(cx_mid + norm_in_x * arrow_len)
        tip_suct_y = int(cy_mid + norm_in_y * arrow_len)
        cv2.arrowedLine(frame, (cx_mid, cy_mid), (tip_suct_x, tip_suct_y), (255, 220, 40), 2, tipLength=0.3, line_type=cv2.LINE_AA)
        draw_latex(frame, r"\frac{\partial p}{\partial n} = \frac{\rho u^2}{R}", cx_mid + 25, cy_mid - 25, fontsize=18, color="#FDE047")

    def _get_subtitle_for_time(self, t: float) -> Tuple[str, str]:
        """Provides pedagogical subtitles matching the 4 narrative phases of the 16.0s video."""
        if self.lang == "ES":
            if t < 4.0:
                headline = "ENTRENAMIENTO Y NUCLEACIÓN DE SUCCIÓN"
                explanation = (
                    "Un chorro fluido de alta velocidad arrastra aire del entorno por fricción viscosa. "
                    "La pared curva impide la entrada de aire inferior, creando un bolsillo de succión subatmosférico."
                )
            elif t < 8.0:
                headline = "EQUILIBRIO CENTRÍFUGO Y ADHERENCIA"
                explanation = (
                    "El gradiente de presión radial equilibra la aceleración centrífuga de las líneas de corriente. "
                    "Esta depresión absorbe y mantiene pegado el fluido a la superficie curva hasta 85 grados."
                )
            elif t < 12.0:
                headline = "DEFLEXIÓN DE CANTIDAD DE MOVIMIENTO Y SUSTENTACIÓN"
                explanation = (
                    "Al curvar el chorro hacia abajo, la conservación de momento genera una fuerza de reacción ascendente. "
                    "El cilindro experimenta una sustentación neta sin necesidad de ángulo de ataque."
                )
            else:
                headline = "APLICACIONES: ALAS SOPLADAS Y CIRCULACIÓN"
                explanation = (
                    "El Efecto Coandă permite el control de circulación en aviones de despegue ultracorto (C-17, YC-14), "
                    "colas de helicóptero NOTAR sin rotor antipar y ventiladores sin aspas."
                )
        else:
            if t < 4.0:
                headline = "ENTRAINMENT & SUCTION POCKET NUCLEATION"
                explanation = (
                    "A high-speed fluid jet entrains ambient fluid through viscous shear stresses. "
                    "The curved wall blocks ambient replenishment, creating a localized subambient suction pocket."
                )
            elif t < 8.0:
                headline = "CENTRIFUGAL EQUILIBRIUM & ADHERENCE"
                explanation = (
                    "The radial pressure gradient balances centrifugal acceleration across curved streamlines. "
                    "This intense suction depression pins the high-speed stream to the convex cylinder up to 85 degrees."
                )
            elif t < 12.0:
                headline = "MOMENTUM DEFLECTION & REACTION LIFT"
                explanation = (
                    "Deflecting the jet downward forces a strong upward reaction by momentum conservation. "
                    "The curved obstacle produces substantial aerodynamic lift with zero physical angle of attack."
                )
            else:
                headline = "AEROSPACE APPLICATIONS & CIRCULATION CONTROL"
                explanation = (
                    "The Coandă effect powers Upper Surface Blowing in STOL transports (Boeing YC-14, C-17), "
                    "NOTAR tail booms replacing helicopter tail rotors, and bladeless air multipliers."
                )
        return headline, explanation

    def export_video(
        self,
        output_mp4: str,
        audio_wav: Optional[str] = None,
        duration: float = 16.0,
        verify_layout: bool = True
    ) -> str:
        """
        Renders all 960 frames and pipes them directly to FFmpeg with high efficiency.
        """
        os.makedirs(os.path.dirname(output_mp4), exist_ok=True)
        total_frames = int(self.fps * duration)
        print(f"\n[*] Rendering {total_frames} frames (1080x1920 @ {self.fps} FPS, {duration:.1f}s) for {self.lang}...")

        # Visual layout QA validation on critical frames
        if verify_layout:
            print("[QA] Running automated layout inspection on sample frames...")
            test_times = [2.0, 6.0, 10.0, 14.0]
            cards = [
                (60, 185, 460, 165),
                (560, 185, 460, 165),
                (60, 1520, 960, 180)
            ]
            for test_t in test_times:
                test_frame = self.render_frame(test_t)
                assert_frame_layout(test_frame, name=f"Coanda_{self.lang}_t{test_t:.1f}", cards=cards)
            print("[QA] Layout verification PASSED: Zero safe-zone or card overflows.")

        # FFmpeg piped command
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "bgr24",
            "-r", str(self.fps),
            "-i", "-",
        ]

        if audio_wav and os.path.exists(audio_wav):
            ffmpeg_cmd.extend(["-i", audio_wav, "-c:a", "aac", "-b:a", "256k"])

        ffmpeg_cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            output_mp4
        ])

        start_time = time.time()
        process = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        for frame_idx in range(total_frames):
            t_curr = frame_idx / self.fps
            frame_bgr = self.render_frame(t_curr)
            process.stdin.write(frame_bgr.tobytes())

            if (frame_idx + 1) % 120 == 0 or frame_idx == total_frames - 1:
                elapsed = time.time() - start_time
                fps_render = (frame_idx + 1) / max(elapsed, 1e-4)
                print(f"    Progress: {frame_idx + 1}/{total_frames} frames ({((frame_idx + 1) / total_frames) * 100:.1f}%) | {fps_render:.1f} FPS")

        process.stdin.close()
        process.wait()

        render_elapsed = time.time() - start_time
        print(f"[OK] Video successfully encoded in {render_elapsed:.1f}s ({total_frames / max(render_elapsed, 1e-4):.1f} FPS): {output_mp4}")
        return output_mp4
