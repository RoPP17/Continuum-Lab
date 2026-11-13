"""
Continuum Lab // 01 Mecánica de Fluidos: Gotas Caminantes y Ondas Piloto de Couder
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_couder_poster.py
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
from src.physics.couder_sim import CouderWalkerSim


def render_couder_poster(output_path: str, width: int = 1920, height: int = 1080):
    """Renders the panoramic 16:9 scientific poster for Couder Walking Droplets & Hydrodynamic Quantum Analogs."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = CouderWalkerSim()
    theme = THEME_OCEANIC

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Header Banner
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 01\ MEC\acute{A}NICA\ DE\ FLUIDOS}",
        x=80,
        y=70,
        fontsize=13,
        color="#2DD4BF",
        anchor="mid_left",
        max_width=1600
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{AN\acute{A}LOGOS\ CU\acute{A}NTICOS\ HIDRODIN\acute{A}MICOS\ Y\ ONDAS\ PILOTO\ DE\ COUDER}",
        x=80,
        y=115,
        fontsize=16,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1600
    )

    # 2. Technical Card Left: Theoretical Hydrodynamic Foundations (width = 580)
    draw_frosted_card(poster, x=80, y=180, width=580, height=840, corner_radius=16, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{CAMPO\ ONDULATORIO\ COLECTIVO\ (BESSEL\ J_0)}", 110, 225, 12, "#2DD4BF", "mid_left", max_width=520)
    draw_latex(poster, r"h(\mathbf{x}, t) = A_F \sum_{n} J_0(k_F |\mathbf{x} - \mathbf{x}_p(t_n)|) e^{-\frac{t - t_n}{\tau_M}} \cos[\omega_F (t - t_n)]", 110, 280, 11, "#FFFFFF", "mid_left", max_width=520)

    draw_latex(poster, r"\mathbf{RELACI\acute{O}N\ DE\ DISPERSI\acute{O}N\ DE\ FARADAY}", 110, 360, 12, "#2DD4BF", "mid_left", max_width=520)
    draw_latex(poster, r"\omega_F^2 = \left(g k_F + \frac{\sigma}{\rho} k_F^3\right) \tanh(k_F h_0), \quad \omega_F = \frac{\omega_0}{2}", 110, 415, 12, "#FFFFFF", "mid_left", max_width=520)

    draw_latex(poster, r"\mathbf{PAR\acute{A}METRO\ DE\ MEMORIA\ Y\ TIEMPO\ DE\ VIDA}", 110, 495, 12, "#2DD4BF", "mid_left", max_width=520)
    draw_latex(poster, r"M = \frac{1}{1 - \gamma / \gamma_F} = 66.7, \qquad \tau_M = \frac{T_F}{\pi (1 - \gamma / \gamma_F)} \approx 0.53\ \mathrm{s}", 110, 545, 12, "#38BDF8", "mid_left", max_width=520)
    draw_latex(poster, r"k_F = 1322.4\ \mathrm{rad/m}, \qquad \lambda_F = \frac{2\pi}{k_F} = 4.75\ \mathrm{mm}", 110, 600, 12, "#FFFFFF", "mid_left", max_width=520)

    draw_latex(poster, r"\mathbf{DIN\acute{A}MICA\ HORIZONTAL\ DE\ LA\ GOTA\ (BUSH\ 2015)}", 110, 680, 12, "#2DD4BF", "mid_left", max_width=520)
    draw_latex(poster, r"m \ddot{\mathbf{x}}_p + D \dot{\mathbf{x}}_p = - m g \nabla h(\mathbf{x}_p, t)", 110, 730, 13, "#FFFFFF", "mid_left", max_width=520)

    draw_latex(poster, r"\mathbf{CUANTIZACI\acute{O}N\ ORBITAL\ DE\ BOHR-SOMMERFELD}", 110, 810, 12, "#2DD4BF", "mid_left", max_width=520)
    draw_latex(poster, r"\oint \mathbf{p} \cdot d\mathbf{x} = n h_{\mathrm{eff}}, \qquad R_n = \frac{j_{1,n}}{k_F} \Rightarrow R_1 \approx 3.8\ \mathrm{mm},\ R_2 \approx 6.4\ \mathrm{mm}", 110, 860, 12, "#FFFFFF", "mid_left", max_width=520)

    # 3. Center/Right Canvas: Visual Representation of the Bath, Waves, and Quantized Orbits
    cx = 1270
    cy = 580
    r_bath = 360

    # Shaker outer ring
    cv2.circle(poster, (cx, cy), r_bath + 30, (24, 30, 44), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_bath + 30, (60, 75, 95), 2, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_bath + 10, (16, 22, 34), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_bath + 10, (45, 212, 191), 1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_bath, (8, 16, 28), -1, lineType=cv2.LINE_AA)

    # Draw quantized orbits
    r1_px = int(sim.quantized_radii[0] * 1e3 * 9.0)
    r2_px = int(sim.quantized_radii[1] * 1e3 * 9.0)
    c_shell = (250, 139, 167)  # Lavender

    cv2.circle(poster, (cx, cy), r1_px, (c_shell[0] // 3, c_shell[1] // 3, c_shell[2] // 3), 2, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r1_px, c_shell, 1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r2_px, (c_shell[0] // 3, c_shell[1] // 3, c_shell[2] // 3), 2, lineType=cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r2_px, c_shell, 1, lineType=cv2.LINE_AA)

    # Draw droplet on n=1 orbit
    ang = math.pi * 0.35
    dx = int(cx + r1_px * math.cos(ang))
    dy = int(cy + r1_px * math.sin(ang))

    # Draw multiple concentric Faraday standing wave rings
    for kr in range(1, 10):
        w_rad = int(kr * 34)
        w_alpha = max(0.08, 0.85 - kr * 0.08)
        w_col = (int(191 * w_alpha), int(212 * w_alpha), int(45 * w_alpha))
        cv2.circle(poster, (dx, dy), w_rad, w_col, 1, lineType=cv2.LINE_AA)

    # Droplet glow and body
    cv2.circle(poster, (dx, dy), 26, (36, 191, 251), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (dx, dy), 16, (60, 210, 255), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (dx, dy), 10, (255, 235, 170), -1, lineType=cv2.LINE_AA)
    cv2.circle(poster, (dx - 2, dy - 2), 3, (255, 255, 255), -1, lineType=cv2.LINE_AA)

    cv2.imwrite(output_path, poster)
    print(f"[OK] Scientific poster rendered: {output_path}")
    return output_path
