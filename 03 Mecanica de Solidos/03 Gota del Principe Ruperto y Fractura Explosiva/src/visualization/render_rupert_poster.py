"""
Continuum Lab - 16:9 Scientific Hero Poster Generator: Prince Rupert's Drop
Module: 03 Mecánica de Sólidos / 03 Gota del Príncipe Ruperto y Fractura Explosiva
File: src/visualization/render_rupert_poster.py
"""

from pathlib import Path
import numpy as np
import cv2

from core import THEME_KINETIC, draw_cinematic_background, draw_frosted_card, draw_latex
from .render_rupert_video import MasterRupertDropRenderer


def render_rupert_drop_poster(output_png: str):
    """
    Renders an ultra-clean 1920x1080 (16:9) scientific poster showcasing
    the dual nature of Prince Rupert's Drop: Indestructible Head vs Mach 5 Supersonic Tail Fracture.
    """
    width = 1920
    height = 1080
    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=THEME_KINETIC, center_y_ratio=0.5)

    # Subtle grid
    for gx in range(80, width, 120):
        cv2.line(poster, (gx, 0), (gx, height), (28, 30, 36), 1, cv2.LINE_AA)
    for gy in range(80, height, 120):
        cv2.line(poster, (0, gy), (width, gy), (28, 30, 36), 1, cv2.LINE_AA)

    # 1. Main Header Title
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ MECANICA\ DE\ SOLIDOS:\ GOTA\ DEL\ PRINCIPE\ RUPERTO}",
        x=960,
        y=70,
        fontsize=24,
        color="#F8FAFC",
        anchor="center"
    )
    draw_latex(
        poster,
        latex_str=r"\text{Tensiones Residuales: Cabeza a } -620\ \mathrm{MPa}\ \text{vs Fractura Explosiva a Mach } 4.8",
        x=960,
        y=115,
        fontsize=16,
        color="#FDE047",
        anchor="center"
    )

    # 2. Left Panel: Indestructible Head & Residual Stress Balance
    draw_frosted_card(poster, x=60, y=170, width=540, height=840, corner_radius=16, border_color_hex="#FDE047", opacity=0.92)
    draw_latex(
        poster,
        latex_str=r"\mathbf{I.\ BLINDAJE\ COMPRESIVO\ (CABEZA)}",
        x=90,
        y=210,
        fontsize=18,
        color="#FDE047",
        anchor="mid_left"
    )
    left_notes = [
        (r"\sigma_{\mathrm{comp}} = -620\ \mathrm{MPa}", 280),
        (r"\int_0^R 2\pi r \sigma_z(r) dr = 0\ \text{(Equilibrio)}", 360),
        (r"F_{\mathrm{contact}} > 18.5\ \mathrm{kN}\ \text{(Resiste bala .38)}", 440),
        (r"K_{\mathrm{I}} < K_{\mathrm{Ic}} \Rightarrow \text{Cero avance de grieta}", 520),
        (r"\text{El enfriamiento violento en agua}", 630),
        (r"\text{congela la corteza exterior mientras}", 680),
        (r"\text{el interior caliente intenta contraerse,}", 730),
        (r"\text{generando una coraza indestructible.}", 780),
    ]
    for tex, y_pos in left_notes:
        draw_latex(poster, latex_str=tex, x=90, y=y_pos, fontsize=15, color="#F8FAFC", anchor="mid_left")

    # 3. Center Graphic: Master 9:16 Frame at Crack Bifurcation (scaled to fit center)
    renderer = MasterRupertDropRenderer(width=1080, height=1920, fps=60, lang="ES")
    hero_916 = renderer.render_frame(8.2)
    # Scale 9:16 frame to height 840
    scaled_h = 840
    scaled_w = int(1080 * (scaled_h / 1920))
    scaled_hero = cv2.resize(hero_916, (scaled_w, scaled_h), interpolation=cv2.INTER_AREA)

    center_x = (width - scaled_w) // 2
    poster[170:170 + scaled_h, center_x:center_x + scaled_w] = scaled_hero
    cv2.rectangle(poster, (center_x, 170), (center_x + scaled_w, 170 + scaled_h), (244, 63, 94), 2, cv2.LINE_AA)

    # 4. Right Panel: Supersonic Fracture & Yoffe Instability
    draw_frosted_card(poster, x=width - 600, y=170, width=540, height=840, corner_radius=16, border_color_hex="#F43F5E", opacity=0.92)
    draw_latex(
        poster,
        latex_str=r"\mathbf{II.\ FRACTURA\ EXPLOSIVA\ A\ MACH\ 4.8}",
        x=width - 570,
        y=210,
        fontsize=18,
        color="#F43F5E",
        anchor="mid_left"
    )
    right_notes = [
        (r"v_{\mathrm{crack}} = 1{,}650\ \mathrm{m/s}\ (\mathrm{Mach}\ 4.8)", 280),
        (r"c_R = 3{,}130\ \mathrm{m/s}\ \text{(Limite de Rayleigh)}", 360),
        (r"u_e = \frac{\sigma_t^2}{2E} = 667\ \mathrm{kJ/m}^3", 440),
        (r"N_{\mathrm{ramas}} = 2^{k(t)} > 250{,}000", 520),
        (r"\text{Cortar la punta libera la tension:}", 630),
        (r"\text{la grieta supera } v/c_R > 0.6,", 680),
        (r"\text{activando la inestabilidad de Yoffe}", 730),
        (r"\text{y pulverizando la gota en polvo.}", 780),
    ]
    for tex, y_pos in right_notes:
        draw_latex(poster, latex_str=tex, x=width - 570, y=y_pos, fontsize=15, color="#F8FAFC", anchor="mid_left")

    Path(output_png).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_png, poster)
    print(f"[OK] Póster científico 16:9 generado exitosamente: {output_png}")
