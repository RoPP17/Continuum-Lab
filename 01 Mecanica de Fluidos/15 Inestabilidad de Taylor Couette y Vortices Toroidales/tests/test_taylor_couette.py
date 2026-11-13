"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Taylor-Couette
Unit & Mathematical Verification Test Suite
File: tests/test_taylor_couette.py
"""

import os
import sys
import math
import tempfile
import wave
from pathlib import Path
import pytest
import numpy as np
import openpyxl

current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent
if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))

from src.physics.taylor_couette_sim import TaylorCouetteSim, TaylorCouetteParameters
from src.physics.export_excel_benchmark import generate_taylor_couette_benchmark_excel
from src.audio.taylor_couette_audio import generate_taylor_couette_audio


def test_system_parameters_and_geometry():
    sim = TaylorCouetteSim()
    assert sim.r1 < sim.r2, "Inner radius must be smaller than outer radius."
    assert math.isclose(sim.d, 0.015, rel_tol=1e-5), f"Gap d expected 0.015 m, got {sim.d}"
    assert math.isclose(sim.eta, 0.850, rel_tol=1e-3), f"Radius ratio expected 0.850, got {sim.eta}"
    assert sim.lambda_z == 2.0 * sim.d, "Wavelength of toroidal pair must be 2*d."


def test_base_couette_flow_boundary_conditions():
    sim = TaylorCouetteSim()
    # At inner cylinder: v_theta = Omega_1 * R_1
    v_r1 = sim.base_azimuthal_velocity(sim.r1)
    expected_v_r1 = sim.omega1 * sim.r1
    assert math.isclose(v_r1, expected_v_r1, rel_tol=1e-5), f"Expected {expected_v_r1}, got {v_r1}"

    # At outer cylinder: v_theta = Omega_2 * R_2 = 0
    v_r2 = sim.base_azimuthal_velocity(sim.r2)
    assert math.isclose(v_r2, 0.0, abs_tol=1e-7), f"Expected 0.0 at outer wall, got {v_r2}"


def test_rayleigh_centrifugal_instability_criterion():
    """
    Verifies that the Rayleigh discriminant Phi(r) = (1/r^3) * d/dr [ (r * v_theta)^2 ] < 0
    everywhere in the fluid annulus, proving centrifugal instability.
    """
    sim = TaylorCouetteSim()
    r_samples = np.linspace(sim.r1 + 1e-4, sim.r2 - 1e-4, 25)
    for r in r_samples:
        phi = sim.rayleigh_stability_function(r)
        assert phi < 0.0, f"Rayleigh stability criterion violated at r={r}: Phi={phi} >= 0"


def test_taylor_number_and_supercritical_bifurcation():
    sim = TaylorCouetteSim()
    assert sim.ta > sim.ta_c, f"Taylor number {sim.ta} must exceed critical threshold {sim.ta_c} = 1708"
    assert sim.epsilon > 0.0, "Supercritical parameter epsilon must be positive."
    assert sim.ta_ratio > 1.5, f"Supercritical ratio expected > 1.5, got {sim.ta_ratio}"


def test_incompressible_continuity_divergence_free():
    """
    Numerically checks that the secondary Taylor vortex field satisfies div(u) = 0 in cylindrical coordinates:
    (1/r) * d(r*u_r)/dr + d(u_z)/dz = 0.
    """
    sim = TaylorCouetteSim()
    r_test = 0.5 * (sim.r1 + sim.r2)
    z_test = 0.012
    dr = 1e-6
    dz = 1e-6

    # Numerical derivatives
    ur_p, _, _ = sim.velocity_components(r_test + dr, z_test)
    ur_m, _, _ = sim.velocity_components(r_test - dr, z_test)
    d_r_ur_dr = ((r_test + dr) * ur_p - (r_test - dr) * ur_m) / (2.0 * dr)
    term_r = (1.0 / r_test) * d_r_ur_dr

    _, _, uz_p = sim.velocity_components(r_test, z_test + dz)
    _, _, uz_m = sim.velocity_components(r_test, z_test - dz)
    duz_dz = (uz_p - uz_m) / (2.0 * dz)

    div_u = term_r + duz_dz
    assert abs(div_u) < 1e-4, f"Divergence-free condition failed: div(u) = {div_u}"


def test_secondary_streamfunction_boundary_conditions():
    sim = TaylorCouetteSim()
    for z in [0.0, 0.01, 0.02, 0.03]:
        psi_inner = sim.streamfunction(sim.r1, z)
        psi_outer = sim.streamfunction(sim.r2, z)
        assert math.isclose(psi_inner, 0.0, abs_tol=1e-8), "Streamfunction at inner wall must be zero."
        assert math.isclose(psi_outer, 0.0, abs_tol=1e-8), "Streamfunction at outer wall must be zero."


def test_procedural_audio_generation():
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        generate_taylor_couette_audio(tmp_path, duration=0.5, sample_rate=22050)
        assert os.path.exists(tmp_path)
        assert os.path.getsize(tmp_path) > 1000

        with wave.open(tmp_path, "rb") as wf:
            assert wf.getnchannels() == 2, "Audio must be stereo."
            assert wf.getframerate() == 22050
            frames = wf.readframes(wf.getnframes())
            samples = np.frombuffer(frames, dtype=np.int16)
            peak = np.max(np.abs(samples)) / 32767.0
            assert peak > 0.1, "Audio must have non-zero amplitude."
            assert peak <= 1.0, "Audio must not clip."
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_excel_benchmark_generation():
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        generate_taylor_couette_benchmark_excel(tmp_path)
        assert os.path.exists(tmp_path)
        assert os.path.getsize(tmp_path) > 5000

        wb = openpyxl.load_workbook(tmp_path, data_only=False)
        expected_sheets = ["Executive Parameters", "Rayleigh Stability Analysis", "Toroidal Vortex Kinematics"]
        for s in expected_sheets:
            assert s in wb.sheetnames, f"Sheet '{s}' missing from generated workbook."
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
