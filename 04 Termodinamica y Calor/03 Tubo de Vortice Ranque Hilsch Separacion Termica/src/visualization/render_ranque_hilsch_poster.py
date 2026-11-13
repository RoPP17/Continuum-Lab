"""
Continuum Lab // 04 Termodinámica y Calor: Tubo de Vórtice de Ranque-Hilsch
Póster Científico de Alta Resolución 16:9 (1920x1080)
File: src/visualization/render_ranque_hilsch_poster.py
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
from src.physics.ranque_hilsch_sim import RanqueHilschSim


def render_ranque_hilsch_poster(output_path: str):
    """
    Renderiza un póster científico 16:9 (1920x1080) con el esquema termodinámico
    del Tubo de Vórtice de Ranque-Hilsch, separación en contracorriente y fundamentos analíticos.
    """
    w, h = 1920, 1080
    theme = THEME_SOLAR
    sim = RanqueHilschSim()

    poster = np.zeros((h, w, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # -------------------------------------------------------------
    # 1. Esquema Físico a la Izquierda (cx=500, cy=540)
    # -------------------------------------------------------------
    cx = 500
    cy = 540
    x1 = cx - 350
    x2 = cx + 350
    r_tube = 110
    r_core = 48

    y_top = cy - r_tube
    y_bot = cy + r_tube

    # Fondo oscuro de la cámara interna
    cv2.rectangle(poster, (x1, y_top), (x2, y_bot), (16, 14, 20), -1)

    # Paredes de cuarzo transparente con reborde metálico
    cv2.rectangle(poster, (x1, y_top - 8), (x2, y_top), (85, 95, 110), -1)
    cv2.rectangle(poster, (x1, y_bot), (x2, y_bot + 8), (85, 95, 110), -1)
    cv2.rectangle(poster, (x1, y_top - 10), (x2, y_bot + 10), (50, 55, 65), 2, cv2.LINE_AA)
    cv2.line(poster, (x1 + 15, y_top + 18), (x2 - 15, y_top + 18), (170, 190, 215), 1, cv2.LINE_AA)

    # Tobera de inyección tangencial superior
    ix = cx - 160
    iy_top = cy - 250
    iw = 42
    cv2.rectangle(poster, (ix - iw // 2, iy_top), (ix + iw // 2, y_top), (50, 58, 68), -1)
    cv2.rectangle(poster, (ix - iw // 2, iy_top), (ix + iw // 2, y_top), (120, 135, 150), 2, cv2.LINE_AA)
    cv2.rectangle(poster, (ix - iw // 2 - 10, iy_top - 16), (ix + iw // 2 + 10, iy_top), (80, 90, 105), -1)
    cv2.rectangle(poster, (ix - iw // 2 - 10, iy_top - 16), (ix + iw // 2 + 10, iy_top), (150, 165, 180), 1, cv2.LINE_AA)
    cv2.arrowedLine(poster, (ix, iy_top + 20), (ix, y_top - 10), (28, 159, 255), 4, tipLength=0.35)

    # Extremo izquierdo: Carcasa de orificio central frío
    cv2.rectangle(poster, (x1 - 45, y_top - 20), (x1 + 35, y_bot + 20), (65, 75, 88), -1)
    cv2.rectangle(poster, (x1 - 45, y_top - 20), (x1 + 35, y_bot + 20), (140, 155, 175), 2, cv2.LINE_AA)
    cv2.rectangle(poster, (x1 - 160, cy - r_core), (x1 - 45, cy + r_core), (40, 48, 58), -1)
    cv2.rectangle(poster, (x1 - 160, cy - r_core), (x1 - 45, cy + r_core), (100, 115, 130), 2, cv2.LINE_AA)

    # Extremo derecho: Válvula cónica de estrangulación caliente
    cv2.rectangle(poster, (x2 - 25, y_top - 15), (x2 + 45, y_bot + 15), (65, 75, 88), -1)
    cv2.rectangle(poster, (x2 - 25, y_top - 15), (x2 + 45, y_bot + 15), (140, 155, 175), 2, cv2.LINE_AA)
    cone_pts = np.array([
        [x2 + 35, cy - r_tube + 14],
        [x2 - 70, cy],
        [x2 + 35, cy + r_tube - 14]
    ], dtype=np.int32)
    cv2.fillPoly(poster, [cone_pts], (180, 150, 110))
    cv2.polylines(poster, [cone_pts], True, (240, 210, 160), 2, cv2.LINE_AA)
    cv2.rectangle(poster, (x2 + 45, cy - r_tube + 18), (x2 + 150, cy - r_tube + 48), (40, 48, 58), -1)
    cv2.rectangle(poster, (x2 + 45, cy + r_tube - 48), (x2 + 150, cy + r_tube - 18), (40, 48, 58), -1)
    cv2.rectangle(poster, (x2 + 45, cy - r_tube + 18), (x2 + 150, cy - r_tube + 48), (100, 115, 130), 1, cv2.LINE_AA)
    cv2.rectangle(poster, (x2 + 45, cy + r_tube - 48), (x2 + 150, cy + r_tube - 18), (100, 115, 130), 1, cv2.LINE_AA)

    # Trazado de líneas de corriente duales (Glow layer)
    glow_layer = np.zeros_like(poster)
    c_amber = (28, 159, 255)       # Outer hot BGR
    c_plasma = (102, 51, 255)      # Super hot BGR
    c_cryo_cyan = (248, 189, 56)   # Inner cold BGR
    c_ice_white = (255, 245, 230)

    # Torbellino periférico exterior caliente (derecha)
    for px_step in range(int(ix), int(x2 - 10), 4):
        frac = (px_step - ix) / (x2 - ix)
        for helix in range(6):
            phase = px_step * 0.08 + helix * (2 * np.pi / 6)
            r_rad = r_core + 12 + (r_tube - r_core - 22) * (0.5 + 0.5 * np.cos(helix * 1.5))
            py_pos = int(cy + r_rad * np.sin(phase))
            col = (
                int(c_amber[0] * (1.0 - 0.5 * frac) + c_plasma[0] * (0.5 * frac)),
                int(c_amber[1] * (1.0 - 0.5 * frac) + c_plasma[1] * (0.5 * frac)),
                int(c_amber[2] * (1.0 - 0.5 * frac) + c_plasma[2] * (0.5 * frac)),
            )
            cv2.circle(glow_layer, (px_step, py_pos), 4, col, -1, cv2.LINE_AA)
            cv2.circle(poster, (px_step, py_pos), 1, (255, 235, 210), -1, cv2.LINE_AA)

    # Torbellino central criogénico frío (izquierda)
    for cx_step in range(int(x1 + 10), int(x2 - 50), 3):
        for c_helix in range(4):
            c_phase = -cx_step * 0.10 + c_helix * (2 * np.pi / 4)
            r_c_rad = (r_core - 8) * (0.4 + 0.6 * np.sin(c_helix * 1.2) ** 2)
            cpy_pos = int(cy + r_c_rad * np.sin(c_phase))
            cv2.circle(glow_layer, (cx_step, cpy_pos), 4, c_cryo_cyan, -1, cv2.LINE_AA)
            cv2.circle(poster, (cx_step, cpy_pos), 1, c_ice_white, -1, cv2.LINE_AA)

    glow_blur = cv2.GaussianBlur(glow_layer, (29, 29), 0)
    cv2.addWeighted(poster, 1.0, glow_blur, 0.75, 0, poster)

    # Callouts en el esquema físico
    card_in_w, card_in_h = 280, 44
    draw_frosted_card(
        canvas_bgr=poster,
        x=ix - card_in_w // 2,
        y=iy_top - 62,
        width=card_in_w,
        height=card_in_h,
        corner_radius=12,
        border_color_hex="#FBBF24",
        border_width=2,
        card_bg_rgb=theme.bg_center_rgb
    )
    draw_latex(poster, r"p_0 = 6.0\ \mathrm{bar},\ T_0 = 20^\circ\mathrm{C}", ix, iy_top - 40, 9.8, "#FBBF24", "center")

    card_c_w, card_c_h = 280, 44
    cold_call_x = x1 - 150
    draw_frosted_card(
        canvas_bgr=poster,
        x=cold_call_x,
        y=cy + 130,
        width=card_c_w,
        height=card_c_h,
        corner_radius=12,
        border_color_hex="#38BDF8",
        border_width=2,
        card_bg_rgb=theme.bg_center_rgb
    )
    draw_latex(poster, r"T_c = -40.0^\circ\mathrm{C}\ (233\ \mathrm{K})", cold_call_x + card_c_w // 2, cy + 152, 9.8, "#38BDF8", "center")
    cv2.line(poster, (x1 - 100, cy), (cold_call_x + card_c_w // 2, cy + 130), (56, 189, 248), 1, cv2.LINE_AA)

    card_h_w, card_h_h = 280, 44
    hot_call_x = x2 - 70
    draw_frosted_card(
        canvas_bgr=poster,
        x=hot_call_x,
        y=cy + 130,
        width=card_h_w,
        height=card_h_h,
        corner_radius=12,
        border_color_hex="#FF3366",
        border_width=2,
        card_bg_rgb=theme.bg_center_rgb
    )
    draw_latex(poster, r"T_h = +100.0^\circ\mathrm{C}\ (373\ \mathrm{K})", hot_call_x + card_h_w // 2, cy + 152, 9.8, "#FF3366", "center")
    cv2.line(poster, (x2 + 95, cy - 30), (hot_call_x + card_h_w // 2, cy + 130), (255, 51, 102), 1, cv2.LINE_AA)

    # -------------------------------------------------------------
    # 2. Panel Editorial y Fórmulas a la Derecha (x=1090 a 1870, y=60 a 1020)
    # -------------------------------------------------------------
    panel_x, panel_y, panel_w, panel_h = 1090, 60, 780, 960
    draw_frosted_card(
        canvas_bgr=poster,
        x=panel_x,
        y=panel_y,
        width=panel_w,
        height=panel_h,
        corner_radius=16,
        border_color_hex=theme.primary_accent_hex,
        border_width=2,
        card_bg_rgb=theme.bg_center_rgb
    )

    # Títulos del Panel
    draw_latex(
        poster,
        latex_str=r"\mathbf{RANQUE-HILSCH\ VORTEX\ TUBE\ AND\ THERMAL\ SEPARATION}",
        x=panel_x + panel_w // 2,
        y=panel_y + 55,
        fontsize=12,
        color="#FF9F1C",
        anchor="center",
        max_width=panel_w - 80
    )

    draw_latex(
        poster,
        latex_str=r"\mathbf{ENERGY\ SEPARATION\ IN\ SUPERSONIC\ COMPRESSIBLE\ VORTEX\ FLOW}",
        x=panel_x + panel_w // 2,
        y=panel_y + 88,
        fontsize=10,
        color="#94A3B8",
        anchor="center",
        max_width=panel_w - 80
    )

    cv2.line(poster, (panel_x + 30, panel_y + 115), (panel_x + panel_w - 30, panel_y + 115), (60, 50, 40), 1)

    # Ecuaciones Fundamentales
    eqs = [
        (r"\mathbf{1.\ Radial\ Momentum\ and\ Centrifugal\ Balance:}", r"\frac{\partial p}{\partial r} = \rho \frac{v_\theta^2}{r} \quad \Rightarrow \quad a_c > 10^6\ g"),
        (r"\mathbf{2.\ Rankine\ Combined\ Vortex\ Model:}", r"v_\theta(r) = \Omega r\ (r \leq r_c),\quad v_\theta(r) = v_{\max}(r_c / r)^{0.7}\ (r > r_c)"),
        (r"\mathbf{3.\ 1st\ Law\ Total\ Enthalpy\ Conservation:}", r"T_0 = y_c T_c + (1 - y_c) T_h \quad \Rightarrow \quad \dot{m} h_0 = \dot{m}_c h_c + \dot{m}_h h_h"),
        (r"\mathbf{4.\ Viscous\ Shear\ Work\ Transfer\ (Kassner-Knoernschild):}", r"\dot{W}_{\tau} = -\tau_{r\theta} v_\theta = -\mu r \frac{\partial}{\partial r}\left(\frac{v_\theta}{r}\right) v_\theta"),
        (r"\mathbf{5.\ Isentropic\ Expansion\ Limit:}", r"\Delta T_{\mathrm{isen}} = T_0 [ 1 - (p_a / p_0)^{(\gamma - 1)/\gamma} ] \approx 118\ \mathrm{K}"),
        (r"\mathbf{6.\ Vortex\ Angular\ Speed:}", r"\omega_{\max} \approx 850{,}000\ \mathrm{RPM} \quad (v_{\theta,\max} \approx 315\ \mathrm{m/s})"),
    ]

    y_cursor = panel_y + 155
    for hdr, eq in eqs:
        draw_latex(poster, hdr, panel_x + 40, y_cursor, fontsize=11, color="#FBBF24", anchor="left", max_width=panel_w - 80)
        y_cursor += 34
        draw_latex(poster, eq, panel_x + 60, y_cursor, fontsize=13, color="#FFFFFF", anchor="left", max_width=panel_w - 100)
        y_cursor += 58

    # Pie de página institucional
    cv2.line(poster, (panel_x + 30, panel_y + panel_h - 70), (panel_x + panel_w - 30, panel_y + panel_h - 70), (60, 50, 40), 1)
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ THERMODYNAMICS\ AND\ HEAT\ TRANSFER\ //\ PURDUE\ ME\ 50900}",
        x=panel_x + panel_w // 2,
        y=panel_y + panel_h - 38,
        fontsize=10,
        color="#FF9F1C",
        anchor="center",
        max_width=panel_w - 80
    )

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_p), poster)
    print(f"[OK] Póster científico 16:9 generado: {output_path}")


if __name__ == "__main__":
    render_ranque_hilsch_poster("ranque_poster_test.png")
