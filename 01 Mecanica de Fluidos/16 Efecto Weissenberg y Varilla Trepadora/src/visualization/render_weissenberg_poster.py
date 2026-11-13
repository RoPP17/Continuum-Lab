"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Weissenberg y Varilla Trepadora
Póster Científico 16:9 UHD (1920x1080)
File: src/visualization/render_weissenberg_poster.py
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
from src.physics.weissenberg_sim import WeissenbergSim, WeissenbergParameters


def render_weissenberg_poster(output_path: str, width: int = 1920, height: int = 1080):
    """
    Renders the panoramic 16:9 scientific poster for the Weissenberg Effect & Rod-Climbing Flow.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = WeissenbergSim()
    metrics = sim.get_summary_metrics()
    theme = THEME_OCEANIC

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    c_teal = hex_to_bgr(theme.primary_accent_hex)       # #2DD4BF
    c_azure = hex_to_bgr(theme.secondary_accent_hex)     # #38BDF8
    c_coral = (94, 63, 244)                             # #F43F5E BGR
    c_gold = (102, 209, 255)                            # #FFD166 BGR
    c_white = (255, 255, 255)

    # 1. Header Banner
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 01\ MEC\acute{A}NICA\ DE\ FLUIDOS\ //\ REOLOG\acute{I}A\ VISCOEL\acute{A}STICA}",
        x=80,
        y=65,
        fontsize=12,
        color="#2DD4BF",
        anchor="mid_left",
        max_width=1600
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{EL\ EFECTO\ WEISSENBERG:\ TREPADO\ DE\ VARILLA\ Y\ TENSI\acute{O}N\ NORMAL}",
        x=80,
        y=112,
        fontsize=24,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1600
    )

    # 2. Main Column Left: Newton vs Weissenberg Comparison Cards
    # Card 1: Newtonian Inertial Depression (X: 80, Y: 170, W: 520, H: 410)
    draw_frosted_card(
        poster, x=80, y=170, width=540, height=410,
        corner_radius=12, border_color_hex="#38BDF8", border_width=1, opacity=0.88, card_bg_rgb=(10, 24, 38)
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{I.\ FLUIDO\ NEWTONIANO:\ V\acute{O}RTICE\ INERCIAL}",
        x=110, y=210, fontsize=14, color="#38BDF8", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"-\frac{v_\theta^2}{r} = -\frac{1}{\rho}\frac{\partial p}{\partial r} \Rightarrow \frac{dh}{dr} > 0",
        x=110, y=260, fontsize=12, color="#FFFFFF", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"h_{\mathrm{Newton}}(r) = -\frac{\Omega_1^2 R_1^4}{2 g r^2}",
        x=110, y=305, fontsize=13, color="#FFD166", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"\mathrm{Fuerza\ centr\acute{\imath}fuga\ expulsa\ el\ fluido\ hacia\ el\ exterior,}",
        x=110, y=355, fontsize=10, color="#CBD5E1", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"\mathrm{formando\ una\ depresi\acute{o}n\ parab\acute{o}lica\ central\ }(h_{\mathrm{dip}} = -2.6\ \mathrm{mm}).",
        x=110, y=385, fontsize=10, color="#CBD5E1", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"N_1 \equiv 0 \quad (\mathrm{Tensiones\ normales\ nulas\ en\ fluidos\ newtonianos})",
        x=110, y=430, fontsize=11, color="#F43F5E", anchor="mid_left", max_width=480
    )

    # Card 2: Viscoelastic Hoop Strangulation (X: 80, Y: 605, W: 540, H: 410)
    draw_frosted_card(
        poster, x=80, y=605, width=540, height=410,
        corner_radius=12, border_color_hex="#2DD4BF", border_width=1, opacity=0.88, card_bg_rgb=(10, 24, 38)
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{II.\ FLUIDO\ POLIM\acute{E}RICO:\ ESTRANGULAMIENTO\ EL\acute{A}STICO}",
        x=110, y=645, fontsize=14, color="#2DD4BF", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"N_1(r) = \tau_{\theta\theta} - \tau_{rr} = \Psi_1 \dot{\gamma}(r)^2 > 0",
        x=110, y=695, fontsize=13, color="#FFD166", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"f_{\mathrm{radial}} = -\frac{N_1(r)}{r} < 0 \quad (\mathrm{Fuerza\ compresiva\ centr\acute{\imath}peta})",
        x=110, y=740, fontsize=12, color="#FFFFFF", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"\mathrm{Las\ cadenas\ de\ pol\acute{\imath}mero\ estiradas\ act\acute{u}an\ como\ bandas\ el\acute{a}sticas}",
        x=110, y=790, fontsize=10, color="#CBD5E1", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"\mathrm{que\ estrangulan\ el\ cilindro\ y\ fuerzan\ al\ l\acute{\imath}quido\ a\ trepar\ }(h = 16.4\ \mathrm{mm}).",
        x=110, y=820, fontsize=10, color="#CBD5E1", anchor="mid_left", max_width=480
    )
    draw_latex(
        poster,
        latex_str=r"\mathrm{Condici\acute{o}n\ de\ trepado:\ } \Psi_1 + 2\Psi_2 > \frac{1}{4}\rho R_1^2",
        x=110, y=865, fontsize=11, color="#2DD4BF", anchor="mid_left", max_width=480
    )

    # 3. Center Section: Apparatus Schematic (X: 660, Y: 170, W: 700, H: 845)
    draw_frosted_card(
        poster, x=660, y=170, width=700, height=845,
        corner_radius=12, border_color_hex="#2DD4BF", border_width=1, opacity=0.92, card_bg_rgb=(8, 20, 32)
    )

    app_cx = 1010
    bath_y = 780
    rod_r_px = 36
    rod_top = 220
    rod_bot = 960

    # Fluid Bath Body
    cup_r_px = 300
    pts_bath = np.array([
        [app_cx - cup_r_px, bath_y],
        [app_cx + cup_r_px, bath_y],
        [app_cx + cup_r_px, rod_bot],
        [app_cx - cup_r_px, rod_bot]
    ], np.int32)
    cv2.fillPoly(poster, [pts_bath], (28, 48, 65))

    # Viscoelastic Climbing Meniscus Profile h(r)
    r_pix = np.linspace(rod_r_px, cup_r_px, 120)
    # Joseph-Fosdick bell profile
    h_pix = 340.0 * np.exp(-3.2 * (r_pix - rod_r_px) / (cup_r_px * 0.45))
    
    pts_climb_r = []
    for rp, hp in zip(r_pix, h_pix):
        pts_climb_r.append([app_cx + int(rp), bath_y - int(hp)])
    
    pts_climb_l = []
    for rp, hp in zip(reversed(r_pix), reversed(h_pix)):
        pts_climb_l.append([app_cx - int(rp), bath_y - int(hp)])

    pts_meniscus = pts_climb_l + pts_climb_r + [[app_cx + cup_r_px, bath_y], [app_cx - cup_r_px, bath_y]]
    cv2.fillPoly(poster, [np.array(pts_meniscus, np.int32)], (55, 110, 115))

    # Draw Central Metallic Rotating Rod
    cv2.rectangle(poster, (app_cx - rod_r_px, rod_top), (app_cx + rod_r_px, rod_bot), (160, 175, 185), -1)
    # Highlight reflection strip
    cv2.rectangle(poster, (app_cx - int(rod_r_px * 0.4), rod_top), (app_cx - int(rod_r_px * 0.1), rod_bot), (220, 235, 245), -1)
    cv2.rectangle(poster, (app_cx - rod_r_px, rod_top), (app_cx + rod_r_px, rod_bot), (100, 120, 135), 2)

    # Luminous Hoop Stress Rings (Tensile rings squeezing inward)
    for ring_idx, ring_y in enumerate([bath_y - 280, bath_y - 190, bath_y - 110, bath_y - 40]):
        ring_r = int(rod_r_px + 22 + ring_idx * 16)
        cv2.ellipse(poster, (app_cx, ring_y), (ring_r, int(ring_r * 0.35)), 0, 0, 360, (255, 209, 102), 2, cv2.LINE_AA)
        # Centripetal inward force arrows
        for sign in [-1, 1]:
            tip_x = app_cx + sign * (rod_r_px + 6)
            start_x = app_cx + sign * (ring_r + 4)
            cv2.arrowedLine(poster, (start_x, ring_y), (tip_x, ring_y), (94, 63, 244), 2, tipLength=0.25)

    # Callout on Climbing Column
    draw_latex(
        poster,
        latex_str=r"\mathbf{Columna\ de\ Trepado\ } h(R_1) = 54.2\ \mathrm{mm}",
        x=app_cx + 110, y=bath_y - 250, fontsize=12, color="#2DD4BF", anchor="mid_left", max_width=250
    )
    cv2.line(poster, (app_cx + rod_r_px + 10, bath_y - 250), (app_cx + 105, bath_y - 250), (45, 212, 191), 2)

    # 4. Right Section: Telemetry & Exact Scaling Laws (X: 1400, Y: 170, W: 440, H: 845)
    draw_frosted_card(
        poster, x=1400, y=170, width=440, height=845,
        corner_radius=12, border_color_hex="#38BDF8", border_width=1, opacity=0.90, card_bg_rgb=(10, 24, 38)
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{TELEMETR\acute{I}A\ REOL\acute{O}GICA}",
        x=1430, y=210, fontsize=14, color="#38BDF8", anchor="mid_left", max_width=380
    )

    metrics_list = [
        (r"R_1", rf"{metrics['r_rod_mm']:.1f}\ \mathrm{{mm}}"),
        (r"\Omega_1", rf"{metrics['omega_rad_s']:.1f}\ \mathrm{{rad/s}}\ ({metrics['rpm']:.0f}\ \mathrm{{RPM}})"),
        (r"\mathrm{{Wi}}", rf"{metrics['weissenberg_number']:.2f}"),
        (r"\mathrm{{Re}}", rf"{metrics['reynolds_number']:.2f}"),
        (r"\mathrm{{El}}", rf"{metrics['elasticity_number']:.1f}"),
        (r"N_1(R_1)", rf"{metrics['n1_max_pa']:,.0f}\ \mathrm{{Pa}}"),
        (r"\Psi_1", rf"{metrics['psi_1']:.2f}\ \mathrm{{Pa\cdot s^2}}"),
        (r"\eta_0", rf"{metrics['eta_0']:.2f}\ \mathrm{{Pa\cdot s}}"),
        (r"\lambda_1", rf"{metrics['lambda_s']:.2f}\ \mathrm{{s}}"),
        (r"h_{\mathrm{{climb}}}", rf"{metrics['h_climb_mm']:.1f}\ \mathrm{{mm}}"),
        (r"h_{\mathrm{{dip}}}", rf"{metrics['h_newton_dip_mm']:.1f}\ \mathrm{{mm}}"),
        (r"\mathrm{{Dominancia}}", rf"{metrics['elasticity_ratio']:.1f}\times\ \mathrm{{Inercia}}")
    ]

    y_cur = 260
    for sym, val in metrics_list:
        draw_latex(poster, latex_str=rf"${sym}$", x=1430, y=y_cur, fontsize=11, color="#2DD4BF", anchor="mid_left", max_width=120)
        draw_latex(poster, latex_str=rf"${val}$", x=1580, y=y_cur, fontsize=11, color="#FFFFFF", anchor="mid_left", max_width=240)
        cv2.line(poster, (1430, y_cur + 16), (1800, y_cur + 16), (30, 55, 80), 1)
        y_cur += 42

    # Bottom Formula in Right Card
    draw_latex(
        poster,
        latex_str=r"\mathbf{Soluci\acute{o}n\ de\ Joseph\text{-}Fosdick\ (1973):}",
        x=1430, y=795, fontsize=11, color="#FFD166", anchor="mid_left", max_width=380
    )
    draw_latex(
        poster,
        latex_str=r"h(R_1) = \frac{\Omega_1^2 R_1^2}{g}\left[\frac{2\Psi_1+4\Psi_2}{\rho R_1^2} - \frac{1}{2}\right]",
        x=1430, y=840, fontsize=11, color="#FFFFFF", anchor="mid_left", max_width=380
    )

    cv2.imwrite(output_path, poster)
    return output_path
