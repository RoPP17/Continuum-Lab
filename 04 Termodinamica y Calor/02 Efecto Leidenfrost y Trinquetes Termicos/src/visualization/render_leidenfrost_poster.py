"""
Continuum Lab // 04 Termodinámica y Calor: Efecto Leidenfrost y Trinquetes Térmicos
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_leidenfrost_poster.py
"""

import os
import sys
from pathlib import Path
import math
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

from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex
)
from src.physics.leidenfrost_sim import LeidenfrostSim


def render_leidenfrost_poster(output_path: str, width: int = 1920, height: int = 1080):
    """Renderiza el póster panorámico 16:9 del Efecto Leidenfrost y Trinquetes Térmicos."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = LeidenfrostSim()
    theme = THEME_SOLAR

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Header Editorial Bounded
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 04\ TERMODIN\acute{A}MICA\ Y\ CALOR}",
        x=80,
        y=75,
        fontsize=14,
        color="#FF9F1C",
        anchor="mid_left",
        max_width=1760
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{EFECTO\ LEIDENFROST\ Y\ AUTOPROPULSI\acute{O}N\ SOBRE\ TRINQUETES\ T\acute{E}RMICOS}",
        x=80,
        y=125,
        fontsize=21,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1760
    )

    # 2. Tarjeta Técnica Izquierda: Fundamentos y Lubricación (x in [80, 640] -> width = 560)
    draw_frosted_card(poster, x=80, y=180, width=560, height=840, corner_radius=16, border_color_hex="#FF9F1C")
    draw_latex(poster, r"\mathbf{MODELO\ DE\ LUBRICACI\acute{O}N\ Y\ COJ\acute{I}N\ DE\ VAPOR}", 110, 225, 12, "#FF9F1C", "mid_left", max_width=500)
    draw_latex(poster, r"h_0 = \left[ \frac{3 k_v \Delta T \mu_v R_0^4}{2 \rho_L \Delta h_{\mathrm{vap}} \rho_v g} \right]^{1/4} \approx 58\ \mu\mathrm{m}", 110, 280, 13, "#FFFFFF", "mid_left", max_width=500)
    draw_latex(poster, r"\Delta T = T_s - T_{\mathrm{sat}} = 220\ \mathrm{K} \quad (T_s = 320^\circ\mathrm{C} > T_L)", 110, 335, 12, "#FF3366", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Condici\acute{o}n\ de\ Leidenfrost\ (1756):}", 110, 395, 12, "#FFFBEB", "mid_left", max_width=500)
    draw_latex(poster, r"T_L \approx 210^\circ\mathrm{C} \quad (\mathrm{Transici\acute{o}n\ a\ Ebullici\acute{o}n\ en\ Pel\acute{i}cula})", 110, 440, 12, "#CBD5E1", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Fuerza\ de\ Propulsi\acute{o}n\ por\ Trinquete\ Asim\acute{e}trico:}", 110, 500, 12, "#FFFBEB", "mid_left", max_width=500)
    draw_latex(poster, r"\mathbf{F}_{\mathrm{prop}} = \int_{A_b} \tau_w \, dA = \int \mu_v \left.\frac{\partial u}{\partial z}\right|_h dA \approx 42\ \mu\mathrm{N}", 110, 545, 12, "#FF9F1C", "mid_left", max_width=500)
    draw_latex(poster, r"\mathbf{F}_{\mathrm{lift}} = \int [p(r) - p_a]\, dA = m g \approx 230\ \mu\mathrm{N}", 110, 595, 12, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{\acute{A}ngulo\ M\acute{a}ximo\ de\ Escalada\ Desafiando\ la\ Gravedad:}", 110, 655, 12, "#FFFBEB", "mid_left", max_width=500)
    draw_latex(poster, r"\theta_{\mathrm{max}} = \arcsin\left(\frac{F_{\mathrm{prop}}}{m g}\right) \approx 10.5^\circ \quad (v_{\mathrm{term}} \approx 12.5\ \mathrm{cm/s})", 110, 700, 12, "#2DD4BF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Convecci\acute{o}n\ Termocapilar\ de\ Marangoni:}", 110, 760, 12, "#FFFBEB", "mid_left", max_width=500)
    draw_latex(poster, r"\mathrm{Ma} = \frac{|\frac{d\gamma}{dT}| \Delta T_{\mathrm{drop}} R_0}{\mu_L \alpha_L} \approx 4.8 \times 10^4 \gg 1", 110, 805, 12, "#E2E8F0", "mid_left", max_width=500)
    draw_latex(poster, r"\mathbf{N\acute{u}mero\ de\ Bond\ y\ Morfolog\acute{i}a:}", 110, 865, 12, "#FFFBEB", "mid_left", max_width=500)
    draw_latex(poster, r"\mathrm{Bo} = \frac{\rho_L g R_0^2}{\gamma} \approx 0.517 < 1 \quad (\mathrm{Gota\ Cuasi-Esf\acute{e}rica})", 110, 910, 12, "#38BDF8", "mid_left", max_width=500)

    # 3. Canvas Central Derecho: Ilustración y Diagrama de Fuerzas (X in [670, 1850], width = 1180)
    draw_frosted_card(poster, x=670, y=180, width=1180, height=840, corner_radius=16, border_color_hex="#FF3366")
    draw_latex(poster, r"\mathbf{MEC\acute{A}NICA\ DE\ AUTOPROPULSI\acute{O}N:\ DIENTES\ DE\ SIERRA\ \to\ FLUJO\ RECTIFICADO\ \to\ EMPUJE}", 710, 225, 13, "#FF9F1C", "mid_left", max_width=1100)

    # 3 Sub-tarjetas
    draw_frosted_card(poster, x=710, y=265, width=350, height=130, corner_radius=10, border_color_hex="#FF9F1C")
    draw_latex(poster, r"\mathbf{Etapa\ 1:\ Coj\acute{i}n\ Aislante}", 730, 295, 11, "#FF9F1C", "mid_left", max_width=310)
    draw_latex(poster, r"T_s > T_L \to \mathrm{Barrera\ de\ vapor}", 730, 335, 10, "#E2E8F0", "mid_left", max_width=310)
    draw_latex(poster, r"k_v \ll k_L \to \mathrm{Evaporaci\acute{o}n\ lenta}", 730, 365, 10, "#94A3B8", "mid_left", max_width=310)

    draw_frosted_card(poster, x=1085, y=265, width=350, height=130, corner_radius=10, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{Etapa\ 2:\ Rectificaci\acute{o}n\ Viscosa}", 1105, 295, 11, "#2DD4BF", "mid_left", max_width=310)
    draw_latex(poster, r"\mathrm{Escape\ preferente\ por\ rampa}", 1105, 335, 10, "#E2E8F0", "mid_left", max_width=310)
    draw_latex(poster, r"\tau_w = \mu_v \frac{u}{h} \to \mathrm{Empuje\ neto}", 1105, 365, 10, "#94A3B8", "mid_left", max_width=310)

    draw_frosted_card(poster, x=1460, y=265, width=350, height=130, corner_radius=10, border_color_hex="#FF3366")
    draw_latex(poster, r"\mathbf{Etapa\ 3:\ Escalada\ Mec\acute{a}nica}", 1480, 295, 11, "#FF3366", "mid_left", max_width=310)
    draw_latex(poster, r"F_{\mathrm{prop}} > m g \sin\theta \to \mathrm{Ascenso}", 1480, 335, 10, "#E2E8F0", "mid_left", max_width=310)
    draw_latex(poster, r"\mathrm{Fricci\acute{o}n\ s\acute{o}lida\ nula\ (\mu \approx 0)}", 1480, 365, 10, "#94A3B8", "mid_left", max_width=310)

    # Esquema visual de la gota y el trinquete en el área principal derecha
    diag_cx = 1260
    diag_cy = 660

    # Dientes de trinquete en el póster
    tw = 140
    th = 40
    ratchet_pts = [[690, 880]]
    for i in range(8):
        x0 = 700 + i * tw
        y0 = 740 - i * 12
        x1 = x0 + tw
        y1 = y0 - th - 12
        y2 = y1 + th
        ratchet_pts.append([x0, y0])
        ratchet_pts.append([x1, y1])
        ratchet_pts.append([x1, y2])
    ratchet_pts.append([1830, 880])
    cv2.fillPoly(poster, [np.array(ratchet_pts, dtype=np.int32)], (25, 20, 50))
    for i in range(1, len(ratchet_pts) - 2, 3):
        cv2.line(poster, tuple(ratchet_pts[i]), tuple(ratchet_pts[i+1]), (40, 160, 255), 3, cv2.LINE_AA)
        cv2.line(poster, tuple(ratchet_pts[i+1]), tuple(ratchet_pts[i+2]), (30, 80, 240), 2, cv2.LINE_AA)

    # Gota central levitando
    cv2.ellipse(poster, (diag_cx, diag_cy), (130, 110), 0, 0, 360, (230, 180, 50), -1, cv2.LINE_AA)
    cv2.ellipse(poster, (diag_cx, diag_cy), (130, 110), 0, 0, 360, (255, 235, 140), 2, cv2.LINE_AA)
    cv2.ellipse(poster, (diag_cx - 40, diag_cy - 40), (35, 20), -25, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)

    # Vectores de fuerza
    cv2.arrowedLine(poster, (diag_cx, diag_cy), (diag_cx + 140, diag_cy), (40, 160, 255), 3, cv2.LINE_AA, tipLength=0.2)
    draw_latex(poster, r"\mathbf{F}_{\mathrm{prop}}", diag_cx + 155, diag_cy + 4, 13, "#FF9F1C", "mid_left", max_width=150)

    cv2.arrowedLine(poster, (diag_cx, diag_cy), (diag_cx, diag_cy - 120), (80, 230, 255), 3, cv2.LINE_AA, tipLength=0.2)
    draw_latex(poster, r"\mathbf{F}_{\mathrm{lift}} = m g", diag_cx + 10, diag_cy - 135, 13, "#2DD4BF", "mid_left", max_width=180)

    cv2.imwrite(output_path, poster)
    print(f"[OK] Póster científico 16:9 exportado exitosamente: {output_path}")
