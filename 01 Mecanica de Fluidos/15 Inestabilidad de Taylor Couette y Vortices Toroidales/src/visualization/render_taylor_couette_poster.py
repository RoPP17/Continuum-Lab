"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Taylor-Couette
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_taylor_couette_poster.py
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
    THEME_OCEANIC,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr
)
from src.physics.taylor_couette_sim import TaylorCouetteSim, TaylorCouetteParameters


def render_taylor_couette_poster(output_path: str, width: int = 1920, height: int = 1080):
    """
    Renders the panoramic 16:9 scientific poster for Taylor-Couette Flow & Toroidal Vortices.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = TaylorCouetteSim()
    theme = THEME_OCEANIC

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    c_teal = hex_to_bgr(theme.primary_accent_hex)
    c_azure = hex_to_bgr(theme.secondary_accent_hex)
    c_coral = (94, 63, 244)

    # 1. Header Banner
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 01\ MEC\acute{A}NICA\ DE\ FLUIDOS\ //\ ESTABILIDAD\ HIDRODIN\acute{A}MICA}",
        x=80,
        y=65,
        fontsize=12,
        color="#2DD4BF",
        anchor="mid_left",
        max_width=1600
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{INESTABILIDAD\ DE\ TAYLOR-COUETTE\ (1923)}",
        x=80,
        y=102,
        fontsize=16,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1600
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{Bifurcaci\acute{o}n\ Centr\acute{i}fuga\ y\ V\acute{o}rtices\ Toroidales\ Contrarrotantes\ en\ Espacio\ Anular}",
        x=80,
        y=138,
        fontsize=12,
        color="#38BDF8",
        anchor="mid_left",
        max_width=1600
    )

    # 2. Technical Card Left: Theoretical & Mathematical Foundations (width = 640)
    draw_frosted_card(poster, x=80, y=175, width=640, height=845, corner_radius=16, border_color_hex="#2DD4BF")

    draw_latex(poster, r"\mathbf{1.\ FLUJO\ BASE\ DE\ COUETTE\ CIRCULAR\ (CCF)}", 110, 220, 12, "#2DD4BF", "mid_left", max_width=580)
    draw_latex(poster, r"v_{\theta,0}(r) = A r + \frac{B}{r}, \quad A = -\Omega_1 \frac{\eta^2}{1-\eta^2}, \quad B = \Omega_1 \frac{R_1^2}{1-\eta^2}", 110, 270, 11, "#FFFFFF", "mid_left", max_width=580)
    draw_latex(poster, r"\eta = \frac{R_1}{R_2} = 0.850, \quad d = R_2 - R_1 = 15.0\ \mathrm{mm}, \quad \Omega_1 = 38.0\ \mathrm{rad/s}", 110, 315, 11, "#94A3B8", "mid_left", max_width=580)

    draw_latex(poster, r"\mathbf{2.\ CRITERIO\ CENTR\acute{I}FUGO\ DE\ RAYLEIGH\ (1916)}", 110, 380, 12, "#2DD4BF", "mid_left", max_width=580)
    draw_latex(poster, r"\Phi(r) = \frac{1}{r^3}\frac{d}{dr}\left[(r v_\theta)^2\right] = \frac{4A}{r^2}(Ar^2 + B) < 0 \quad (\forall\ r \in [R_1, R_2])", 110, 430, 11, "#F43F5E", "mid_left", max_width=580)
    draw_latex(poster, r"\text{El momento angular decrece hacia el exterior} \Rightarrow \text{Inestabilidad centrifuga}", 110, 470, 10, "#CBD5E1", "mid_left", max_width=580)

    draw_latex(poster, r"\mathbf{3.\ N\acute{U}MERO\ DE\ TAYLOR\ Y\ BIFURCACI\acute{O}N\ SUPERCR\acute{I}TICA}", 110, 535, 12, "#2DD4BF", "mid_left", max_width=580)
    draw_latex(poster, r"Ta = \frac{\Omega_1^2 R_1 d^3}{\nu^2} = 4{,}142 > Ta_c = 1{,}708 \quad (\text{Bifurcacion Pitchfork/Hopf})", 110, 585, 11, "#38BDF8", "mid_left", max_width=580)
    draw_latex(poster, r"\epsilon = \frac{Ta - Ta_c}{Ta_c} \approx 1.425 \Rightarrow \text{Regimen plenamente supercritico}", 110, 625, 11, "#FFFFFF", "mid_left", max_width=580)

    draw_latex(poster, r"\mathbf{4.\ CINEM\acute{A}TICA\ DE\ LOS\ V\acute{O}RTICES\ TOROIDALES\ (TVF)}", 110, 690, 12, "#2DD4BF", "mid_left", max_width=580)
    draw_latex(poster, r"\psi(r, z) = \psi_0 \sin\left(\frac{\pi(r - R_1)}{d}\right) \cos\left(k_z z\right), \quad \lambda_z = 2d = 30.0\ \mathrm{mm}", 110, 740, 11, "#FFFFFF", "mid_left", max_width=580)
    draw_latex(poster, r"u_r = \frac{k_z}{r} \psi_0 \sin\left(\frac{\pi\xi}{d}\right)\sin(k_z z), \quad u_z = \frac{\pi}{r d}\psi_0 \cos\left(\frac{\pi\xi}{d}\right)\cos(k_z z)", 110, 790, 10, "#CBD5E1", "mid_left", max_width=580)

    draw_latex(poster, r"\mathbf{5.\ TRANSICI\acute{O}N\ A\ FLUJO\ ONDULADO\ (WAVY\ VORTEX\ FLOW)}", 110, 855, 12, "#2DD4BF", "mid_left", max_width=580)
    draw_latex(poster, r"z_{\mathrm{eff}} = z - A_w \cos\left(m\theta - \omega_w t\right), \quad m = 4\ \text{ondas azimutales viajeras}", 110, 905, 11, "#FDE047", "mid_left", max_width=580)
    draw_latex(poster, r"\text{Ondulación helicoidal tridimensional que transporta vorticidad radial y axial}", 110, 945, 10, "#94A3B8", "mid_left", max_width=580)

    # 3. Center/Right Canvas: Meridional (r, z) and 3D Annular Visualization
    # Panel A: Meridional plane slice
    card_m_x = 760
    card_m_y = 175
    card_m_w = 480
    card_m_h = 845
    draw_frosted_card(poster, card_m_x, card_m_y, card_m_w, card_m_h, corner_radius=16, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{CELDAS\ TOROIDALES\ APILADAS\ (PLANO\ r-z)}", card_m_x + 30, card_m_y + 35, 12, "#2DD4BF", "mid_left", max_width=420)

    # Render stacked vortex rolls in poster
    slice_x0 = card_m_x + 60
    slice_x1 = card_m_x + card_m_w - 60
    slice_w = slice_x1 - slice_x0
    slice_y0 = card_m_y + 70
    slice_y1 = card_m_y + card_m_h - 60
    slice_h = slice_y1 - slice_y0

    cv2.line(poster, (slice_x0, slice_y0), (slice_x0, slice_y1), c_teal, 3)
    cv2.line(poster, (slice_x1, slice_y0), (slice_x1, slice_y1), (200, 215, 230), 3)

    draw_latex(poster, r"R_1\ (\mathrm{Rotor})", slice_x0 - 10, slice_y1 + 25, 11, "#2DD4BF", "mid_left")
    draw_latex(poster, r"R_2\ (\mathrm{Fijo})", slice_x1 - 10, slice_y1 + 25, 11, "#CBD5E1", "mid_left")

    num_rolls = 8
    roll_h = slice_h / num_rolls
    for k in range(num_rolls):
        cy_k = slice_y0 + (k + 0.5) * roll_h
        cx_k = (slice_x0 + slice_x1) * 0.5
        is_cw = (k % 2 == 1)
        col = c_coral if is_cw else c_teal

        for rad_f in [0.4, 0.7, 0.95]:
            ew = int((slice_w * 0.42) * rad_f)
            eh = int((roll_h * 0.42) * rad_f)
            cv2.ellipse(poster, (int(cx_k), int(cy_k)), (ew, eh), 0, 0, 360, col, 1, cv2.LINE_AA)
        cv2.circle(poster, (int(cx_k), int(cy_k)), 4, col, -1, cv2.LINE_AA)

        # Inflow / Outflow markers
        if k < num_rolls - 1:
            y_junc = int(slice_y0 + (k + 1) * roll_h)
            if k % 2 == 0:
                cv2.arrowedLine(poster, (slice_x0 + 15, y_junc), (slice_x1 - 15, y_junc), (80, 80, 255), 2, tipLength=0.2)
            else:
                cv2.arrowedLine(poster, (slice_x1 - 15, y_junc), (slice_x0 + 15, y_junc), (255, 220, 80), 2, tipLength=0.2)

    # Panel B: 3D Annular Cutaway
    card_3d_x = 1280
    card_3d_y = 175
    card_3d_w = 560
    card_3d_h = 845
    draw_frosted_card(poster, card_3d_x, card_3d_y, card_3d_w, card_3d_h, corner_radius=16, border_color_hex="#38BDF8")
    draw_latex(poster, r"\mathbf{RECONSTRUCCI\acute{O}N\ 3D\ ANULAR\ (WAVY\ VORTEX)}", card_3d_x + 30, card_3d_y + 35, 12, "#38BDF8", "mid_left", max_width=500)

    cx_3d = card_3d_x + card_3d_w // 2
    y3d_top = card_3d_y + 140
    y3d_bot = card_3d_y + card_3d_h - 90
    h3d = y3d_bot - y3d_top

    r_in = 80
    r_out = 190
    tilt = 0.28

    # Outer glass envelope
    cv2.line(poster, (cx_3d - r_out, y3d_top), (cx_3d - r_out, y3d_bot), (90, 120, 150), 1, cv2.LINE_AA)
    cv2.line(poster, (cx_3d + r_out, y3d_top), (cx_3d + r_out, y3d_bot), (90, 120, 150), 1, cv2.LINE_AA)

    # Stacked 3D wavy toroidal rings
    for r_idx in range(num_rolls):
        cy_r = y3d_top + (r_idx + 0.5) * (h3d / num_rolls)
        is_cw = (r_idx % 2 == 1)
        col = c_coral if is_cw else c_teal

        angles = np.linspace(0.0, math.pi, 50)
        pts = []
        for ang in angles:
            w_disp = 8.0 * math.sin(4 * ang)
            rx = cx_3d + (r_out + r_in) * 0.5 * math.cos(ang)
            ry = cy_r + (r_out + r_in) * 0.5 * tilt * math.sin(ang) + w_disp
            pts.append((int(rx), int(ry)))
        for i in range(len(pts) - 1):
            cv2.line(poster, pts[i], pts[i + 1], col, 2, cv2.LINE_AA)

    # Rotor Shaft
    for xo in range(-r_in, r_in + 1, 2):
        illum = math.sqrt(max(0.0, 1.0 - (xo / r_in) ** 2))
        cv2.line(poster, (cx_3d + xo, y3d_top), (cx_3d + xo, y3d_bot), (int(25 + 75 * illum), int(45 + 95 * illum), int(40 + 85 * illum)), 2)

    cv2.ellipse(poster, (cx_3d, y3d_top), (r_in, int(r_in * tilt)), 0, 0, 360, c_teal, 2, cv2.LINE_AA)
    cv2.ellipse(poster, (cx_3d, y3d_top), (r_out, int(r_out * tilt)), 0, 0, 360, (140, 170, 200), 2, cv2.LINE_AA)

    draw_latex(poster, r"m = 4\ \text{ondas azimutales en rotación}", cx_3d - 120, y3d_bot + 40, 12, "#38BDF8", "mid_left")

    cv2.imwrite(output_path, poster)
    print(f"[OK] Taylor-Couette scientific poster written: {output_path}")
    return output_path


if __name__ == "__main__":
    test_out = r"C:\Users\andre\OneDrive\Desktop\Continuum Lab\RENDERS\33 Inestabilidad de Taylor Couette y Vortices Toroidales\extra\capturas\taylor_couette_poster.png"
    render_taylor_couette_poster(test_out)
