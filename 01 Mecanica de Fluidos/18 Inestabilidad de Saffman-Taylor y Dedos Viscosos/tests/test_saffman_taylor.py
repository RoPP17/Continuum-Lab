"""
Continuum Lab // 01 Mecánica de Fluidos
Tests de Verificación Numérica y Aseguramiento de Calidad
18 Inestabilidad de Saffman-Taylor y Dedos Viscosos en Celda de Hele-Shaw
"""

import os
import sys
from pathlib import Path
import pytest
import numpy as np

current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.saffman_taylor_sim import SaffmanTaylorSim, SaffmanTaylorParameters
from src.visualization.render_saffman_taylor_video import MasterSaffmanTaylorRenderer
from core import assert_frame_layout


def test_saffman_taylor_parameters_validity():
    """Valida que los parámetros de entrada respeten las cotas físicas del régimen de Hele-Shaw."""
    sim = SaffmanTaylorSim()
    p = sim.p
    assert p.gap_b_mm > 0.0
    assert p.cell_radius_mm > p.nozzle_radius_mm > 0.0
    assert p.mu_2_Pa_s > p.mu_1_mPa_s * 1e-3
    assert sim.viscosity_ratio_m > 500.0  # Fuerte contraste viscoso
    assert sim.darcy_permeability > 0.0


def test_darcy_permeability_and_conservation():
    """Valida la ley de permeabilidad k = b²/12 y conservación de masa."""
    sim = SaffmanTaylorSim()
    expected_k = (0.5e-3) ** 2 / 12.0
    assert np.isclose(sim.darcy_permeability, expected_k, rtol=1e-5)

    r_0 = sim.mean_interface_radius(0.0)
    r_5 = sim.mean_interface_radius(5.0)
    r_10 = sim.mean_interface_radius(10.0)
    assert r_0 > 0.0
    assert r_10 > r_5 > r_0


def test_mean_radial_velocity_decay():
    """La velocidad frontal U(R) debe decrecer inversamente con el radio R."""
    sim = SaffmanTaylorSim()
    u_small = sim.mean_radial_velocity(0.01)
    u_large = sim.mean_radial_velocity(0.05)
    assert u_small > u_large > 0.0


def test_dispersion_relation_behavior():
    """
    Verifica que sigma(m) sea positiva para los modos inestables intermedios
    y negativa para modos muy altos estabilizados por tensión superficial.
    """
    sim = SaffmanTaylorSim()
    r_eval = sim.mean_interface_radius(8.0)

    # Modo 1 debe ser neutro / traslación
    sigma_1 = sim.dispersion_growth_rate(1, r_eval)
    assert sigma_1 == 0.0

    # Modo dominante debe ser positivo (crecimiento inestable)
    m_star = sim.most_dangerous_mode(r_eval)
    sigma_star = sim.dispersion_growth_rate(m_star, r_eval)
    assert sigma_star > 0.0

    # Modo por encima del corte m_c debe ser negativo (estabilizado por gamma)
    m_c = sim.cutoff_wavenumber(r_eval)
    sigma_high = sim.dispersion_growth_rate(int(m_c + 50), r_eval)
    assert sigma_high < 0.0


def test_cutoff_and_dominant_wavenumber():
    """Valida que m* sea menor que el corte m_c según la relación m* ≈ m_c / sqrt(3)."""
    sim = SaffmanTaylorSim()
    r_eval = sim.mean_interface_radius(8.0)
    m_c = sim.cutoff_wavenumber(r_eval)
    m_star = sim.most_dangerous_mode(r_eval)
    assert m_c > m_star >= 3


def test_dendritic_tree_growth():
    """Valida que el árbol fractal de dedos viscosos crezca y bifurque con el tiempo."""
    sim = SaffmanTaylorSim()
    tree_0 = sim.generate_dendritic_tree_skeleton(0.5)
    tree_mid = sim.generate_dendritic_tree_skeleton(6.0)
    tree_late = sim.generate_dendritic_tree_skeleton(14.0)

    assert tree_0["total_branches"] > 0
    assert tree_late["total_branches"] >= tree_mid["total_branches"] >= tree_0["total_branches"]
    assert tree_late["r_current_outer_px"] > tree_0["r_current_outer_px"]


def test_single_frame_layout_qa():
    """Renderiza un fotograma de prueba y certifica ausencia de desbordamientos de layout."""
    renderer = MasterSaffmanTaylorRenderer(lang="ES")
    frame = renderer.render_single_frame(t=8.0)
    assert frame.shape == (1920, 1080, 3)
    # Ejecuta el protocolo obligatorio de Visual QA
    assert_frame_layout(frame)
