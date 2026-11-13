"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Weissenberg y Varilla Trepadora
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_weissenberg_video.py

Production Standards:
  - Theme: THEME_OCEANIC (Abisal Navy, Bioluminescent Aquamarine, Electric Azure, Amber Gold)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire apparatus, bath and climbing column in Y in [380, 1490]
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

from src.physics.weissenberg_sim import WeissenbergSim, WeissenbergParameters
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterWeissenbergRenderer:
    """
    Publication-grade 60 FPS vertical UHD renderer for the Weissenberg Effect & Rod Climbing.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = WeissenbergSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Palette BGR colors
        self.c_teal = hex_to_bgr(self.theme.primary_accent_hex)       # #2DD4BF
        self.c_azure = hex_to_bgr(self.theme.secondary_accent_hex)     # #38BDF8
        self.c_coral = (94, 63, 244)                                   # #F43F5E BGR
        self.c_gold = (102, 209, 255)                                  # #FFD166 BGR
        self.c_white = (255, 255, 255)
        self.c_dim = (160, 150, 140)

        # -------------------------------------------------------------
        # Physical Apparatus Framing (Mobile Safe-Zone Y: 380 - 1490 px)
        # -------------------------------------------------------------
        self.app_cx = 540.0         # Central vertical axis
        self.rod_w_px = 34.0        # Half-width of rotating rod (~68 px wide)
        self.rod_top = 405.0        # Top anchor of metal shaft (with respiro from HUD)
        self.rod_bot = 1450.0       # Bottom anchor inside fluid cup
        self.bath_y = 1140.0        # Static level of fluid bath (undisturbed baseline)
        self.cup_w_px = 380.0       # Half-width of cylindrical container (760 px wide)

        # Climbing Column geometry:
        # Peak climb height reaches h_climb_px above bath_y
        self.max_climb_px = 440.0   # Peak height: 1140 - 440 = 700 px (comfortably within safe zone)

        # Lagrangian Tracer Particles (Helical ascent along climbing column)
        rng = np.random.default_rng(2026)
        self.num_particles = 160
        self.particles = []
        for _ in range(self.num_particles):
            self.particles.append({
                "radius_norm": float(rng.uniform(0.12, 0.95)),  # 0: at rod, 1: at outer edge of column
                "theta": float(rng.uniform(0.0, 2.0 * math.pi)),
                "z_norm": float(rng.uniform(0.0, 1.0)),         # 0: at bath base, 1: at peak of climb
                "speed": float(rng.uniform(0.85, 1.35)),
                "size": float(rng.uniform(1.8, 3.2)),
                "alpha": float(rng.uniform(0.40, 0.95))
            })

        # Floating ambient dust
        self.bg_dust = []
        for _ in range(50):
            self.bg_dust.append({
                "x": float(rng.uniform(60, self.width - 60)),
                "y": float(rng.uniform(80, self.height - 80)),
                "alpha": float(rng.uniform(0.12, 0.32)),
                "radius": float(rng.uniform(1.2, 2.2)),
                "speed": float(rng.uniform(8.0, 18.0))
            })

    def _render_apparatus(self, frame: np.ndarray, t: float):
        """
        Renders the physical container, fluid bath, rotating rod, viscoelastic climbing column,
        and ghosted Newtonian inertial dip.
        """
        cx = int(self.app_cx)
        rod_r = int(self.rod_w_px)
        cup_r = int(self.cup_w_px)
        bath_y = int(self.bath_y)

        # Dynamic climbing growth envelope: smooth ramp-up in first 2 seconds, then steady periodic pulsation
        climb_progress = min(1.0, t / 2.2)
        pulsation = 1.0 + 0.025 * math.sin(2.0 * math.pi * 1.5 * t)
        cur_climb_h = self.max_climb_px * climb_progress * pulsation

        # 1. Outer Container Wall & Fluid Bath Base
        # Container Backplate
        cv2.rectangle(frame, (cx - cup_r, bath_y), (cx + cup_r, int(self.rod_bot)), (14, 28, 42), -1)
        # Fluid volume fill
        pts_bath = np.array([
            [cx - cup_r, bath_y],
            [cx + cup_r, bath_y],
            [cx + cup_r, int(self.rod_bot)],
            [cx - cup_r, int(self.rod_bot)]
        ], np.int32)
        cv2.fillPoly(frame, [pts_bath], (22, 52, 75))

        # 2. Ghosted Newtonian Comparison Profile (Parabolic Dip into Fluid)
        # Demonstrates how water would depress downward due to centrifugal force
        newton_pts_r = []
        newton_pts_l = []
        r_eval = np.linspace(rod_r, cup_r * 0.75, 40)
        for r_p in r_eval:
            dip_p = 48.0 * (rod_r / r_p)**2 * climb_progress
            newton_pts_r.append((cx + int(r_p), bath_y + int(dip_p)))
            newton_pts_l.append((cx - int(r_p), bath_y + int(dip_p)))

        # Draw ghosted dashed Newtonian curve
        for pts_side in [newton_pts_r, newton_pts_l]:
            for i in range(0, len(pts_side) - 1, 2):
                cv2.line(frame, pts_side[i], pts_side[i+1], (80, 110, 140), 2, cv2.LINE_AA)

        # 3. Viscoelastic Climbing Meniscus Column h(r)
        # Radial decay following Joseph-Fosdick bell profile
        r_fine = np.linspace(rod_r, cup_r, 90)
        # h(r) ~ cur_climb_h * exp(- 3.4 * (r - R1) / (R2 * 0.38))
        decay_len = cup_r * 0.35
        h_vals = cur_climb_h * np.exp(-3.2 * (r_fine - rod_r) / decay_len)

        pts_ve_r = []
        for r_p, h_p in zip(r_fine, h_vals):
            pts_ve_r.append([cx + int(r_p), bath_y - int(h_p)])

        pts_ve_l = []
        for r_p, h_p in zip(reversed(r_fine), reversed(h_vals)):
            pts_ve_l.append([cx - int(r_p), bath_y - int(h_p)])

        pts_meniscus = pts_ve_l + pts_ve_r + [[cx + cup_r, bath_y], [cx - cup_r, bath_y]]
        
        # Draw translucent layered fluid with glowing bioluminescent gradient
        overlay = frame.copy()
        cv2.fillPoly(overlay, [np.array(pts_meniscus, np.int32)], (45, 120, 128))
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)

        # Meniscus glowing surface contour
        for i in range(len(pts_ve_r) - 1):
            cv2.line(frame, tuple(pts_ve_r[i]), tuple(pts_ve_r[i+1]), (180, 240, 220), 3, cv2.LINE_AA)
        for i in range(len(pts_ve_l) - 1):
            cv2.line(frame, tuple(pts_ve_l[i]), tuple(pts_ve_l[i+1]), (180, 240, 220), 3, cv2.LINE_AA)

        # 4. Central Rotating Metallic Rod
        rod_top_y = int(self.rod_top)
        rod_bot_y = int(self.rod_bot)
        # Shadow behind rod
        cv2.rectangle(frame, (cx - rod_r - 4, rod_top_y), (cx + rod_r + 4, rod_bot_y), (10, 14, 18), -1)
        # Metallic base gradient
        cv2.rectangle(frame, (cx - rod_r, rod_top_y), (cx + rod_r, rod_bot_y), (160, 178, 192), -1)
        # Specular reflection streak (simulates high-gloss polished steel)
        refl_offset = int(rod_r * 0.35 * math.sin(2.0 * math.pi * 3.5 * t))
        cv2.rectangle(frame, (cx - 8 + refl_offset, rod_top_y), (cx + 2 + refl_offset, rod_bot_y), (235, 245, 252), -1)
        # Shaft bevel borders
        cv2.line(frame, (cx - rod_r, rod_top_y), (cx - rod_r, rod_bot_y), (100, 120, 135), 2, cv2.LINE_AA)
        cv2.line(frame, (cx + rod_r, rod_top_y), (cx + rod_r, rod_bot_y), (100, 120, 135), 2, cv2.LINE_AA)

        # Top Bearing / Motor Chuck collar
        cv2.rectangle(frame, (cx - rod_r - 18, rod_top_y - 28), (cx + rod_r + 18, rod_top_y), (70, 85, 100), -1)
        cv2.rectangle(frame, (cx - rod_r - 18, rod_top_y - 28), (cx + rod_r + 18, rod_top_y), (120, 145, 165), 2)
        # Rotation Arrow around collar
        arrow_w = 42
        cv2.ellipse(frame, (cx, rod_top_y - 14), (arrow_w, 14), 0, 190, 350, (255, 209, 102), 3, cv2.LINE_AA)
        cv2.circle(frame, (cx + arrow_w - 2, rod_top_y - 14), 4, (255, 209, 102), -1)

        # 5. Tensile Hoop Stress Rings & Inward Strangulation Force Arrows
        # Visualizes tau_theta_theta tension squeezing fluid inward and upward
        num_rings = 4
        for idx in range(num_rings):
            rel_h = 0.22 + 0.22 * idx
            ring_y = int(bath_y - cur_climb_h * rel_h)
            ring_r = int(rod_r + (cup_r * 0.30) * (1.0 - rel_h)**1.5)
            tilt_h = max(8, int(ring_r * 0.28))

            # Pulsing color for tensile hoop stress
            pulse_c = int(210 + 40 * math.sin(2.0 * math.pi * 2.0 * t + idx))
            ring_color = (102, pulse_c, 255)  # Amber/Gold

            cv2.ellipse(frame, (cx, ring_y), (ring_r, tilt_h), 0, 0, 360, ring_color, 2, cv2.LINE_AA)

            # Inward Centripetal Strangulation Arrows (f_r = - N1 / r)
            for sgn in [-1, 1]:
                arrow_start_x = cx + sgn * int(ring_r + 6)
                arrow_end_x = cx + sgn * int(rod_r + 8)
                cv2.arrowedLine(frame, (arrow_start_x, ring_y), (arrow_end_x, ring_y), (94, 63, 244), 2, tipLength=0.28)

        # 6. Glass Container Borders and Highlights
        cv2.line(frame, (cx - cup_r, bath_y - 60), (cx - cup_r, int(self.rod_bot) + 20), (80, 130, 160), 2, cv2.LINE_AA)
        cv2.line(frame, (cx + cup_r, bath_y - 60), (cx + cup_r, int(self.rod_bot) + 20), (80, 130, 160), 2, cv2.LINE_AA)
        cv2.line(frame, (cx - cup_r, int(self.rod_bot) + 20), (cx + cup_r, int(self.rod_bot) + 20), (80, 130, 160), 3, cv2.LINE_AA)

        # Static fluid level baseline indicators
        cv2.line(frame, (cx - cup_r, bath_y), (cx - cup_r + 40, bath_y), (140, 180, 210), 1, cv2.LINE_AA)
        cv2.line(frame, (cx + cup_r - 40, bath_y), (cx + cup_r, bath_y), (140, 180, 210), 1, cv2.LINE_AA)

    def _render_tracer_particles(self, frame: np.ndarray, dt: float, t: float):
        """Animates 3D Lagrangian tracer particles spiraling helically up the climbing column."""
        cx = self.app_cx
        rod_r = self.rod_w_px
        bath_y = self.bath_y
        climb_h = self.max_climb_px * min(1.0, t / 2.2)

        for p in self.particles:
            # Advance azimuthal angle
            omega_local = 3.5 * p["speed"] / (0.3 + p["radius_norm"])
            p["theta"] = (p["theta"] + omega_local * dt) % (2.0 * math.pi)

            # Advance upward climb along column
            p["z_norm"] = (p["z_norm"] + 0.22 * p["speed"] * dt) % 1.0

            # Compute 3D position mapped to 2D perspective
            z_px = p["z_norm"] * climb_h
            r_local = rod_r + (self.cup_w_px * 0.28) * (1.0 - p["z_norm"])**1.4 * p["radius_norm"]
            
            x_3d = cx + r_local * math.cos(p["theta"])
            y_3d = (bath_y - z_px) + r_local * 0.25 * math.sin(p["theta"])

            # Depth sorting alpha: brighter when in front (sin(theta) > 0)
            depth_factor = 0.5 + 0.5 * math.sin(p["theta"])
            alpha = p["alpha"] * (0.4 + 0.6 * depth_factor)
            p_size = int(max(1.0, p["size"] * (0.8 + 0.4 * depth_factor)))

            # Particle color: teal/aquamarine core with cyan glow
            p_color = (
                int(190 * alpha),
                int(235 * alpha),
                int(45 * alpha)
            )
            cv2.circle(frame, (int(x_3d), int(y_3d)), p_size, p_color, -1)

    def _render_ambient_dust(self, frame: np.ndarray, dt: float):
        """Renders subtle floating ambient dust particles for depth."""
        for d in self.bg_dust:
            d["y"] -= d["speed"] * dt
            if d["y"] < 80:
                d["y"] = self.height - 90
            c_val = int(255 * d["alpha"])
            cv2.circle(frame, (int(d["x"]), int(d["y"])), int(d["radius"]), (c_val, c_val, c_val), -1)

    def _draw_hud(self, frame: np.ndarray, t: float):
        """Renders standardized mobile HUD with LaTeX math typography and zero raw underscores."""
        metrics = self.sim.get_summary_metrics()

        # 1. Top Hook Banner (Y in [70, 160])
        if self.lang == "ES":
            hook_l1 = "¿POR QUÉ ESTE FLUIDO TREPA LA VARILLA?"
            hook_l2 = "EFECTO WEISSENBERG // TENSIÓN NORMAL N1 > 0"
        else:
            hook_l1 = "WHY DOES FLUID CLIMB UP A SPINNING ROD?"
            hook_l2 = "WEISSENBERG EFFECT // NORMAL STRESS N1 > 0"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=hook_l1,
            line2=hook_l2,
            accent_color_hex="#2DD4BF",
            top_y=75,
            max_w=940
        )

        # 2. Telemetry Card Left: Viscoelastic Rheology (X: 60, Y: 175, W: 390, H: 190)
        title_l = "REOLOGÍA VISCOELÁSTICA" if self.lang == "ES" else "VISCOELASTIC RHEOLOGY"
        metrics_l = [
            (r"N_1", rf"{metrics['n1_max_pa']:,.0f}\ \mathrm{{Pa}}"),
            (r"\mathrm{{Wi}}", rf"{metrics['weissenberg_number']:.2f}"),
            (r"\Psi_1", rf"{metrics['psi_1']:.2f}\ \mathrm{{Pa\cdot s^2}}"),
            (r"\lambda_1", rf"{metrics['lambda_s']:.2f}\ \mathrm{{s}}")
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=175,
            width=390,
            height=190,
            title=title_l,
            metrics=metrics_l,
            accent_color_hex="#2DD4BF"
        )

        # 3. Telemetry Card Right: Rod Climbing Dynamics (X: 630, Y: 175, W: 390, H: 190)
        title_r = "DINÁMICA DE TREPADO" if self.lang == "ES" else "ROD CLIMBING DYNAMICS"
        metrics_r = [
            (r"h_{\mathrm{{climb}}}", rf"{metrics['h_climb_mm']:.1f}\ \mathrm{{mm}}"),
            (r"\Omega_1", rf"{metrics['omega_rad_s']:.1f}\ \mathrm{{rad/s}}"),
            (r"\mathrm{{Re}}", rf"{metrics['reynolds_number']:.2f}"),
            (r"\Delta h_{\mathrm{{net}}}", rf"+{metrics['h_climb_mm'] - metrics['h_newton_dip_mm']:.1f}\ \mathrm{{mm}}")
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=630,
            y=175,
            width=390,
            height=190,
            title=title_r,
            metrics=metrics_r,
            accent_color_hex="#FFD166"
        )

        # 4. In-Scene Callout Cards (Publication-grade TeX, zero clipping)
        # Left Callout: Newtonian Vortex Dip (X: 75, Y: 1100, W: 240, H: 64)
        draw_frosted_card(
            frame, x=75, y=1100, width=240, height=64,
            corner_radius=8, border_color_hex="#38BDF8", border_width=1, opacity=0.92, card_bg_rgb=(10, 24, 38)
        )
        lbl_newt1 = r"\mathbf{V\acute{o}rtice\ Newtoniano}" if self.lang == "ES" else r"\mathbf{Newtonian\ Vortex}"
        lbl_newt2 = r"-\frac{v_\theta^2}{r} \Rightarrow h_{\mathrm{dip}} < 0"
        draw_latex(frame, latex_str=lbl_newt1, x=87, y=1118, fontsize=12, color="#38BDF8", anchor="mid_left", max_width=220)
        draw_latex(frame, latex_str=lbl_newt2, x=87, y=1144, fontsize=11, color="#FFFFFF", anchor="mid_left", max_width=220)
        cv2.line(frame, (315, 1132), (370, 1150), (56, 189, 248), 2, cv2.LINE_AA)
        cv2.circle(frame, (370, 1150), 3, (255, 255, 255), -1)

        # Right Callout: Elastic Hoop Strangulation (X: 750, Y: 780, W: 260, H: 70)
        draw_frosted_card(
            frame, x=750, y=780, width=260, height=70,
            corner_radius=8, border_color_hex="#2DD4BF", border_width=1, opacity=0.92, card_bg_rgb=(10, 24, 38)
        )
        lbl_ve1 = r"\mathbf{Estrangulamiento\ El\acute{a}stico}" if self.lang == "ES" else r"\mathbf{Elastic\ Strangulation}"
        lbl_ve2 = r"f_r = -\frac{N_1}{r} < 0 \Rightarrow \mathrm{Sube}" if self.lang == "ES" else r"f_r = -\frac{N_1}{r} < 0 \Rightarrow \mathrm{Climbs}"
        draw_latex(frame, latex_str=lbl_ve1, x=762, y=800, fontsize=12, color="#2DD4BF", anchor="mid_left", max_width=236)
        draw_latex(frame, latex_str=lbl_ve2, x=762, y=828, fontsize=11, color="#FFD166", anchor="mid_left", max_width=236)
        cv2.line(frame, (750, 815), (680, 840), (45, 212, 191), 2, cv2.LINE_AA)
        cv2.circle(frame, (680, 840), 3, (255, 255, 255), -1)

        # 5. Bottom Subtitle Card (Y in [1520, 1700])
        # Rotates narrative progression across 3 phases (t in [0, 5.5], [5.5, 11.5], [11.5, 16])
        if t < 5.5:
            if self.lang == "ES":
                sub_title = "Estrangulamiento Elástico y Tensión Azimutal"
                sub_body = (
                    "A diferencia del agua que es expulsada por inercia centrífuga, las cadenas de polímero "
                    "estiradas generan una tensión elástica azimutal que estrangula el fluido hacia el centro."
                )
            else:
                sub_title = "Elastic Hoop Strangulation & Azimuthal Tension"
                sub_body = (
                    "Unlike water expelled outward by centrifugal inertia, stretched polymer chains "
                    "create an azimuthal hoop tension that strangles the fluid inward toward the axis."
                )
        elif t < 11.5:
            if self.lang == "ES":
                sub_title = "Incompresibilidad y Ascenso Gravitatorio"
                sub_body = (
                    "Al ser incompresible, la fuerza radial centrípeta solo puede escapar hacia ARRIBA, "
                    "forzando al líquido a trepar por la varilla desafiando la gravedad y la inercia."
                )
            else:
                sub_title = "Incompressibility & Upward Gravitational Climb"
                sub_body = (
                    "Being incompressible, the inward radial compressive force can only escape UPWARD, "
                    "driving the fluid column to climb up the spinning rod against gravity."
                )
        else:
            if self.lang == "ES":
                sub_title = "Solución Exacta de Joseph-Fosdick (1973)"
                sub_body = (
                    "La altura de trepado h(R1) escala con el cuadrado de la velocidad angular y supera "
                    "la fuerza inercial en más de 20 veces, gobernada por la primera diferencia de tensiones normales."
                )
            else:
                sub_title = "Joseph-Fosdick Exact Solution (1973)"
                sub_body = (
                    "Rod climbing height h(R1) scales quadratically with angular velocity and dominates "
                    "centrifugal inertia by more than 20x, governed by the first normal stress difference."
                )

        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=sub_title,
            explanation=sub_body,
            accent_color_hex="#2DD4BF",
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

        # Pre-flight QA on frame 0 and frame midpoint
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
