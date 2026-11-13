"""
Continuum Lab - 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
Verification and Unit Testing Suite: Physics, Mathematical Invariants, Audio & Visual QA.
"""

import os
import math
import tempfile
import numpy as np
import pytest
import openpyxl

from src.physics.rayleigh_benard_sim import RayleighBenardSim, RayleighBenardParameters
from src.physics.export_excel_benchmark import generate_rayleigh_benard_benchmark_excel
from src.audio.rayleigh_benard_audio import generate_rayleigh_benard_audio
from src.visualization.render_rayleigh_benard_video import MasterRayleighBenardRenderer
from core import assert_frame_layout


def test_physical_parameters_and_critical_thresholds():
    sim = RayleighBenardSim()
    m = sim.get_summary_metrics()

    assert m["rayleigh_critical"] == pytest.approx(1707.76, rel=1e-3)
    assert m["k_critical"] == pytest.approx(3.117, rel=1e-3)
    assert m["prandtl_number"] > 5.0
    assert m["critical_wavelength_mm"] == pytest.approx(24.19, rel=1e-2)
    assert m["delta_t_k"] == 25.0
    assert m["t_hot_c"] > m["t_cold_c"]


def test_conduction_regime_invariants():
    sim = RayleighBenardSim()
    # At subcritical Rayleigh number (e.g. Ra = 1200)
    amp = sim.get_convective_amplitude(1200.0)
    nu = sim.get_nusselt_number(1200.0)

    assert amp == 0.0
    assert nu == 1.0

    # Velocity field should be strictly zero
    xs = np.linspace(0, sim.w_m, 20)
    zs = np.linspace(0, sim.d_m, 20)
    xm, zm = np.meshgrid(xs, zs)
    u, w = sim.get_velocity_field(xm, zm, t=1.0, duration=16.0)

    assert np.all(u == 0.0)
    assert np.all(w == 0.0)


def test_convection_regime_and_nusselt_scaling():
    sim = RayleighBenardSim()
    # At supercritical Rayleigh number Ra = 35,000
    amp = sim.get_convective_amplitude(35000.0)
    nu = sim.get_nusselt_number(35000.0)
    bl = sim.get_thermal_boundary_layer_thickness_mm(nu)

    assert amp > 0.8
    assert nu > 3.0  # Convective heat transfer enhancement
    assert bl < (sim.p.cell_height_d_mm / 2.0)  # Boundary layer thinner than half depth


def test_no_penetration_boundary_conditions():
    sim = RayleighBenardSim()
    xs = np.linspace(0, sim.w_m, 30)

    # At bottom plate z = 0
    z_bot = np.zeros_like(xs)
    _, w_bot = sim.get_velocity_field(xs, z_bot, t=8.0, duration=16.0)
    assert np.allclose(w_bot, 0.0, atol=1e-7)

    # At top plate z = d
    z_top = np.full_like(xs, sim.d_m)
    _, w_top = sim.get_velocity_field(xs, z_top, t=8.0, duration=16.0)
    assert np.allclose(w_top, 0.0, atol=1e-7)


def test_divergence_free_velocity_field():
    sim = RayleighBenardSim()
    # Numerical divergence check via finite differences
    dx = 1e-4
    dz = 1e-4
    x = 0.5 * sim.w_m
    z = 0.5 * sim.d_m

    u_plus, _ = sim.get_velocity_field(np.array([x + dx]), np.array([z]), t=8.0)
    u_minus, _ = sim.get_velocity_field(np.array([x - dx]), np.array([z]), t=8.0)
    _, w_plus = sim.get_velocity_field(np.array([x]), np.array([z + dz]), t=8.0)
    _, w_minus = sim.get_velocity_field(np.array([x]), np.array([z - dz]), t=8.0)

    du_dx = (u_plus[0] - u_minus[0]) / (2.0 * dx)
    dw_dz = (w_plus[0] - w_minus[0]) / (2.0 * dz)
    div_u = du_dx + dw_dz

    assert abs(div_u) < 1e-4  # Analytically divergence-free


def test_temperature_field_bounds():
    sim = RayleighBenardSim()
    xs = np.linspace(0, sim.w_m, 25)
    zs = np.linspace(0, sim.d_m, 25)
    xm, zm = np.meshgrid(xs, zs)

    t_field = sim.get_temperature_field(xm, zm, t=8.0, duration=16.0)

    assert np.all(t_field >= sim.p.t_cold_c - 1e-5)
    assert np.all(t_field <= sim.p.t_hot_c + 1e-5)


def test_excel_benchmark_generation():
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        generate_rayleigh_benard_benchmark_excel(tmp_path)
        assert os.path.exists(tmp_path)
        wb = openpyxl.load_workbook(tmp_path, data_only=False)

        assert "Parametros_Fisicos" in wb.sheetnames
        assert "Regimen_Convectivo" in wb.sheetnames
        assert "Perfil_Temperatura" in wb.sheetnames

        ws1 = wb["Parametros_Fisicos"]
        assert ws1["C23"].value == 1707.76
        # Verify dynamic formula
        assert str(ws1["C22"].value).startswith("=")
        assert str(ws1["C26"].value).startswith("=")

    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_procedural_audio_synthesis():
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        generate_rayleigh_benard_audio(tmp_path, duration=2.0)
        assert os.path.exists(tmp_path)
        assert os.path.getsize(tmp_path) > 10000
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_visual_qa_layout_integrity():
    renderer = MasterRayleighBenardRenderer(lang="ES")
    frame = renderer.render_frame(t=8.0, dt=1.0 / 60.0)

    assert frame.shape == (1920, 1080, 3)
    # Validate mobile layout safe zones and typography
    assert_frame_layout(frame)
