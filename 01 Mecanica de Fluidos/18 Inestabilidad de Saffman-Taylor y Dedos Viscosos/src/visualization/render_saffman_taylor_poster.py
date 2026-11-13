"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Saffman-Taylor
Póster Científico de Alta Resolución 16:9 (1920x1080)
File: src/visualization/render_saffman_taylor_poster.py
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
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr
)
from src.physics.saffman_taylor_sim import SaffmanTaylorSim


def render_saffman_taylor_poster(output_path: str):
    """
    Renderiza un póster científico de 1920x1080 con la celda de Hele-Shaw,
    el árbol fractal de dedos viscosos y el panel de fundamentos matemáticos.
    """
    w, h = 1920, 1080
    theme = THEME_OCEANIC
    sim = SaffmanTaylorSim()

    poster = np.zeros((h, w, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Celda de Hele-Shaw a la izquierda (cx=620, cy=540, R=450)
    cx, cy = 620, 540
    r_outer = 450

    cv2.circle(poster, (cx, cy), r_outer, (28, 20, 10), -1)

    # Anillo exterior
    cv2.circle(poster, (cx, cy), r_outer + 14, (50, 58, 68), 10, cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_outer + 18, (70, 80, 95), 2, cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), r_outer, (15, 18, 22), 4, cv2.LINE_AA)

    # Pernos
    for b_i in range(16):
        th = (2.0 * np.pi * b_i) / 16
        bx = int(cx + (r_outer + 14) * np.cos(th))
        by = int(cy + (r_outer + 14) * np.sin(th))
        cv2.circle(poster, (bx, by), 7, (120, 135, 150), -1, cv2.LINE_AA)
        cv2.circle(poster, (bx, by), 2, (210, 225, 240), -1, cv2.LINE_AA)

    # Árbol fractal a t = 11.5 s
    tree = sim.generate_dendritic_tree_skeleton(t=11.5)
    branches = tree["branches"]

    glow_layer = np.zeros_like(poster)
    c_teal = hex_to_bgr(theme.primary_accent_hex)
    c_azure = hex_to_bgr(theme.secondary_accent_hex)
    c_core = (180, 245, 255)
    c_amber = (27, 158, 245)

    for b in branches:
        if not b["active"]:
            continue
        gen = b["gen"]
        p0 = (int(cx + b["p_start"][0] * 1.12), int(cy + b["p_start"][1] * 1.12))
        p1 = (int(cx + b["p_end"][0] * 1.12), int(cy + b["p_end"][1] * 1.12))
        bw = max(2, int(b["width_px"] * 1.1))

        col = c_teal if gen == 0 else (c_azure if gen == 1 else c_core)
        col_g = (int(col[0] * 0.4), int(col[1] * 0.4), int(col[2] * 0.4))

        cv2.line(glow_layer, p0, p1, col_g, bw + 14, cv2.LINE_AA)
        cv2.line(poster, p0, p1, col, bw, cv2.LINE_AA)
        cv2.circle(poster, p1, int(bw * 0.55), col, -1, cv2.LINE_AA)

    glow_blur = cv2.GaussianBlur(glow_layer, (35, 35), 0)
    cv2.addWeighted(poster, 1.0, glow_blur, 0.8, 0, poster)

    # Boquilla central
    cv2.circle(poster, (cx, cy), 26, c_amber, -1, cv2.LINE_AA)
    cv2.circle(poster, (cx, cy), 12, (255, 255, 255), -1, cv2.LINE_AA)

    # 2. Panel Editorial y Fórmulas a la derecha (x=1110 a 1860, y=80 a 1000)
    panel_x, panel_y, panel_w, panel_h = 1110, 80, 750, 920
    draw_frosted_card(
        canvas_bgr=poster,
        x=panel_x,
        y=panel_y,
        width=panel_w,
        height=panel_h,
        border_color_hex=theme.primary_accent_hex,
        border_width=2,
        card_bg_rgb=theme.bg_center_rgb
    )

    # Título del Póster
    draw_latex(
        poster,
        latex_str=r"\mathbf{SAFFMAN-TAYLOR\ INSTABILITY\ AND\ HELE-SHAW\ FLOW}",
        x=panel_x + panel_w // 2,
        y=panel_y + 50,
        fontsize=12,
        color="#2DD4BF",
        anchor="center"
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{LAPLACIAN\ FRACTAL\ GROWTH\ IN\ CONFINED\ MEDIA}",
        x=panel_x + panel_w // 2,
        y=panel_y + 85,
        fontsize=10,
        color="#94A3B8",
        anchor="center"
    )

    # Separador
    cv2.line(poster, (panel_x + 30, panel_y + 115), (panel_x + panel_w - 30, panel_y + 115), (50, 70, 90), 1)

    # Ecuaciones Principales
    eqs = [
        (r"\mathbf{1.\ Darcy\ Law\ in\ Thin\ Gap\ (b < L):}", r"\vec{u} = -\frac{b^2}{12\mu} \nabla p"),
        (r"\mathbf{2.\ Incompressibility\ and\ Potential\ Flow:}", r"\nabla \cdot \vec{u} = 0 \Rightarrow \nabla^2 p = 0"),
        (r"\mathbf{3.\ Young-Laplace\ Interfacial\ Jump:}", r"p_1 - p_2 = \gamma \kappa = \gamma \left(\frac{1}{R_{\parallel}} + \frac{2}{b}\right)"),
        (r"\mathbf{4.\ Linear\ Dispersion\ Relation\ (Paterson\ 1981):}", r"\sigma(m) = \frac{U}{R}(m-1)\frac{M-1}{M+1} - \frac{b^2 \gamma}{12\mu R^3} m(m^2-1)"),
        (r"\mathbf{5.\ Critical\ Tip-Splitting\ Scale:}", r"\lambda_c = 2\pi b \sqrt{\frac{\gamma}{12 \mu_2 U_{\rm tip}}}"),
        (r"\mathbf{6.\ Fractal\ Dimension\ (DLA\ Universality):}", r"D_f \approx 1.71 \pm 0.04"),
    ]

    y_cursor = panel_y + 155
    for hdr, eq in eqs:
        draw_latex(poster, hdr, panel_x + 40, y_cursor, fontsize=11, color="#38BDF8", anchor="left")
        y_cursor += 36
        draw_latex(poster, eq, panel_x + 60, y_cursor, fontsize=13, color="#FFFFFF", anchor="left")
        y_cursor += 54

    # Pie de página institucional
    cv2.line(poster, (panel_x + 30, panel_y + panel_h - 70), (panel_x + panel_w - 30, panel_y + panel_h - 70), (50, 70, 90), 1)
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ FLUID\ MECHANICS\ //\ PURDUE\ ME\ 50900}",
        x=panel_x + panel_w // 2,
        y=panel_y + panel_h - 35,
        fontsize=10,
        color="#2DD4BF",
        anchor="center"
    )

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_p), poster)
    print(f"[OK] Póster científico 16:9 generado: {output_path}")


if __name__ == "__main__":
    render_saffman_taylor_poster("saffman_poster_test.png")
