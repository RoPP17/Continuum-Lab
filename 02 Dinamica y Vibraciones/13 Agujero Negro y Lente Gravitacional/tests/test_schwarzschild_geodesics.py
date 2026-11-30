"""
Continuum Lab — Black Hole Gravitational Lensing & Photon Rings
File: tests/test_schwarzschild_geodesics.py
"""

import math
from pathlib import Path
import sys

import numpy as np

MODULE_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_ROOT.parents[1]
CORE_ROOT = PROJECT_ROOT / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))
if str(CORE_ROOT) not in sys.path:
    sys.path.insert(0, str(CORE_ROOT))

from core.visual_qa import assert_frame_layout
from src.physics.schwarzschild_geodesics import (
    B_CRIT,
    R_ISCO,
    R_PHOTON,
    R_S,
    BlackHoleRayTracer,
    SchwarzschildGeodesicSolver,
)


def test_analytical_schwarzschild_constants() -> None:
    solver = SchwarzschildGeodesicSolver()
    assert math.isclose(solver.event_horizon_radius(), 2.0, rel_tol=1e-9)
    assert math.isclose(solver.photon_sphere_radius(), 3.0, rel_tol=1e-9)
    assert math.isclose(solver.shadow_radius(), 3.0 * math.sqrt(3.0), rel_tol=1e-9)
    assert math.isclose(solver.isco_radius(), 6.0, rel_tol=1e-9)
    assert math.isclose(solver.isco_local_velocity(), 0.50, rel_tol=1e-9)
    assert math.isclose(R_PHOTON / R_S, 1.5, rel_tol=1e-9)
    assert math.isclose(B_CRIT / R_S, 1.5 * math.sqrt(3.0), rel_tol=1e-9)
    assert math.isclose(R_ISCO / R_S, 3.0, rel_tol=1e-9)


def test_rk4_capture_and_escape_boundary() -> None:
    solver = SchwarzschildGeodesicSolver()
    _, _, cap_in, _ = solver.compute_equatorial_ray(0.99 * B_CRIT, r_start=18.0, psi_max=4.0 * math.pi, n_steps=1200)
    _, _, cap_out, defl_out = solver.compute_equatorial_ray(1.01 * B_CRIT, r_start=18.0, psi_max=4.0 * math.pi, n_steps=1400)
    assert cap_in is True
    assert cap_out is False
    assert defl_out > math.pi


def test_weak_field_einstein_deflection() -> None:
    solver = SchwarzschildGeodesicSolver()
    b = 25.0
    _, _, cap, defl = solver.compute_equatorial_ray(b, r_start=180.0, psi_max=2.5 * math.pi, n_steps=1600)
    assert cap is False
    einstein_2pn = (4.0 / b) + (15.0 * math.pi) / (4.0 * b * b)
    rel_err_2pn = abs(defl - einstein_2pn) / einstein_2pn
    assert rel_err_2pn < 0.025

    _, _, cap50, defl50 = solver.compute_equatorial_ray(50.0, r_start=500.0, psi_max=2.5 * math.pi, n_steps=1600)
    assert cap50 is False
    assert abs(defl50 - (4.0 / 50.0)) / (4.0 / 50.0) < 0.07


def test_doppler_beaming_asymmetry_and_qa_frame() -> None:
    solver = SchwarzschildGeodesicSolver()
    tracer = BlackHoleRayTracer(solver=solver)

    frame_sym = tracer.render_frame(theta_0_deg=78.0, t_anim=0.0, doppler_strength=0.0)
    frame_dopp = tracer.render_frame(theta_0_deg=78.0, t_anim=0.0, doppler_strength=1.0)

    assert frame_dopp.shape == (1920, 1080, 3)
    assert frame_dopp.dtype == np.uint8

    # Luminance in left vs right halves (approaching X < 0 should be brighter when doppler_strength=1.0)
    lum_sym_l = float(np.mean(frame_sym[500:1420, :540]))
    lum_sym_r = float(np.mean(frame_sym[500:1420, 540:]))
    assert abs(lum_sym_l - lum_sym_r) / max(1e-3, lum_sym_l) < 0.25

    lum_dopp_l = float(np.mean(frame_dopp[500:1420, :540]))
    lum_dopp_r = float(np.mean(frame_dopp[500:1420, 540:]))
    assert lum_dopp_l > 1.35 * lum_dopp_r

    # Must pass automated Safe Zone visual QA
    assert_frame_layout(frame_dopp, name="unit_test_bh_frame", cards=[], strings=["RELATIVISTIC DOPPLER"])
