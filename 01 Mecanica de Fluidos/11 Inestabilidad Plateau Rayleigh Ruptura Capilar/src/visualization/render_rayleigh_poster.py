"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Plateau-Rayleigh
Póster Científico 16:9 UHD (3840x2160 o 1920x1080)
File: src/visualization/render_rayleigh_poster.py
"""

from pathlib import Path
import math
import numpy as np
import cv2

from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex
)
from src.physics.plateau_rayleigh_sim import PlateauRayleighSim


def render_plateau_rayleigh_poster(output_path: str, width: int = 1920, height: int = 1080):
    """Renderiza el póster panorámico 16:9 de la inestabilidad de Plateau-Rayleigh."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = PlateauRayleighSim()
    theme = THEME_OCEANIC

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Header Editorial Bounded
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
        latex_str=r"\mathbf{INESTABILIDAD\ DE\ PLATEAU-RAYLEIGH\ Y\ RUPTURA\ CAPILAR}",
        x=80,
        y=125,
        fontsize=21,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1760
    )

    # 2. Tarjeta Técnica Izquierda: Ecuación y Relación de Dispersión
    # x in [80, 640] -> width = 560
    draw_frosted_card(poster, x=80, y=180, width=560, height=840, corner_radius=16, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{RELACI\acute{O}N\ DE\ DISPERSI\acute{O}N\ (RAYLEIGH\ 1878)}", 110, 225, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\omega^2(x) = \frac{\gamma}{\rho R_0^3} x (1 - x^2) \frac{I_1(x)}{I_0(x)}", 110, 280, 13, "#FFFFFF", "mid_left", max_width=500)
    draw_latex(poster, r"x = k R_0 = \frac{2\pi R_0}{\lambda} \quad (x < 1 \to \mathrm{Inestable})", 110, 335, 12, "#38BDF8", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Condici\acute{o}n\ de\ Plateau\ (1873):}", 110, 395, 12, "#F0FDF4", "mid_left", max_width=500)
    draw_latex(poster, r"\lambda_c = 2\pi R_0 \approx 9.42\ \mathrm{mm} \quad (\Delta A_{\mathrm{sup}} < 0)", 110, 440, 12, "#CBD5E1", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Modo\ de\ M\acute{a}xima\ Amplificaci\acute{o}n:}", 110, 500, 12, "#F0FDF4", "mid_left", max_width=500)
    draw_latex(poster, r"\lambda_{\mathrm{opt}} = 9.015\ R_0 \approx 13.52\ \mathrm{mm} \quad (x_{\mathrm{opt}} \approx 0.697)", 110, 545, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\omega_{\mathrm{max}} = 0.3433 \sqrt{\frac{\gamma}{\rho R_0^3}} \approx 50.4\ \mathrm{s^{-1}}", 110, 595, 12, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Frecuencia\ de\ Kelvin\ (Modo\ l = 2):}", 110, 655, 12, "#F0FDF4", "mid_left", max_width=500)
    draw_latex(poster, r"\omega_{\mathrm{Kelvin}} = \sqrt{\frac{8\gamma}{\rho R_{\mathrm{drop}}^3}} \approx 159\ \mathrm{rad/s} \quad (25.4\ \mathrm{Hz})", 110, 700, 12, "#38BDF8", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{Escalas\ Temporales\ y\ Longitud\ de\ Ruptura:}", 110, 760, 12, "#F0FDF4", "mid_left", max_width=500)
    draw_latex(poster, r"t_b \approx 2.91 \tau_{\mathrm{cap}} \ln(R_0/\delta_0) \approx 83.2\ \mathrm{ms}", 110, 805, 12, "#E2E8F0", "mid_left", max_width=500)
    draw_latex(poster, r"L_b = v_{\mathrm{jet}} \cdot t_b \approx 99.9\ \mathrm{mm} \quad (\mathrm{We} \approx 59.2)", 110, 855, 12, "#2DD4BF", "mid_left", max_width=500)
    draw_latex(poster, r"\mathrm{Oh} = \frac{\mu}{\sqrt{\rho \gamma R_0}} \approx 0.0030 \ll 1 \quad (\mathrm{Inercial})", 110, 910, 12, "#38BDF8", "mid_left", max_width=500)

    # 3. Chorro Líquido Horizontal Transversal Central (X in [670, 1850], width = 1180)
    draw_frosted_card(poster, x=670, y=180, width=1180, height=840, corner_radius=16, border_color_hex="#38BDF8")
    draw_latex(poster, r"\mathbf{ANATOM\acute{I}A\ DE\ LA\ RUPTURA:\ CHORRO\ \to\ CUELLOS\ \to\ GOTAS\ Y\ SAT\acute{E}LITES}", 710, 225, 13, "#38BDF8", "mid_left", max_width=1100)

    # Mini tarjetas de etapas en la parte superior
    draw_frosted_card(poster, x=710, y=265, width=350, height=130, corner_radius=10, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{Fase\ 1:\ Perturbaci\acute{o}n\ Axil}", 730, 295, 11, "#2DD4BF", "mid_left", max_width=310)
    draw_latex(poster, r"\lambda > 2\pi R_0 \to \mathrm{Gradiente\ de\ Laplace}", 730, 335, 10, "#E2E8F0", "mid_left", max_width=310)
    draw_latex(poster, r"\Delta p = \gamma (\kappa_1 + \kappa_2) \to \mathrm{Flujo\ a\ crestas}", 730, 365, 10, "#94A3B8", "mid_left", max_width=310)

    draw_frosted_card(poster, x=1085, y=265, width=350, height=130, corner_radius=10, border_color_hex="#38BDF8")
    draw_latex(poster, r"\mathbf{Fase\ 2:\ Pinch-off\ Singular}", 1105, 295, 11, "#38BDF8", "mid_left", max_width=310)
    draw_latex(poster, r"r_{\mathrm{min}} \propto (t_0 - t)^{2/3} \quad (\mathrm{Auto-similar})", 1105, 335, 10, "#E2E8F0", "mid_left", max_width=310)
    draw_latex(poster, r"\mathrm{Estrangulamiento\ no\ lineal\ r\acute{a}pido}", 1105, 365, 10, "#94A3B8", "mid_left", max_width=310)

    draw_frosted_card(poster, x=1460, y=265, width=350, height=130, corner_radius=10, border_color_hex="#818CF8")
    draw_latex(poster, r"\mathbf{Fase\ 3:\ Gotas\ y\ Sat\acute{e}lites}", 1480, 295, 11, "#818CF8", "mid_left", max_width=310)
    draw_latex(poster, r"R_{\mathrm{prim}} \approx 1.89 R_0 \approx 2.76\ \mathrm{mm}", 1480, 335, 10, "#E2E8F0", "mid_left", max_width=310)
    draw_latex(poster, r"R_{\mathrm{sat}} \approx 0.81 R_0 \approx 1.22\ \mathrm{mm}", 1480, 365, 10, "#94A3B8", "mid_left", max_width=310)

    # Dibujo del tren de deformación de izquierda a derecha (y center = 680)
    cy_p = 680
    xs_jet = np.linspace(720, 1200, 240)
    pts_top = []
    pts_bot = []
    r0_p = 26.0

    for xj in xs_jet:
        dist_x = xj - 720
        growth = math.exp((dist_x / 480.0) * 2.8) - 1.0
        amp = r0_p * 0.12 * growth
        phase = 2.0 * math.pi * dist_x / 150.0
        r_j = max(2.5, r0_p - amp * math.cos(phase))
        pts_top.append([xj, cy_p - r_j])
        pts_bot.append([xj, cy_p + r_j])

    poly_jet = pts_top + pts_bot[::-1]
    cv2.fillPoly(poster, [np.array(poly_jet, dtype=np.int32)], (90, 60, 20))
    cv2.polylines(poster, [np.array(pts_top, dtype=np.int32)], False, (220, 210, 50), 2, cv2.LINE_AA)
    cv2.polylines(poster, [np.array(pts_bot, dtype=np.int32)], False, (220, 210, 50), 2, cv2.LINE_AA)

    # Tobera inyectora izquierda
    cv2.rectangle(poster, (695, int(cy_p - r0_p - 6)), (720, int(cy_p + r0_p + 6)), (140, 110, 40), -1)
    cv2.rectangle(poster, (695, int(cy_p - r0_p - 6)), (720, int(cy_p + r0_p + 6)), (230, 210, 70), 2)

    # Gotas a la derecha
    centers_drops = [1330, 1530, 1720]
    for idx_d, xd in enumerate(centers_drops):
        # Gota primaria
        r_drop = 44
        cv2.circle(poster, (xd, cy_p), r_drop + 10, (120, 80, 25), -1, cv2.LINE_AA)
        cv2.circle(poster, (xd, cy_p), r_drop, (220, 190, 45), -1, cv2.LINE_AA)
        cv2.circle(poster, (xd, cy_p), r_drop, (255, 240, 140), 2, cv2.LINE_AA)
        cv2.circle(poster, (xd - 12, cy_p - 12), 10, (255, 255, 255), -1, cv2.LINE_AA)

        # Gota satélite intermedia
        if idx_d < len(centers_drops) - 1:
            x_sat = (xd + centers_drops[idx_d + 1]) // 2
            cv2.circle(poster, (x_sat, cy_p), 18, (100, 70, 20), -1, cv2.LINE_AA)
            cv2.circle(poster, (x_sat, cy_p), 14, (230, 210, 60), -1, cv2.LINE_AA)
            cv2.circle(poster, (x_sat - 3, cy_p - 3), 4, (255, 255, 255), -1, cv2.LINE_AA)

    # Anotaciones con posiciones seguras dentro de límites
    draw_latex(poster, r"\mathbf{Chorro\ Cil\acute{\imath}ndrico}", 740, cy_p - 75, 11, "#CBD5E1", "mid_left", max_width=220)
    draw_latex(poster, r"\mathbf{Cuello\ Singular\ (Pinch-off)}", 1020, cy_p - 75, 11, "#2DD4BF", "mid_left", max_width=240)
    draw_latex(poster, r"\mathbf{Gota\ Primaria}", 1330, cy_p - 85, 11, "#FFFFFF", "center", max_width=180)
    draw_latex(poster, r"\mathbf{Gota\ Sat\acute{e}lite}", 1430, cy_p + 65, 10, "#38BDF8", "center", max_width=140)

    # Footer editorial inferior
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ 2026\ //\ SIMULACI\acute{O}N\ COMPUTACIONAL\ DE\ MEDIOS\ CONTINUOS}",
        x=width // 2,
        y=1050,
        fontsize=11,
        color="#64748B",
        anchor="center",
        max_width=1500
    )

    cv2.imwrite(output_path, poster)
    print(f"[OK] Póster científico 16:9 exportado: {output_path}")
