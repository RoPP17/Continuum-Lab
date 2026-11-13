"""
Continuum Lab // 01 Mecánica de Fluidos: Gotas Caminantes y Ondas Piloto de Couder
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_couder_video.py

Enforces Continuum Lab Master Production Standards:
  - Theme: THEME_OCEANIC (Deep Abyssal Navy, Bioluminescent Aquamarine, Electric Azure, Golden Spark)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire vibrating bath and pilot wave field contained within Y in [375, 1490]
  - Ultra-fast FFmpeg Piped Rawvideo Rendering (<60s)
  - Automated Visual Layout Inspection (assert_frame_layout)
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
from scipy.special import j0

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

from src.physics.couder_sim import CouderWalkerSim
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterCouderRenderer:
    """
    Publication-grade 60 FPS renderer for Couder Walking Droplets & Hydrodynamic Quantum Analogs.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = CouderWalkerSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Geometric Centers & Physical Projection
        self.cx = self.width / 2.0
        self.cy = 935.0          # Centered cleanly in active zone Y in [370, 1500]
        self.bath_radius = 420.0  # Pixel radius of circular bath container

        # Scale factor: physical bath radius 42 mm mapped to 420 px -> 10.0 px/mm
        self.scale_px_mm = self.bath_radius / (self.sim.r_bath * 1e3)

        # Precompute wavefield calculation grid (downsampled for ultra-fast vectorised Bessel rendering)
        self.grid_res = 140
        gx = np.linspace(-self.sim.r_bath, self.sim.r_bath, self.grid_res, dtype=np.float32)
        gy = np.linspace(-self.sim.r_bath, self.sim.r_bath, self.grid_res, dtype=np.float32)
        self.mesh_x, self.mesh_y = np.meshgrid(gx, gy)
        self.mesh_dist = np.sqrt(self.mesh_x ** 2 + self.mesh_y ** 2)
        self.mesh_mask = (self.mesh_dist <= self.sim.r_bath).astype(np.float32)

        # Background ambient floating particles
        rng = np.random.default_rng(2026)
        self.bg_particles = []
        for _ in range(75):
            px = float(rng.uniform(50, self.width - 50))
            py = float(rng.uniform(70, self.height - 70))
            self.bg_particles.append({
                "x": px,
                "y": py,
                "alpha": float(rng.uniform(0.12, 0.40)),
                "radius": float(rng.uniform(1.2, 2.4)),
                "speed": float(rng.uniform(10.0, 26.0))
            })

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renders a single 1080x1920 video frame at time t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Atmospheric Cinematic Studio Background with Radial Vignette
        draw_cinematic_background(frame, self.theme, center_y_ratio=0.48)

        # 2. Ambient Floating Fluid Particles
        c_dust = hex_to_bgr(self.theme.primary_accent_hex)
        for p in self.bg_particles:
            cur_y = int((p["y"] - t * p["speed"]) % (self.height - 160)) + 80
            cur_x = int(p["x"] + 10.0 * math.sin(t * 1.2 + p["y"]))
            cv2.circle(frame, (cur_x, cur_y), int(p["radius"]), c_dust, -1, lineType=cv2.LINE_AA)

        # 3. Physics State at Time t
        state = self.sim.get_droplet_trajectory(t, period=16.0)
        gamma_ratio = state["gamma_ratio"]
        memory_val = state["memory"]
        speed_mm = state["speed"] * 1e3
        quantum_n = state["quantum_n"]

        # 4. Draw Shaker Table & Circular Bath Base
        self._draw_shaker_bath_base(frame, t)

        # 5. Draw 2D Pilot-Wave Elevation Field with Bessel Superposition
        self._draw_pilot_wavefield(frame, t)

        # 6. Draw Quantized Bohr-Sommerfeld Orbital Guides
        self._draw_quantized_orbital_shells(frame, t, state)

        # 7. Draw Droplet Particle Trail & Walking Droplet
        self._draw_droplet_and_trail(frame, t, state)

        # 8. Cinematic HUD: Hero Hook (Top Safe Zone: Y in [70, 160])
        acc_primary = self.theme.primary_accent_hex
        if self.lang == "ES":
            h1 = "¿PUEDE UNA GOTA DE ACEITE SER CUÁNTICA?"
            h2 = "ANÁLOGO CUÁNTICO HIDRODINÁMICO DE COUDER"
        else:
            h1 = "CAN AN OIL DROPLET BEHAVE QUANTUM?"
            h2 = "COUDER PILOT WAVES & HYDRODYNAMIC QUANTUM ANALOGS"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=h1,
            line2=h2,
            accent_color_hex=acc_primary,
            top_y=82,
            max_w=940
        )

        # 9. Frosted Glass Telemetry Cards (Y in [185, 350])
        # Left Card: Shaker Vibration & Path Memory
        if self.lang == "ES":
            card_l_title = "Excitación y Memoria"
            mem_label = r"$\mathrm{Memoria}\ M$"
            state_label = r"$\mathrm{Régimen}$"
            state_txt = r"\text{Alta Memoria}" if gamma_ratio > 0.90 else r"\text{Caminante}"
        else:
            card_l_title = "Vibration & Path Memory"
            mem_label = r"$\mathrm{Memory}\ M$"
            state_label = r"$\mathrm{Regime}$"
            state_txt = r"\text{High Memory}" if gamma_ratio > 0.90 else r"\text{Walker}"

        left_metrics = [
            (r"$\gamma / \gamma_F$", f"{gamma_ratio:.3f}"),
            (r"$f_0$", f"{self.sim.f_0:.1f}\\ \\mathrm{{Hz}}"),
            (mem_label, f"{memory_val:.1f}"),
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

        # Right Card: Pilot Wavelength & Quantized Action
        lambda_f_mm = self.sim.lambda_F * 1e3
        if self.lang == "ES":
            card_r_title = "Longitud de Onda y Órbita"
            speed_label = r"$v_{\mathrm{walker}}$"
            quantum_label = r"$n$"
            quantum_txt = r"1\ \text{(Cuantizado)}" if state["orbit_r"] < 0.0042 else r"2\ \text{(Excitado)}"
        else:
            card_r_title = "Wavelength & Quantized State"
            speed_label = r"$v_{\mathrm{walker}}$"
            quantum_label = r"$n$"
            quantum_txt = r"1\ \text{(Quantized)}" if state["orbit_r"] < 0.0042 else r"2\ \text{(Excited)}"

        right_metrics = [
            (r"$\lambda_F$", f"{lambda_f_mm:.2f}\\ \\mathrm{{mm}}"),
            (speed_label, f"{speed_mm:.1f}\\ \\mathrm{{mm/s}}"),
            (quantum_label, quantum_txt),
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

        # 10. Subtitle Card (Bottom Safe Zone: Y in [1520, 1700])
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

    def _draw_shaker_bath_base(self, frame: np.ndarray, t: float):
        """Draws the vibrating circular petri dish and shaker electromagnetic rim."""
        icx = int(self.cx)
        icy = int(self.cy)
        irad = int(self.bath_radius)

        # Vibration vertical offset for visual shaker realism (tiny 1.5 px oscillation)
        shaker_disp = int(1.5 * math.sin(2.0 * math.pi * 12.0 * t))
        icy_vib = icy + shaker_disp

        # Outer metallic electromagnetic shaker ring
        cv2.circle(frame, (icx, icy_vib), irad + 26, (24, 30, 42), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy_vib), irad + 26, (60, 75, 95), 2, lineType=cv2.LINE_AA)

        # Inner glowing acoustic isolation boundary
        cv2.circle(frame, (icx, icy_vib), irad + 8, (16, 22, 34), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (icx, icy_vib), irad + 8, (45, 212, 191), 1, lineType=cv2.LINE_AA)

        # Fluid bath base background
        cv2.circle(frame, (icx, icy_vib), irad, (8, 16, 28), -1, lineType=cv2.LINE_AA)

    def _draw_pilot_wavefield(self, frame: np.ndarray, t: float):
        """
        Computes and renders the 2D surface wavefield elevation with bioluminescent gradient shading.
        """
        # Vectorised calculation on precomputed mesh
        wave_raw = self.sim.compute_wavefield_grid(
            self.mesh_x, self.mesh_y, t, num_past_bounces=25, period=16.0
        )
        # Apply circular container mask
        wave_masked = wave_raw * self.mesh_mask

        # Normalize elevation to [0, 255] color map
        # Max wave amplitude ~ 1.5e-5 m
        norm_wave = np.clip(wave_masked / 2.0e-5, -1.0, 1.0)
        
        # Color mapping:
        # Negative elevation (troughs) -> deep abyssal navy (14, 18, 32)
        # Zero elevation -> oceanic medium blue (28, 48, 70)
        # Positive elevation (crests) -> radiant bioluminescent teal (45, 212, 191)
        # High peaks -> electric azure (56, 189, 248)
        c_trough = np.array([32, 18, 14], dtype=np.float32)
        c_mid = np.array([70, 48, 28], dtype=np.float32)
        c_crest = np.array([191, 212, 45], dtype=np.float32)
        c_peak = np.array([248, 189, 56], dtype=np.float32)

        # Bilinear interpolation of color based on norm_wave
        colored_small = np.zeros((self.grid_res, self.grid_res, 3), dtype=np.float32)
        pos_mask = norm_wave > 0.0
        neg_mask = ~pos_mask

        # For negative values [-1, 0]
        w_neg = (norm_wave[neg_mask] + 1.0)[:, None]  # 0 to 1
        colored_small[neg_mask] = c_trough * (1.0 - w_neg) + c_mid * w_neg

        # For positive values [0, 1]
        w_pos = norm_wave[pos_mask][:, None]  # 0 to 1
        colored_small[pos_mask] = c_mid * (1.0 - w_pos) + c_crest * w_pos

        # Upscale wave field smoothly with bicubic filtering
        dish_diameter = int(self.bath_radius * 2)
        upscaled_wave = cv2.resize(
            colored_small.astype(np.uint8),
            (dish_diameter, dish_diameter),
            interpolation=cv2.INTER_CUBIC
        )

        # Circular mask on upscaled image
        mask_circ = np.zeros((dish_diameter, dish_diameter), dtype=np.uint8)
        cv2.circle(mask_circ, (int(self.bath_radius), int(self.bath_radius)), int(self.bath_radius), 255, -1)

        # Paste onto frame
        x0 = int(self.cx - self.bath_radius)
        y0 = int(self.cy - self.bath_radius)
        sub_roi = frame[y0 : y0 + dish_diameter, x0 : x0 + dish_diameter]

        alpha_mask = (mask_circ > 0)[:, :, None]
        # Blend wave field with 85% opacity
        sub_roi[:] = np.where(alpha_mask, (0.85 * upscaled_wave + 0.15 * sub_roi).astype(np.uint8), sub_roi)

    def _draw_quantized_orbital_shells(self, frame: np.ndarray, t: float, state: Dict[str, Any]):
        """Draws the discrete Bohr-Sommerfeld quantized orbital radii as celestial guide rings."""
        icx = int(self.cx)
        icy = int(self.cy)

        # Lavender accent for quantum shells
        c_shell = (250, 139, 167)  # Celestial lavender in BGR

        # Draw R_1 and R_2 quantized orbits
        r1_px = int(self.sim.quantized_radii[0] * 1e3 * self.scale_px_mm)
        r2_px = int(self.sim.quantized_radii[1] * 1e3 * self.scale_px_mm)

        # Guide rings for n=1 and n=2
        for r_px in [r1_px, r2_px]:
            cv2.circle(frame, (icx, icy), r_px, (c_shell[0] // 3, c_shell[1] // 3, c_shell[2] // 3), 2, lineType=cv2.LINE_AA)
            cv2.circle(frame, (icx, icy), r_px, c_shell, 1, lineType=cv2.LINE_AA)

        # Subtle center crosshair
        cv2.drawMarker(frame, (icx, icy), (60, 80, 110), cv2.MARKER_CROSS, 10, 1, cv2.LINE_AA)

    def _draw_droplet_and_trail(self, frame: np.ndarray, t: float, state: Dict[str, Any]):
        """Draws the glowing particle trail and the bouncing oil droplet."""
        icx = self.cx
        icy = self.cy

        # 1. Past trajectory trail (last 1.8 seconds)
        n_trail = 40
        trail_pts = []
        for i in range(n_trail):
            t_hist = t - (i / n_trail) * 1.6
            hist_state = self.sim.get_droplet_trajectory(t_hist, period=16.0)
            hx = int(icx + hist_state["x"] * 1e3 * self.scale_px_mm)
            hy = int(icy + hist_state["y"] * 1e3 * self.scale_px_mm)
            trail_pts.append((hx, hy))

        # Draw smooth glowing segments
        c_trail = (191, 212, 45)  # Bioluminescent teal in BGR
        for i in range(len(trail_pts) - 1):
            alpha = (1.0 - (i / n_trail)) ** 1.5
            thickness = max(1, int(3 * alpha))
            col = (int(c_trail[0] * alpha), int(c_trail[1] * alpha), int(c_trail[2] * alpha))
            cv2.line(frame, trail_pts[i], trail_pts[i + 1], col, thickness, lineType=cv2.LINE_AA)

        # Current droplet pixel position
        px = int(icx + state["x"] * 1e3 * self.scale_px_mm)
        py = int(icy + state["y"] * 1e3 * self.scale_px_mm)

        # Vertical bounce displacement (subharmonic 40 Hz)
        z_offset = int(state["z_bounce"] * 1e3 * self.scale_px_mm * 1.8)
        py_drop = py - z_offset

        # Drop shadow on liquid surface (diffuse dark ellipse)
        shadow_rx = int(14 + z_offset * 0.4)
        shadow_ry = int(8 + z_offset * 0.2)
        cv2.ellipse(frame, (px, py + 2), (shadow_rx, shadow_ry), 0, 0, 360, (6, 12, 20), -1, lineType=cv2.LINE_AA)

        # Droplet outer radiant glow (warm gold / amber)
        cv2.circle(frame, (px, py_drop), 22, (36, 191, 251), -1, lineType=cv2.LINE_AA)  # Subtle golden bloom
        cv2.circle(frame, (px, py_drop), 14, (60, 210, 255), -1, lineType=cv2.LINE_AA)

        # Droplet sphere body with specular highlight
        cv2.circle(frame, (px, py_drop), 9, (255, 235, 170), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (px - 2, py_drop - 2), 3, (255, 255, 255), -1, lineType=cv2.LINE_AA)

        # Velocity vector arrow indicating direction of walking motion
        vx_px = state["vx"] * 1e3 * self.scale_px_mm * 0.18
        vy_px = state["vy"] * 1e3 * self.scale_px_mm * 0.18
        tip_x = int(px + vx_px)
        tip_y = int(py_drop + vy_px)
        cv2.arrowedLine(frame, (px, py_drop), (tip_x, tip_y), (56, 189, 248), 2, tipLength=0.3, line_type=cv2.LINE_AA)

    def _get_subtitle_for_time(self, t: float) -> Tuple[str, str]:
        """Provides pedagogical subtitles matching the 4 narrative phases of the 16.0s video."""
        if self.lang == "ES":
            if t < 4.0:
                headline = "REBOTE Y COJÍN DE AIRE"
                explanation = (
                    "Una gota de aceite rebota sin fusionarse gracias a una delgada película de aire. "
                    "Cada impacto perturba la superficie líquida generando una onda capilar estacionaria."
                )
            elif t < 8.0:
                headline = "PROPULSIÓN POR ONDA PILOTO"
                explanation = (
                    "Cerca del umbral de Faraday, el parámetro de memoria se dispara a M = 67. "
                    "La gota surfea sobre la pendiente inclinada de su propio campo ondulatorio a 11.4 mm/s."
                )
            elif t < 12.0:
                headline = "CUANTIZACIÓN ORBITAL DE BOHR"
                explanation = (
                    "Al confinar la gota, su onda piloto interfiere con sus impactos pasados. "
                    "La partícula queda atrapada exclusivamente en órbitas discretas de radios cuantizados."
                )
            else:
                headline = "DUALIDAD ONDA-PARTÍCULA MACROSCÓPICA"
                explanation = (
                    "Una entidad clásica guiada por una onda colectiva reproduce la mecánica de De Broglie-Bohm: "
                    "difracción, efecto túnel y niveles de energía cuantizados a simple vista."
                )
        else:
            if t < 4.0:
                headline = "BOUNCING & LUBRICATING AIR CUSHION"
                explanation = (
                    "An oil droplet bounces indefinitely on a thin lubricating air cushion without coalescing. "
                    "Each collision perturbs the bath, emitting a standing subharmonic Faraday capillary wave."
                )
            elif t < 8.0:
                headline = "PILOT-WAVE SELF-PROPULSION"
                explanation = (
                    "Near the Faraday threshold, the memory parameter skyrockets to M = 67. "
                    "The droplet surfs spontaneously on the inclined slope of its own pilot wave at 11.4 mm/s."
                )
            elif t < 12.0:
                headline = "BOHR ORBITAL QUANTIZATION"
                explanation = (
                    "Under harmonic confinement, the pilot wave interferes with its past wake. "
                    "The droplet is trapped exclusively in discrete quantized orbits matching Bessel zeros."
                )
            else:
                headline = "MACROSCOPIC WAVE-PARTICLE DUALITY"
                explanation = (
                    "A classical particle guided by a collective pilot wave mimics De Broglie-Bohm mechanics: "
                    "single-particle diffraction, tunneling, and quantized orbits in plain sight."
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
                assert_frame_layout(test_frame, name=f"Couder_{self.lang}_t{test_t:.1f}", cards=cards)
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
