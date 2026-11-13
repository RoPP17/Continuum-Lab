"""
Continuum Lab - 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
Scientific Poster 16:9 UHD (1920x1080)
File: src/visualization/render_rayleigh_benard_poster.py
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
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex
)
from src.physics.rayleigh_benard_sim import RayleighBenardSim


def render_rayleigh_benard_poster(output_path: str, width: int = 1920, height: int = 1080):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = RayleighBenardSim()
    theme = THEME_SOLAR

    poster = np.zeros((height, width, 3), dtype=np.uint8)
    draw_cinematic_background(poster, theme=theme, center_y_ratio=0.50)

    # 1. Header Editorial
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONTINUUM\ LAB\ //\ 04\ TERMODIN\acute{A}MICA\ Y\ CALOR}",
        x=80,
        y=75,
        fontsize=14,
        color="#FF9F1C",
        anchor="mid_left",
        max_width=1760
    )
    draw_latex(
        poster,
        latex_str=r"\mathbf{CONVECCI\acute{O}N\ DE\ RAYLEIGH-B\acute{E}NARD\ Y\ CELDAS\ T\acute{E}RMICAS\ HEXAGONALES}",
        x=80,
        y=125,
        fontsize=21,
        color="#FFFFFF",
        anchor="mid_left",
        max_width=1760
    )

    # 2. Left Technical Card: Theoretical Foundations & Boussinesq Model
    draw_frosted_card(poster, x=80, y=180, width=560, height=840, corner_radius=16, border_color_hex="#FF9F1C")
    draw_latex(poster, r"\mathbf{FUNDAMENTOS\ Y\ APROXIMACI\acute{O}N\ BOUSSINESQ}", 110, 225, 12, "#FF9F1C", "mid_left", max_width=500)
    draw_latex(poster, r"\rho_0 \left( \frac{\partial \mathbf{u}}{\partial t} + \mathbf{u}\cdot\nabla\mathbf{u} \right) = -\nabla p' + \mu \nabla^2 \mathbf{u} + \rho_0 g \beta (T - T_0)\hat{\mathbf{k}}", 110, 280, 11, "#FFFFFF", "mid_left", max_width=500)
    draw_latex(poster, r"\frac{\partial T}{\partial t} + (\mathbf{u}\cdot\nabla)T = \alpha \nabla^2 T \quad (\nabla\cdot\mathbf{u} = 0)", 110, 335, 12, "#FFE8D6", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{CRITERIO\ DE\ INESTABILIDAD\ CR\acute{I}TICA}", 110, 400, 12, "#FF9F1C", "mid_left", max_width=500)
    draw_latex(poster, r"Ra = \frac{g \beta \Delta T d^3}{\nu \alpha} > Ra_c \approx 1{,}707.76", 110, 450, 13, "#FFFFFF", "mid_left", max_width=500)
    draw_latex(poster, r"k_c = 3.117 / d \rightarrow \lambda_c = \frac{2\pi d}{k_c} \approx 2.016 d", 110, 500, 12, "#FFE8D6", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{TRANSPORTE\ Y\ LEY\ DE\ POTENCIA\ DE\ NUSSELT}", 110, 570, 12, "#FF9F1C", "mid_left", max_width=500)
    draw_latex(poster, r"Nu = \frac{q_{\mathrm{conv}}}{q_{\mathrm{cond}}} = 1 + 1.44\left(1 - \frac{Ra_c}{Ra}\right) + 0.16\left(\frac{Ra}{Ra_c}-1\right)^{0.45}", 110, 620, 11, "#FFFFFF", "mid_left", max_width=500)
    draw_latex(poster, r"\delta_T = \frac{d}{2 Nu} \approx 1.57\ \mathrm{mm} \quad (\text{Capa L\'imite T\'ermica})", 110, 675, 12, "#FFE8D6", "mid_left", max_width=500)
    draw_latex(poster, r"q_{\mathrm{conv}} = Nu \cdot k \frac{\Delta T}{d} \approx 4.89\ \mathrm{kW/m^2}", 110, 725, 12, "#FFFFFF", "mid_left", max_width=500)

    draw_latex(poster, r"\mathbf{PAR\acute{A}METROS\ DE\ ENSAYO\ (FLUIDO)}", 110, 790, 12, "#FF9F1C", "mid_left", max_width=500)
    draw_latex(poster, r"d = 12.0\ \mathrm{mm},\quad \Delta T = 25.0\ \mathrm{K}\quad (45^\circ\mathrm{C}\ \mathrm{a}\ 20^\circ\mathrm{C})", 110, 835, 12, "#CBD5E1", "mid_left", max_width=500)
    draw_latex(poster, r"\nu = 1.20\times 10^{-6}\ \mathrm{m^2/s},\quad \alpha = 1.45\times 10^{-7}\ \mathrm{m^2/s}", 110, 875, 11, "#CBD5E1", "mid_left", max_width=500)
    draw_latex(poster, r"Pr = \nu / \alpha = 8.28,\quad U_{\max} \approx 14.8\ \mathrm{mm/s}", 110, 915, 12, "#FF9F1C", "mid_left", max_width=500)

    # 3. Center Hero Simulation Box (X in [680, 1240], Width: 560, Height: 840)
    draw_frosted_card(poster, x=680, y=180, width=560, height=840, corner_radius=16, border_color_hex="#2DD4BF")
    draw_latex(poster, r"\mathbf{TOPOLOG\acute{I}A\ DE\ FLUJO\ Y\ RODILLOS\ CONVECTIVOS}", 710, 225, 12, "#2DD4BF", "mid_left", max_width=500)

    # Simulation Canvas within center card (X: 720 to 1200, Y: 270 to 760)
    sim_x1, sim_y1 = 715, 270
    sim_w, sim_h = 490, 480
    sim_x2, sim_y2 = sim_x1 + sim_w, sim_y1 + sim_h

    # Render temperature colormap in simulation box
    nx, nz = 160, 160
    xs = np.linspace(0, sim.w_m, nx)
    zs = np.linspace(0, sim.d_m, nz)
    xm, zm = np.meshgrid(xs, zs)
    temp_field = sim.get_temperature_field(xm, zm, t=8.0, duration=16.0)

    # Normalize temperature to 0..1
    t_norm = np.clip((temp_field - sim.p.t_cold_c) / sim.p.delta_t_k, 0.0, 1.0)
    # BGR Colormap: Dark Navy at 0 -> Teal at 0.5 -> Amber at 0.85 -> Bright Gold-White at 1.0
    cell_img = np.zeros((nz, nx, 3), dtype=np.uint8)
    for iz in range(nz):
        for ix in range(nx):
            val = float(t_norm[iz, ix])
            if val < 0.5:
                f = val / 0.5
                b = int(38 + (191 - 38) * f)
                g = int(24 + (212 - 24) * f)
                r = int(8 + (45 - 8) * f)
            else:
                f = (val - 0.5) / 0.5
                b = int(191 * (1 - f) + 28 * f)
                g = int(212 * (1 - f) + 159 * f)
                r = int(45 * (1 - f) + 255 * f)
            cell_img[nz - 1 - iz, ix] = (b, g, r)

    cell_resized = cv2.resize(cell_img, (sim_w, sim_h), interpolation=cv2.INTER_LINEAR)
    poster[sim_y1:sim_y2, sim_x1:sim_x2] = cell_resized

    # Draw cold plate at top (sim_y1) and hot plate at bottom (sim_y2)
    cv2.rectangle(poster, (sim_x1 - 4, sim_y1 - 10), (sim_x2 + 4, sim_y1), (248, 189, 56), -1)  # Ice Blue
    cv2.rectangle(poster, (sim_x1 - 4, sim_y2), (sim_x2 + 4, sim_y2 + 10), (28, 159, 255), -1)  # Hot Amber

    # Draw streamline vortex circles & directional arrows
    cx_left = sim_x1 + int(sim_w * 0.25)
    cx_right = sim_x1 + int(sim_w * 0.75)
    cy_mid = sim_y1 + int(sim_h * 0.50)

    for r_px in [40, 75, 110]:
        cv2.circle(poster, (cx_left, cy_mid), r_px, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.circle(poster, (cx_right, cy_mid), r_px, (255, 255, 255), 1, cv2.LINE_AA)

    # Roll center labels
    cv2.putText(poster, "CCW", (cx_left - 18, cy_mid + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(poster, "CW", (cx_right - 14, cy_mid + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)

    draw_latex(poster, r"T_{\mathrm{cold}} = 20^\circ\mathrm{C}\quad (\text{Placa Fr\'ia Superior})", 715, 785, 11, "#38BDF8", "mid_left", max_width=490)
    draw_latex(poster, r"T_{\mathrm{hot}} = 45^\circ\mathrm{C}\quad (\text{Placa Caliente Inferior})", 715, 825, 11, "#FF9F1C", "mid_left", max_width=490)
    draw_latex(poster, r"\Delta T = 25\ \mathrm{K} \rightarrow Ra = 35{,}000 \gg Ra_c = 1{,}708", 715, 865, 12, "#FFFFFF", "mid_left", max_width=490)
    draw_latex(poster, r"\text{Dos rodillos contrarrotantes con pluma central ascendente}", 715, 905, 10, "#CBD5E1", "mid_left", max_width=490)

    # 4. Right Technical Card: Invariants & Engineering Telemetry
    draw_frosted_card(poster, x=1280, y=180, width=560, height=840, corner_radius=16, border_color_hex="#A78BFA")
    draw_latex(poster, r"\mathbf{INVARIANTES\ TERMODIN\acute{A}MICOS\ Y\ TELEMETR\acute{I}A}", 1310, 225, 12, "#A78BFA", "mid_left", max_width=500)

    metrics_right = [
        (r"Ra", r"35{,}000 > Ra_c = 1{,}708"),
        (r"Ra / Ra_c", r"20.5\quad (\text{Supercr\'itico})"),
        (r"Nu", r"3.82\quad (q_{\mathrm{conv}} / q_{\mathrm{cond}})"),
        (r"\delta_T", r"1.57\ \mathrm{mm}\quad (d / 2Nu)"),
        (r"U_{\max}", r"14.8\ \mathrm{mm/s}"),
        (r"Pr", r"8.28\quad (\text{\'Oleo / Agua})"),
        (r"\Gamma = W/d", r"2.016\quad (2\ \text{Rodillos})"),
        (r"\lambda_c", r"24.2\ \mathrm{mm}"),
        (r"q_{\mathrm{cond}}", r"1.28\ \mathrm{kW/m^2}"),
        (r"q_{\mathrm{conv}}", r"4.89\ \mathrm{kW/m^2}"),
    ]

    curr_y = 280
    for l_tex, v_tex in metrics_right:
        draw_latex(poster, f"${l_tex} = {v_tex}$", 1310, curr_y, 12, "#FFFFFF", "mid_left", max_width=500)
        curr_y += 48

    draw_latex(poster, r"\mathbf{OBSERVACI\acute{O}N\ EXPERIMENTAL}", 1310, 800, 12, "#A78BFA", "mid_left", max_width=500)
    draw_latex(poster, r"\text{Bifurcaci\'on supercr\'itica tipo pitchfork: en } Ra < Ra_c \text{ el fluido}", 1310, 840, 10, "#CBD5E1", "mid_left", max_width=500)
    draw_latex(poster, r"\text{permanece est\'atico y el calor fluye por pura conducci\'on.}", 1310, 868, 10, "#CBD5E1", "mid_left", max_width=500)
    draw_latex(poster, r"\text{Al superar } Ra_c \text{, la flotabilidad vence a la disipaci\'on viscosa}", 1310, 896, 10, "#CBD5E1", "mid_left", max_width=500)
    draw_latex(poster, r"\text{y auto-organiza celdas hexagonales y rodillos bidimensionales.}", 1310, 924, 10, "#CBD5E1", "mid_left", max_width=500)

    # Save
    cv2.imwrite(output_path, poster)
    print(f"[OK] Poster 16:9 guardado en: {output_path}")
