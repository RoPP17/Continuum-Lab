"""
Continuum Lab // 01 Mecánica de Fluidos: Salto Hidráulico Circular y Agujero Blanco
Póster Científico 16:9 de Alta Definición (1920x1080)
File: src/visualization/render_hydraulic_poster.py
"""

import os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

from src.physics.hydraulic_jump_sim import CircularHydraulicJumpSim


def render_hydraulic_jump_poster(output_path: str) -> str:
    """
    Genera el póster infográfico y científico 16:9 del Salto Hidráulico Circular.
    """
    sim = CircularHydraulicJumpSim()

    # Configuración de lienzo 1920x1080 @ 150 DPI
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="#06121E")
    gs = gridspec.GridSpec(2, 3, width_ratios=[1.2, 1.0, 1.0], height_ratios=[1.0, 1.0], wspace=0.28, hspace=0.32)

    # 1. Panel Principal: Esquema del Perfil Hidrodinámico de la Lámina y el Salto
    ax1 = fig.add_subplot(gs[0, :2])
    ax1.set_facecolor("#081826")

    r_profile = np.linspace(0.002, 0.12, 500)
    h_profile = np.zeros_like(r_profile)
    R_j = sim.R_jump

    for i, r in enumerate(r_profile):
        if r < R_j:
            h_profile[i] = sim.film_thickness_upstream(r) * 1e3
        else:
            # Transición suave del frente de choque
            dr = r - R_j
            h_profile[i] = (sim.jump_metrics["h1_mm"] +
                            (sim.jump_metrics["h2_mm"] - sim.jump_metrics["h1_mm"]) *
                            (1.0 / (1.0 + np.exp(-dr * 800.0))))

    ax1.plot(r_profile * 1e3, h_profile, color="#2DD4BF", lw=3.0, label=r"Superficie Libre $h(r)$")
    ax1.fill_between(r_profile * 1e3, 0, h_profile, color="#0EA5E9", alpha=0.25)
    ax1.axvline(R_j * 1e3, color="#F43F5E", ls="--", lw=2.0, label=rf"Salto Hidráulico / Horizonte $R_j = {R_j*1e3:.1f}\ \mathrm{{mm}}$")

    # Zona supercrítica vs subcrítica
    ax1.axvspan(0, R_j * 1e3, color="#2DD4BF", alpha=0.08)
    ax1.axvspan(R_j * 1e3, 120, color="#6366F1", alpha=0.08)

    ax1.text(R_j * 1e3 * 0.45, 2.5, "ZONA SUPERCRÍTICA\n" + r"$Fr > 1 \quad (u_1 > c_1)$" + "\n[Agujero Blanco]",
             color="#2DD4BF", fontsize=11, fontweight="bold", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#06121E", edgecolor="#2DD4BF", alpha=0.85))

    ax1.text(R_j * 1e3 + 25.0, 2.5, "ZONA SUBCRÍTICA\n" + r"$Fr < 1 \quad (u_2 < c_2)$" + "\n[Ondas Libres]",
             color="#A78BFA", fontsize=11, fontweight="bold", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#06121E", edgecolor="#A78BFA", alpha=0.85))

    ax1.set_xlim(0, 120)
    ax1.set_ylim(0, 4.2)
    ax1.set_xlabel(r"Radio desde el Chorro $r\ [\mathrm{mm}]$", color="#CBD5E1", fontsize=11)
    ax1.set_ylabel(r"Profundidad $h\ [\mathrm{mm}]$", color="#CBD5E1", fontsize=11)
    ax1.set_title(r"Perfil Transversal de Lámina Viscosa y Salto Discontinuo de Bélanger",
                  color="#F8FAFC", fontsize=13, fontweight="bold", pad=12)
    ax1.tick_params(colors="#94A3B8")
    ax1.grid(True, color="#1E293B", ls=":", alpha=0.6)
    ax1.legend(facecolor="#0B132B", edgecolor="#334155", labelcolor="#F1F5F9", loc="upper left")

    # 2. Panel Superior Derecho: Curva del Número de Froude
    ax2 = fig.add_subplot(gs[0, 2])
    ax2.set_facecolor("#081826")

    r_fr = np.linspace(0.01, R_j, 200)
    fr_vals = []
    for r in r_fr:
        h1 = sim.film_thickness_upstream(r)
        u1 = sim.mean_velocity_upstream(r, h1)
        fr_vals.append(u1 / np.sqrt(sim.fluid.g * h1))

    ax2.plot(r_fr * 1e3, fr_vals, color="#38BDF8", lw=2.5)
    ax2.axhline(1.0, color="#F43F5E", ls=":", lw=2.0, label=r"$Fr = 1$ (Límite Sónico)")
    ax2.scatter([R_j * 1e3], [sim.jump_metrics["Fr1"]], color="#FBBF24", s=90, zorder=5,
                label=rf"$Fr_1 \approx {sim.jump_metrics['Fr1']:.2f}$")

    ax2.set_xlabel(r"Radio $r\ [\mathrm{mm}]$", color="#CBD5E1", fontsize=10)
    ax2.set_ylabel(r"Número de Froude $Fr = u / \sqrt{gh}$", color="#CBD5E1", fontsize=10)
    ax2.set_title(r"Evolución Radial del Froude", color="#F8FAFC", fontsize=12, fontweight="bold")
    ax2.tick_params(colors="#94A3B8")
    ax2.grid(True, color="#1E293B", ls=":", alpha=0.6)
    ax2.legend(facecolor="#0B132B", edgecolor="#334155", labelcolor="#F1F5F9", loc="upper right")

    # 3. Panel Inferior Izquierdo: Velocidad de Chorro vs Velocidad de Onda
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor("#081826")

    u1_vals = [sim.mean_velocity_upstream(r, sim.film_thickness_upstream(r)) for r in r_fr]
    c1_vals = [np.sqrt(sim.fluid.g * sim.film_thickness_upstream(r)) for r in r_fr]

    ax3.plot(r_fr * 1e3, u1_vals, color="#2DD4BF", lw=2.5, label=r"Velocidad de Flujo $u_1(r)$")
    ax3.plot(r_fr * 1e3, c1_vals, color="#F59E0B", lw=2.5, ls="--", label=r"Velocidad de Onda $c_1(r) = \sqrt{gh}$")
    ax3.set_xlabel(r"Radio $r\ [\mathrm{mm}]$", color="#CBD5E1", fontsize=10)
    ax3.set_ylabel(r"Velocidad $[\mathrm{m/s}]$", color="#CBD5E1", fontsize=10)
    ax3.set_title(r"Condición de Bloqueo de Onda: $u_1 > c_1$", color="#F8FAFC", fontsize=12, fontweight="bold")
    ax3.tick_params(colors="#94A3B8")
    ax3.grid(True, color="#1E293B", ls=":", alpha=0.6)
    ax3.legend(facecolor="#0B132B", edgecolor="#334155", labelcolor="#F1F5F9", loc="upper right")

    # 4. Panel Inferior Central: Relación de Dispersión Onda Grav-Capilar
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor("#081826")

    k_arr = np.linspace(10.0, 800.0, 300)
    c_thin = [sim.dispersion_wave_speed(k, sim.jump_metrics["h1_mm"] * 1e-3) for k in k_arr]
    c_deep = [sim.dispersion_wave_speed(k, sim.jump_metrics["h2_mm"] * 1e-3) for k in k_arr]

    ax4.plot(k_arr, c_thin, color="#2DD4BF", lw=2.0, label=r"Lámina Delgada $h_1$")
    ax4.plot(k_arr, c_deep, color="#A78BFA", lw=2.0, label=r"Charco Exterior $h_2$")
    ax4.axhline(sim.jump_metrics["u1_mps"], color="#F43F5E", ls="--", lw=1.5, label=r"Flujo $u_1(R_j)$")

    ax4.set_xlabel(r"Número de Onda $k\ [\mathrm{rad/m}]$", color="#CBD5E1", fontsize=10)
    ax4.set_ylabel(r"Velocidad de Fase $c(k)\ [\mathrm{m/s}]$", color="#CBD5E1", fontsize=10)
    ax4.set_title(r"Dispersión Capilar-Gravitatoria", color="#F8FAFC", fontsize=12, fontweight="bold")
    ax4.tick_params(colors="#94A3B8")
    ax4.grid(True, color="#1E293B", ls=":", alpha=0.6)
    ax4.legend(facecolor="#0B132B", edgecolor="#334155", labelcolor="#F1F5F9", loc="lower right")

    # 5. Panel Inferior Derecho: Cuadro de Ecuaciones Maestras y Telemetría
    ax5 = fig.add_subplot(gs[1, 2])
    ax5.set_facecolor("#081826")
    ax5.axis("off")

    info_box = (
        r"$\mathbf{ECUACIONES\ GOBERNANTES:}$" + "\n\n"
        r"$\bullet\ \mathrm{Capa\ L\acute{i}mite\ (Watson)}:\ \delta(r) = 2.126\sqrt{\frac{\nu r}{V_0}}$" + "\n"
        r"$\bullet\ \mathrm{Salto\ de\ B\acute{e}langer}:\ \frac{h_2}{h_1} = \frac{1}{2}\left(\sqrt{1 + 8Fr_1^2} - 1\right)$" + "\n"
        r"$\bullet\ \mathrm{Disipaci\acute{o}n\ Turbulenta}:\ \Delta E = \frac{g(h_2 - h_1)^3}{4 h_1 h_2}$" + "\n"
        r"$\bullet\ \mathrm{M\acute{e}trica\ Ac\acute{u}stica}:\ ds^2 \propto -(c^2 - u^2)dt^2 + dr^2$" + "\n\n"
        r"$\mathbf{TELEMETR\acute{I}A\ NOMINAL:}$" + "\n"
        rf"$\bullet\ Q = {sim.jet.flow_rate_lpm:.1f}\ \mathrm{{L/min}} \quad V_0 = {sim.V0:.2f}\ \mathrm{{m/s}}$" + "\n"
        rf"$\bullet\ R_j = {sim.jump_metrics['R_jump_mm']:.1f}\ \mathrm{{mm}} \quad Fr_1 = {sim.jump_metrics['Fr1']:.2f}$" + "\n"
        rf"$\bullet\ h_2/h_1 = {sim.jump_metrics['height_ratio']:.2f} \quad \Delta E = {sim.jump_metrics['delta_E_mJ_kg']:.2f}\ \mathrm{{mJ/kg}}$"
    )

    ax5.text(0.08, 0.5, info_box, color="#F1F5F9", fontsize=10.5, va="center", ha="left",
             bbox=dict(boxstyle="round,pad=0.8", facecolor="#0B1B2B", edgecolor="#2DD4BF", lw=1.5))

    # Título General Superior
    fig.suptitle("CONTINUUM LAB // SALTO HIDRÁULICO CIRCULAR & HORIZONTE DE AGUJERO BLANCO",
                 color="#F8FAFC", fontsize=17, fontweight="bold", y=0.97)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=120, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Póster científico 16:9 exportado: {output_path}")
    return output_path
