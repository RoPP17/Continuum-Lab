"""
Continuum Lab // 01 Mecánica de Fluidos
16 Efecto Weissenberg y Varilla Trepadora (Weissenberg Effect & Rod Climbing)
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

from src.physics.weissenberg_sim import WeissenbergSim, WeissenbergParameters
from src.physics.export_excel_benchmark import generate_weissenberg_benchmark_excel
from src.audio.weissenberg_audio import generate_weissenberg_audio
from src.visualization.render_weissenberg_video import MasterWeissenbergRenderer
from core import assert_frame_layout


def test_weissenberg_geometry_and_parameters():
    sim = WeissenbergSim()
    assert sim.r_rod > 0.0
    assert sim.r_cup > sim.r_rod
    assert sim.p.density_kg_m3 > 0.0
    assert sim.p.eta_0_pa_s > 0.0
    assert sim.p.relaxation_time_s > 0.0
    assert sim.psi_1 > 0.0
    assert sim.psi_2 < 0.0


def test_shear_rate_and_azimuthal_velocity():
    sim = WeissenbergSim()
    r_arr = np.linspace(sim.r_rod, sim.r_cup, 50)
    v_theta = sim.azimuthal_velocity(r_arr)
    gamma_dot = sim.shear_rate(r_arr)

    # Condición de no deslizamiento en r = R1: v_theta = Omega * R1
    expected_v1 = sim.p.omega_rad_s * sim.r_rod
    assert np.isclose(v_theta[0], expected_v1, rtol=1e-3)

    # Condición de reposo en la pared exterior r = R2: v_theta = 0
    assert np.isclose(v_theta[-1], 0.0, atol=1e-5)

    # La tasa de cizalla debe ser máxima en la varilla y decrecer hacia afuera
    assert gamma_dot[0] > gamma_dot[-1]
    assert np.all(gamma_dot > 0.0)


def test_first_and_second_normal_stresses():
    sim = WeissenbergSim()
    r_arr = np.linspace(sim.r_rod, sim.r_cup, 30)
    n1, n2 = sim.normal_stresses(r_arr)

    # N1 > 0 (tracción elástica a lo largo de las líneas de corriente)
    assert np.all(n1 > 0.0)
    # N2 < 0 (segunda diferencia normal negativa)
    assert np.all(n2 < 0.0)
    # Magnitud máxima en la pared del rotor
    assert n1[0] > n1[-1]
    assert abs(n2[0]) > abs(n2[-1])


def test_joseph_fosdick_climbing_profile():
    sim = WeissenbergSim()
    h_climb_m = sim.climbing_height_at_rod()
    h_newton_m = sim.newtonian_profile(np.array([sim.r_rod]))[0]

    # El fluido viscoelástico debe subir (h > 0)
    assert h_climb_m > 0.010  # Elevación física positiva demostrada
    # El fluido newtoniano debe bajar (h < 0)
    assert h_newton_m < 0.0

    # Delta neto de trepado
    delta_h = h_climb_m - h_newton_m
    assert delta_h > h_climb_m


def test_critical_climbing_condition():
    sim = WeissenbergSim()
    crit = sim.critical_climbing_condition()
    assert crit["climbs_up"] is True
    assert crit["elasticity_ratio"] > 1.0


def test_excel_benchmark_generation(tmp_path):
    excel_path = tmp_path / "test_weissenberg.xlsx"
    out = generate_weissenberg_benchmark_excel(str(excel_path))
    assert os.path.exists(out)
    assert os.path.getsize(out) > 5000


def test_audio_generation(tmp_path):
    wav_path = tmp_path / "test_weissenberg.wav"
    out = generate_weissenberg_audio(str(wav_path), duration=1.0)
    assert os.path.exists(out)
    assert os.path.getsize(out) > 44100 * 4 * 0.9


def test_video_frame_layout_and_zero_underscores():
    renderer = MasterWeissenbergRenderer(lang="ES")
    frame = renderer.render_single_frame(t=3.0, dt=1.0/60.0)
    assert frame.shape == (1920, 1080, 3)

    # Verificación estricta de zonas seguras y ausencia de fallos
    assert_frame_layout(frame)
