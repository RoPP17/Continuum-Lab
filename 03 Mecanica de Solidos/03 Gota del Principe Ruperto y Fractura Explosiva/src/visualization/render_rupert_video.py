"""
Continuum Lab - Master 9:16 UHD 60 FPS Visual Video Renderer for Prince Rupert's Drop
Module: 03 Mecánica de Sólidos / 03 Gota del Príncipe Ruperto y Fractura Explosiva
File: src/visualization/render_rupert_video.py

Standardized Cinematic Production Engine:
  - Theme: THEME_KINETIC (Industrial Slate, Crimson Shock, Electrum Yield)
  - Zero Raw Underscores ('_') - 100% True LaTeX Mathematical Telemetry
  - Mobile Safe Zones (TikTok / Reels / Shorts 9:16 @ 60 FPS)
  - Photoelastic stress birefringence rendering (Isochromatics under polarized light)
  - Indestructible bulbous head resisting 18.5 kN bullet/press impact
  - Fragile tail breach triggering terminal Rayleigh crack at 1,650 m/s (~Mach 5)
  - Dynamic fractal crack branching (Yoffe instability) and explosive particle cloud
  - 16.0s seamless infinite loop architecture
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

from src.physics.rupert_drop_sim import PrinceRupertDropSim
from core import (
    THEME_KINETIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
)


class MasterRupertDropRenderer:
    """
    Master 9:16 60 FPS Visual Renderer for Prince Rupert's Drop Explosive Fracture.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = PrinceRupertDropSim()
        self.theme = THEME_KINETIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Build parametric drop spline (N = 300 nodes from s = 0 head apex to s = 1 tail tip)
        self.n_nodes = 300
        self.nodes_s = np.linspace(0.0, 1.0, self.n_nodes)
        self.nodes_xy, self.nodes_r, self.nodes_tangents, self.nodes_normals = self._build_drop_geometry()

        # Pre-seed explosive fragmentation shards (1,600 particles for high-res pulverization)
        rng = np.random.default_rng(2026)
        self.n_shards = 1600
        # Assign each shard an origin along the drop spline s in [0, 1]
        self.shard_s = rng.uniform(0.0, 1.0, self.n_shards)
        self.shard_eta = rng.uniform(-0.95, 0.95, self.n_shards)
        self.shard_angle = rng.uniform(0.0, 2.0 * math.pi, self.n_shards)
        self.shard_speed = rng.uniform(180.0, 720.0, self.n_shards)  # Radial explosive velocity px/s
        self.shard_rot_speed = rng.uniform(-15.0, 15.0, self.n_shards)
        self.shard_size = rng.choice([2, 3, 4, 5], size=self.n_shards, p=[0.45, 0.35, 0.15, 0.05])
        self.shard_color_idx = rng.choice([0, 1, 2, 3], size=self.n_shards, p=[0.35, 0.35, 0.20, 0.10])

        # Background dust/grid
        self.bg_dots = []
        for _ in range(75):
            bx = float(rng.uniform(30, self.width - 30))
            by = float(rng.uniform(50, self.height - 50))
            self.bg_dots.append((bx, by, float(rng.uniform(0.15, 0.45))))

    def _build_drop_geometry(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Constructs the midline coordinates and radius profile of the Prince Rupert's Drop.
        Contained strictly within Y in [430, 1460] px, X in [320, 720] px.
        """
        xy = np.zeros((self.n_nodes, 2), dtype=np.float64)
        radii = np.zeros(self.n_nodes, dtype=np.float64)

        for i, s in enumerate(self.nodes_s):
            # Midline curve: Head centered at (540, 560), gentle S-curve down to tail at (440, 1440)
            if s <= 0.22:
                # Head bulb section: vertical line
                x = 540.0
                y = 440.0 + (s / 0.22) * 220.0  # 440 to 660 px
                # Bulbous teardrop radius
                xi = (s - 0.11) / 0.12
                r = 125.0 * math.sqrt(max(0.01, 1.0 - xi ** 2)) if abs(xi) < 1.0 else 35.0
            else:
                # Tapering neck and curved tail section
                tau = (s - 0.22) / 0.78
                # Smooth cubic S-curve
                x = 540.0 + 55.0 * math.sin(tau * math.pi * 1.3) - 155.0 * (tau ** 1.8)
                y = 660.0 + tau * 780.0  # 660 to 1440 px
                # Exponential radius taper: 42 px down to 4.5 px at tip
                r = 4.5 + 42.0 * math.exp(-3.5 * tau)

            xy[i] = [x, y]
            radii[i] = max(4.0, r)

        # Compute unit tangents and normals
        tangents = np.zeros_like(xy)
        normals = np.zeros_like(xy)
        for i in range(self.n_nodes):
            if i == 0:
                t_vec = xy[1] - xy[0]
            elif i == self.n_nodes - 1:
                t_vec = xy[-1] - xy[-2]
            else:
                t_vec = xy[i + 1] - xy[i - 1]
            length = math.hypot(t_vec[0], t_vec[1])
            if length > 1e-6:
                t_vec /= length
            else:
                t_vec = np.array([0.0, 1.0])
            tangents[i] = t_vec
            normals[i] = np.array([-t_vec[1], t_vec[0]])

        return xy, radii, tangents, normals

    def _draw_background_environment(self, img_bgr: np.ndarray, t: float):
        """Draws studio cinematic radial vignette and engineering coordinate grid."""
        draw_cinematic_background(img_bgr, theme=self.theme, center_y_ratio=0.48)

        # Subtle engineering grid lines
        for gx in range(60, self.width, 120):
            cv2.line(img_bgr, (gx, 0), (gx, self.height), (28, 30, 36), 1, cv2.LINE_AA)
        for gy in range(80, self.height, 120):
            cv2.line(img_bgr, (0, gy), (self.width, gy), (28, 30, 36), 1, cv2.LINE_AA)

        # Starry dust
        for bx, by, a in self.bg_dots:
            val = int(200 * a)
            cv2.circle(img_bgr, (int(bx), int(by)), 1, (val, val, val), -1)

    def _draw_intact_drop_body(self, img_bgr: np.ndarray, fracture_progress: float, contact_force_kN: float):
        """
        Renders the glass drop with realistic photoelastic birefringence fringes,
        glass specular reflections, and compressive outer sheath.
        Fracture progress in [0, 1] shatters from tail (s = 1.0) towards head (s = 0.0).
        Remaining intact portion is s in [0, 1.0 - fracture_progress].
        """
        cutoff_s = max(0.0, 1.0 - fracture_progress)
        cutoff_idx = int(cutoff_s * (self.n_nodes - 1))

        if cutoff_idx < 2:
            return  # Drop is entirely pulverized

        # 1. Fill base glass volume with dark polished refractive tint
        poly_left = []
        poly_right = []
        for i in range(cutoff_idx + 1):
            p = self.nodes_xy[i]
            n = self.nodes_normals[i]
            r = self.nodes_r[i]
            poly_left.append(p - n * r)
            poly_right.append(p + n * r)

        poly_pts = np.array(poly_left + poly_right[::-1], dtype=np.int32)
        glass_overlay = img_bgr.copy()
        cv2.fillPoly(glass_overlay, [poly_pts], (42, 38, 52))
        cv2.addWeighted(glass_overlay, 0.75, img_bgr, 0.25, 0, img_bgr)

        # 2. Render Photoelastic Stress Birefringence Bands (Isochromatics)
        # Core is in tension (+310 MPa: Electric Cyan/Violet), Outer skin is in compression (-620 MPa: Crimson/Amber)
        n_layers = 10
        for lay in range(n_layers, 0, -1):
            eta = lay / n_layers  # 1.0 = surface, 0.0 = core
            # Stress profile: sigma_z = 310 * (1 - 3 * eta^4)
            sigma_z = 310.0 * (1.0 - 3.0 * (eta ** 4))

            if sigma_z > 80.0:
                # Tensile core: Cyan / Electric Lavender
                b, g, r_col = (240, 160, 60)  # Electric cyan-azure in BGR
                alpha = 0.45 * (sigma_z / 310.0)
            elif sigma_z < -100.0:
                # Compressive skin: Radiant Crimson / Shock Rose
                b, g, r_col = (85, 45, 235)  # Crimson shock in BGR
                # Enhance compression color if contact impact is active
                if contact_force_kN > 1.0:
                    b, g, r_col = (70, 150, 255)  # Bright amber glow under impact
                alpha = 0.40 * min(1.0, abs(sigma_z) / 620.0)
            else:
                # Inversion zone: Golden Amber
                b, g, r_col = (60, 210, 250)
                alpha = 0.35

            lay_left = []
            lay_right = []
            for i in range(cutoff_idx + 1):
                p = self.nodes_xy[i]
                n = self.nodes_normals[i]
                r_eff = self.nodes_r[i] * eta
                lay_left.append(p - n * r_eff)
                lay_right.append(p + n * r_eff)

            lay_poly = np.array(lay_left + lay_right[::-1], dtype=np.int32)
            overlay = img_bgr.copy()
            cv2.fillPoly(overlay, [lay_poly], (b, g, r_col))
            cv2.addWeighted(overlay, alpha, img_bgr, 1.0 - alpha, 0, img_bgr)

        # 3. Outer Glass Specular Rim Highlight (White polished edge)
        pts_left = np.array(poly_left, dtype=np.int32)
        pts_right = np.array(poly_right, dtype=np.int32)
        cv2.polylines(img_bgr, [pts_left], False, (220, 230, 245), 2, cv2.LINE_AA)
        cv2.polylines(img_bgr, [pts_right], False, (220, 230, 245), 2, cv2.LINE_AA)
        # Cap at head apex
        cv2.circle(img_bgr, (int(self.nodes_xy[0, 0]), int(self.nodes_xy[0, 1])), int(self.nodes_r[0]), (240, 245, 255), 1, cv2.LINE_AA)

        # 4. Impact Tool / Hydraulic Press Anvil in Phase 1
        if contact_force_kN > 0.5:
            anvil_y = int(self.nodes_xy[0, 1] - 8)
            cv2.rectangle(img_bgr, (460, anvil_y - 70), (620, anvil_y), (85, 95, 115), -1)
            cv2.rectangle(img_bgr, (460, anvil_y - 70), (620, anvil_y), (220, 230, 245), 2, cv2.LINE_AA)
            # Contact force vector arrow (Crimson)
            cv2.arrowedLine(img_bgr, (540, anvil_y - 120), (540, anvil_y - 10), (90, 60, 255), 4, tipLength=0.25)
            # Impact spark flashes
            rng_spark = np.random.default_rng(int(contact_force_kN * 100))
            for _ in range(12):
                sx = 540 + rng_spark.uniform(-40, 40)
                sy = anvil_y + rng_spark.uniform(-10, 20)
                cv2.circle(img_bgr, (int(sx), int(sy)), int(rng_spark.uniform(2, 4)), (120, 230, 255), -1)

    def _draw_supersonic_fracture_front(self, img_bgr: np.ndarray, fracture_progress: float, t: float):
        """
        Renders the Mach 4.8 terminal crack front, Yoffe fractal branching web,
        and explosive glass particle plume expanding into 3D space.
        """
        if fracture_progress <= 0.001:
            return

        cutoff_s = max(0.0, 1.0 - fracture_progress)
        cutoff_idx = int(cutoff_s * (self.n_nodes - 1))
        front_pos = self.nodes_xy[cutoff_idx]
        front_r = self.nodes_r[cutoff_idx]

        # 1. Radiant Shock Needle at the exact crack front (Electrum Gold / Incandescent White)
        if cutoff_s > 0.01:
            cv2.circle(img_bgr, (int(front_pos[0]), int(front_pos[1])), int(front_r + 14), (80, 215, 255), -1)
            cv2.circle(img_bgr, (int(front_pos[0]), int(front_pos[1])), int(front_r + 6), (255, 255, 255), -1)
            # Supersonic Mach shock cone lines
            tangent = self.nodes_tangents[cutoff_idx]
            normal = self.nodes_normals[cutoff_idx]
            mach_angle = math.asin(1.0 / 4.81)  # Mach angle ~ 12 deg
            p1 = front_pos + 65.0 * (tangent * math.cos(mach_angle) + normal * math.sin(mach_angle))
            p2 = front_pos + 65.0 * (tangent * math.cos(mach_angle) - normal * math.sin(mach_angle))
            cv2.line(img_bgr, (int(front_pos[0]), int(front_pos[1])), (int(p1[0]), int(p1[1])), (100, 230, 255), 2, cv2.LINE_AA)
            cv2.line(img_bgr, (int(front_pos[0]), int(front_pos[1])), (int(p2[0]), int(p2[1])), (100, 230, 255), 2, cv2.LINE_AA)

        # 2. Yoffe Fractal Branching Web in the shattered zone (from s = cutoff_s to s = 1.0)
        # Draw micro-cracks spiderwebbing through the glass volume
        rng_branch = np.random.default_rng(2026)
        n_crack_lines = min(120, int(fracture_progress * 130))
        for _ in range(n_crack_lines):
            rand_s = rng_branch.uniform(cutoff_s, 1.0)
            idx_s = int(rand_s * (self.n_nodes - 1))
            cp = self.nodes_xy[idx_s]
            cr = self.nodes_r[idx_s] * rng_branch.uniform(0.1, 0.9)
            ang = rng_branch.uniform(0.0, 2.0 * math.pi)
            p_start = cp + np.array([math.cos(ang), math.sin(ang)]) * cr
            ang_branch = ang + rng_branch.uniform(-0.6, 0.6)
            len_branch = rng_branch.uniform(10.0, 35.0)
            p_end = p_start + np.array([math.cos(ang_branch), math.sin(ang_branch)]) * len_branch
            cv2.line(img_bgr, (int(p_start[0]), int(p_start[1])), (int(p_end[0]), int(p_end[1])), (240, 245, 255), 1, cv2.LINE_AA)

        # 3. Explosive Lagrangian Particle Dust Cloud
        # Shards whose origin s >= cutoff_s are actively expanding
        dt_active = max(0.0, (t - 7.5))
        active_mask = (self.shard_s >= cutoff_s)
        active_indices = np.where(active_mask)[0]

        # Color palette for shards (Glass fragments, diamond dust, amber sparks)
        shard_colors = [
            (245, 245, 255),  # Pure diamond white
            (220, 210, 160),  # Soft cyan glass
            (80, 180, 255),   # Amber spark
            (100, 60, 245),   # Crimson stress shard
        ]

        for idx in active_indices:
            s_orig = self.shard_s[idx]
            node_idx = int(s_orig * (self.n_nodes - 1))
            orig_xy = self.nodes_xy[node_idx]
            orig_r = self.nodes_r[node_idx] * self.shard_eta[idx]
            orig_norm = self.nodes_normals[node_idx]

            # Time since the crack front passed this shard's s_orig
            # s progresses from 1.0 down to 0.0 in 6.0 seconds
            t_pass = 7.5 + (1.0 - s_orig) * 5.6
            dt_shard = max(0.0, t - t_pass)

            if dt_shard > 0.0:
                dist = self.shard_speed[idx] * dt_shard * (1.0 - 0.25 * min(1.0, dt_shard))
                ang = self.shard_angle[idx]
                px = orig_xy[0] + orig_norm[0] * orig_r + dist * math.cos(ang)
                py = orig_xy[1] + orig_norm[1] * orig_r + dist * math.sin(ang)

                # Shard size and alpha decay
                sz = self.shard_size[idx]
                col = shard_colors[self.shard_color_idx[idx]]
                if 0 <= px < self.width and 0 <= py < self.height:
                    cv2.circle(img_bgr, (int(px), int(py)), sz, col, -1)

    def _draw_tail_pliers_in_phase_2(self, img_bgr: np.ndarray, t: float):
        """Renders high-contrast mechanical wire-cutter blades clamping on the tail tip at s = 1.0."""
        if not (4.5 <= t <= 7.6):
            return

        tip_pos = self.nodes_xy[-1]  # (430, 1440)
        # Approach distance: clamps shut at t = 7.5
        tau = min(1.0, max(0.0, (t - 4.5) / 2.9))
        gap = 45.0 * (1.0 - tau)

        # Left blade
        b_left = np.array([
            [tip_pos[0] - 65 - gap, tip_pos[1] - 25],
            [tip_pos[0] - 5 - gap, tip_pos[1]],
            [tip_pos[0] - 65 - gap, tip_pos[1] + 25]
        ], dtype=np.int32)
        # Right blade
        b_right = np.array([
            [tip_pos[0] + 65 + gap, tip_pos[1] - 25],
            [tip_pos[0] + 5 + gap, tip_pos[1]],
            [tip_pos[0] + 65 + gap, tip_pos[1] + 25]
        ], dtype=np.int32)

        cv2.fillPoly(img_bgr, [b_left], (75, 80, 95))
        cv2.polylines(img_bgr, [b_left], True, (240, 245, 255), 2, cv2.LINE_AA)
        cv2.fillPoly(img_bgr, [b_right], (75, 80, 95))
        cv2.polylines(img_bgr, [b_right], True, (240, 245, 255), 2, cv2.LINE_AA)

        # Micro-skin thickness callout
        if t > 5.5:
            draw_latex(
                img_bgr,
                latex_str=r"\delta_{\mathrm{skin}} < 35\ \mu\mathrm{m}",
                x=int(tip_pos[0] + 95),
                y=int(tip_pos[1] - 30),
                fontsize=16,
                color="#FDE047",
                anchor="mid_left"
            )

    def render_frame(self, t: float) -> np.ndarray:
        """Renders a single master 1080x1920 BGR frame at time t in [0, 16.0]."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        st = self.sim.get_dynamic_state(t)

        # 1. Background radial vignette & engineering grid
        self._draw_background_environment(frame, t)

        # 2. Main Drop Body & Stress Field
        self._draw_intact_drop_body(
            frame,
            fracture_progress=st["fracture_progress"],
            contact_force_kN=st["contact_force_kN"]
        )

        # 3. Pliers in Phase 2
        self._draw_tail_pliers_in_phase_2(frame, t)

        # 4. Supersonic Fracture Wave & Explosive Shards
        self._draw_supersonic_fracture_front(frame, st["fracture_progress"], t)

        # 5. Top Hero Hook (TikTok Mobile Safe Zone Y in [70, 170])
        if self.lang == "ES":
            h1 = "¿POR QUÉ UNA BALA NO PUEDE ROMPERLA,"
            h2 = "PERO CORTAR LA COLA LA EXPLOTA A MACH 5?"
        else:
            h1 = "WHY CAN'T A BULLET BREAK THIS DROP,"
            h2 = "YET SNIPPING THE TAIL EXPLODES IT AT MACH 5?"
        self.hud.draw_hero_hook(frame, line1=h1, line2=h2, accent_color_hex="#FDE047", top_y=75)

        # 6. Telemetry HUD Card (Mobile Safe Zone Y in [190, 360])
        # Maximum 2-3 key metrics with generous vertical breathing room
        if st["phase"] == "PHASE_1_BULLET_IMPACT":
            title_card = "ENSAYO DE IMPACTO BALÍSTICO (CABEZA INDESTRUCTIBLE)" if self.lang == "ES" else "BALLISTIC IMPACT TEST (INDESTRUCTIBLE HEAD)"
            metrics = [
                (r"\sigma_{\mathrm{comp}}", f"{st['compressive_stress_MPa']:.0f}\\ \\mathrm{{MPa}}"),
                (r"F_{\mathrm{contact}}", f"{st['contact_force_kN']:.1f}\\ \\mathrm{{kN}}"),
                (r"K_{\mathrm{I}} < K_{\mathrm{Ic}}", r"\mathrm{SIN\ FRACTURA}" if self.lang == "ES" else r"\mathrm{ZERO\ CRACK}")
            ]
            border_hex = "#FDE047"
        elif st["phase"] == "PHASE_2_TAIL_BREACH":
            title_card = "TALÓN DE AQUILES: ROTURA DE PIEL COMPRESIVA" if self.lang == "ES" else "ACHILLES HEEL: COMPRESSIVE SKIN BREACH"
            metrics = [
                (r"\sigma_{\mathrm{tens}}", f"{st['tensile_stress_MPa']:.0f}\\ \\mathrm{{MPa}}"),
                (r"u_e", r"667\ \mathrm{kJ/m}^3"),
                (r"\delta_{\mathrm{skin}}", r"< 35\ \mu\mathrm{m}")
            ]
            border_hex = "#F43F5E"
        else:
            title_card = "FRACTURA SUPERSONICA Y RAMIFICACIÓN FRACTAL" if self.lang == "ES" else "SUPERSONIC FRACTURE & FRACTAL BRANCHING"
            metrics = [
                (r"v_{\mathrm{crack}}", r"1{,}650\ \mathrm{m/s}\ (\mathrm{Mach}\ 4.8)"),
                (r"c_R", r"3{,}130\ \mathrm{m/s}\ (\mathrm{Rayleigh})"),
                (r"N_{\mathrm{ramas}}", f"{st['n_branches']:,}")
            ]
            border_hex = "#F43F5E"

        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=190,
            width=self.width - 120,
            height=165,
            title=title_card,
            metrics=metrics,
            accent_color_hex=border_hex
        )

        # 7. Lower Educational Subtitles Card (Mobile Safe Zone Y in [1520, 1700])
        if st["phase"] == "PHASE_1_BULLET_IMPACT":
            if self.lang == "ES":
                sub_head = "El templado térmico crea una coraza exterior a -620 MPa."
                sub_body = "Cualquier golpe exterior debe vencer primero la compresión previa."
            else:
                sub_head = "Thermal quenching freezes a -620 MPa compressive shell."
                sub_body = "External impacts must overcome compressive pre-stress before tension forms."
        elif st["phase"] == "PHASE_2_TAIL_BREACH":
            if self.lang == "ES":
                sub_head = "Al quebrar la punta, la grieta toca el núcleo hiper-traccionado."
                sub_body = "La piel compresiva se anula, liberando 667 kJ/m³ de energía elástica acumulada."
            else:
                sub_head = "Snapping the tail pierces the hyper-tensioned core."
                sub_body = "The compressive sheath fails, releasing 667 kJ/m³ of stored strain energy."
        else:
            if self.lang == "ES":
                sub_head = "La grieta viaja a Mach 4.8 pulverizando el vidrio sodocálcico."
                sub_body = "La inestabilidad de Yoffe bifurca el frente en millones de micro-ramas."
            else:
                sub_head = "The crack shoots at Mach 4.8 pulverizing the entire glass body."
                sub_body = "Yoffe instability continuously bifurcates the crack front into micro-branches."

        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=sub_head,
            explanation=sub_body,
            accent_color_hex=border_hex,
            box_y1=1520,
            box_y2=1690
        )

        return frame


def render_rupert_drop_video(
    output_mp4: str,
    audio_wav: Optional[str] = None,
    duration: float = 16.0,
    fps: int = 60,
    lang: str = "ES",
    hero_capture_path: Optional[str] = None
):
    """
    Renders 16.0s master vertical video (9:16 UHD 1080x1920 @ 60 FPS) and pipes rawvideo directly to FFmpeg.
    """
    width = 1080
    height = 1920
    total_frames = int(duration * fps)

    renderer = MasterRupertDropRenderer(width=width, height=height, fps=fps, lang=lang)
    Path(output_mp4).parent.mkdir(parents=True, exist_ok=True)

    # Capture Hero Preview at t = 2.0s (Bullet impact) or t = 8.5s (Supersonic shockwave)
    if hero_capture_path:
        hero_frame = renderer.render_frame(8.2)
        Path(hero_capture_path).parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(hero_capture_path, hero_frame)
        print(f"[OK] Captura Hero 9:16 exportada: {hero_capture_path}")

    # FFmpeg pipe command
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "bgr24",
        "-r", str(fps),
        "-i", "-",
    ]

    if audio_wav and os.path.exists(audio_wav):
        cmd.extend(["-i", audio_wav, "-c:a", "aac", "-b:a", "192k"])

    cmd.extend([
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-shortest",
        output_mp4
    ])

    print(f"\n---> Iniciando renderizado de video cinematográfico [{lang}]: {Path(output_mp4).name}")
    start_time = time.time()
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    try:
        for f_idx in range(total_frames):
            t_curr = f_idx / float(fps)
            frame_bgr = renderer.render_frame(t_curr)
            process.stdin.write(frame_bgr.tobytes())

            if f_idx % 120 == 0 or f_idx == total_frames - 1:
                elapsed = time.time() - start_time
                fps_render = (f_idx + 1) / max(0.001, elapsed)
                pct = (f_idx + 1) / total_frames * 100.0
                print(f"     Fotograma {f_idx+1:4d}/{total_frames} ({pct:5.1f}%) | Rend: {fps_render:4.1f} FPS | Elapsed: {elapsed:4.1f}s", flush=True)

        process.stdin.close()
        process.wait()
    except Exception as e:
        process.kill()
        raise e

    elapsed_tot = time.time() - start_time
    print(f"[OK] Video renderizado exitosamente: {output_mp4} ({elapsed_tot:.1f}s)\n")
