"""
Continuum Lab // 04 Termodinámica y Calor: Tubo de Vórtice de Ranque-Hilsch
Master Cinematic Video Renderer (1080x1920 @ 60 FPS Vertical UHD)
File: src/visualization/render_ranque_hilsch_video.py

Production Standards:
  - Theme: THEME_SOLAR (Obsidiana Cálida, Ámbar Radiante, Plasma Rosa, Oro Supernova)
  - True LaTeX Math Typography (Zero raw code underscores)
  - 100% Mobile Safe-Zone Compliance (9:16 vertical TikTok/Reels/Shorts)
  - Full Physical Framing: Entire Vortex Tube in Y in [580, 1380], X in [90, 990]
  - Piped FFmpeg 60 FPS UHD rendering with seamless loop (stderr=subprocess.DEVNULL)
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

from src.physics.ranque_hilsch_sim import RanqueHilschSim, RanqueHilschParameters
from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterRanqueHilschRenderer:
    """
    Publication-grade 60 FPS vertical UHD renderer for the Ranque-Hilsch Vortex Tube
    and spontaneous thermal separation in supersonic vortex flow.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = RanqueHilschSim()
        self.theme = THEME_SOLAR
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Palette BGR colors (Solar & Cryo Dualism)
        self.c_amber = hex_to_bgr(self.theme.primary_accent_hex)       # #FF9F1C BGR (28, 159, 255)
        self.c_plasma = hex_to_bgr(self.theme.secondary_accent_hex)     # #FF3366 BGR (102, 51, 255)
        self.c_gold = (36, 191, 251)                                   # #FBBF24 BGR
        self.c_cryo_cyan = (248, 189, 56)                              # #38BDF8 BGR (Cold stream)
        self.c_ice_white = (255, 245, 230)                             # Crisp Frost BGR
        self.c_white = (255, 255, 255)
        self.c_dim = (148, 163, 184)                                    # Frosted slate BGR

        # -------------------------------------------------------------
        # Physical Geometry & Coordinates (Mobile Safe-Zone Y: 580 - 1380 px)
        # -------------------------------------------------------------
        # Horizontal apparatus centered at (540, 940)
        self.tube_x1 = 230.0        # Left end of vortex tube (Swirl chamber & Cold Diaphragm)
        self.tube_x2 = 850.0        # Right end of vortex tube (Hot Conical Control Valve)
        self.tube_cy = 930.0        # Centerline Y
        self.tube_radius = 82.0     # Outer radius in pixels (Diameter: 164 px)
        self.core_radius = 36.0     # Inner reverse core radius in pixels

        self.inlet_x = 350.0        # X position of tangential inlet nozzle
        self.inlet_top_y = 730.0    # Top of inlet pipe

        # Lagrangian Flow Particle Tracers
        rng = np.random.default_rng(2026)
        self.n_hot_particles = 120
        self.hot_x = rng.uniform(self.inlet_x, self.tube_x2 - 30.0, self.n_hot_particles)
        self.hot_phase = rng.uniform(0.0, 2.0 * np.pi, self.n_hot_particles)
        self.hot_speed = rng.uniform(180.0, 280.0, self.n_hot_particles)

        self.n_cold_particles = 90
        self.cold_x = rng.uniform(self.tube_x1 + 20.0, self.tube_x2 - 80.0, self.n_cold_particles)
        self.cold_phase = rng.uniform(0.0, 2.0 * np.pi, self.n_cold_particles)
        self.cold_speed = rng.uniform(160.0, 240.0, self.n_cold_particles)

    def draw_vortex_tube_apparatus(self, canvas: np.ndarray, t: float):
        """
        Dibuja la estructura mecánica del tubo de Ranque-Hilsch:
        cilindro transparente de cuarzo, tobera tangencial de entrada,
        diafragma frío a la izquierda y válvula cónica de control a la derecha.
        """
        cy = int(self.tube_cy)
        x1, x2 = int(self.tube_x1), int(self.tube_x2)
        r_tube = int(self.tube_radius)
        r_core = int(self.core_radius)

        # 1. Fondo de la cámara interna (degradado térmico radial y axial)
        # Dibujamos bandas horizontales interiores
        y_top = cy - r_tube + 4
        y_bot = cy + r_tube - 4
        tube_w = x2 - x1

        # Cuero oscuro transparente de fondo
        cv2.rectangle(canvas, (x1, y_top), (x2, y_bot), (14, 12, 18), -1)

        # 2. Pared de cuarzo exterior con bisel y reflejos especulares
        # Reborde metálico / vidrio
        cv2.rectangle(canvas, (x1, y_top - 6), (x2, y_top), (85, 95, 110), -1)
        cv2.rectangle(canvas, (x1, y_bot), (x2, y_bot + 6), (85, 95, 110), -1)
        cv2.rectangle(canvas, (x1, y_top - 8), (x2, y_bot + 8), (45, 50, 60), 2, cv2.LINE_AA)

        # Reflejo especular horizontal de tubo de vidrio
        cv2.line(canvas, (x1 + 10, y_top + 14), (x2 - 10, y_top + 14), (160, 180, 205), 1, cv2.LINE_AA)

        # 3. Tobera de Inyección Tangencial de Entrada (Superior en x = inlet_x)
        ix = int(self.inlet_x)
        iy_top = int(self.inlet_top_y)
        iw = 34
        cv2.rectangle(canvas, (ix - iw // 2, iy_top), (ix + iw // 2, y_top), (50, 58, 68), -1)
        cv2.rectangle(canvas, (ix - iw // 2, iy_top), (ix + iw // 2, y_top), (120, 135, 150), 2, cv2.LINE_AA)

        # Brida de entrada superior
        cv2.rectangle(canvas, (ix - iw // 2 - 8, iy_top - 12), (ix + iw // 2 + 8, iy_top), (80, 90, 105), -1)
        cv2.rectangle(canvas, (ix - iw // 2 - 8, iy_top - 12), (ix + iw // 2 + 8, iy_top), (150, 165, 180), 1, cv2.LINE_AA)

        # Flecha de inyección de aire a 20 °C (dorado cálido)
        arrow_y = iy_top + int((t * 90.0) % 50.0)
        cv2.arrowedLine(canvas, (ix, arrow_y), (ix, arrow_y + 24), self.c_amber, 3, tipLength=0.35)

        # 4. Extremo Izquierdo: Cámara de Torbellino y Orificio Central Frío (Diaphragm)
        # Carcasa de la cámara de giro
        cv2.rectangle(canvas, (x1 - 35, y_top - 15), (x1 + 30, y_bot + 15), (65, 75, 88), -1)
        cv2.rectangle(canvas, (x1 - 35, y_top - 15), (x1 + 30, y_bot + 15), (140, 155, 175), 2, cv2.LINE_AA)

        # Tubo de escape frío hacia la izquierda
        cv2.rectangle(canvas, (x1 - 120, cy - r_core), (x1 - 35, cy + r_core), (40, 48, 58), -1)
        cv2.rectangle(canvas, (x1 - 120, cy - r_core), (x1 - 35, cy + r_core), (100, 115, 130), 2, cv2.LINE_AA)

        # 5. Extremo Derecho: Válvula Cónica de Estrangulación Caliente (Conical Valve)
        # Carcasa del extremo caliente
        cv2.rectangle(canvas, (x2 - 20, y_top - 10), (x2 + 35, y_bot + 10), (65, 75, 88), -1)
        cv2.rectangle(canvas, (x2 - 20, y_top - 10), (x2 + 35, y_bot + 10), (140, 155, 175), 2, cv2.LINE_AA)

        # Cono metálico interior que bloquea el núcleo y fuerza el retorno
        cone_pts = np.array([
            [x2 + 25, cy - r_tube + 10],
            [x2 - 50, cy],
            [x2 + 25, cy + r_tube - 10]
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [cone_pts], (180, 150, 110))
        cv2.polylines(canvas, [cone_pts], True, (240, 210, 160), 2, cv2.LINE_AA)

        # Ranura anular de escape caliente hacia la derecha
        cv2.rectangle(canvas, (x2 + 35, cy - r_tube + 14), (x2 + 120, cy - r_tube + 38), (40, 48, 58), -1)
        cv2.rectangle(canvas, (x2 + 35, cy + r_tube - 38), (x2 + 120, cy + r_tube - 14), (40, 48, 58), -1)
        cv2.rectangle(canvas, (x2 + 35, cy - r_tube + 14), (x2 + 120, cy - r_tube + 38), (100, 115, 130), 1, cv2.LINE_AA)
        cv2.rectangle(canvas, (x2 + 35, cy + r_tube - 38), (x2 + 120, cy + r_tube - 14), (100, 115, 130), 1, cv2.LINE_AA)

    def draw_dual_vortex_streamlines(self, canvas: np.ndarray, t: float):
        """
        Renderiza las dos corrientes helicoidales en contracorriente:
          1. Torbellino exterior periférico CALIENTE (+100 °C, espiral ámbar hacia la derecha).
          2. Torbellino central interior FRÍO (-40 °C, espiral criogénica cian en reversa hacia la izquierda).
        """
        cy = self.tube_cy
        x1, x2 = self.tube_x1, self.tube_x2
        r_tube = self.tube_radius
        r_core = self.core_radius
        dt_sim = 1.0 / 60.0

        glow_layer = np.zeros_like(canvas)

        # -------------------------------------------------------------
        # A. FLUJO PERIFÉRICO CALIENTE (+100 °C) -> Hacia la derecha
        # -------------------------------------------------------------
        for i in range(self.n_hot_particles):
            # Avance hacia la derecha
            self.hot_x[i] += self.hot_speed[i] * dt_sim
            if self.hot_x[i] > x2 + 100.0:
                self.hot_x[i] = self.inlet_x + np.random.uniform(-10.0, 10.0)

            # Trayectoria helicoidal en el anillo r in [r_core, r_tube - 10]
            self.hot_phase[i] += 14.0 * dt_sim
            r_part = r_core + 8.0 + (r_tube - r_core - 18.0) * (0.6 + 0.4 * np.sin(i * 1.3))
            px = int(self.hot_x[i])
            py = int(cy + r_part * np.sin(self.hot_phase[i]))

            # Gradiente térmico: más caliente conforme avanza hacia la derecha
            progress = np.clip((self.hot_x[i] - self.inlet_x) / (x2 - self.inlet_x), 0.0, 1.0)
            col_part = (
                int(self.c_amber[0] * (1.0 - 0.4 * progress) + self.c_plasma[0] * (0.4 * progress)),
                int(self.c_amber[1] * (1.0 - 0.4 * progress) + self.c_plasma[1] * (0.4 * progress)),
                int(self.c_amber[2] * (1.0 - 0.4 * progress) + self.c_plasma[2] * (0.4 * progress)),
            )

            # Render de partículas con brillo
            cv2.circle(glow_layer, (px, py), 5, col_part, -1, cv2.LINE_AA)
            cv2.circle(canvas, (px, py), 2, (255, 230, 200), -1, cv2.LINE_AA)

        # Pluma térmica caliente expulsada a la derecha
        for plume_i in range(12):
            plume_x = int(x2 + 40 + (t * 80.0 + plume_i * 8.0) % 75.0)
            plume_y_top = int(cy - r_tube + 26 + 4 * np.sin(t * 8.0 + plume_i))
            plume_y_bot = int(cy + r_tube - 26 + 4 * np.cos(t * 8.0 + plume_i))
            cv2.circle(glow_layer, (plume_x, plume_y_top), 6, self.c_plasma, -1, cv2.LINE_AA)
            cv2.circle(glow_layer, (plume_x, plume_y_bot), 6, self.c_plasma, -1, cv2.LINE_AA)

        # -------------------------------------------------------------
        # B. FLUJO CENTRAL CRIOGÉNICO FRÍO (-40 °C) -> En reversa hacia la izquierda
        # -------------------------------------------------------------
        for j in range(self.n_cold_particles):
            # Avance hacia la izquierda
            self.cold_x[j] -= self.cold_speed[j] * dt_sim
            if self.cold_x[j] < x1 - 100.0:
                self.cold_x[j] = x2 - 50.0 + np.random.uniform(-10.0, 10.0)

            # Trayectoria helicoidal estrecha en el núcleo r < r_core - 4
            self.cold_phase[j] -= 18.0 * dt_sim  # Giro en contra-rotación aparente
            r_c_part = (r_core - 6.0) * (0.4 + 0.6 * np.sin(j * 1.7) ** 2)
            cpx = int(self.cold_x[j])
            cpy = int(cy + r_c_part * np.sin(self.cold_phase[j]))

            # Color azul hielo criogénico con centro blanco escarcha
            cv2.circle(glow_layer, (cpx, cpy), 5, self.c_cryo_cyan, -1, cv2.LINE_AA)
            cv2.circle(canvas, (cpx, cpy), 2, self.c_ice_white, -1, cv2.LINE_AA)

        # Pluma criogénica expulsada a la izquierda
        for plume_j in range(10):
            p_cold_x = int(x1 - 40 - (t * 75.0 + plume_j * 9.0) % 75.0)
            p_cold_y = int(cy + 6 * np.sin(t * 10.0 + plume_j))
            cv2.circle(glow_layer, (p_cold_x, p_cold_y), 7, self.c_cryo_cyan, -1, cv2.LINE_AA)
            cv2.circle(canvas, (p_cold_x, p_cold_y), 3, (255, 255, 255), -1, cv2.LINE_AA)

        # Difuminado gaussiano para el resplandor térmico dual (Bloom)
        glow_blur = cv2.GaussianBlur(glow_layer, (25, 25), 0)
        cv2.addWeighted(canvas, 1.0, glow_blur, 0.70, 0, canvas)

    def draw_physical_annotations(self, canvas: np.ndarray, t: float):
        """
        Dibuja callouts científicos cinemáticos con tarjetas frosted glass
        para la entrada a 20 °C, escape caliente a +100 °C y escape frío a -40 °C.
        """
        cy = int(self.tube_cy)
        x1, x2 = int(self.tube_x1), int(self.tube_x2)

        # 1. Callout de Entrada (Tangential Inlet: 6 bar, 20 °C)
        card_in_w, card_in_h = 280, 44
        inlet_call_x = int(self.inlet_x) - card_in_w // 2
        inlet_call_y = int(self.inlet_top_y) - 62
        draw_frosted_card(
            canvas_bgr=canvas,
            x=inlet_call_x,
            y=inlet_call_y,
            width=card_in_w,
            height=card_in_h,
            corner_radius=12,
            border_color_hex="#FBBF24",
            border_width=2,
            card_bg_rgb=self.theme.bg_center_rgb
        )
        draw_latex(
            canvas_bgr=canvas,
            latex_str=r"p_0 = 6.0\ \mathrm{bar},\ T_0 = 20^\circ\mathrm{C}",
            x=inlet_call_x + card_in_w // 2,
            y=inlet_call_y + card_in_h // 2,
            fontsize=9.8,
            color="#FBBF24",
            anchor="center",
            max_width=card_in_w - 30
        )
        cv2.line(canvas, (int(self.inlet_x), inlet_call_y + card_in_h), (int(self.inlet_x), int(self.inlet_top_y) - 12), (251, 191, 36), 1, cv2.LINE_AA)

        # 2. Callout de Escape Frío (Cold Outlet: -40 °C)
        card_c_w, card_c_h = 280, 44
        cold_call_x = 60
        cold_call_y = cy + 120
        draw_frosted_card(
            canvas_bgr=canvas,
            x=cold_call_x,
            y=cold_call_y,
            width=card_c_w,
            height=card_c_h,
            corner_radius=12,
            border_color_hex="#38BDF8",
            border_width=2,
            card_bg_rgb=self.theme.bg_center_rgb
        )
        draw_latex(
            canvas_bgr=canvas,
            latex_str=r"T_c = -40.0^\circ\mathrm{C}\ (233\ \mathrm{K})",
            x=cold_call_x + card_c_w // 2,
            y=cold_call_y + card_c_h // 2,
            fontsize=9.8,
            color="#38BDF8",
            anchor="center",
            max_width=card_c_w - 30
        )
        # Línea directriz con codo limpio
        cv2.line(canvas, (x1 - 80, cy), (cold_call_x + card_c_w // 2, cold_call_y - 12), (56, 189, 248), 1, cv2.LINE_AA)
        cv2.circle(canvas, (x1 - 80, cy), 4, (56, 189, 248), -1, cv2.LINE_AA)

        # 3. Callout de Escape Caliente (Hot Outlet: +100 °C)
        card_h_w, card_h_h = 280, 44
        hot_call_x = 1080 - 60 - card_h_w  # 740
        hot_call_y = cy + 120
        draw_frosted_card(
            canvas_bgr=canvas,
            x=hot_call_x,
            y=hot_call_y,
            width=card_h_w,
            height=card_h_h,
            corner_radius=12,
            border_color_hex="#FF3366",
            border_width=2,
            card_bg_rgb=self.theme.bg_center_rgb
        )
        draw_latex(
            canvas_bgr=canvas,
            latex_str=r"T_h = +100.0^\circ\mathrm{C}\ (373\ \mathrm{K})",
            x=hot_call_x + card_h_w // 2,
            y=hot_call_y + card_h_h // 2,
            fontsize=9.8,
            color="#FF3366",
            anchor="center",
            max_width=card_h_w - 30
        )
        cv2.line(canvas, (x2 + 75, cy - 26), (hot_call_x + card_h_w // 2, hot_call_y - 12), (255, 51, 102), 1, cv2.LINE_AA)
        cv2.circle(canvas, (x2 + 75, cy - 26), 4, (255, 51, 102), -1, cv2.LINE_AA)

    def draw_hud(self, canvas: np.ndarray, t: float):
        """
        Dibuja los componentes HUD de calidad editorial:
        Hero Hook, Tarjetas de Telemetría Frosted Glass y Subtítulo Dinámico.
        """
        # 1. Hero Hook Superior
        if self.lang == "ES":
            line1 = "¿Cómo separa este tubo aire en -40 °C y +100 °C"
            line2 = "SIN NINGUNA PARTE MÓVIL?"
        else:
            line1 = "How Does This Tube Split Air into -40 °C & +100 °C"
            line2 = "WITH ZERO MOVING PARTS?"

        self.hud.draw_hero_hook(
            canvas_bgr=canvas,
            line1=line1,
            line2=line2,
            accent_color_hex=self.theme.primary_accent_hex,
            top_y=75,
            max_w=940
        )

        # 2. Telemetría Superior Izquierda: Dinámica de Vórtice
        card_l_x = 60
        card_l_y = 190
        card_l_w = 460
        card_l_h = 165

        title_l = "Dinámica de Vórtice" if self.lang == "ES" else "Vortex Dynamics"
        self.hud.draw_telemetry_card(
            canvas_bgr=canvas,
            x=card_l_x,
            y=card_l_y,
            width=card_l_w,
            height=card_l_h,
            title=title_l,
            metrics=[
                (r"$v_\theta(r)$", r"\text{Vórtice de Rankine}"),
                (r"\partial p / \partial r", r"\rho v_\theta^2 / r\ \text{(Centrífugo)}"),
                (r"\omega_{\max}", r"850{,}000\ \mathrm{RPM}"),
            ],
            accent_color_hex=self.theme.primary_accent_hex
        )

        # 3. Telemetría Superior Derecha: Separación Térmica
        card_r_x = 560
        card_r_y = 190
        card_r_w = 460
        card_r_h = 165

        title_r = "Separación Térmica" if self.lang == "ES" else "Thermal Separation"
        self.hud.draw_telemetry_card(
            canvas_bgr=canvas,
            x=card_r_x,
            y=card_r_y,
            width=card_r_w,
            height=card_r_h,
            title=title_r,
            metrics=[
                (r"$T_0$", r"y_c T_c + (1-y_c) T_h"),
                (r"$T_c$", r"-40.0^\circ\mathrm{C}\quad (233\ \mathrm{K})"),
                (r"$T_h$", r"+100.0^\circ\mathrm{C}\quad (373\ \mathrm{K})"),
            ],
            accent_color_hex=self.theme.secondary_accent_hex
        )

        # 4. Subtítulo Dinámico Inferior (Y in [1520, 1710])
        # Sincronización en 4 fases narrativas
        if t < 4.0:
            sub_title = "Fase 1: Inyección Tangencial a 6 bar" if self.lang == "ES" else "Phase 1: Tangential Injection at 6 bar"
            sub_body = (
                "El aire comprimido a 20 °C entra a velocidad sónica en la cámara, generando un torbellino a más de 850,000 RPM."
                if self.lang == "ES" else
                "Compressed air at 20 °C enters at sonic speed into the chamber, creating a vortex spinning over 850,000 RPM."
            )
        elif t < 9.0:
            sub_title = "Fase 2: Aceleración Centrífuga (10⁶ g)" if self.lang == "ES" else "Phase 2: Centrifugal Force (10⁶ g)"
            sub_body = (
                "La fuerza centrífuga comprime el gas periférico contra la pared; la fricción viscosa lo sobrecalienta a +100 °C."
                if self.lang == "ES" else
                "Centrifugal force compresses peripheral gas against the tube wall; viscous shear heats it up to +100 °C."
            )
        elif t < 13.0:
            sub_title = "Fase 3: Transferencia de Trabajo de Cizalla" if self.lang == "ES" else "Phase 3: Viscous Shear Work Transfer"
            sub_body = (
                "El núcleo cede energía mecánica al anillo exterior; al perder entalpía y expandirse, cae en picada a -40 °C."
                if self.lang == "ES" else
                "The core transmits mechanical energy outward; losing enthalpy and expanding, its temperature drops to -40 °C."
            )
        else:
            sub_title = "Fase 4: Contracorriente y Conservación" if self.lang == "ES" else "Phase 4: Counter-Current & 1st Law"
            sub_body = (
                "La válvula cónica refleja el núcleo frío en reversa por el centro, conservando la entalpía total según la 1ra Ley."
                if self.lang == "ES" else
                "The conical valve reflects the cold core in reverse along the axis, strictly conserving total enthalpy (1st Law)."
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
        self.draw_vortex_tube_apparatus(frame, t)
        self.draw_dual_vortex_streamlines(frame, t)
        self.draw_physical_annotations(frame, t)
        self.draw_hud(frame, t)
        return frame

    def render_video(self, output_path: str, duration: float = 16.0, audio_path: Optional[str] = None):
        """
        Renderiza los 960 fotogramas a 60 FPS mediante tubería directa a FFmpeg
        (stderr=subprocess.DEVNULL para evitar bloqueos) e integra el audio procedural.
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
    renderer = MasterRanqueHilschRenderer(lang="ES")
    hero_frame = renderer.render_single_frame(t=8.0)
    cv2.imwrite("ranque_hero_test.png", hero_frame)
    print("Test frame saved to ranque_hero_test.png")
