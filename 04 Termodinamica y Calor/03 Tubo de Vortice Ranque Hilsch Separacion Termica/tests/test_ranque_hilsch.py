"""
Continuum Lab // 04 Termodinámica y Calor
Tests de Verificación Numérica y Aseguramiento de Calidad
03 Tubo de Vórtice de Ranque-Hilsch y Separación Térmica Espontánea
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

from src.physics.ranque_hilsch_sim import RanqueHilschSim, RanqueHilschParameters
from src.visualization.render_ranque_hilsch_video import MasterRanqueHilschRenderer
from core import assert_frame_layout


def test_ranque_hilsch_parameters_validity():
    """Valida que los parámetros de entrada respeten las cotas físicas y de conservación."""
    sim = RanqueHilschSim()
    p = sim.p
    assert p.p_inlet_bar > p.p_exhaust_bar > 0.0
    assert 0.0 < p.cold_mass_fraction_y_c < 1.0
    assert np.isclose(sim.y_c + sim.y_h, 1.0, rtol=1e-6)
    assert p.tube_radius_mm > p.cold_orifice_dia_mm / 2.0 > 0.0
    assert p.tube_length_mm > p.tube_radius_mm


def test_first_law_enthalpy_conservation():
    """
    Verifica con estricta precisión termodinámica la 1ra Ley de la Termodinámica:
    T_0 = y_c * T_c + (1 - y_c) * T_h.
    """
    sim = RanqueHilschSim()
    t_0_k = sim.t_0_k
    t_c_k = sim.cold_temperature_k()
    t_h_k = sim.hot_temperature_k()
    y_c = sim.y_c
    y_h = sim.y_h

    # Balance total de entalpía (c_p constante)
    t_mix_k = y_c * t_c_k + y_h * t_h_k
    assert np.isclose(t_mix_k, t_0_k, rtol=1e-5), f"Fallo en balance: T_mix={t_mix_k} vs T_0={t_0_k}"

    # En Celsius: T_0_c = y_c * T_c_c + y_h * T_h_c
    t_mix_c = y_c * sim.cold_temperature_c() + y_h * sim.hot_temperature_c()
    assert np.isclose(t_mix_c, sim.p.t_inlet_c, rtol=1e-5)


def test_second_law_and_isentropic_limit():
    """
    La caída de temperatura real hacia la corriente fría no puede exceder
    el límite de expansión isentrópica máxima (Segunda Ley).
    """
    sim = RanqueHilschSim()
    delta_t_isen = sim.isentropic_temperature_drop()
    delta_t_real = sim.t_0_k - sim.cold_temperature_k()

    assert delta_t_isen > 0.0
    assert delta_t_real > 0.0
    assert delta_t_real < delta_t_isen
    assert 0.35 < (delta_t_real / delta_t_isen) < 0.65  # Rango de eficiencia experimental típico


def test_extreme_centrifugal_dynamics():
    """Verifica que las aceleraciones centrífugas superen 10^5 g y el giro supere 500,000 RPM."""
    sim = RanqueHilschSim()
    rpm = sim.angular_velocity_rpm()
    acc_g = sim.centrifugal_acceleration_g()

    assert rpm > 500000.0, f"RPM calculadas: {rpm}"
    assert acc_g > 500000.0, f"Aceleración centrífuga: {acc_g} g"


def test_rankine_vortex_velocity_profile():
    """
    Verifica que el vórtice combinado de Rankine tenga velocidad nula en el eje,
    crecimiento lineal en el núcleo y decaimiento en la zona exterior.
    """
    sim = RanqueHilschSim()
    r_core = sim.r_core
    r_tube = sim.r_tube

    # Velocidad en el centro debe ser 0
    assert np.isclose(sim.tangential_velocity_profile(0.0), 0.0)

    # Crecimiento lineal en el núcleo
    v_half_core = sim.tangential_velocity_profile(0.5 * r_core)
    v_core = sim.tangential_velocity_profile(r_core)
    assert np.isclose(v_half_core, 0.5 * v_core, rtol=1e-4)

    # Decaimiento fuera del núcleo
    v_outer = sim.tangential_velocity_profile(0.9 * r_tube)
    assert v_outer < v_core


def test_temperature_radial_gradient():
    """Verifica que la temperatura aumente monótonamente desde el eje frío hasta la periferia caliente."""
    sim = RanqueHilschSim()
    r_tube = sim.r_tube

    t_center = sim.temperature_radial_profile_c(0.0)
    t_mid = sim.temperature_radial_profile_c(0.42 * r_tube)
    t_wall = sim.temperature_radial_profile_c(r_tube)

    assert t_center < t_mid < t_wall
    assert np.isclose(t_center, sim.cold_temperature_c(), atol=1.0)
    assert np.isclose(t_wall, sim.hot_temperature_c(), atol=1.0)


def test_frame_layout_visual_qa():
    """Certifica mediante el validador oficial que el frame respeta márgenes y zonas seguras."""
    renderer = MasterRanqueHilschRenderer(width=1080, height=1920, fps=60, lang="ES")
    frame = renderer.render_single_frame(t=6.0)
    assert frame.shape == (1920, 1080, 3)
    # Valida layout sin excepciones
    assert_frame_layout(frame)
