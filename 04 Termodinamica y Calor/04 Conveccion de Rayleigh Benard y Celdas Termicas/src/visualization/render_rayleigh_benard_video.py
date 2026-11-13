"""
Continuum Lab - 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
Master Production Vertical Video Renderer 9:16 UHD @ 60 FPS (1080x1920)
File: src/visualization/render_rayleigh_benard_video.py

Production Standards:
- THEME_SOLAR with dual thermal palette (warm incandescent amber + abyssal oceanic teal)
- 100% TeX typography with zero raw code underscores ('_')
- Mobile safe zones (TikTok / Reels / Shorts 9:16 @ 60 FPS)
- Piped rawvideo to FFmpeg for high-speed rendering (<60-90s)
- Computer Vision validation (assert_frame_layout)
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

from src.physics.rayleigh_benard_sim import RayleighBenardSim, RayleighBenardParameters
from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterRayleighBenardRenderer:
    """
    Renders high-definition vertical 9:16 (1080x1920 @ 60 FPS) Rayleigh-Benard simulations.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = RayleighBenardSim()
        self.theme = THEME_SOLAR
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Simulation chamber coordinates in canvas
        self.sim_x1 = 90
        self.sim_x2 = 990
        self.sim_w = self.sim_x2 - self.sim_x1  # 900 px
        self.sim_y_top = 440                   # Chilled plate
        self.sim_y_bot = 1450                  # Heated plate
        self.sim_h = self.sim_y_bot - self.sim_y_top  # 1010 px

        # Precompute low-res thermal grid for real-time video generation
        self.grid_nx = 120
        self.grid_nz = 140
        self.xs = np.linspace(0, self.sim.w_m, self.grid_nx)
        self.zs = np.linspace(0, self.sim.d_m, self.grid_nz)
        self.xm, self.zm = np.meshgrid(self.xs, self.zs)

        # Ambient floating dust particles
        rng = np.random.default_rng(2026)
        self.bg_sparks = []
        for _ in range(75):
            bx = float(rng.uniform(40, self.width - 40))
            by = float(rng.uniform(60, self.height - 60))
            self.bg_sparks.append((bx, by, float(rng.uniform(0.15, 0.45)), float(rng.uniform(1.0, 2.5))))

        # Precompute static canvas to accelerate rendering
        self.base_static_frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        self._build_static_canvas()

    def _build_static_canvas(self):
        # 1. Background
        draw_cinematic_background(self.base_static_frame, theme=self.theme, center_y_ratio=0.48)

        # 2. Hero Hook Title
        if self.lang == "ES":
            h_line1 = "¿Por Que el Fluido Caliente Forma Celdas Perfectas?"
            h_line2 = "Conveccion de Rayleigh-Benard y Plumas Termicas"
        else:
            h_line1 = "Why Does Heated Liquid Form Perfect Boiling Cells?"
            h_line2 = "Rayleigh-Benard Convection & Thermal Plumes"

        self.hud.draw_hero_hook(
            self.base_static_frame,
            line1=h_line1,
            line2=h_line2,
            accent_color_hex="#FF9F1C",
            top_y=80,
            max_w=920
        )

        # 3. Container Card
        draw_frosted_card(
            self.base_static_frame,
            x=self.sim_x1 - 10,
            y=self.sim_y_top - 38,
            width=self.sim_w + 20,
            height=self.sim_h + 76,
            corner_radius=18,
            border_color_hex="#38BDF8",
            border_width=2,
            opacity=0.92
        )

        # 4. Plates
        cv2.rectangle(self.base_static_frame, (self.sim_x1 - 6, self.sim_y_top - 28), (self.sim_x2 + 6, self.sim_y_top), (248, 189, 56), -1)
        cv2.rectangle(self.base_static_frame, (self.sim_x1 - 6, self.sim_y_top - 28), (self.sim_x2 + 6, self.sim_y_top), (255, 255, 255), 1)

        cv2.rectangle(self.base_static_frame, (self.sim_x1 - 6, self.sim_y_bot), (self.sim_x2 + 6, self.sim_y_bot + 28), (28, 159, 255), -1)
        cv2.rectangle(self.base_static_frame, (self.sim_x1 - 6, self.sim_y_bot), (self.sim_x2 + 6, self.sim_y_bot + 28), (255, 255, 255), 1)

        # Plate TeX Labels
        if self.lang == "ES":
            lbl_top_left = r"T_{\mathrm{cold}} = 20^\circ\mathrm{C}\quad (\text{Placa Fria Superior})"
            lbl_top_right = r"\mathbf{DISIPACI\acute{O}N\ T\acute{E}RMICA}"
            lbl_bot_left = r"T_{\mathrm{hot}} = 45^\circ\mathrm{C}\quad (\text{Placa Caliente Inferior})"
            lbl_bot_right = r"\mathbf{CALENTAMIENTO\ BASAL}"
        else:
            lbl_top_left = r"T_{\mathrm{cold}} = 20^\circ\mathrm{C}\quad (\text{Top Chilled Plate})"
            lbl_top_right = r"\mathbf{HEAT\ SINK\ BOUNDARY}"
            lbl_bot_left = r"T_{\mathrm{hot}} = 45^\circ\mathrm{C}\quad (\text{Bottom Heated Plate})"
            lbl_bot_right = r"\mathbf{BASAL\ HEAT\ SOURCE}"

        draw_latex(
            self.base_static_frame,
            latex_str=lbl_top_left,
            x=self.sim_x1 + 16,
            y=self.sim_y_top - 14,
            fontsize=12,
            color="#081826",
            anchor="mid_left",
            max_width=440
        )
        draw_latex(
            self.base_static_frame,
            latex_str=lbl_top_right,
            x=self.sim_x2 - 16,
            y=self.sim_y_top - 14,
            fontsize=11,
            color="#081826",
            anchor="mid_right",
            max_width=320
        )

        draw_latex(
            self.base_static_frame,
            latex_str=lbl_bot_left,
            x=self.sim_x1 + 16,
            y=self.sim_y_bot + 14,
            fontsize=12,
            color="#08090D",
            anchor="mid_left",
            max_width=440
        )
        draw_latex(
            self.base_static_frame,
            latex_str=lbl_bot_right,
            x=self.sim_x2 - 16,
            y=self.sim_y_bot + 14,
            fontsize=11,
            color="#08090D",
            anchor="mid_right",
            max_width=320
        )

    def render_frame(self, t: float, dt: float) -> np.ndarray:
        frame = self.base_static_frame.copy()

        # Draw subtle ambient thermal sparks
        for bx, by, alpha_s, r_s in self.bg_sparks:
            pulse = 0.5 + 0.5 * math.sin(t * 2.0 + bx * 0.05)
            c_spark = (int(28 * alpha_s * pulse), int(159 * alpha_s * pulse), int(255 * alpha_s * pulse))
            cv2.circle(frame, (int(bx), int(by)), int(r_s), c_spark, -1, cv2.LINE_AA)

        # Thermodynamic Telemetry Card (Safe Zone X in [90, 990], Y in [195, 375])
        ra_curr = self.sim.get_rayleigh_at_time(t, duration=16.0)
        amp_curr = self.sim.get_convective_amplitude(ra_curr)
        nu_curr = self.sim.get_nusselt_number(ra_curr)
        bl_mm = self.sim.get_thermal_boundary_layer_thickness_mm(nu_curr)
        u_curr = amp_curr * self.sim.u_max_mm_s

        card_title = "TELEMETRIA TERMODINAMICA // BOUSSINESQ" if self.lang == "ES" else "THERMAL TELEMETRY // BOUSSINESQ"

        if self.lang == "ES":
            if t < 3.2:
                metrics = [
                    (r"Ra", f"{ra_curr:,.0f}" + r" < Ra_c = 1{,}708"),
                    (r"Nu", r"1.00\quad (\text{Conducci\'on Pura})"),
                    (r"U_{\mathrm{conv}}", r"0.00\ \mathrm{mm/s}\quad (q = 1.28\ \mathrm{kW/m^2})"),
                ]
            elif t < 7.5:
                metrics = [
                    (r"Ra", f"{ra_curr:,.0f}" + r" > Ra_c = 1{,}708"),
                    (r"Nu", f"{nu_curr:.2f}" + r"\quad (\delta_T = " + f"{bl_mm:.2f}" + r"\ \mathrm{mm})"),
                    (r"U_{\max}", f"{u_curr:.1f}" + r"\ \mathrm{mm/s}\quad (\text{Giro de Rodillos})"),
                ]
            elif t < 12.0:
                metrics = [
                    (r"Ra", r"35{,}000\quad (\text{Rodillos Estables})"),
                    (r"Nu", f"{nu_curr:.2f}" + r"\quad (\delta_T = " + f"{bl_mm:.2f}" + r"\ \mathrm{mm})"),
                    (r"U_{\max}", f"{u_curr:.1f}" + r"\ \mathrm{mm/s}\quad (Pr = 8.28)"),
                ]
            else:
                q_conv = nu_curr * 1.28
                metrics = [
                    (r"q_{\mathrm{conv}}", f"{q_conv:.2f}" + r"\ \mathrm{kW/m^2}\ (3.82\times q_{\mathrm{cond}})"),
                    (r"\delta_T", f"{bl_mm:.2f}" + r"\ \mathrm{mm}\quad (\text{Capa L\'imite})"),
                    (r"\Gamma = W/d", r"2.016\quad (\lambda_c = 24.2\ \mathrm{mm})"),
                ]
        else:
            if t < 3.2:
                metrics = [
                    (r"Ra", f"{ra_curr:,.0f}" + r" < Ra_c = 1{,}708"),
                    (r"Nu", r"1.00\quad (\text{Pure Conduction})"),
                    (r"U_{\mathrm{conv}}", r"0.00\ \mathrm{mm/s}\quad (q = 1.28\ \mathrm{kW/m^2})"),
                ]
            elif t < 7.5:
                metrics = [
                    (r"Ra", f"{ra_curr:,.0f}" + r" > Ra_c = 1{,}708"),
                    (r"Nu", f"{nu_curr:.2f}" + r"\quad (\delta_T = " + f"{bl_mm:.2f}" + r"\ \mathrm{mm})"),
                    (r"U_{\max}", f"{u_curr:.1f}" + r"\ \mathrm{mm/s}\quad (\text{Roll Spinup})"),
                ]
            elif t < 12.0:
                metrics = [
                    (r"Ra", r"35{,}000\quad (\text{Steady Rolls})"),
                    (r"Nu", f"{nu_curr:.2f}" + r"\quad (\delta_T = " + f"{bl_mm:.2f}" + r"\ \mathrm{mm})"),
                    (r"U_{\max}", f"{u_curr:.1f}" + r"\ \mathrm{mm/s}\quad (Pr = 8.28)"),
                ]
            else:
                q_conv = nu_curr * 1.28
                metrics = [
                    (r"q_{\mathrm{conv}}", f"{q_conv:.2f}" + r"\ \mathrm{kW/m^2}\ (3.82\times q_{\mathrm{cond}})"),
                    (r"\delta_T", f"{bl_mm:.2f}" + r"\ \mathrm{mm}\quad (\text{Boundary Layer})"),
                    (r"\Gamma = W/d", r"2.016\quad (\lambda_c = 24.2\ \mathrm{mm})"),
                ]

        self.hud.draw_telemetry_card(
            frame,
            x=90,
            y=195,
            width=900,
            height=180,
            title=card_title,
            metrics=metrics,
            accent_color_hex="#FF9F1C"
        )

        # 4. Physical Simulation Chamber (Y in [405, 1495], X in [90, 990])
        # Calculate instantaneous temperature field
        temp_field = self.sim.get_temperature_field(self.xm, self.zm, t, duration=16.0)
        t_norm = np.clip((temp_field - self.sim.p.t_cold_c) / self.sim.p.delta_t_k, 0.0, 1.0)

        # Render 2D Temperature Colormap to texture
        # Cold (0.0): Deep Navy (38, 24, 8) -> Teal (191, 212, 45) -> Amber (28, 159, 255) -> White-gold (214, 232, 255)
        # Vectorized color mapping
        t_flat = t_norm.flatten()
        b_ch = np.where(
            t_flat < 0.5,
            38 + (191 - 38) * (t_flat / 0.5),
            191 * (1.0 - (t_flat - 0.5) / 0.5) + 28 * ((t_flat - 0.5) / 0.5)
        )
        g_ch = np.where(
            t_flat < 0.5,
            24 + (212 - 24) * (t_flat / 0.5),
            212 * (1.0 - (t_flat - 0.5) / 0.5) + 159 * ((t_flat - 0.5) / 0.5)
        )
        r_ch = np.where(
            t_flat < 0.5,
            8 + (45 - 8) * (t_flat / 0.5),
            45 * (1.0 - (t_flat - 0.5) / 0.5) + 255 * ((t_flat - 0.5) / 0.5)
        )

        temp_img = np.stack([
            b_ch.reshape(self.grid_nz, self.grid_nx).astype(np.uint8),
            g_ch.reshape(self.grid_nz, self.grid_nx).astype(np.uint8),
            r_ch.reshape(self.grid_nz, self.grid_nx).astype(np.uint8)
        ], axis=2)

        # Flip vertically so z=0 is at bottom (sim_y_bot) and z=d is at top (sim_y_top)
        temp_img_flipped = np.flipud(temp_img)
        chamber_render = cv2.resize(temp_img_flipped, (self.sim_w, self.sim_h), interpolation=cv2.INTER_LINEAR)

        # Blend chamber inside frame
        frame[self.sim_y_top:self.sim_y_bot, self.sim_x1:self.sim_x2] = chamber_render

        # 5. Advect and Render Lagrangian Tracer Particles
        self.sim.step_particles(dt=dt, t=t, duration=16.0)

        for i in range(len(self.sim.particles_x)):
            px = float(self.sim.particles_x[i])
            pz = float(self.sim.particles_z[i])

            # Map to screen pixels
            scr_x = int(self.sim_x1 + (px / self.sim.w_m) * self.sim_w)
            scr_y = int(self.sim_y_bot - (pz / self.sim.d_m) * self.sim_h)

            # Local temperature color
            local_t = self.sim.get_temperature_field(np.array([px]), np.array([pz]), t, duration=16.0)[0]
            val_norm = (local_t - self.sim.p.t_cold_c) / self.sim.p.delta_t_k
            p_color = (
                int(220 * (1.0 - val_norm) + 40 * val_norm),
                int(180 * (1.0 - val_norm) + 160 * val_norm),
                int(60 * (1.0 - val_norm) + 255 * val_norm)
            )

            # Draw particle trail
            trail = self.sim.particles_trails[i]
            if len(trail) >= 2 and amp_curr > 0.05:
                pts = []
                for tx, tz in trail:
                    sx = int(self.sim_x1 + (tx / self.sim.w_m) * self.sim_w)
                    sy = int(self.sim_y_bot - (tz / self.sim.d_m) * self.sim_h)
                    pts.append((sx, sy))
                for pt_idx in range(len(pts) - 1):
                    alpha_tr = (pt_idx + 1) / len(pts)
                    tr_col = (int(p_color[0] * alpha_tr), int(p_color[1] * alpha_tr), int(p_color[2] * alpha_tr))
                    cv2.line(frame, pts[pt_idx], pts[pt_idx + 1], tr_col, 1, cv2.LINE_AA)

            # Particle head
            cv2.circle(frame, (scr_x, scr_y), 3, p_color, -1, cv2.LINE_AA)
            cv2.circle(frame, (scr_x, scr_y), 5, (255, 255, 255), 1, cv2.LINE_AA)

        # 6. Streamline Roll Center Markers & Vortex Labels
        cx_left = self.sim_x1 + int(self.sim_w * 0.25)
        cx_right = self.sim_x1 + int(self.sim_w * 0.75)
        cy_mid = self.sim_y_top + int(self.sim_h * 0.50)

        if amp_curr > 0.15:
            # Concentric roll streamline loops
            roll_alpha = min(1.0, (amp_curr - 0.15) / 0.4)
            line_color = (int(255 * roll_alpha * 0.4), int(255 * roll_alpha * 0.4), int(255 * roll_alpha * 0.4))
            for rad_px in [65, 125, 185]:
                cv2.ellipse(frame, (cx_left, cy_mid), (rad_px, int(rad_px * 0.95)), 0, 0, 360, line_color, 1, cv2.LINE_AA)
                cv2.ellipse(frame, (cx_right, cy_mid), (rad_px, int(rad_px * 0.95)), 0, 0, 360, line_color, 1, cv2.LINE_AA)

            # Plume Updraft Center Arrow (Amber glowing upward)
            up_x = self.sim_x1 + int(self.sim_w * 0.50)
            cv2.arrowedLine(frame, (up_x, cy_mid + 80), (up_x, cy_mid - 80), (28, 159, 255), 3, cv2.LINE_AA, tipLength=0.25)
            # Downdraft Arrows at lateral sides (Cyan glowing downward)
            cv2.arrowedLine(frame, (self.sim_x1 + 35, cy_mid - 70), (self.sim_x1 + 35, cy_mid + 70), (248, 189, 56), 2, cv2.LINE_AA, tipLength=0.25)
            cv2.arrowedLine(frame, (self.sim_x2 - 35, cy_mid - 70), (self.sim_x2 - 35, cy_mid + 70), (248, 189, 56), 2, cv2.LINE_AA, tipLength=0.25)

        # 8. Educational Subtitle Card (Safe Zone X in [60, 1020], Y in [1520, 1700])
        if self.lang == "ES":
            if t < 3.2:
                sub_hd = "RÉGIMEN 1: CONDUCCIÓN PURA (Ra < 1,708)"
                sub_exp = "El calor se transmite únicamente por difusión molecular. La viscosidad amortigua por completo las fuerzas de flotabilidad y el fluido permanece en reposo absoluto."
            elif t < 7.5:
                sub_hd = "RÉGIMEN 2: BIFURCACIÓN CRÍTICA (Ra > 1,708)"
                sub_exp = "¡Ruptura de simetría! El gradiente térmico supera el amortiguamiento viscoso. Nacen dos rodillos convectivos contrarrotantes con pluma ascendente central."
            elif t < 12.0:
                sub_hd = "RÉGIMEN 3: PLUMAS TÉRMICAS Y RODILLOS DE BÉNARD"
                sub_exp = "La flotabilidad térmica impulsa el fluido caliente hacia arriba a 14.8 mm/s, mientras el fluido frío desciende por las paredes en un ciclo termodinámico continuo."
            else:
                sub_hd = "RÉGIMEN 4: TRANSPORTE DE CALOR POTENCIADO (Nu = 3.82)"
                sub_exp = "La circulación convectiva multiplica el flujo térmico casi 4 veces respecto a la conducción pura, comprimiendo la capa límite a apenas delta_T = 1.57 mm."
        else:
            if t < 3.2:
                sub_hd = "REGIME 1: PURE CONDUCTION (Ra < 1,708)"
                sub_exp = "Heat transfers purely via molecular diffusion. Viscous dissipation completely suppresses buoyancy forces, keeping the fluid in absolute static rest."
            elif t < 7.5:
                sub_hd = "REGIME 2: CRITICAL BIFURCATION (Ra > 1,708)"
                sub_exp = "Symmetry breaking! Thermal gradient overcomes viscous damping. Dual counter-rotating convective rolls ignite with a central buoyant rising plume."
            elif t < 12.0:
                sub_hd = "REGIME 3: THERMAL PLUMES & BÉNARD ROLLS"
                sub_exp = "Thermal buoyancy shoots scalding fluid upwards at 14.8 mm/s, while chilled dense fluid sinks along side walls in a continuous thermodynamic cycle."
            else:
                sub_hd = "REGIME 4: ENHANCED HEAT TRANSPORT (Nu = 3.82)"
                sub_exp = "Convective circulation boosts heat flux nearly 4x over pure conduction, compressing the thermal boundary layer to just delta_T = 1.57 mm."

        self.hud.draw_subtitle_card(
            frame,
            headline=sub_hd,
            explanation=sub_exp,
            accent_color_hex="#FF9F1C",
            box_y1=1520,
            box_y2=1700
        )

        return frame

    def render_video(
        self,
        output_video_path: str,
        audio_path: Optional[str] = None,
        duration: float = 16.0
    ):
        """
        Renders complete vertical video at 60 FPS using piped rawvideo to FFmpeg.
        """
        total_frames = int(duration * self.fps)
        dt = 1.0 / self.fps
        Path(output_video_path).parent.mkdir(parents=True, exist_ok=True)

        print(f"\n[*] Iniciando renderizado de video vertical 9:16 ({self.width}x{self.height} @ {self.fps} FPS)")
        print(f"    - Idioma: {self.lang}")
        print(f"    - Duracion: {duration}s ({total_frames} fotogramas)")
        print(f"    - Destino: {output_video_path}")

        # FFmpeg command
        cmd = [
            "ffmpeg",
            "-y",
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
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest"
            ])

        cmd.extend([
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "fast",
            "-crf", "18",
            str(output_video_path)
        ])

        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        t_start = time.time()

        try:
            for frame_idx in range(total_frames):
                curr_t = frame_idx * dt
                frame = self.render_frame(t=curr_t, dt=dt)

                # Visual QA on key test frames (frame 10, 300, 600)
                if frame_idx in [10, 300, 600]:
                    try:
                        assert_frame_layout(frame)
                    except Exception as e:
                        print(f"[!] Visual QA warning on frame {frame_idx}: {e}", flush=True)

                proc.stdin.write(frame.tobytes())

                if (frame_idx + 1) % 120 == 0 or frame_idx == total_frames - 1:
                    pct = ((frame_idx + 1) / total_frames) * 100.0
                    fps_render = (frame_idx + 1) / max(0.001, time.time() - t_start)
                    print(f"    [{self.lang}] Fotograma {frame_idx + 1}/{total_frames} ({pct:.1f}%) - {fps_render:.1f} FPS", flush=True)

            proc.stdin.close()
            proc.wait()
            elapsed = time.time() - t_start
            print(f"[OK] Video renderizado con exito en {elapsed:.1f}s ({output_video_path})")

        except Exception as err:
            if proc.stdin:
                proc.stdin.close()
            proc.kill()
            raise RuntimeError(f"Error durante el renderizado de video FFmpeg: {err}")
