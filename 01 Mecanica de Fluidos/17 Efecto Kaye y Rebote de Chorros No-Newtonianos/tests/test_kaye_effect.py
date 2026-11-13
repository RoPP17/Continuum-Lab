"""
Continuum Lab // 01 Mecánica de Fluidos
17 Efecto Kaye y Rebote de Chorros No-Newtonianos (The Kaye Effect & Leaping Liquid Jet)
Suite de Verificación y Pruebas Unitarias Automatizadas (pytest)
"""

import os
import sys
from pathlib import Path
import numpy as np
import pytest

MODULE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = MODULE_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.kaye_sim import KayeSim, KayeParameters
from src.physics.export_excel_benchmark import generate_kaye_benchmark_excel
from src.audio.kaye_audio import generate_kaye_audio
from src.visualization.render_kaye_video import MasterKayeRenderer
from core import assert_frame_layout


def test_kaye_parameters_and_geometry():
    sim = KayeSim()
    assert sim.h_fall > 0.0
    assert sim.r_0 > 0.0
    assert sim.v_0 > 0.0
    assert sim.p.density_kg_m3 > 0.0
    assert sim.p.flow_index_n < 1.0  # Comportamiento pseudoplástico adelgazante
    assert sim.p.eta_0_pa_s > 1.0
    assert sim.p.delta_air_um > 0.0
    assert sim.p.delta_slip_um > sim.p.delta_air_um


def test_impact_velocity_and_conservation_of_mass():
    sim = KayeSim()
    v_imp = sim.impact_velocity()
    r_imp = sim.jet_impact_radius()

    # Velocidad de impacto debe superar la inicial debido a la aceleración gravitatoria
    assert v_imp > sim.v_0
    assert np.isclose(v_imp, np.sqrt(sim.v_0**2 + 2.0 * sim.g * sim.h_fall), rtol=1e-3)

    # Conservación de masa: r_imp < r_0 (adelgazamiento gravitatorio del chorro)
    assert r_imp < sim.r_0
    q_0 = np.pi * (sim.r_0**2) * sim.v_0
    q_imp = np.pi * (r_imp**2) * v_imp
    assert np.isclose(q_0, q_imp, rtol=1e-3)


def test_shear_thinning_and_viscosity_collapse():
    sim = KayeSim()
    gamma_dot = sim.shear_rate_dimple()
    eta_sl = sim.slip_viscosity()
    ratio = sim.viscosity_drop_ratio()

    # Tasa de cizalla extrema en la micro-capa de deslizamiento
    assert gamma_dot > 10000.0  # s^-1

    # Viscosidad aparente debe colapsar por ley de potencia (eta_slip << eta_0)
    assert eta_sl < 0.10  # Pa*s
    assert ratio > 50.0   # Más de 50x de caída de viscosidad


def test_ballistic_leaping_kinematics():
    sim = KayeSim()
    v_leap = sim.leap_velocity()
    h_max = sim.max_leap_height()
    r_leap = sim.ballistic_range()
    t_fl = sim.flight_duration()

    # Velocidad de salto menor o igual a impacto (por disipación parcial de deslizamiento)
    assert 0.0 < v_leap <= sim.impact_velocity()

    # Altura máxima y alcance consistentes con balística parabólica
    expected_h = ((v_leap * np.sin(sim.theta_rad))**2) / (2.0 * sim.g)
    assert np.isclose(h_max, expected_h, rtol=1e-3)
    assert h_max > 0.05  # Más de 5 cm de elevación

    expected_r = ((v_leap**2) * np.sin(2.0 * sim.theta_rad)) / sim.g
    assert np.isclose(r_leap, expected_r, rtol=1e-3)
    assert t_fl > 0.15


def test_reynolds_and_deborah_numbers():
    sim = KayeSim()
    re_0, re_sl = sim.reynolds_numbers()
    de = sim.deborah_number()

    # En reposo el fluido es muy viscoso (Re_0 pequeño), en la capa slip Re aumenta
    assert re_0 < re_sl
    # Cohesión elástica alta: De >> 1 evita dispersión capilar en gotas
    assert de > 10.0


def test_excel_benchmark_generation(tmp_path):
    excel_path = tmp_path / "test_kaye.xlsx"
    out = generate_kaye_benchmark_excel(str(excel_path))
    assert os.path.exists(out)
    assert os.path.getsize(out) > 5000


def test_audio_generation(tmp_path):
    wav_path = tmp_path / "test_kaye.wav"
    out = generate_kaye_audio(str(wav_path), duration=1.0)
    assert os.path.exists(out)
    assert os.path.getsize(out) > 44100 * 4 * 0.9


def test_video_frame_layout_and_zero_underscores():
    renderer = MasterKayeRenderer(lang="ES")
    frame = renderer.render_single_frame(t=3.0, dt=1.0/60.0)
    assert frame.shape == (1920, 1080, 3)

    # Verificación estricta de zonas seguras y ausencia de fallos
    assert_frame_layout(frame)
