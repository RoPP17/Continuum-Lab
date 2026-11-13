"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Coandă y Adherencia de Flujo Curvo
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_coanda_poster.py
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
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr
)
from src.physics.coanda_sim import CoandaSim, CoandaParameters


def render_coanda_poster(output_path: str, width: int = 1920, height: int = 1080):
    """
    Renders the panoramic 16:9 scientific poster for the Coandă Effect & Curved Wall Jet Deflection.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = CoandaSim()
    theme = THEME_SOLAR

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Header Banner
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 01\ MEC\acute{A}NICA\ DE\ FLUIDOS}",
        x=80,
        y=70,
        fontsize=13,
        color="#FF9F1C",
        anchor="mid_left",
        max_width=1600
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{EL\ EFECTO\ COAND\check{A}\ Y\ LA\ ADHERENCIA\ DE\ CHORROS\ A\ SUPERFICIES\ CURVAS}",
        x=80,
        y=115,
        fontsize=16,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1600
    )

    # 2. Technical Card Left: Theoretical & Mathematical Foundations (width = 620)
    draw_frosted_card(poster, x=80, y=180, width=620, height=840, corner_radius=16, border_color_hex="#FF9F1C")
    draw_latex(poster, r"\mathbf{EQUILIBRIO\ RADIAL\ DE\ CANTIDAD\ DE\ MOVIMIENTO}", 110, 225, 12, "#FF9F1C", "mid_left", max_width=560)
    draw_latex(poster, r"\frac{\partial p}{\partial n} = \frac{\rho u^2(s, n)}{R(s) + n}, \qquad \Delta p_{\mathrm{pared}} = - \int_0^\infty \frac{\rho u^2}{R + n} dn < 0", 110, 280, 11, "#FFFFFF", "mid_left", max_width=560)

    draw_latex(poster, r"\mathbf{DEPRESI\acute{O}N\ SUBAUTMOSF\acute{E}RICA\ EN\ EL\ LABIO\ (NEWMAN\ 1961)}", 110, 360, 12, "#FF9F1C", "mid_left", max_width=560)
    draw_latex(poster, r"\Delta p_{\mathrm{wall}, 0} \approx - \alpha \frac{\rho U_0^2 b_0}{R} \approx -1{,}240\ \mathrm{Pa}, \quad C_p = \frac{\Delta p}{\frac{1}{2}\rho U_0^2} \approx -1.95", 110, 415, 11, "#FFFFFF", "mid_left", max_width=560)

    draw_latex(poster, r"\mathbf{CRECIMIENTO\ DEL\ CHORRO\ PARIETAL\ Y\ DESPRENDIMIENTO}", 110, 495, 12, "#FF9F1C", "mid_left", max_width=560)
    draw_latex(poster, r"b(s) = b_0 \left(1 + C_b \frac{s}{b_0}\right), \quad U_m(s) = \frac{U_0}{\sqrt{1 + C_u \frac{s}{b_0}}}, \quad \theta_{\mathrm{sep}} \approx 84.5^\circ", 110, 545, 11, "#FF3366", "mid_left", max_width=560)
    draw_latex(poster, r"\mathrm{Re}_{b0} = \frac{U_0 b_0}{\nu} = 32{,}285 \quad (\text{Régimen plenamente turbulento})", 110, 600, 11, "#FFFFFF", "mid_left", max_width=560)

    draw_latex(poster, r"\mathbf{SUSTENTACI\acute{O}N\ Y\ FUERZAS\ DE\ REACCI\acute{O}N\ AERODIN\acute{A}MICAS}", 110, 680, 12, "#FF9F1C", "mid_left", max_width=560)
    draw_latex(poster, r"F_L = \dot{m} U_{\mathrm{exit}} \sin\theta_d = \rho b_0 W U_0 U_{\mathrm{exit}} \sin\theta_d \approx 48.6\ \mathrm{N/m}", 110, 730, 12, "#FFFFFF", "mid_left", max_width=560)
    draw_latex(poster, r"F_D = \dot{m} \left(U_0 - U_{\mathrm{exit}} \cos\theta_d\right) \approx 39.2\ \mathrm{N/m}", 110, 785, 12, "#FFFFFF", "mid_left", max_width=560)

    draw_latex(poster, r"\mathbf{APLICACIONES\ EN\ INGENIER\acute{I}A\ Y\ AERON\acute{A}UTICA}", 110, 865, 12, "#FF9F1C", "mid_left", max_width=560)
    draw_latex(poster, r"\text{Upper Surface Blowing (Boeing YC-14), Colas NOTAR, Difusores F1 y Dyson}", 110, 915, 11, "#FDE047", "mid_left", max_width=560)

    # 3. Center/Right Canvas: Visual Representation of Cylinder & Deflected Jet
    cx = 1320
    cy = 600
    r_cyl = 230
    scale = r_cyl / sim.r  # px/m

    # Outer cylinder rim
    cv2.circle(poster, (cx, cy), r_cyl + 8, (36, 42, 56), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_cyl + 8, (80, 95, 120), 1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_cyl, (20, 24, 32), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_cyl, (255, 159, 28), 2, lineType=cv2.LINE_AA)

    # Center axle
    cv2.circle(poster, (cx, cy), 35, (48, 58, 76), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), 35, (255, 159, 28), 2, lineType=cv2.LINE_AA)

    # Streamlines at steady state (theta = 84.5 deg)
    th_max = math.radians(84.5)
    for n_frac in [0.05, 0.25, 0.50, 0.75, 1.05]:
        n_off = n_frac * sim.b_0
        pts = sim.compute_streamline(n_off, th_max, num_pts=70)
        # Clip inflow to avoid overlap with left theoretical card (x_min = -0.28 m)
        pts = [p for p in pts if p[0] >= -0.28]
        s_pts = [(int(cx + p[0] * scale), int(cy - p[1] * scale)) for p in pts]
        c_line = (36, 175, 255) if n_frac > 0.8 else ((255, 120, 36) if n_frac < 0.2 else (255, 220, 100))
        for j in range(len(s_pts) - 1):
            cv2.line(poster, s_pts[j], s_pts[j + 1], c_line, 2, lineType=cv2.LINE_AA)

    # Suction pocket callout
    draw_latex(poster, r"\Delta p < 0\ \text{(Bolsillo de Succión)}", cx + 80, cy - r_cyl - 50, 13, "#FF3366", "mid_left")
    draw_latex(poster, r"\vec{F}_L\ \text{(Sustentación Reacción)}", cx - 40, cy - r_cyl + 60, 14, "#2DD4BF", "mid_right")
    cv2.arrowedLine(poster, (cx, cy), (cx, cy - 140), (45, 212, 191), 3, tipLength=0.25, line_type=cv2.LINE_AA)

    cv2.imwrite(output_path, poster)
    print(f"[OK] Coanda scientific poster generated: {output_path}")
    return output_path


if __name__ == "__main__":
    test_poster = r"C:\Users\andre\OneDrive\Desktop\Continuum Lab\RENDERS\32 Efecto Coanda y Adherencia de Flujo Curvo\extra\capturas\coanda_poster.png"
    render_coanda_poster(test_poster)
