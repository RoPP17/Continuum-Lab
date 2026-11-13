"""
Continuum Lab // 04 Termodinámica y Calor: Efecto Leidenfrost y Trinquetes Térmicos
Renderizador Maestro de Video Vertical 9:16 UHD @ 60 FPS (1080x1920)
File: src/visualization/render_leidenfrost_video.py

Estándares Cinematográficos Continuum Lab:
  - Tema: THEME_SOLAR (Obsidiana Cálida, Ámbar Radiante, Plasma Rosa)
  - Cero Guiones Bajos Crudos ('_') - 100% Tipografía TeX (draw_latex con max_width)
  - Zonas Seguras Móviles (TikTok / Reels / Shorts 9:16 @ 60 FPS)
  - Visualización del Cojín de Vapor, Dientes de Trinquete, Convección Marangoni y Empuje
  - Tubería directa de rawvideo a FFmpeg para renderizado de alta velocidad (<60s)
  - Validación Automatizada de Visión Artificial (assert_frame_layout)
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

from src.physics.leidenfrost_sim import LeidenfrostSim
from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterLeidenfrostRenderer:
    """
    Renderizador visual de alta definición para el Efecto Leidenfrost y Trinquetes Térmicos.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = LeidenfrostSim()
        self.theme = THEME_SOLAR
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Dimensiones de la gota y del trinquete en píxeles
        self.cx = self.width / 2.0
        self.base_surface_y = 1080.0
        self.R_drop_px = 145.0  # Radio visual de la gota

        # Partículas de trazado térmico e interno de Marangoni
        rng = np.random.default_rng(2026)
        self.bg_sparks = []
        for _ in range(85):
            bx = float(rng.uniform(40, self.width - 40))
            by = float(rng.uniform(60, self.height - 60))
            self.bg_sparks.append((bx, by, float(rng.uniform(0.12, 0.40)), float(rng.uniform(1.0, 2.5))))

        # Partículas internas de convección Marangoni
        self.marangoni_particles = []
        for _ in range(60):
            rad_frac = float(rng.uniform(0.25, 0.82))
            angle_p = float(rng.uniform(0, 2 * math.pi))
            side = 1 if math.cos(angle_p) >= 0 else -1
            self.marangoni_particles.append({
                "rad_frac": rad_frac,
                "angle": angle_p,
                "side": side,
                "speed": float(rng.uniform(1.2, 2.8))
            })

        # Líneas de corriente del vapor de escape
        self.vapor_streamlines = []
        for i in range(24):
            sx = float(rng.uniform(-140, 140))
            sy = float(rng.uniform(0, 18))
            speed = float(rng.uniform(180, 320))
            self.vapor_streamlines.append({"x": sx, "y": sy, "speed": speed, "phase": float(rng.uniform(0, 1))})

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renderiza un fotograma a 1080x1920 en el instante t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Fondo Atmosférico Cinematográfico Solar Incandescent
        draw_cinematic_background(frame, theme=self.theme, center_y_ratio=0.52)

        # Destellos y chispas térmicas de radiación
        for bx, by, alpha, sz in self.bg_sparks:
            pulse = 0.5 + 0.5 * math.sin(t * 3.5 + bx)
            c_val = int(180 * pulse * alpha)
            cv2.circle(frame, (int(bx), int(by)), int(sz), (20, int(c_val * 0.7), c_val + 50), -1, cv2.LINE_AA)

        # 2. Estado Físico
        st = self.sim.get_dynamic_state(t, duration=16.0)

        # 3. Canvas Físico Hero (Y in [375, 1320])
        self._draw_thermal_ratchet_substrate(frame, t, st)
        self._draw_leidenfrost_droplet(frame, t, st)
        self._draw_vapor_cushion_and_streamlines(frame, t, st)
        self._draw_force_vectors_and_telemetry(frame, t, st)

        # 4. Tarjeta Técnica de Lubricación & Navier-Stokes (Y in [1340, 1485])
        self._draw_lubrication_card(frame, st)

        # 5. Tarjetas Superiores HUD de Telemetría (Y in [195, 360])
        self._draw_hud_telemetry_cards(frame, st)

        # 6. Hero Hook Titular (Y in [70, 165])
        if self.lang == "ES":
            hook_title = "¿POR QUÉ ESTA GOTA LEVITA Y SUBE CUESTAS?"
            hook_sub = "EFECTO LEIDENFROST & AUTOPROPULSIÓN TÉRMICA (1756 / 2006)"
        else:
            hook_title = "WHY WATER DROPLETS LEVITATE & CLIMB UPHILL"
            hook_sub = "LEIDENFROST EFFECT & THERMAL RATCHET PROPULSION"

        self.hud.draw_hero_hook(frame, line1=hook_title, line2=hook_sub, accent_color_hex="#FF9F1C")

        # 7. Subtítulos Narrativos (Y in [1520, 1700])
        title_sub, text_sub = self._get_narrative_subtitles(st["phase_key"])
        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=title_sub,
            explanation=text_sub,
            accent_color_hex="#FF9F1C"
        )

        return frame

    def _draw_thermal_ratchet_substrate(self, frame: np.ndarray, t: float, st: Dict[str, Any]):
        """Renderiza el substrato metálico de dientes de sierra al rojo vivo."""
        sy = self.base_surface_y
        tooth_w = 110.0
        tooth_h = 32.0

        # Rampa inclinada suave que simula escalada contra la gravedad (theta ~ 7°)
        incline_slope = -0.095

        # Puntos del perfil de dientes de sierra
        n_teeth = 12
        start_x = -60.0
        pts_ratchet = []
        pts_ratchet.append([0, 1320])

        for i in range(n_teeth):
            x0 = start_x + i * tooth_w
            y0 = sy + incline_slope * (x0 - self.cx)
            # Rampa inclinada suave (alpha ~ 11°)
            x1 = x0 + tooth_w
            y1 = y0 - tooth_h + incline_slope * tooth_w
            # Caída vertical abrupta (beta ~ 90°)
            y2 = y1 + tooth_h

            pts_ratchet.append([x0, y0])
            pts_ratchet.append([x1, y1])
            pts_ratchet.append([x1, y2])

        pts_ratchet.append([self.width, 1320])
        poly_ratchet = np.array(pts_ratchet, dtype=np.int32)

        # Relleno del cuerpo metálico con gradiente incandescente
        metal_overlay = np.zeros_like(frame)
        cv2.fillPoly(metal_overlay, [poly_ratchet], (18, 12, 35))

        # Resplandor incandescente superficial (calor radiante T_s = 320 °C)
        glow_poly = []
        for pt in pts_ratchet[1:-1]:
            glow_poly.append([pt[0], pt[1] + 16])
        if len(glow_poly) > 0:
            glow_poly_np = np.array([[pts_ratchet[1][0], 1320]] + glow_poly + [[pts_ratchet[-2][0], 1320]], dtype=np.int32)
            cv2.fillPoly(metal_overlay, [glow_poly_np], (30, 45, 95))

        # Líneas de contorno de los dientes al rojo vivo
        for i in range(1, len(pts_ratchet) - 2, 3):
            p0 = (int(pts_ratchet[i][0]), int(pts_ratchet[i][1]))
            p1 = (int(pts_ratchet[i+1][0]), int(pts_ratchet[i+1][1]))
            p2 = (int(pts_ratchet[i+2][0]), int(pts_ratchet[i+2][1]))

            # Diente brillante ámbar/plasma
            cv2.line(metal_overlay, p0, p1, (40, 160, 255), 4, cv2.LINE_AA)  # Rampa
            cv2.line(metal_overlay, p1, p2, (25, 80, 240), 3, cv2.LINE_AA)   # Cara vertical
            # Filo incandescente caliente
            cv2.circle(metal_overlay, p1, 4, (120, 230, 255), -1, cv2.LINE_AA)

        # Fusión aditiva del metal caliente
        cv2.add(frame, metal_overlay, dst=frame)

        # Cota de temperatura del substrato
        tag_x = int(self.cx + 260)
        tag_y = int(sy + 90)
        draw_latex(
            canvas_bgr=frame,
            latex_str=r"T_s = 320^\circ\mathrm{C}\ \gg T_L",
            x=tag_x,
            y=tag_y,
            fontsize=15,
            color="#FF9F1C",
            anchor="center",
            max_width=300
        )

    def _draw_leidenfrost_droplet(self, frame: np.ndarray, t: float, st: Dict[str, Any]):
        """Renderiza la gota de agua líquida suspendida, con translucidez y convección Marangoni."""
        # Centro de la gota (levita a altura h_vapor sobre la superficie)
        # La gota oscila suavemente en su posición de levitación
        dx = (st["x_travel_px"] - 300.0) * 0.45
        dx_cycle = math.sin(2.0 * math.pi * st["tau"]) * 22.0
        drop_x = self.cx + dx_cycle
        # Altura levitante sobre el diente central
        drop_y = self.base_surface_y - self.R_drop_px * 0.85 - 28.0

        # Deformación capilar por gravedad y tensión superficial (oblada en la base)
        rx = int(self.R_drop_px * 1.08)
        ry = int(self.R_drop_px * 0.92)

        # Capa translúcida de la gota
        drop_overlay = np.zeros_like(frame)

        # Resplandor exterior (glow bioluminiscente / condensación)
        cv2.ellipse(drop_overlay, (int(drop_x), int(drop_y)), (rx + 14, ry + 14), 0, 0, 360, (60, 40, 20), -1, cv2.LINE_AA)
        cv2.ellipse(drop_overlay, (int(drop_x), int(drop_y)), (rx + 6, ry + 6), 0, 0, 360, (140, 95, 30), -1, cv2.LINE_AA)

        # Masa líquida principal (Agua azul-cian brillante)
        cv2.ellipse(drop_overlay, (int(drop_x), int(drop_y)), (rx, ry), 0, 0, 360, (230, 180, 50), -1, cv2.LINE_AA)
        # Borde exterior reflectante
        cv2.ellipse(drop_overlay, (int(drop_x), int(drop_y)), (rx, ry), 0, 0, 360, (255, 235, 140), 2, cv2.LINE_AA)

        # Base aplanada por presión capilar de Young-Laplace
        base_w = int(rx * 0.82)
        base_y = int(drop_y + ry * 0.88)
        cv2.line(drop_overlay, (int(drop_x - base_w), base_y), (int(drop_x + base_w), base_y), (255, 250, 210), 3, cv2.LINE_AA)

        # Brillo especular superior tipo lente
        spec_x = int(drop_x - rx * 0.32)
        spec_y = int(drop_y - ry * 0.40)
        cv2.ellipse(drop_overlay, (spec_x, spec_y), (int(rx * 0.28), int(ry * 0.16)), -25, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)

        # Vórtices internos de recirculación de Marangoni (dual counter-rotating)
        for p in self.marangoni_particles:
            ang = p["angle"] + (t * p["speed"] * p["side"])
            rad = p["rad_frac"] * (rx * 0.75)
            # Centro del vórtice izquierdo o derecho
            v_cx = drop_x + p["side"] * (rx * 0.38)
            v_cy = drop_y + (ry * 0.12)
            px = int(v_cx + rad * 0.65 * math.cos(ang))
            py = int(v_cy + rad * 0.85 * math.sin(ang))

            cv2.circle(drop_overlay, (px, py), 2, (255, 210, 80), -1, cv2.LINE_AA)

        # Fusión alfa de la gota
        cv2.add(frame, drop_overlay, dst=frame)

        # Rótulo interior TeX: Convección Marangoni
        draw_latex(
            canvas_bgr=frame,
            latex_str=r"\mathrm{Marangoni}\ (\mathrm{Ma} \approx 4.8 \times 10^4)",
            x=int(drop_x),
            y=int(drop_y - 25),
            fontsize=13,
            color="#FFFFFF",
            anchor="center",
            max_width=320
        )

    def _draw_vapor_cushion_and_streamlines(self, frame: np.ndarray, t: float, st: Dict[str, Any]):
        """Renderiza el cojín de vapor continuo (film boiling) y las líneas de escape asimétricas."""
        drop_x = self.cx + math.sin(2.0 * math.pi * st["tau"]) * 22.0
        drop_y = self.base_surface_y - self.R_drop_px * 0.85 - 28.0
        base_y = self.base_surface_y - 28.0

        # Espesor microscópico del vapor (magnificado visualmente para claridad pedagógica)
        h_vis_px = 18.0

        # Colchón de vapor brillante entre la base de la gota y los dientes de metal
        vapor_overlay = np.zeros_like(frame)
        cv2.rectangle(
            vapor_overlay,
            (int(drop_x - 130), int(base_y - h_vis_px)),
            (int(drop_x + 130), int(base_y)),
            (40, 190, 255),
            -1
        )
        cv2.addWeighted(frame, 1.0, vapor_overlay, 0.45, 0.0, dst=frame)

        # Líneas de corriente del vapor de escape asimétrico (hacia la izquierda por la rampa)
        for s in self.vapor_streamlines:
            phase_t = (t * 2.8 + s["phase"]) % 1.0
            # Las partículas de vapor escapan preferentemente hacia la izquierda (X decreciente)
            vx = drop_x - (phase_t * 260.0) + s["x"] * 0.3
            vy = base_y - 8.0 + (math.sin(phase_t * math.pi) * 12.0)

            # Cola de la línea de corriente
            tail_x = vx + 16.0
            tail_y = vy
            alpha = math.sin(phase_t * math.pi)
            if alpha > 0.1:
                col = (int(50 * alpha), int(200 * alpha), int(255 * alpha))
                cv2.line(frame, (int(tail_x), int(tail_y)), (int(vx), int(vy)), col, 2, cv2.LINE_AA)
                cv2.circle(frame, (int(vx), int(vy)), 2, (200, 240, 255), -1, cv2.LINE_AA)

        # Micro-cota del espesor h_0 en espacio superior izquierdo despejado
        cota_x = int(drop_x - 210)
        cota_y = int(drop_y - 85.0)
        # Línea indicadora hacia el colchón de vapor
        cv2.line(frame, (cota_x + 30, cota_y + 16), (int(drop_x - 90), int(base_y - 12)), (100, 180, 220), 1, cv2.LINE_AA)
        cv2.circle(frame, (int(drop_x - 90), int(base_y - 12)), 2, (180, 220, 255), -1, cv2.LINE_AA)
        draw_latex(
            canvas_bgr=frame,
            latex_str=r"h_{\mathrm{vapor}} \approx 58\ \mu\mathrm{m}",
            x=cota_x,
            y=cota_y,
            fontsize=13,
            color="#38BDF8",
            anchor="center",
            max_width=240
        )

    def _draw_force_vectors_and_telemetry(self, frame: np.ndarray, t: float, st: Dict[str, Any]):
        """Renderiza los vectores de fuerza dinámicos: Sustentación, Propulsión y Peso sin solapamientos."""
        drop_x = self.cx + math.sin(2.0 * math.pi * st["tau"]) * 22.0
        drop_y = self.base_surface_y - self.R_drop_px * 0.85 - 28.0
        rx = int(self.R_drop_px * 1.08)
        ry = int(self.R_drop_px * 0.92)

        # Vector 1: Fuerza de sustentación del vapor F_lift (Emergiendo limpiamente sobre la cúspide)
        lift_start_y = int(drop_y - ry)
        lift_end_y = int(lift_start_y - 65)
        cv2.arrowedLine(
            frame,
            (int(drop_x), lift_start_y),
            (int(drop_x), lift_end_y),
            (80, 230, 255),
            3,
            cv2.LINE_AA,
            tipLength=0.25
        )
        draw_latex(
            canvas_bgr=frame,
            latex_str=r"\mathbf{F}_{\mathrm{lift}} = m g",
            x=int(drop_x),
            y=int(lift_end_y - 18),
            fontsize=14,
            color="#2DD4BF",
            anchor="center",
            max_width=240
        )

        # Vector 2: Fuerza de propulsión viscosa del trinquete F_prop (Hacia la derecha)
        prop_start_x = int(drop_x + rx * 0.70)
        prop_end_x = int(prop_start_x + 95)
        cv2.arrowedLine(
            frame,
            (prop_start_x, int(drop_y)),
            (prop_end_x, int(drop_y)),
            (40, 160, 255),
            3,
            cv2.LINE_AA,
            tipLength=0.25
        )
        draw_latex(
            canvas_bgr=frame,
            latex_str=r"\mathbf{F}_{\mathrm{prop}} = \int \tau_w\, dA",
            x=int(prop_end_x + 12),
            y=int(drop_y + 2),
            fontsize=13,
            color="#FF9F1C",
            anchor="left",
            max_width=240
        )

        # Vector 3: Peso gravitatorio m*g (A la izquierda en zona media despejada)
        grav_x = int(drop_x - rx - 55)
        grav_start_y = int(drop_y - 15)
        grav_end_y = int(drop_y + 55)
        cv2.arrowedLine(
            frame,
            (grav_x, grav_start_y),
            (grav_x, grav_end_y),
            (80, 80, 240),
            3,
            cv2.LINE_AA,
            tipLength=0.25
        )
        draw_latex(
            canvas_bgr=frame,
            latex_str=r"m\mathbf{g}",
            x=int(grav_x),
            y=int(grav_end_y + 18),
            fontsize=14,
            color="#FF3366",
            anchor="center",
            max_width=120
        )

    def _draw_lubrication_card(self, frame: np.ndarray, st: Dict[str, Any]):
        """Renderiza una tarjeta técnica esmerilada con la ecuación de lubricación y empuje."""
        box_x1, box_x2 = 100, 980
        box_y1, box_y2 = 1320, 1495
        card_w = box_x2 - box_x1
        card_h = box_y2 - box_y1

        draw_frosted_card(
            frame,
            x=box_x1,
            y=box_y1,
            width=card_w,
            height=card_h,
            corner_radius=16,
            border_color_hex="#FF9F1C",
            border_width=2
        )

        # Encabezado técnico TeX con espaciado explícito
        if self.lang == "ES":
            title_tag = r"\mathbf{MECANISMO\ DE\ LUBRICACI\acute{O}N\ Y\ RECTIFICACI\acute{O}N\ VISCOSA}"
        else:
            title_tag = r"\mathbf{LUBRICATION\ AND\ VISCOUS\ RECTIFICATION\ MODEL}"

        draw_latex(
            canvas_bgr=frame,
            latex_str=title_tag,
            x=int((box_x1 + box_x2) / 2),
            y=box_y1 + 24,
            fontsize=12,
            color="#FF9F1C",
            anchor="center",
            max_width=750
        )

        eq1 = r"h_0 \approx \left[ \frac{3 k_v \Delta T \mu_v R_0^4}{2 \rho_L \Delta h_{\mathrm{vap}} \rho_v g} \right]^{1/4} \approx 58\ \mu\mathrm{m}"
        eq2 = r"\mathbf{F}_{\mathrm{prop}} = \int \tau_w \, dA \approx 42\ \mu\mathrm{N}"

        draw_latex(canvas_bgr=frame, latex_str=eq1, x=box_x1 + 40, y=box_y1 + 68, fontsize=12, color="#FFFFFF", anchor="left", max_width=440)
        draw_latex(canvas_bgr=frame, latex_str=eq2, x=box_x2 - 40, y=box_y1 + 68, fontsize=13, color="#2DD4BF", anchor="right", max_width=380)

        # Métrica al pie de tarjeta con espaciado generoso
        if self.lang == "ES":
            summary_txt = r"\text{Ascenso cuesta arriba a } 12.5\ \mathrm{cm/s}\ \text{sin friccion solida ni contacto con el metal}"
        else:
            summary_txt = r"\text{Frictionless uphill climb at } 12.5\ \mathrm{cm/s}\ \text{powered purely by vapor thrust}"

        draw_latex(
            canvas_bgr=frame,
            latex_str=summary_txt,
            x=int((box_x1 + box_x2) / 2),
            y=box_y1 + 138,
            fontsize=11,
            color="#E2E8F0",
            anchor="center",
            max_width=800
        )

    def _draw_hud_telemetry_cards(self, frame: np.ndarray, st: Dict[str, Any]):
        """Renderiza las dos tarjetas HUD superiores de telemetría sin guiones bajos."""
        card_w = 460
        card_h = 165
        y_pos = 195

        # Tarjeta Izquierda: Termodinámica de Fase
        title_l = "Condiciones Térmicas" if self.lang == "ES" else "Thermal Conditions"
        subheat_str = r"220.0\ \mathrm{K}\ \text{(Sobrecalentamiento)}" if self.lang == "ES" else r"220.0\ \mathrm{K}\ \text{(Superheat)}"
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=y_pos,
            width=card_w,
            height=card_h,
            title=title_l,
            metrics=[
                (r"T_s", r"320.0^\circ\mathrm{C}\ (593.15\ \mathrm{K})"),
                (r"T_L", r"210.0^\circ\mathrm{C}\ \text{(Leidenfrost)}"),
                (r"\Delta T", subheat_str)
            ],
            accent_color_hex="#FF9F1C"
        )

        # Tarjeta Derecha: Dinámica y Lubricación
        title_r = "Dinámica y Lubricación" if self.lang == "ES" else "Dynamics & Lubrication"
        h_str = f"{st['h_microns']:.1f}" + r"\ \mu\mathrm{m}"
        f_str = f"{st['F_prop_uN']:.1f}" + r"\ \mu\mathrm{N}"
        v_str = f"{st['v_climb_cms']:.1f}" + r"\ \mathrm{cm/s}"

        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=560,
            y=y_pos,
            width=card_w,
            height=card_h,
            title=title_r,
            metrics=[
                (r"h_{\mathrm{vapor}}", h_str),
                (r"F_{\mathrm{prop}}", f_str),
                (r"v_{\mathrm{climb}}", v_str)
            ],
            accent_color_hex="#2DD4BF"
        )

    def _get_narrative_subtitles(self, phase: str) -> Tuple[str, str]:
        """Retorna el título y texto explicativo según la fase narrativa del bucle."""
        if self.lang == "ES":
            if phase == "PHASE_1_NUCLEATE_TO_LEIDENFROST":
                return (
                    "COLAPSO DE CONTACTO Y PUNTO DE LEIDENFROST",
                    "A temperaturas inferiores a 210 °C el agua hierve violentamente en contacto con el metal. Al superar T_L, se genera un colchón instantáneo de vapor aislante."
                )
            elif phase == "PHASE_2_VAPOR_LUBRICATION":
                return (
                    "LUBRICACIÓN DE NAVIER-STOKES Y FRICCIÓN CERO",
                    "La película de vapor de 58 micrones soporta el peso completo de la gota mediante presión hidrodinámica, reduciendo el coeficiente de rozamiento a casi cero."
                )
            elif phase == "PHASE_3_RATCHET_SELF_PROPULSION":
                return (
                    "AUTOPROPULSIÓN SOBRE TRINQUETE TÉRMICO",
                    "Los micro-dientes de sierra asimétricos rectifican la salida del vapor hacia la izquierda. El arrastre viscoso resultante empuja la gota hacia adelante."
                )
            else:
                return (
                    "CONVECCIÓN MARANGONI Y ASCENSO CONTRA GRAVEDAD",
                    "El gradiente térmico induce vórtices toroidales internos. La fuerza propulsora supera la gravedad, permitiendo a la gota subir rampas inclinadas sin motor."
                )
        else:
            if phase == "PHASE_1_NUCLEATE_TO_LEIDENFROST":
                return (
                    "BOILING CRISIS & THE LEIDENFROST POINT",
                    "Below 210 °C liquid violently boils on contact. Above the Leidenfrost threshold T_L, an insulating vapor cushion instantly levitates the droplet."
                )
            elif phase == "PHASE_2_VAPOR_LUBRICATION":
                return (
                    "NAVIER-STOKES LUBRICATION & ZERO CONTACT",
                    "The 58-micron micro-layer sustains the entire droplet weight through hydrodynamic vapor pressure, reducing solid surface friction to virtually zero."
                )
            elif phase == "PHASE_3_RATCHET_SELF_PROPULSION":
                return (
                    "ASYMMETRIC THERMAL RATCHET RECTIFICATION",
                    "Sawtooth micro-teeth force the escaping vapor to eject preferentially backward. Viscous shear stress propels the droplet forward like a rocket."
                )
            else:
                return (
                    "MARANGONI CONVECTION & GRAVITY-DEFYING CLIMB",
                    "Internal thermal gradients drive dual toroidal vortices. Net propulsive thrust exceeds gravity, letting the droplet climb uphill without moving parts."
                )


def render_leidenfrost_video(
    output_mp4: str,
    audio_wav: Optional[str] = None,
    duration: float = 16.0,
    fps: int = 60,
    lang: str = "ES",
    hero_capture_path: Optional[str] = None
):
    """
    Renderiza el video vertical maestro (9:16 UHD 1080x1920 @ 60 FPS) mediante tubería FFmpeg directa.
    """
    width = 1080
    height = 1920
    total_frames = int(duration * fps)

    renderer = MasterLeidenfrostRenderer(width=width, height=height, fps=fps, lang=lang)
    Path(output_mp4).parent.mkdir(parents=True, exist_ok=True)

    # 1. Exportar captura Hero y certificar layout por Visión Artificial
    if hero_capture_path:
        hero_frame = renderer.render_frame(6.5)
        Path(hero_capture_path).parent.mkdir(parents=True, exist_ok=True)
        cards = [
            (60, 195, 460, 165),
            (560, 195, 460, 165),
            (60, 1520, 960, 180),
            (100, 1335, 880, 160)
        ]
        assert_frame_layout(hero_frame, name=f"hero_leidenfrost_{lang.lower()}", cards=cards)
        cv2.imwrite(hero_capture_path, hero_frame)
        print(f"[OK] Captura Hero 9:16 exportada y certificada por Visión Artificial: {hero_capture_path}")

    # 2. Comando FFmpeg con tubería de memoria cruda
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
