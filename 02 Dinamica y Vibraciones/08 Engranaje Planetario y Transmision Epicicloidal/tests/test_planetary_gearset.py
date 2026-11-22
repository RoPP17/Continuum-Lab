"""
Unit tests for Planetary Gearset & Epicyclic Transmission:
  - Coaxial constraint Z_R = Z_S + 2*Z_P, assembly integrality (Z_S+Z_R)%N_P = 0, clearance
  - Exact Willis kinematics & pitch-point tangential speed equality (< 1e-12)
  - Zero-overlap involute tooth meshing across Sun, 3 Planets, and internal Ring at arbitrary angles
  - Merritt / Tuplin efficiency ordering (overdrive > underdrive > reverse > 0.97)
  - Static torque equilibrium (tau_S + tau_C + tau_R = 0) & ideal power conservation
  - 3-planet load sharing (3.00x Lewis bending reduction, sqrt(3)x Hertzian reduction)
  - Exact 120-deg radial force cancellation (||sum F_r|| < 1e-11 N)
  - Hybrid e-CVT zero-clutch launch (0 RPM) to highway overdrive (+2,800 RPM)
  - Dynamic formula-driven Excel benchmark integrity across all 3 sheets
  - Finite 3-layer stereo audio synthesis
"""

import math
from pathlib import Path
import sys

import cv2
import numpy as np
import openpyxl

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.audio.planetary_audio import synthesize_planetary_audio_layers
from src.physics.export_excel_benchmark import generate_planetary_benchmark_excel
from src.physics.planetary_gearset_sim import (
    PlanetaryGearParams,
    compute_contact_ratios,
    compute_hybrid_ecvt_sweep,
    compute_mesh_efficiency,
    compute_operating_modes,
    compute_stress_and_balance,
    generate_external_gear_polygon,
    generate_internal_ring_polygon,
    solve_willis_kinematics,
    solve_willis_speeds,
)


def _rotate_and_translate(poly_mm: np.ndarray, angle_rad: float, tx_mm: float = 0.0, ty_mm: float = 0.0) -> np.ndarray:
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    x = poly_mm[:, 0] * c - poly_mm[:, 1] * s + tx_mm
    y = poly_mm[:, 0] * s + poly_mm[:, 1] * c + ty_mm
    return np.stack([x, y], axis=1)


def test_assembly_integrality_and_clearance():
    p = PlanetaryGearParams()
    assert p.z_ring == p.z_sun + 2 * p.z_planet
    assert (p.z_sun + p.z_ring) % p.n_planets == 0
    assert p.assembly_index == 32
    assert p.planet_clearance_mm > 35.0


def test_willis_speeds_and_pitch_equality():
    p = PlanetaryGearParams()
    test_cases = [
        {"omega_sun_rpm": 3000.0, "omega_ring_rpm": 0.0},
        {"omega_sun_rpm": 0.0, "omega_carrier_rpm": 3000.0},
        {"omega_sun_rpm": 3000.0, "omega_carrier_rpm": 0.0},
        {"omega_sun_rpm": 6000.0, "omega_carrier_rpm": 1500.0},
    ]
    for kw in test_cases:
        sp = solve_willis_speeds(p, **kw)
        lhs = sp["omega_sun_rpm"] * p.z_sun + sp["omega_ring_rpm"] * p.z_ring
        rhs = sp["omega_carrier_rpm"] * (p.z_sun + p.z_ring)
        assert abs(lhs - rhs) < 1e-10
        assert sp["pitch_residual"] < 1e-12


def test_involute_zero_overlap_meshing():
    """Rasterizes Sun, 3 Planets, and internal Ring at arbitrary angles to prove zero tooth interference."""
    p = PlanetaryGearParams()
    sun_poly = generate_external_gear_polygon(p.z_sun, p.module_mm, p.pressure_angle_deg)
    pl_poly = generate_external_gear_polygon(p.z_planet, p.module_mm, p.pressure_angle_deg)
    ring_inner_poly = generate_internal_ring_polygon(p.z_ring, p.module_mm, p.pressure_angle_deg)

    scale = 6.0  # px per mm -> canvas ~ 1300x1300
    sz = 1320
    cx = sz * 0.5
    cy = sz * 0.5

    for th_s, th_c in [(0.0, 0.0), (0.37, 0.0925), (1.13, 0.65)]:
        kin = solve_willis_kinematics(p, theta_sun_rad=th_s, theta_carrier_rad=th_c)

        sun_m = np.zeros((sz, sz), dtype=np.uint8)
        sun_w = _rotate_and_translate(sun_poly, th_s)
        sun_px = np.round(np.stack([cx + sun_w[:, 0] * scale, cy - sun_w[:, 1] * scale], axis=1)).astype(np.int32)
        cv2.fillPoly(sun_m, [sun_px], 1, lineType=cv2.LINE_8)

        ring_m = np.zeros((sz, sz), dtype=np.uint8)
        cv2.circle(ring_m, (int(cx), int(cy)), int((p.r_ring_mm + 12.0) * scale), 1, -1, lineType=cv2.LINE_8)
        ring_w = _rotate_and_translate(ring_inner_poly, float(kin["theta_ring_rad"]))
        ring_px = np.round(np.stack([cx + ring_w[:, 0] * scale, cy - ring_w[:, 1] * scale], axis=1)).astype(np.int32)
        cv2.fillPoly(ring_m, [ring_px], 0, lineType=cv2.LINE_8)

        for beta_k, th_pk in zip(kin["carrier_arm_angles_rad"], kin["planet_angles_rad"]):
            pl_m = np.zeros((sz, sz), dtype=np.uint8)
            tx = p.center_distance_mm * math.cos(beta_k)
            ty = p.center_distance_mm * math.sin(beta_k)
            pl_w = _rotate_and_translate(pl_poly, th_pk, tx_mm=tx, ty_mm=ty)
            pl_px = np.round(np.stack([cx + pl_w[:, 0] * scale, cy - pl_w[:, 1] * scale], axis=1)).astype(np.int32)
            cv2.fillPoly(pl_m, [pl_px], 1, lineType=cv2.LINE_8)

            sun_overlap = int(np.sum((sun_m & pl_m) > 0))
            ring_overlap = int(np.sum((ring_m & pl_m) > 0))
            assert sun_overlap == 0, f"Sun-Planet overlap {sun_overlap} px at th_s={th_s}, th_c={th_c}"
            assert ring_overlap == 0, f"Planet-Ring overlap {ring_overlap} px at th_s={th_s}, th_c={th_c}"


def test_operating_modes_efficiency_and_equilibrium():
    p = PlanetaryGearParams()
    eps_sp, eps_pr = compute_contact_ratios(p)
    assert 1.4 < eps_sp < 1.9
    assert eps_pr > 1.5

    mesh = compute_mesh_efficiency(p)
    assert 0.97 < mesh["eta_0"] < 1.0

    modes = compute_operating_modes(p)
    ud, od, rv, dd = modes["underdrive"], modes["overdrive"], modes["reverse"], modes["direct_drive"]

    assert math.isclose(ud.ratio, 4.0, rel_tol=1e-9)
    assert math.isclose(od.ratio, 0.75, rel_tol=1e-9)
    assert math.isclose(rv.ratio, -3.0, rel_tol=1e-9)
    assert math.isclose(dd.ratio, 1.0, rel_tol=1e-9)

    assert dd.efficiency > od.efficiency > ud.efficiency > rv.efficiency > 0.97
    for m in modes.values():
        torque_sum = m.torque_sun_nm + m.torque_carrier_nm + m.torque_ring_nm
        assert abs(torque_sum) < 1e-10, f"Static torque imbalance in {m.mode_id}: {torque_sum}"


def test_load_sharing_and_radial_cancellation():
    p = PlanetaryGearParams()
    st = compute_stress_and_balance(p)
    assert math.isclose(st.bending_reduction_factor, 3.0, rel_tol=1e-9)
    assert math.isclose(st.contact_reduction_factor, math.sqrt(3.0), rel_tol=1e-9)
    assert st.radial_sum_mag_n < 1e-11
    assert st.sigma_b_planet_mpa < 130.0
    assert st.sigma_h_planet_mpa < 650.0


def test_hybrid_ecvt_sweep():
    p = PlanetaryGearParams()
    sw = compute_hybrid_ecvt_sweep(p, omega_carrier_rpm=1500.0, omega_sun_start=6000.0, omega_sun_end=-2400.0, n_points=25)
    assert abs(float(sw["omega_ring_rpm"][0]) - 0.0) < 1e-9
    assert abs(float(sw["omega_ring_rpm"][-1]) - 2800.0) < 1e-9
    assert np.all(np.diff(sw["omega_ring_rpm"]) > 0.0)


def test_excel_benchmark_dynamic_formulas(tmp_path):
    xlsx_path = generate_planetary_benchmark_excel(tmp_path / "planetary_bench.xlsx")
    assert xlsx_path.exists()
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws_sum = wb["Planetary Gearset Summary"]
    ws_mod = wb["Operating Modes & Willis Law"]
    ws_ecv = wb["Hybrid e-CVT Nomogram Sweep"]

    assert str(ws_sum["C16"].value) == "=C8/C6"
    assert str(ws_sum["C22"].value) == "=MOD(C6+C8,C9)"
    assert str(ws_sum["C32"].value) == "=C30/C31"
    assert str(ws_sum["C35"].value).startswith("=MAX('Operating Modes & Willis Law'!I4:I7)")
    assert str(ws_sum["C36"].value).startswith("=MAX('Operating Modes & Willis Law'!G4:G7)")
    assert str(ws_mod["M4"].value) == "=J4+K4+L4"
    assert str(ws_mod["M6"].value) == "=J6+K6+L6"
    assert str(ws_ecv["C4"].value).startswith("=(('Planetary Gearset Summary'!$C$6+'Planetary Gearset Summary'!$C$8)*B4")
    assert str(ws_ecv["F4"].value).startswith("=IF(ABS(C4)<1E-6,0,B4/C4)")


def test_audio_synthesizer_produces_finite_stereo():
    dummy_timeline = {
        "total_duration_s": 12.0,
        "scenes": [
            {"scene_id": "01_hook_paradox", "start_s": 0.0, "end_s": 2.0, "cues": {"backward_cue": 1.4}},
            {"scene_id": "02_underdrive_torque", "start_s": 2.0, "end_s": 4.0, "cues": {"lock_cue": 2.2, "torque_cue": 3.5}},
            {"scene_id": "03_overdrive_reverse", "start_s": 4.0, "end_s": 6.0, "cues": {"swap_cue": 4.2, "reverse_cue": 5.1}},
            {"scene_id": "04_macro_involute_load", "start_s": 6.0, "end_s": 8.0, "cues": {"cancel_cue": 7.4}},
            {"scene_id": "05_hybrid_power_split", "start_s": 8.0, "end_s": 10.0, "cues": {"unlock_cue": 8.2, "infinite_cue": 9.4}},
            {"scene_id": "06_payoff_cta", "start_s": 10.0, "end_s": 12.0, "cues": {"ev_cue": 11.2}},
        ],
    }
    sfx, music = synthesize_planetary_audio_layers(dummy_timeline, sr=44100)
    assert sfx.shape == music.shape
    assert sfx.shape[1] == 2
    assert np.all(np.isfinite(sfx))
    assert np.all(np.isfinite(music))
    assert np.max(np.abs(sfx)) <= 0.95
    assert np.max(np.abs(music)) <= 0.95
