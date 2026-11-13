"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Rosensweig y Ferrofluidos
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_rosensweig_poster.py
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
from src.physics.rosensweig_sim import RosensweigSim


def render_rosensweig_poster(output_path: str, width: int = 1920, height: int = 1080):
    """Renders the panoramic 16:9 scientific poster for Rosensweig Instability & Ferrohydrodynamics."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = RosensweigSim()
    theme = THEME_OCEANIC

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Header
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 01\ MEC\acute{A}NICA\ DE\ FLUIDOS}",
        x=80,
        y=75,
        fontsize=14,
        color="#2DD4BF",
        anchor="mid_left",
        max_width=1760
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{INESTABILIDAD\ DE\ ROSENSWEIG\ Y\ CELOS\acute{I}A\ HEXAGONAL\ EN\ FERROFLUIDOS}",
        x=80,
        y=125,
        fontsize=21,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1760
    )

    # 2. Technical Card Left: Theoretical Formulation (width = 560)
    draw_frosted_card(poster, x=80, y=180, width=560, height=840, corner_radius=16, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{ACOPLAMIENTO\ NAVIER-STOKES\ +\ MAXWELL}", 110, 225, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\rho \left(\frac{\partial \mathbf{u}}{\partial t} + \mathbf{u}\cdot\nabla\mathbf{u}\right) = -\nabla p + \mu \nabla^2\mathbf{u} + \rho \mathbf{g} + \mu_0 (\mathbf{M}\cdot\nabla)\mathbf{H}", 110, 280, 11, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{RELACI\acute{O}N\ DE\ DISPERSI\acute{O}N\ (COWLEY\ y\ ROSENSWEIG\ 1967)}", 110, 360, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\omega^2(k) = g k + \frac{\gamma}{\rho} k^3 - \frac{\mu_0 M^2}{\rho \left(1 + \frac{1}{\mu_r}\right)} k^2", 110, 415, 13, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{MAGNITUDES\ CR\acute{I}TICAS\ DE\ BIFURCACI\acute{O}N}", 110, 495, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"B_c = \frac{\mu_r}{\chi} \sqrt{2 \mu_0 \left(1 + \frac{1}{\mu_r}\right) \sqrt{\rho g \gamma}} = 12.15\ \mathrm{mT}", 110, 545, 12, "#38BDF8", "mid_left", max_width=500)
    draw_latex(poster, r"k_c = \sqrt{\frac{\rho g}{\gamma}} = 653.8\ \mathrm{rad/m}, \qquad \lambda_c = \frac{2\pi}{k_c} = 9.69\ \mathrm{mm}", 110, 600, 12, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{CONDICI\acute{O}N\ DE\ CONTORNO\ DE\ YOUNG-LAPLACE}", 110, 680, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\Delta p_{\mathrm{mag}} = \frac{1}{2}\mu_0 M_n^2 = \gamma (\nabla\cdot\mathbf{n}) + \rho g \eta", 110, 730, 13, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{AUTO-ORGANIZACI\acute{O}N\ HEXAGONAL}", 110, 810, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\eta(\mathbf{r}) = A \sum_{i=1}^3 \cos(\mathbf{k}_i \cdot \mathbf{r}), \quad |\mathbf{k}_i| = k_c, \quad \sum \mathbf{k}_i = \mathbf{0}", 110, 860, 12, "#FFFFFF", "mid_left", max_width=500)

    # 3. Center Canvas: 3D Visualization of the Hexagonal Spikes Array
    cx = 1260
    cy = 580
    rx = 520
    ry = 260

    # Solenoid coil
    cv2.ellipse(poster, (cx, cy + 50), (rx + 70, ry + 35), 0, 0, 360, (20, 28, 42), 16, lineType=cv2.LINE_AA)
    cv2.ellipse(poster, (cx, cy + 50), (rx + 70, ry + 35), 0, 0, 180, (40, 110, 195), 8, lineType=cv2.LINE_AA)

    # Petri dish base
    cv2.ellipse(poster, (cx, cy + 20), (rx + 15, ry + 10), 0, 0, 180, (50, 65, 85), 6, lineType=cv2.LINE_AA)
    cv2.ellipse(poster, (cx, cy), (rx, ry), 0, 0, 360, (12, 16, 26), -1, lineType=cv2.LINE_AA)
    cv2.ellipse(poster, (cx, cy), (int(rx * 0.94), int(ry * 0.94)), 0, 0, 360, (6, 10, 18), -1, lineType=cv2.LINE_AA)

    # Draw hexagonal spikes on poster
    spikes = sim.get_spike_lattice_positions(1.4 * sim.B_c)
    spikes.sort(key=lambda s: s["y"])
    scale_px_mm_poster = rx / (sim.r_pool * 1e3)

    c_teal = hex_to_bgr("#2DD4BF")
    c_blue = hex_to_bgr("#38BDF8")

    for s in spikes:
        px = int(cx + s["x"] * 1e3 * scale_px_mm_poster)
        py = int(cy + (s["y"] * 1e3 * scale_px_mm_poster) * (ry / rx))
        h_px = int((s["height"] * 1e3) * scale_px_mm_poster * 1.6)

        tx = px
        ty = py - h_px
        r_base = 22
        r_base_y = int(r_base * (ry / rx))

        poly = np.array([[px - r_base, py], [tx, ty], [px + r_base, py], [px, py + r_base_y]], dtype=np.int32)
        cv2.fillPoly(poster, [poly], (10, 14, 22), lineType=cv2.LINE_AA)

        # Specular ridge
        ridge = np.array([[px - 7, py], [tx, ty], [px, py]], dtype=np.int32)
        cv2.fillPoly(poster, [ridge], (38, 55, 75), lineType=cv2.LINE_AA)
        cv2.line(poster, (px, py), (tx, ty), (75, 110, 145), 2, lineType=cv2.LINE_AA)

        # Apex glow
        cv2.circle(poster, (tx, ty), 4, c_teal, -1, lineType=cv2.LINE_AA)
        cv2.circle(poster, (tx, ty), 9, c_blue, 1, lineType=cv2.LINE_AA)

    # Ambient Magnetic Flux Streamlines
    for a in np.linspace(-math.pi * 0.8, -math.pi * 0.2, 7):
        bx = int(cx + rx * 0.7 * math.cos(a))
        by = int(cy + ry * 0.7 * math.sin(a))
        cv2.line(poster, (bx, by), (bx, by - 220), (35, 75, 95), 1, lineType=cv2.LINE_AA)
        cv2.arrowedLine(poster, (bx, by - 200), (bx, by - 225), c_teal, 2, tipLength=0.35)

    # 4. Floating Callouts on Poster
    draw_latex(poster, r"\mathbf{L\acute{I}NEAS\ DE\ FLUJO\ MAGN\acute{E}TICO\ B}", cx - 220, cy - 250, 11, "#2DD4BF", "mid_left", max_width=350)
    draw_latex(poster, r"\mathbf{PICO\ CONO\ DE\ TAYLOR\ FERROHIDRODIN\acute{A}MICO}", cx + 60, cy - 180, 11, "#38BDF8", "mid_left", max_width=400)
    draw_latex(poster, r"\mathbf{SOLENOIDE\ DE\ EXCITACI\acute{O}N}", cx + 240, cy + 180, 11, "#F59E0B", "mid_left", max_width=350)

    cv2.imwrite(output_path, poster)
    print(f"[OK] Scientific Poster saved: {output_path}")
    return output_path
