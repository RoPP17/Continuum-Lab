"""
Continuum Lab // 01 Mecanica de Fluidos: 19 Efecto Marangoni y Lagrimas de Vino
Post-Flight Architectural Poster 16:9 (1920x1080)
File: src/visualization/render_marangoni_poster.py
"""

import sys
from pathlib import Path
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
    draw_latex,
    hex_to_bgr
)
from src.physics.marangoni_sim import MarangoniSim


def render_marangoni_poster(output_path: str):
    """
    Renders a 16:9 1080p architectural poster illustrating the physical mechanics
    of solutocapillary Marangoni climbing, thin-film lubrication, and tear pinch-off.
    """
    w, h = 1920, 1080
    sim = MarangoniSim()
    m = sim.get_summary_metrics()

    poster = np.zeros((h, w, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=THEME_SOLAR, center_y_ratio=0.50)

    # Ambient deep wine gradient overlay
    overlay = np.zeros_like(poster)
    for y in range(h):
        alpha = 0.35 * (1.0 - abs(y - 540) / 540.0)
        overlay[y, :] = (int(25 * alpha), int(10 * alpha), int(35 * alpha))
    cv2.add(poster, overlay, dst=poster)

    # -------------------------------------------------------------
    # 1. Physical Apparatus: Crystal Wine Glass Cross-Section
    # -------------------------------------------------------------
    # Glass center at (540, 560)
    cx, cy = 540, 560
    glass_w = 260
    glass_h = 380

    # Draw wine glass outline (Left and Right curved walls)
    pts_left = []
    pts_right = []
    for y_rel in np.linspace(-glass_h // 2, glass_h // 2, 80):
        # Parabolic cup curvature
        norm_y = (y_rel + glass_h // 2) / glass_h
        curv = 1.0 - 0.45 * np.cos(norm_y * np.pi)
        xl = int(cx - (glass_w // 2) * curv)
        xr = int(cx + (glass_w // 2) * curv)
        yp = int(cy + y_rel)
        pts_left.append((xl, yp))
        pts_right.append((xr, yp))

    # Glass stem and base
    cv2.line(poster, (cx, cy + glass_h // 2), (cx, cy + glass_h // 2 + 130), (140, 155, 175), 4, cv2.LINE_AA)
    cv2.ellipse(poster, (cx, cy + glass_h // 2 + 130), (110, 18), 0, 0, 360, (140, 155, 175), 3, cv2.LINE_AA)
    cv2.ellipse(poster, (cx, cy + glass_h // 2 + 130), (106, 15), 0, 0, 360, (80, 95, 115), -1)

    # Bulk Wine Pool in bowl (y from cy + 20 to cy + glass_h // 2)
    wine_poly = [(cx, cy + 30)]
    for pt in pts_left:
        if pt[1] >= cy + 30:
            wine_poly.append(pt)
    for pt in reversed(pts_right):
        if pt[1] >= cy + 30:
            wine_poly.append(pt)

    cv2.fillPoly(poster, [np.array(wine_poly, dtype=np.int32)], (35, 18, 120))  # Deep Ruby BGR
    # Wine surface meniscus
    cv2.ellipse(poster, (cx, cy + 30), (int(glass_w * 0.44), 16), 0, 0, 360, (55, 35, 175), -1)
    cv2.ellipse(poster, (cx, cy + 30), (int(glass_w * 0.44), 16), 0, 0, 360, (120, 85, 230), 2, cv2.LINE_AA)

    # Glass walls reflection
    pts_left_arr = np.array(pts_left, dtype=np.int32)
    pts_right_arr = np.array(pts_right, dtype=np.int32)
    cv2.polylines(poster, [pts_left_arr], False, (180, 195, 215), 2, cv2.LINE_AA)
    cv2.polylines(poster, [pts_right_arr], False, (180, 195, 215), 2, cv2.LINE_AA)

    # Climbing Film & Tears along Left Wall
    y_meniscus = cy + 30
    y_ridge = cy - 130
    cv2.line(poster, (pts_left[25][0] + 5, y_meniscus), (pts_left[10][0] + 5, y_ridge), (70, 50, 220), 6, cv2.LINE_AA)
    cv2.line(poster, (pts_right[25][0] - 5, y_meniscus), (pts_right[10][0] - 5, y_ridge), (70, 50, 220), 6, cv2.LINE_AA)

    # Marangoni Traction Arrows pointing UP
    for arr_y in [cy - 20, cy - 70, cy - 110]:
        cv2.arrowedLine(poster, (pts_left[20][0] + 16, arr_y + 18), (pts_left[20][0] + 16, arr_y - 14), (28, 159, 255), 2, tipLength=0.4)
        cv2.arrowedLine(poster, (pts_right[20][0] - 16, arr_y + 18), (pts_right[20][0] - 16, arr_y - 14), (28, 159, 255), 2, tipLength=0.4)

    # Wine tears droplets falling down
    for t_y in [cy - 50, cy + 10]:
        cv2.circle(poster, (pts_left[20][0] + 8, t_y), 6, (90, 60, 240), -1)
        cv2.circle(poster, (pts_left[20][0] + 8, t_y), 7, (220, 200, 255), 1, cv2.LINE_AA)
        cv2.arrowedLine(poster, (pts_left[20][0] + 8, t_y - 12), (pts_left[20][0] + 8, t_y + 12), (180, 140, 255), 1, tipLength=0.4)

    # Inset Callouts
    draw_latex(poster, r"$\mathbf{Tracci\acute{o}n\ Marangoni}\ \tau_M = \nabla_s \gamma$", cx - 180, cy - 150, fontsize=12, color="#FF9F1C", anchor="top_right")
    draw_latex(poster, r"$\mathbf{L\acute{a}grimas\ Capilares}\ \lambda_c = 6.4\ \mathrm{mm}$", cx - 180, cy - 30, fontsize=12, color="#FB7185", anchor="top_right")
    draw_latex(poster, r"$\mathbf{Evaporaci\acute{o}n}\ J_e(C_2H_5OH)$", cx, cy - 180, fontsize=13, color="#38BDF8", anchor="mid_center")

    # -------------------------------------------------------------
    # 2. Hero Header Card & Title Block
    # -------------------------------------------------------------
    draw_frosted_card(poster, x=60, y=50, width=1800, height=110, corner_radius=12, border_color_hex="#E11D48", border_width=1, opacity=0.92)
    draw_latex(poster, r"\mathbf{CONTINUUM\ LAB\ //\ MEC\acute{A}NICA\ DE\ FLUIDOS:\ EFECTO\ MARANGONI}", 90, 80, fontsize=16, color="#FB7185", anchor="mid_left")
    draw_latex(poster, r"\mathbf{El\ Motor\ Capilar\ del\ Vino:\ Ascenso\ Solutal\ y\ Formaci\acute{o}n\ de\ L\acute{a}grimas}", 90, 122, fontsize=13, color="#FFFFFF", anchor="mid_left")

    # -------------------------------------------------------------
    # 3. Analytical Formulation Cards on the Right (x=1120 to 1860)
    # -------------------------------------------------------------
    # Card 1: Ecuaciones Gobernantes de Lubricación
    draw_frosted_card(poster, x=1120, y=190, width=740, height=410, corner_radius=12, border_color_hex="#FF9F1C", border_width=1, opacity=0.90)
    draw_latex(poster, r"\mathbf{ECUACIONES\ GOBERNANTES\ (LUBRICACI\acute{O}N\ Y\ TENSI\acute{O}N)}", 1150, 225, fontsize=14, color="#FF9F1C", anchor="mid_left")
    
    eqs = [
        (r"1.\ Balance\ de\ Esfuerzo\ Tangencial:", r"\left.\mu \frac{\partial u}{\partial y}\right|_{y=h} = \tau_M = \frac{d\gamma}{dz} = \left|\frac{\partial \gamma}{\partial c}\right| \frac{dc}{dz}"),
        (r"2.\ Perfil\ de\ Velocidad\ u(y):", r"u(y) = \frac{\tau_M}{\mu} y - \frac{\rho g}{\mu}\left(h y - \frac{y^2}{2}\right)"),
        (r"3.\ Caudal\ Volum\acute{e}trico\ Trepador\ q:", r"q(h) = \int_0^h u(y) dy = \frac{\tau_M h^2}{2\mu} - \frac{\rho g h^3}{3\mu} > 0"),
        (r"4.\ Espesor\ Cr\acute{i}tico\ de\ Ascenso\ h_c:", r"h_c = \frac{3\tau_M}{2\rho g} \approx 60.6\ \mu\mathrm{m} \quad (h_0 < h_c \Rightarrow \mathrm{Ascenso})"),
        (r"5.\ Inestabilidad\ Capilar\ (Troian\ 1989):", r"\lambda_c = 2\pi \sqrt{\frac{\gamma h_{\mathrm{ridge}}}{3\tau_M}} \approx 6.4\ \mathrm{mm} \quad (\sim 32\ \mathrm{l\acute{a}grimas})")
    ]
    for idx, (lbl, form) in enumerate(eqs):
        y_pos = 265 + idx * 64
        draw_latex(poster, lbl, 1150, y_pos, fontsize=11, color="#E2E8F0", anchor="mid_left")
        draw_latex(poster, form, 1150, y_pos + 26, fontsize=12, color="#FFD166", anchor="mid_left")

    # Card 2: Dimensionless Numbers & Telemetry
    draw_frosted_card(poster, x=1120, y=630, width=740, height=380, corner_radius=12, border_color_hex="#FB7185", border_width=1, opacity=0.90)
    draw_latex(poster, r"\mathbf{N\acute{U}MEROS\ ADIMENSIONALES\ Y\ TELEMETR\acute{I}A\ DE\ BENCHMARK}", 1150, 665, fontsize=14, color="#FB7185", anchor="mid_left")

    metrics_poster = [
        (r"N\acute{u}mero\ de\ Marangoni\ (Ma):", rf"{m['marangoni_number']:,.0f}", r"Ma = \frac{\Delta \gamma L}{\mu D} \gg 1\ (\mathrm{Advecci\acute{o}n\ Domina})"),
        (r"N\acute{u}mero\ Capilar\ (Ca):", rf"{m['capillary_number']:.2e}", r"Ca = \mu u_{\mathrm{surf}} / \gamma \ll 1"),
        (r"N\acute{u}mero\ de\ Bond\ en\ Film\ (Bo):", rf"{m['bond_number_film']:.2e}", r"Bo = \rho g h_0^2 / \gamma \ll 1\ (\mathrm{Tensi\acute{o}n\ >\ Gravedad})"),
        (r"Esfuerzo\ Cortante\ \tau_M:", rf"{m['tau_marangoni_pa']:.3f}\ \mathrm{{Pa}}", r"\tau_M = \Delta \gamma / L_{\mathrm{climb}}"),
        (r"Velocidad\ Superficial\ u_{\mathrm{surf}}:", rf"{m['u_surface_mm_s']:.1f}\ \mathrm{{mm/s}}", r"u_{\mathrm{surf}} = \frac{\tau_M h_0}{\mu} - \frac{\rho g h_0^2}{2\mu}"),
        (r"Velocidad\ Descenso\ L\acute{a}grima:", rf"{m['v_tear_descent_mm_s']:.1f}\ \mathrm{{mm/s}}", r"v_{\mathrm{tear}} = \rho g R_{\mathrm{drop}}^2 / (8\mu)")
    ]
    for idx, (name, val, formula) in enumerate(metrics_poster):
        y_pos = 705 + idx * 46
        draw_latex(poster, name, 1150, y_pos, fontsize=11, color="#E2E8F0", anchor="mid_left")
        draw_latex(poster, val, 1470, y_pos, fontsize=12, color="#38BDF8", anchor="mid_left")
        draw_latex(poster, formula, 1610, y_pos, fontsize=10, color="#94A3B8", anchor="mid_left")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_path, poster)
    print(f"[OK] Poster cientifico 16:9 renderizado: {output_path}")


if __name__ == "__main__":
    render_marangoni_poster("test_marangoni_poster.png")
    import os
    if os.path.exists("test_marangoni_poster.png"):
        os.remove("test_marangoni_poster.png")
