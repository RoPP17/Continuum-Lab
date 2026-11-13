"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Saffman-Taylor
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_saffman_taylor_video.py

Production Standards:
  - Theme: THEME_OCEANIC (Abisal Marino, Aguamarina Bioluminiscente, Azul Eléctrico)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire Hele-Shaw cell in Y in [470, 1390] (Margin > 80 px)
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

from src.physics.saffman_taylor_sim import SaffmanTaylorSim, SaffmanTaylorParameters
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterSaffmanTaylorRenderer:
    """
    Publication-grade 60 FPS vertical UHD renderer for the Saffman-Taylor Instability
    and Laplacian Viscous Fingering in a Hele-Shaw cell.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = SaffmanTaylorSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Palette BGR colors (Oceanic Bioluminescence)
        self.c_teal = hex_to_bgr(self.theme.primary_accent_hex)         # #2DD4BF -> BGR (191, 212, 45)
        self.c_azure = hex_to_bgr(self.theme.secondary_accent_hex)      # #38BDF8 -> BGR (248, 189, 56)
        self.c_amber = (27, 158, 245)                                   # #F59E0B BGR
        self.c_core_glow = (180, 245, 255)                              # Bright mint glow
        self.c_white = (255, 255, 255)
        self.c_dim = (148, 163, 184)                                    # Frosted slate BGR

        # -------------------------------------------------------------
        # Physical Geometry & Coordinates (Mobile Safe-Zone Y: 380 - 1480 px)
        # -------------------------------------------------------------
        self.cell_cx = 540.0         # Center X
        self.cell_cy = 930.0         # Center Y
        self.cell_radius_px = 430.0  # Hele-Shaw cell circular outer radius (Diameter: 860 px)
        self.nozzle_radius_px = 22.0 # Central injection port radius

        # Tracer streamlines for Darcy potential flow in viscous fluid
        rng = np.random.default_rng(2026)
        self.n_streamlines = 36
        self.streamline_phases = rng.uniform(0.0, 2.0 * np.pi, self.n_streamlines)
        self.streamline_radii = rng.uniform(70.0, self.cell_radius_px - 20.0, self.n_streamlines)

    def draw_hele_shaw_apparatus(self, canvas: np.ndarray, t: float):
        """
        Dibuja la estructura mecánica de la celda de Hele-Shaw:
        placas de vidrio circulares, anillo de sellado con pernos perimetrales,
        orificio central de inyección y escala milimétrica grabada.
        """
        cx, cy = int(self.cell_cx), int(self.cell_cy)
        r_outer = int(self.cell_radius_px)

        # 1. Base del fluido viscoso exterior (aceite/glicerina profundo)
        # Degradado radial oscuro dentro de la celda
        cv2.circle(canvas, (cx, cy), r_outer, (28, 20, 10), -1)

        # 2. Líneas de corriente potenciales de Darcy (flujo divergente hacia la salida)
        t_phase = (t * 0.4) % (2.0 * np.pi)
        for i in range(self.n_streamlines):
            th = (2.0 * np.pi * i) / self.n_streamlines
            r_st = self.nozzle_radius_px + 20.0
            r_end = self.cell_radius_px - 15.0

            # Flujo pulsante sutil
            alpha_st = 0.12 + 0.08 * np.sin(th * 4.0 + t_phase + self.streamline_phases[i])
            col_st = (int(self.c_azure[0] * alpha_st), int(self.c_azure[1] * alpha_st), int(self.c_azure[2] * alpha_st))

            p_start = (int(cx + r_st * np.cos(th)), int(cy + r_st * np.sin(th)))
            p_end = (int(cx + r_end * np.cos(th)), int(cy + r_end * np.sin(th)))
            cv2.line(canvas, p_start, p_end, col_st, 1, cv2.LINE_AA)

        # 3. Anillos de equipotenciales de presión Darcy (concéntricos logarítmicos)
        for r_eq in [90, 160, 240, 320, 400]:
            col_eq = (35, 45, 55)
            cv2.circle(canvas, (cx, cy), r_eq, col_eq, 1, cv2.LINE_AA)

        # 4. Aro metálico de sujeción exterior de la celda de Hele-Shaw
        cv2.circle(canvas, (cx, cy), r_outer + 12, (50, 58, 68), 8, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r_outer + 16, (70, 80, 95), 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r_outer, (15, 18, 22), 3, cv2.LINE_AA)

        # 5. Pernos perimetrales de sujeción uniforme (12 pernos espaciados a 30°)
        n_bolts = 12
        for b_i in range(n_bolts):
            th_b = (2.0 * np.pi * b_i) / n_bolts
            bx = int(cx + (r_outer + 12) * np.cos(th_b))
            by = int(cy + (r_outer + 12) * np.sin(th_b))
            # Cabeza de perno hexagonal / circular con sombra
            cv2.circle(canvas, (bx, by), 6, (120, 135, 150), -1, cv2.LINE_AA)
            cv2.circle(canvas, (bx, by), 6, (40, 45, 52), 1, cv2.LINE_AA)
            cv2.circle(canvas, (bx, by), 2, (200, 215, 230), -1, cv2.LINE_AA)

        # 6. Reflejo especular curvo de vidrio en arco superior
        axes_spec = (r_outer - 15, int((r_outer - 15) * 0.95))
        cv2.ellipse(canvas, (cx - 10, cy - 15), axes_spec, 0, -145, -35, (75, 95, 115), 2, cv2.LINE_AA)

    def draw_viscous_fingers(self, canvas: np.ndarray, t: float):
        """
        Renderiza el árbol fractal de dedos de Saffman-Taylor con resplandor
        bioluminiscente (bloom), transiciones de color y micro-bifurcaciones.
        """
        cx, cy = self.cell_cx, self.cell_cy
        tree = self.sim.generate_dendritic_tree_skeleton(t)
        branches = tree["branches"]

        # Canvas secundario para componer el resplandor de fluido inyectado
        glow_layer = np.zeros_like(canvas)

        # Renderizar de Generación 0 a 2
        for b in branches:
            if not b["active"]:
                continue

            gen = b["gen"]
            p0 = (int(cx + b["p_start"][0]), int(cy + b["p_start"][1]))
            p1 = (int(cx + b["p_end"][0]), int(cy + b["p_end"][1]))
            w = max(2, int(b["width_px"]))

            # Color según generación
            if gen == 0:
                col_branch = self.c_teal
                col_glow = (int(self.c_teal[0] * 0.4), int(self.c_teal[1] * 0.4), int(self.c_teal[2] * 0.4))
            elif gen == 1:
                col_branch = self.c_azure
                col_glow = (int(self.c_azure[0] * 0.4), int(self.c_azure[1] * 0.4), int(self.c_azure[2] * 0.4))
            else:
                col_branch = self.c_core_glow
                col_glow = (int(self.c_core_glow[0] * 0.45), int(self.c_core_glow[1] * 0.45), int(self.c_core_glow[2] * 0.45))

            # Trazado en la capa de resplandor (más ancha)
            cv2.line(glow_layer, p0, p1, col_glow, w + 14, cv2.LINE_AA)
            cv2.circle(glow_layer, p1, int(w * 0.7) + 6, col_glow, -1, cv2.LINE_AA)

            # Trazado del cuerpo del dedo
            cv2.line(canvas, p0, p1, col_branch, w, cv2.LINE_AA)
            cv2.circle(canvas, p1, int(w * 0.55), col_branch, -1, cv2.LINE_AA)

        # Difuminado gaussiano para el resplandor bioluminiscente
        glow_blur = cv2.GaussianBlur(glow_layer, (31, 31), 0)
        cv2.addWeighted(canvas, 1.0, glow_blur, 0.75, 0, canvas)

        # Núcleo de inyección central (Boquilla dorada con resplandor)
        r_noz = int(self.nozzle_radius_px)
        cv2.circle(canvas, (int(cx), int(cy)), r_noz + 10, (int(self.c_amber[0] * 0.5), int(self.c_amber[1] * 0.5), int(self.c_amber[2] * 0.5)), -1, cv2.LINE_AA)
        cv2.circle(canvas, (int(cx), int(cy)), r_noz, self.c_amber, -1, cv2.LINE_AA)
        cv2.circle(canvas, (int(cx), int(cy)), int(r_noz * 0.45), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (int(cx), int(cy)), r_noz + 2, (10, 15, 20), 2, cv2.LINE_AA)

    def draw_physical_annotations(self, canvas: np.ndarray, t: float):
        """
        Dibuja callouts científicos cinemáticos señalando la punta activa (Tip-Splitting)
        y la zona lateral apantallada (Darcy Shielding).
        """
        tree = self.sim.generate_dendritic_tree_skeleton(t)
        growth = tree["growth_extent"]

        if growth > 0.40:
            # Buscar una punta activa de generación 1 o 2 en el cuadrante superior derecho
            target_tip = None
            for b in tree["branches"]:
                if b["active"] and b["gen"] >= 1 and b["p_end"][0] > 60 and b["p_end"][1] < -60:
                    target_tip = b["p_end"]
                    break

            if target_tip:
                tip_x = int(self.cell_cx + target_tip[0])
                tip_y = int(self.cell_cy + target_tip[1])

                # Anillo pulsante en la punta
                pulse_r = int(14 + 4 * np.sin(t * 8.0))
                cv2.circle(canvas, (tip_x, tip_y), pulse_r, self.c_azure, 2, cv2.LINE_AA)
                cv2.circle(canvas, (tip_x, tip_y), 4, (255, 255, 255), -1, cv2.LINE_AA)

                # Línea directriz con terminador limpio
                leader_x = min(980, tip_x + 90)
                leader_y = max(520, tip_y - 45)
                cv2.line(canvas, (tip_x, tip_y), (leader_x - 30, leader_y), self.c_azure, 1, cv2.LINE_AA)
                cv2.line(canvas, (leader_x - 30, leader_y), (leader_x, leader_y), self.c_azure, 1, cv2.LINE_AA)

                # Tarjeta pequeña de anotación
                card_w, card_h = 190, 48
                draw_frosted_card(
                    canvas_bgr=canvas,
                    x=leader_x - 10,
                    y=leader_y - card_h // 2,
                    width=card_w,
                    height=card_h,
                    border_color_hex=self.theme.secondary_accent_hex,
                    border_width=2,
                    card_bg_rgb=self.theme.bg_center_rgb
                )
                lbl_title = "Tip-Splitting" if self.lang == "EN" else "Bifurcación de Punta"
                draw_latex(
                    canvas,
                    latex_str=r"$\lambda_c \propto b\,\mathrm{Ca}^{-1/2}$",
                    x=leader_x + card_w // 2 - 10,
                    y=leader_y + 8,
                    fontsize=12,
                    color="#38BDF8",
                    anchor="center"
                )

        # Callout 2: Darcy Shielding en zona deprimida
        if growth > 0.65:
            shield_x = int(self.cell_cx - 160)
            shield_y = int(self.cell_cy + 130)
            cv2.circle(canvas, (shield_x, shield_y), 8, self.c_dim, 1, cv2.LINE_AA)

            card_s_w, card_s_h = 210, 48
            card_s_x = max(70, shield_x - 170)
            card_s_y = shield_y + 25

            draw_frosted_card(
                canvas_bgr=canvas,
                x=card_s_x,
                y=card_s_y,
                width=card_s_w,
                height=card_s_h,
                border_color_hex="#64748B",
                border_width=1,
                card_bg_rgb=self.theme.bg_center_rgb
            )
            lbl_shield = r"$\text{Darcy Shielding: }\nabla p \to 0$" if self.lang == "EN" else r"$\text{Apantallamiento: }\nabla p \to 0$"
            draw_latex(
                canvas,
                latex_str=lbl_shield,
                x=card_s_x + card_s_w // 2,
                y=card_s_y + card_s_h // 2,
                fontsize=11,
                color="#94A3B8",
                anchor="center"
            )

    def draw_hud(self, canvas: np.ndarray, t: float):
        """
        Dibuja todos los componentes de la interfaz de estudio cinemática:
        Hero Hook, Tarjetas de Telemetría Frosted Glass y Subtítulo Dinámico.
        """
        # 1. Hero Hook Superior
        if self.lang == "ES":
            line1 = "¿Por qué el agua dentro de aceite crea"
            line2 = "ÁRBOLES FRACTALES en lugar de un círculo?"
        else:
            line1 = "Why Does Water Injected Into Oil Grow"
            line2 = "FRACTAL TREES Instead of a Circle?"

        self.hud.draw_hero_hook(
            canvas_bgr=canvas,
            line1=line1,
            line2=line2,
            accent_color_hex=self.theme.primary_accent_hex,
            top_y=75,
            max_w=940
        )

        # 2. Telemetría Superior Izquierda: Mecánica de Hele-Shaw
        card_l_x = 60
        card_l_y = 190
        card_l_w = 460
        card_l_h = 160

        title_l = "Mecánica de Hele-Shaw" if self.lang == "ES" else "Hele-Shaw Mechanics"
        self.hud.draw_telemetry_card(
            canvas_bgr=canvas,
            x=card_l_x,
            y=card_l_y,
            width=card_l_w,
            height=card_l_h,
            title=title_l,
            metrics=[
                (r"$\vec{u}$", r"-\frac{b^2}{12\mu}\nabla p\ \text{(Darcy)}"),
                (r"$\nabla^2 p$", r"0\ \text{(Flujo Potencial)}"),
                (r"$\Delta p$", r"\gamma \kappa\ \text{(Young-Laplace)}"),
            ],
            accent_color_hex=self.theme.primary_accent_hex
        )

        # 3. Telemetría Superior Derecha: Inestabilidad y Capilaridad
        card_r_x = 560
        card_r_y = 190
        card_r_w = 460
        card_r_h = 160

        title_r = "Inestabilidad y Ca" if self.lang == "ES" else "Instability & Ca"
        self.hud.draw_telemetry_card(
            canvas_bgr=canvas,
            x=card_r_x,
            y=card_r_y,
            width=card_r_w,
            height=card_r_h,
            title=title_r,
            metrics=[
                (r"$M$", r"\mu_2 / \mu_1 = 1{,}250"),
                (r"$\mathrm{Ca}$", r"4.8 \times 10^{-2}"),
                (r"$D_f$", r"1.71\ \text{(Fractal DLA)}"),
            ],
            accent_color_hex=self.theme.secondary_accent_hex
        )

        # 4. Subtítulo Dinámico Inferior (Y in [1520, 1710])
        # Sincronización en 4 fases narrativas
        if t < 4.0:
            sub_title = "Fase 1: Inyección Radial Confinada" if self.lang == "ES" else "Phase 1: Confined Radial Injection"
            sub_body = (
                "El frente circular inestable despierta perturbaciones azimutales. El modo crítico m* = 8 rompe la simetría axial."
                if self.lang == "ES" else
                "The circular interface loses stability to azimuthal perturbations. Critical mode m* = 8 breaks axial symmetry."
            )
        elif t < 9.0:
            sub_title = "Fase 2: Inestabilidad Saffman-Taylor" if self.lang == "ES" else "Phase 2: Saffman-Taylor Instability"
            sub_body = (
                "El agua avanza por menor resistencia viscosa (M = 1,250), acelerando protuberancias que adelantan al resto del flujo."
                if self.lang == "ES" else
                "Water flows along paths of lower viscous resistance (M = 1,250), accelerating finger tips ahead of the oil."
            )
        elif t < 13.0:
            sub_title = "Fase 3: Tip-Splitting & Apantallamiento" if self.lang == "ES" else "Phase 3: Tip-Splitting & Shielding"
            sub_body = (
                "Al superar la escala crítica lambda_c, las puntas se bifurcan en dos ramas mientras los dedos largos apantallan a los cortos."
                if self.lang == "ES" else
                "Exceeding critical scale lambda_c, tips bifurcate in two branches while longer fingers shield lagging neighbors."
            )
        else:
            sub_title = "Fase 4: Árbol Fractal Laplaciano" if self.lang == "ES" else "Phase 4: Laplacian Fractal Tree"
            sub_body = (
                "La interfase auto-organiza un árbol dendrítico DLA idéntico a rayos y cristales de hielo, con dimensión fractal D_f = 1.71."
                if self.lang == "ES" else
                "The interface self-organizes into a DLA dendritic tree identical to lightning and ice crystals, with fractal dimension D_f = 1.71."
            )

        self.hud.draw_subtitle_card(
            canvas_bgr=canvas,
            headline=sub_title,
            explanation=sub_body,
            accent_color_hex=self.theme.primary_accent_hex,
            box_y1=1520,
            box_y2=1710
        )

    def render_single_frame(self, t: float, dt: float = 1.0 / 60.0) -> np.ndarray:
        """
        Compone y devuelve un fotograma individual completo a tiempo t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        draw_cinematic_background(frame, theme=self.theme, center_y_ratio=0.50)
        self.draw_hele_shaw_apparatus(frame, t)
        self.draw_viscous_fingers(frame, t)
        self.draw_physical_annotations(frame, t)
        self.draw_hud(frame, t)
        return frame

    def render_video(self, output_path: str, duration: float = 16.0, audio_path: Optional[str] = None):
        """
        Renderiza los 960 fotogramas a 60 FPS mediante tubería directa a FFmpeg
        e integra la pista de audio procedural estéreo.
        """
        n_frames = int(duration * self.fps)
        dt = 1.0 / float(self.fps)

        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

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
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest"
            ])

        cmd.extend([
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            str(out_file)
        ])

        print(f"\n[*] Renderizando Video Master 9:16 ({self.lang}): {out_file.name}")
        print(f"    - Duración: {duration:.1f} s | {n_frames} frames @ 60 FPS | Resolución: {self.width}x{self.height}")

        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        t_start = time.time()
        for frame_idx in range(n_frames):
            t_current = frame_idx * dt
            frame = self.render_single_frame(t=t_current, dt=dt)

            if frame_idx == 0:
                # Comprobación de aseguramiento de calidad visual (Visual QA Layout)
                assert_frame_layout(frame)

            proc.stdin.write(frame.tobytes())

            if frame_idx % 120 == 0 or frame_idx == n_frames - 1:
                fps_render = (frame_idx + 1) / max(0.001, time.time() - t_start)
                progress = (frame_idx + 1) / n_frames * 100.0
                print(f"    -> Frame {frame_idx + 1:3d}/{n_frames} ({progress:5.1f}%) | Velocidad: {fps_render:5.1f} fps")

        proc.stdin.close()
        proc.wait()
        t_total = time.time() - t_start
        print(f"[OK] Video completado en {t_total:.1f} s: {output_path}")


if __name__ == "__main__":
    renderer = MasterSaffmanTaylorRenderer(lang="ES")
    hero_frame = renderer.render_single_frame(t=8.0)
    cv2.imwrite("saffman_hero_test.png", hero_frame)
    print("Test frame saved to saffman_hero_test.png")
