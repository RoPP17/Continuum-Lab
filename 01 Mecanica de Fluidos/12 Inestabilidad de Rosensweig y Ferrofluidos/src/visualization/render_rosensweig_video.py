"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Rosensweig y Ferrofluidos
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_rosensweig_video.py

Enforces Continuum Lab Master Production Standards:
  - Theme: THEME_OCEANIC (Deep Oceanic Abyss, Bioluminescent Aquamarine, Electric Azure)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire ferrofluid pool and magnetic spikes contained within Y in [375, 1490]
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

from src.physics.rosensweig_sim import RosensweigSim
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterRosensweigRenderer:
    """
    Publication-grade 60 FPS renderer for Rosensweig Instability & Ferrohydrodynamics.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = RosensweigSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Geometric Centers & Physical Projection
        self.cx = self.width / 2.0
        self.pool_cy = 940.0
        self.pool_rx = 340.0   # Horizontal ellipse radius for 3D tilt
        self.pool_ry = 175.0   # Vertical ellipse radius (isometric tilt angle ~ 30 deg)

        # Scale factor: pool diameter ~ 76 mm mapped to 680 px -> ~8.95 px/mm
        self.scale_px_mm = self.pool_rx / (self.sim.r_pool * 1e3)

        # Electromagnetic coil geometry
        self.coil_rx = self.pool_rx + 55.0
        self.coil_ry = self.pool_ry + 28.0

        # Background dust / magnetic particles
        rng = np.random.default_rng(2026)
        self.bg_particles = []
        for _ in range(95):
            px = float(rng.uniform(40, self.width - 40))
            py = float(rng.uniform(60, self.height - 60))
            self.bg_particles.append({
                "x": px,
                "y": py,
                "alpha": float(rng.uniform(0.15, 0.45)),
                "radius": float(rng.uniform(1.2, 2.6)),
                "speed": float(rng.uniform(15.0, 35.0))
            })

        # Magnetic field lines (curving upward through dish)
        self.field_streamlines = []
        for i in range(28):
            ang = float(rng.uniform(0, 2.0 * math.pi))
            rad = float(rng.uniform(0.15, 0.95)) * self.pool_rx
            self.field_streamlines.append({
                "ang": ang,
                "rad": rad,
                "speed": float(rng.uniform(90.0, 180.0)),
                "phase": float(rng.uniform(0.0, 1.0))
            })

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renders a single 1080x1920 video frame at time t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Atmospheric Cinematic Studio Background with Vignette
        draw_cinematic_background(frame, self.theme, center_y_ratio=0.48)

        # 2. Ambient Magnetic Dust Floating Upward
        c_dust = hex_to_bgr(self.theme.primary_accent_hex)
        for p in self.bg_particles:
            cur_y = int((p["y"] - t * p["speed"]) % (self.height - 140)) + 70
            cur_x = int(p["x"] + 12.0 * math.sin(t * 1.5 + p["y"]))
            alpha = p["alpha"] * (0.6 + 0.4 * math.sin(t * 2.0 + p["x"]))
            cv2.circle(frame, (cur_x, cur_y), int(p["radius"]), c_dust, -1, lineType=cv2.LINE_AA)

        # Current physics state
        b_now = self.sim.get_magnetic_field_at_time(t, period=16.0)
        b_now_mt = b_now * 1e3
        bc_mt = self.sim.B_c * 1e3
        spike_amp = self.sim.compute_spike_amplitude(b_now)
        h_spike_mm = spike_amp * 1e3
        h_spike_px = h_spike_mm * self.scale_px_mm * 1.85  # Vertical visual exaggeration for 3D depth

        # 3. Draw Solenoid Coil Base & Platform
        self._draw_electromagnetic_coil(frame, t, b_now)

        # 4. Draw Ferrofluid Pool Base Dish
        self._draw_ferrofluid_dish(frame, t)

        # 5. Draw Magnetic Field Lines threading the pool
        self._draw_magnetic_field_lines(frame, t, b_now)

        # 6. Draw Hexagonal Spike Lattice with 3D Shading & Apex Highlights
        self._draw_hexagonal_spikes(frame, t, b_now, h_spike_px)

        # 7. Cinematic HUD: Hero Hook (Top Safe Zone: Y in [70, 160])
        acc_primary = self.theme.primary_accent_hex
        if self.lang == "ES":
            h1 = "¿POR QUÉ ESTE LÍQUIDO CREA PICOS AFILADOS?"
            h2 = "INESTABILIDAD DE ROSENSWEIG Y FERROFLUIDOS"
        else:
            h1 = "WHY DOES THIS LIQUID FORM RAZOR-SHARP SPIKES?"
            h2 = "ROSENSWEIG INSTABILITY & FERROHYDRODYNAMICS"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=h1,
            line2=h2,
            accent_color_hex=acc_primary,
            top_y=82,
            max_w=940
        )

        # 8. Frosted Glass Telemetry Cards (Y in [180, 360])
        # Left Card: Magnetic Field & Threshold
        if self.lang == "ES":
            status_b = r"B > B_c\ \text{(Inestable)}" if b_now > self.sim.B_c else r"B < B_c\ \text{(Estable)}"
            status_label = r"$\mathrm{Estado}$"
            card_l_title = "Campo Magnético y Umbral"
        else:
            status_b = r"B > B_c\ \text{(Unstable)}" if b_now > self.sim.B_c else r"B < B_c\ \text{(Stable)}"
            status_label = r"$\mathrm{Status}$"
            card_l_title = "Magnetic Field & Threshold"

        left_metrics = [
            (r"$B(t)$", f"{b_now_mt:.2f}\\ \\mathrm{{mT}}"),
            (r"$B_c$", f"{bc_mt:.2f}\\ \\mathrm{{mT}}"),
            (status_label, status_b),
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

        # Right Card: Capillary & Lattice Morphology
        lambda_mm = self.sim.lambda_c * 1e3
        if self.lang == "ES":
            n_spikes_txt = r"19\ \text{(Hexagonal)}" if b_now > self.sim.B_c else r"0\ \text{(Plano)}"
            n_label = r"$N_{\mathrm{picos}}$"
            h_label = r"$h_{\mathrm{pico}}$"
            card_r_title = "Morfología de Picos"
        else:
            n_spikes_txt = r"19\ \text{(Hexagonal)}" if b_now > self.sim.B_c else r"0\ \text{(Planar)}"
            n_label = r"$N_{\mathrm{spikes}}$"
            h_label = r"$h_{\mathrm{spike}}$"
            card_r_title = "Spike Morphology & Wavelength"

        right_metrics = [
            (r"$\lambda_c$", f"{lambda_mm:.2f}\\ \\mathrm{{mm}}"),
            (h_label, f"{h_spike_mm:.2f}\\ \\mathrm{{mm}}"),
            (n_label, n_spikes_txt),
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

        # 9. Subtitle Card (Bottom Safe Zone: Y in [1520, 1700])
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

    def _draw_electromagnetic_coil(self, frame: np.ndarray, t: float, b_now: float):
        """Draws the copper solenoid coil base encircling the dish."""
        cx = int(self.cx)
        cy = int(self.pool_cy + 40.0)

        # Dynamic excitation glow
        coil_exc = (b_now / self.sim.B_c)
        glow_val = int(np.clip(coil_exc * 45.0, 10, 85))

        # Coil layers (copper winding stack)
        for i in range(4):
            layer_y = cy + i * 16
            # Base shadow
            cv2.ellipse(frame, (cx, layer_y), (int(self.coil_rx), int(self.coil_ry)), 0, 0, 360, (15, 20, 30), 12, lineType=cv2.LINE_AA)
            # Copper wire sheen
            c_wire = (35 + glow_val // 2, 90 + glow_val, 180 + glow_val)
            cv2.ellipse(frame, (cx, layer_y), (int(self.coil_rx), int(self.coil_ry)), 0, 0, 180, c_wire, 6, lineType=cv2.LINE_AA)

    def _draw_ferrofluid_dish(self, frame: np.ndarray, t: float):
        """Draws the glass/titanium petri dish containing the black ferrofluid pool."""
        cx = int(self.cx)
        cy = int(self.pool_cy)
        rx = int(self.pool_rx)
        ry = int(self.pool_ry)

        # Dish glass bevel & outer rim
        cv2.ellipse(frame, (cx, cy + 18), (rx + 14, ry + 8), 0, 0, 180, (45, 55, 75), 4, lineType=cv2.LINE_AA)
        cv2.ellipse(frame, (cx, cy), (rx + 8, ry + 4), 0, 0, 360, (80, 95, 120), 3, lineType=cv2.LINE_AA)

        # Deep liquid obsidian ferrofluid surface (dark filled ellipse)
        # Gradient shading from deep slate-blue to obsidian black
        cv2.ellipse(frame, (cx, cy), (rx, ry), 0, 0, 360, (14, 18, 28), -1, lineType=cv2.LINE_AA)
        cv2.ellipse(frame, (cx, cy), (int(rx * 0.92), int(ry * 0.92)), 0, 0, 360, (8, 12, 18), -1, lineType=cv2.LINE_AA)

        # Ambient specular reflection curve on the pool surface
        pts_spec = []
        for a in np.linspace(math.pi * 0.95, math.pi * 1.65, 40):
            sx = cx + int(rx * 0.85 * math.cos(a))
            sy = cy + int(ry * 0.85 * math.sin(a))
            pts_spec.append((sx, sy))
        for i in range(len(pts_spec) - 1):
            cv2.line(frame, pts_spec[i], pts_spec[i+1], (40, 65, 85), 2, lineType=cv2.LINE_AA)

    def _draw_magnetic_field_lines(self, frame: np.ndarray, t: float, b_now: float):
        """Renders glowing curved magnetic flux lines threading through the liquid pool."""
        cx = int(self.cx)
        cy = int(self.pool_cy)
        c_teal = hex_to_bgr(self.theme.primary_accent_hex)
        c_blue = hex_to_bgr(self.theme.secondary_accent_hex)

        b_ratio = b_now / self.sim.B_c
        intensity = np.clip((b_ratio - 0.5) / 1.0, 0.15, 1.0)

        for line in self.field_streamlines:
            ang = line["ang"]
            rad = line["rad"]
            x_base = cx + rad * math.cos(ang)
            y_base = cy + (rad * (self.pool_ry / self.pool_rx)) * math.sin(ang)

            # Curved line bending upward into vertical normal field
            pts = []
            h_line = 360.0 * intensity
            for step in range(12):
                frac = step / 11.0
                # Bends inward slightly towards center axis as it ascends
                px = x_base + (cx - x_base) * 0.28 * (frac ** 1.5)
                py = y_base - frac * h_line
                pts.append((int(px), int(py)))

            # Draw smooth curve
            for j in range(len(pts) - 1):
                alpha = (1.0 - (j / 11.0)) * 0.35 * intensity
                bgr = tuple(int(c * alpha) for c in c_teal)
                cv2.line(frame, pts[j], pts[j+1], bgr, 1, lineType=cv2.LINE_AA)

            # Tracer bead moving upward
            prog = (line["phase"] + t * 0.6) % 1.0
            idx_bead = int(prog * 10)
            if idx_bead < len(pts):
                bx, by = pts[idx_bead]
                bead_col = tuple(int(c * intensity) for c in c_blue)
                cv2.circle(frame, (bx, by), 2, bead_col, -1, lineType=cv2.LINE_AA)

    def _draw_hexagonal_spikes(self, frame: np.ndarray, t: float, b_now: float, h_spike_px: float):
        """
        Draws the 3D hexagonal array of ferrofluid conical spikes with specular highlights
        and glowing magnetic flux concentrations at the sharp conical tips.
        """
        cx = int(self.cx)
        cy = int(self.pool_cy)
        c_primary = hex_to_bgr(self.theme.primary_accent_hex)
        c_sec = hex_to_bgr(self.theme.secondary_accent_hex)

        spikes = self.sim.get_spike_lattice_positions(b_now)

        # Sort spikes by Y (back to front rendering for proper 3D occlusion)
        projected_spikes = []
        for s in spikes:
            # Map physical meters (x, y) to elliptical screen coordinates
            px = cx + s["x"] * 1e3 * self.scale_px_mm
            py = cy + (s["y"] * 1e3 * self.scale_px_mm) * (self.pool_ry / self.pool_rx)
            # Local spike height in pixels
            h_px = (s["height"] / (self.sim.compute_spike_amplitude(b_now) + 1e-9)) * h_spike_px
            projected_spikes.append({
                "base_x": px,
                "base_y": py,
                "height_px": h_px,
                "ring": s["ring"],
                "tip_b": s["tip_b"]
            })

        # Draw hexagonal connectivity lattice mesh on the base surface
        if h_spike_px > 3.0:
            for i in range(len(projected_spikes)):
                for j in range(i + 1, len(projected_spikes)):
                    dx = projected_spikes[i]["base_x"] - projected_spikes[j]["base_x"]
                    dy = (projected_spikes[i]["base_y"] - projected_spikes[j]["base_y"]) * (self.pool_rx / self.pool_ry)
                    dist = math.hypot(dx, dy)
                    expected_px = (self.sim.lambda_c * 1e3) * self.scale_px_mm
                    if abs(dist - expected_px) < expected_px * 0.22:
                        p1 = (int(projected_spikes[i]["base_x"]), int(projected_spikes[i]["base_y"]))
                        p2 = (int(projected_spikes[j]["base_x"]), int(projected_spikes[j]["base_y"]))
                        mesh_alpha = min(0.32, h_spike_px / 40.0)
                        c_mesh = tuple(int(c * mesh_alpha) for c in c_primary)
                        cv2.line(frame, p1, p2, c_mesh, 1, lineType=cv2.LINE_AA)

        # Sort back to front by base_y
        projected_spikes.sort(key=lambda s: s["base_y"])

        # Render each 3D spike cone
        for s in projected_spikes:
            bx = int(s["base_x"])
            by = int(s["base_y"])
            h_cone = s["height_px"]

            if h_cone < 2.0:
                # Subcritical faint capillary mound
                cv2.circle(frame, (bx, by), 3, (25, 35, 50), -1, lineType=cv2.LINE_AA)
                continue

            # Apex coordinate
            tx = bx
            ty = int(by - h_cone)

            # Realistic ferrofluid cone aspect ratio
            r_base = max(10, int(26.0 * min(1.0, h_cone / 50.0)))
            r_base_y = int(r_base * (self.pool_ry / self.pool_rx))

            # Build curved cone silhouette with cusp (Taylor cone curvature)
            n_pts = 10
            left_pts = []
            right_pts = []
            for k in range(n_pts + 1):
                frac_y = k / float(n_pts)
                curr_y = by - frac_y * h_cone
                # Cusp width profile: w(y) = r_base * (1 - frac_y)^1.35
                w = r_base * ((1.0 - frac_y) ** 1.35)
                left_pts.append([int(bx - w), int(curr_y)])
                right_pts.append([int(bx + w), int(curr_y)])

            # Base ellipse bottom arc
            base_arc = []
            for ang in np.linspace(0, math.pi, 9):
                arc_x = bx + r_base * math.cos(ang)
                arc_y = by + r_base_y * math.sin(ang)
                base_arc.append([int(arc_x), int(arc_y)])

            full_poly = np.array(left_pts + [[tx, ty]] + right_pts[::-1] + base_arc, dtype=np.int32)
            cv2.fillPoly(frame, [full_poly], (8, 12, 18), lineType=cv2.LINE_AA)

            # Left side shading (dark ambient occlusion)
            left_half = np.array(left_pts + [[tx, ty], [bx, by]] + base_arc[:5], dtype=np.int32)
            cv2.fillPoly(frame, [left_half], (5, 8, 14), lineType=cv2.LINE_AA)

            # Right side glossy highlight & ridge specular
            right_half = np.array([[bx, by], [tx, ty]] + right_pts[::-1], dtype=np.int32)
            cv2.fillPoly(frame, [right_half], (22, 34, 48), lineType=cv2.LINE_AA)

            # Metallic specular ridge line along the cone pointing to light source
            ridge_pts = []
            for k in range(n_pts + 1):
                frac_y = k / float(n_pts)
                curr_y = by - frac_y * h_cone
                w_ridge = (r_base * 0.22) * ((1.0 - frac_y) ** 1.2)
                ridge_pts.append((int(bx + w_ridge), int(curr_y)))
            for j in range(len(ridge_pts) - 1):
                cv2.line(frame, ridge_pts[j], ridge_pts[j+1], (60, 92, 125), 2, lineType=cv2.LINE_AA)
            cv2.line(frame, (bx, by), (tx, ty), (95, 145, 185), 1, lineType=cv2.LINE_AA)

            # Razor-sharp conical tip with concentrated magnetic flux glow
            tip_intensity = min(1.0, h_cone / 40.0)
            if tip_intensity > 0.15:
                # Electric apex point
                c_apex = tuple(int(c * tip_intensity) for c in c_primary)
                cv2.circle(frame, (tx, ty), 3, c_apex, -1, lineType=cv2.LINE_AA)
                # Outer bloom halo
                cv2.circle(frame, (tx, ty), 8, tuple(int(c * 0.55 * tip_intensity) for c in c_sec), 1, lineType=cv2.LINE_AA)
                cv2.circle(frame, (tx, ty), 14, tuple(int(c * 0.22 * tip_intensity) for c in c_primary), 1, lineType=cv2.LINE_AA)

    def _get_subtitle_for_time(self, t: float) -> Tuple[str, str]:
        """Returns dynamic educational subtitles (headline, explanation) synchronized with simulation progression."""
        phase = t % 16.0
        if phase < 3.5:
            if self.lang == "ES":
                return (
                    "RÉGIMEN SUBCRÍTICO: SUPERFICIE PLANA",
                    "El ferrofluido permanece plano mientras B < Bc. La tensión superficial γ y la gravedad g suprimen cualquier perturbación."
                )
            else:
                return (
                    "SUBCRITICAL REGIME: FLAT MIRROR",
                    "The ferrofluid remains flat while B < Bc. Surface tension γ and gravity g suppress all microscopic perturbations."
                )
        elif phase < 8.0:
            if self.lang == "ES":
                return (
                    "INESTABILIDAD DE CAMPO NORMAL (B > Bc)",
                    "Al superar Bc = 12.15 mT, la relación de dispersión se vuelve inestable (ω² < 0) en la longitud de onda crítica λc = 9.69 mm."
                )
            else:
                return (
                    "NORMAL-FIELD INSTABILITY (B > Bc)",
                    "Crossing Bc = 12.15 mT causes the dispersion relation to destabilize (ω² < 0) at the critical wavelength λc = 9.69 mm."
                )
        elif phase < 12.5:
            if self.lang == "ES":
                return (
                    "BIFURCACIÓN HEXAGONAL Y PICOS AFILADOS",
                    "La energía magnética vence a la capilaridad, auto-organizando 19 conos líquidos afilados en una celosía hexagonal perfecta."
                )
            else:
                return (
                    "HEXAGONAL BIFURCATION & SHARP SPIKES",
                    "Magnetic energy overcomes capillarity, self-organizing 19 razor-sharp liquid cones into a perfect hexagonal lattice."
                )
        else:
            if self.lang == "ES":
                return (
                    "RELAJACIÓN ELÁSTICA Y RETORNO PLANO",
                    "Al reducirse el campo magnético, la tensión superficial colapsa los picos, retornando de forma suave a un espejo plano continuo."
                )
            else:
                return (
                    "ELASTIC RELAXATION & RESTORATION",
                    "As the magnetic field relaxes, surface tension collapses the spikes, smoothly restoring the continuous flat mirror."
                )

    def export_video(
        self,
        output_mp4: str,
        audio_wav: Optional[str] = None,
        duration: float = 16.0,
        verify_layout: bool = True
    ) -> str:
        """
        Renders the full 960-frame video sequence at 60 FPS via direct FFmpeg rawvideo pipe.
        """
        total_frames = int(duration * self.fps)
        os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)

        print(f"\n[*] Starting High-Speed Master Render ({self.lang}): {output_mp4}")
        print(f"    - Resolution: {self.width}x{self.height} (9:16 Vertical UHD)")
        print(f"    - Frames:     {total_frames} @ {self.fps} FPS ({duration:.1f}s)")
        print(f"    - Audio:      {audio_wav if audio_wav else 'None'}")

        # Automated layout verification on key frames
        if verify_layout:
            print("[*] Performing Automated Visual QA (assert_frame_layout)...")
            cards = [
                (60, 185, 460, 165),    # Left Telemetry
                (560, 185, 460, 165),   # Right Telemetry
                (60, 1520, 960, 160)    # Subtitle Card
            ]
            # Test frame at peak bifurcation (t = 8.0s)
            test_frame = self.render_frame(8.0)
            assert_frame_layout(test_frame, name=f"rosensweig_{self.lang.lower()}_hero", cards=cards)
            print("[PASS] Visual QA layout validation passed with 0 overflow and 0 safe-zone breaches.")

        # FFmpeg command pipe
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
            ffmpeg_cmd.extend(["-i", audio_wav, "-c:a", "aac", "-b:a", "320k"])

        ffmpeg_cmd.extend([
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-shortest",
            output_mp4
        ])

        start_time = time.time()
        process = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        for frame_idx in range(total_frames):
            t_curr = frame_idx / self.fps
            frame_data = self.render_frame(t_curr)
            process.stdin.write(frame_data.tobytes())

            if frame_idx % 120 == 0 or frame_idx == total_frames - 1:
                elapsed = time.time() - start_time
                fps_render = (frame_idx + 1) / max(elapsed, 0.001)
                print(f"    [Frame {frame_idx:03d}/{total_frames}] {fps_render:.1f} FPS | Elapsed: {elapsed:.1f}s")

        process.stdin.close()
        process.wait()

        render_elapsed = time.time() - start_time
        print(f"[OK] Master Video exported in {render_elapsed:.1f}s ({total_frames / render_elapsed:.1f} render FPS)")
        return output_mp4
