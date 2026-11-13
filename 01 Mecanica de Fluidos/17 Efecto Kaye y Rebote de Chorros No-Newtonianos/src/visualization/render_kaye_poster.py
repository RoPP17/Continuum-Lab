"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Kaye y Rebote de Chorros No-Newtonianos
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_kaye_poster.py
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
from src.physics.kaye_sim import KayeSim, KayeParameters


def render_kaye_poster(output_path: str, width: int = 1920, height: int = 1080):
    """
    Renders the panoramic 16:9 scientific poster for the Kaye Effect & Leaping Liquid Jet.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = KayeSim()
    m = sim.get_summary_metrics()
    theme = THEME_SOLAR

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    c_amber = hex_to_bgr(theme.primary_accent_hex)       # #FF9F1C
    c_plasma = hex_to_bgr(theme.secondary_accent_hex)     # #FF3366
    c_gold = (36, 191, 251)                               # #FBBF24
    c_white = (255, 255, 255)

    # 1. Header Banner
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 01\ MEC\acute{A}NICA\ DE\ FLUIDOS\ //\ EFECTO\ KAYE}",
        x=80,
        y=50,
        fontsize=12,
        color="#FF9F1C",
        anchor="mid_left"
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{REBOTE\ DE\ CHORROS\ NO-NEWTONIANOS\ Y\ CATAPULTA\ POR\ CIZALLA\ EXTREMA}",
        x=80,
        y=85,
        fontsize=16,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1760
    )

    cv2.line(poster, (80, 110), (1840, 110), (255, 159, 28), 2, cv2.LINE_AA)

    # 2. Main Visual Panel (Center-Left: Experimental Apparatus & Leaping Arc)
    draw_frosted_card(
        poster, x=80, y=135, width=1020, height=885,
        corner_radius=16, border_color_hex="#FF9F1C", border_width=2, opacity=0.88, card_bg_rgb=(20, 14, 26)
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{SIMULACI\acute{O}N\ DEL\ CHORRO\ SALTADOR}",
        x=110, y=170, fontsize=14, color="#FF9F1C", anchor="mid_left"
    )

    # Draw mini apparatus on the panel
    app_ox = 340.0
    app_oy = 230.0
    dish_y = 820.0

    # Nozzle
    cv2.rectangle(poster, (int(app_ox - 18), int(app_oy)), (int(app_ox + 18), int(app_oy + 30)), (60, 50, 75), -1)
    cv2.rectangle(poster, (int(app_ox - 18), int(app_oy)), (int(app_ox + 18), int(app_oy + 30)), (190, 180, 210), 2)

    # Falling vertical stream
    for y_step in range(int(app_oy + 30), int(dish_y), 4):
        cv2.line(poster, (int(app_ox - 4), y_step), (int(app_ox + 4), y_step), (30, 140, 255), 2)
        cv2.line(poster, (int(app_ox), y_step), (int(app_ox), y_step), (255, 255, 255), 1)

    # Dish
    dish_poly = np.array([
        [int(app_ox - 220), int(dish_y)],
        [int(app_ox - 180), int(dish_y + 90)],
        [int(app_ox + 600), int(dish_y + 90)],
        [int(app_ox + 640), int(dish_y)]
    ], dtype=np.int32)
    cv2.fillPoly(poster, [dish_poly], (30, 24, 40))
    cv2.polylines(poster, [dish_poly], True, (80, 70, 95), 2)
    cv2.line(poster, (int(app_ox - 220), int(dish_y)), (int(app_ox + 640), int(dish_y)), (50, 180, 255), 3)

    # Parabolic Leaping Jet
    arc_w = 420.0
    arc_h = 390.0
    arc_pts = []
    for s_step in np.linspace(0.0, 1.0, 100):
        x_pt = int(app_ox + 15 + s_step * arc_w)
        y_pt = int(dish_y - 4.0 * arc_h * s_step * (1.0 - s_step))
        arc_pts.append([x_pt, y_pt])

    pts_parabola = np.array(arc_pts, dtype=np.int32)
    cv2.polylines(poster, [pts_parabola], False, (40, 100, 255), 10, cv2.LINE_AA)
    cv2.polylines(poster, [pts_parabola], False, (40, 190, 255), 4, cv2.LINE_AA)
    cv2.polylines(poster, [pts_parabola], False, (255, 255, 255), 1, cv2.LINE_AA)

    # Callouts on poster with clean spacing (Zero overlaps)
    draw_latex(poster, r"v_{\mathrm{impact}} = 2.18\ \mathrm{m/s}", x=115, y=app_oy + 120, fontsize=12, color="#FF9F1C", anchor="mid_left")
    draw_latex(poster, r"H = 220\ \mathrm{mm}", x=115, y=app_oy + 155, fontsize=11, color="#FFFFFF", anchor="mid_left")

    draw_latex(poster, r"\theta_{\mathrm{leap}} = 54.0^\circ,\quad v_{\mathrm{leap}} = 1.91\ \mathrm{m/s}", x=app_ox + 100, y=dish_y - 430, fontsize=13, color="#FBBF24", anchor="mid_left")
    draw_latex(poster, r"h_{\mathrm{max}} = 122\ \mathrm{mm},\quad R = 355\ \mathrm{mm}", x=app_ox + 100, y=dish_y - 390, fontsize=12, color="#FFFFFF", anchor="mid_left")

    # 3. Right Panel: Scientific Theory & Rheology (X: 1140, Y: 135, W: 700, H: 885)
    draw_frosted_card(
        poster, x=1140, y=135, width=700, height=885,
        corner_radius=16, border_color_hex="#FBBF24", border_width=2, opacity=0.88, card_bg_rgb=(20, 14, 26)
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{FUNDAMENTOS\ REOL\acute{O}GICOS\ (VERSLUIS\ 2006)}",
        x=1170, y=170, fontsize=14, color="#FBBF24", anchor="mid_left"
    )

    theory_rows = [
        (r"\mathbf{1.\ Ley\ de\ Potencia\ Ostwald-de\ Waele:}", r"\tau = K \dot{\gamma}^n,\quad \eta(\dot{\gamma}) = K \dot{\gamma}^{n-1}"),
        (r"\mathbf{2.\ \acute{I}ndice\ de\ Flujo\ Pseudopl\acute{a}stico:}", rf"n = {m['flow_index_n']:.2f} < 1\quad (\mathrm{{Adelgazante}})"),
        (r"\mathbf{3.\ Tasa\ de\ Cizalla\ en\ Hoyuelo:}", rf"\dot{{\gamma}} = \frac{{v_{{\mathrm{{impact}}}}}}{{\delta_{{\mathrm{{slip}}}}}} = {m['gamma_dot_s_inv']:,.0f}\ \mathrm{{s^{{-1}}}}"),
        (r"\mathbf{4.\ Colapso\ de\ Viscosidad\ en\ Capa\ Slip:}", rf"\eta_0 = 4.50\ \mathrm{{Pa\cdot s}} \to \eta_{{\mathrm{{slip}}}} = {m['eta_slip_pa_s']:.3f}\ \mathrm{{Pa\cdot s}}\ (-118\times)"),
        (r"\mathbf{5.\ Pel\acute{\imath}cula\ Microsc\acute{o}pica\ de\ Aire:}", rf"\delta_{{\mathrm{{air}}}} = {m['delta_air_um']:.1f}\ \mu\mathrm{{m}}\quad (\mathrm{{Impide\ coalescencia}})"),
        (r"\mathbf{6.\ Cohesi\acute{o}n\ El\acute{a}stica\ de\ Chorro:}", rf"\mathrm{{De}} = \lambda \dot{{\epsilon}} = {m['deborah_number']:.0f} \gg 1\quad (\mathrm{{Evita\ rotura\ capilar}})"),
    ]

    r_y = 230
    for title_tex, eq_tex in theory_rows:
        draw_latex(poster, latex_str=title_tex, x=1170, y=r_y, fontsize=12, color="#FF9F1C", anchor="mid_left", max_width=640)
        draw_latex(poster, latex_str=eq_tex, x=1190, y=r_y + 32, fontsize=12, color="#FFFFFF", anchor="mid_left", max_width=640)
        r_y += 85

    # Footer note
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ OPEN-SOURCE\ SIMULATION\ SUITE\ //\ GITHUB:\ RoPP17/Continuum-Lab}",
        x=960,
        y=1050,
        fontsize=10,
        color="#887799",
        anchor="center"
    )

    cv2.imwrite(output_path, poster)
    print(f"[OK] Póster 16:9 generado exitosamente: {output_path}")
    return output_path
