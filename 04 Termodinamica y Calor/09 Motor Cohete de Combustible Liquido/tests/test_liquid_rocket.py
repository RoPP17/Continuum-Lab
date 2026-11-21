"""
Unit tests for Liquid Rocket Engine (de Laval Nozzle, Bartz Regenerative Cooling & Turbopump):
  - Exact sonic choking at throat M(x_t) = 1.000, subsonic upstream, supersonic M_e > 4.0
  - Area-Mach analytical residual < 1e-10
  - Mass flow continuity rho * v * A conserved within 0.1% across all 200 axial stations
  - Conjugate regenerative cooling: peak q'' > 65 MW/m^2 and cooled CuCrZr wall < 1,358 K melt limit
  - Turbopump power & vacuum thrust/Isp performance bounds
  - Dynamic formula-driven Excel benchmark workbook integrity
  - Finite 3-layer stereo audio synthesis
"""

import math
from pathlib import Path
import sys

import numpy as np
import openpyxl

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.audio.rocket_audio import synthesize_rocket_audio_layers
from src.physics.export_excel_benchmark import generate_rocket_benchmark_excel
from src.physics.liquid_rocket_sim import (
    RocketEngineParams,
    _area_mach_relation,
    compute_altitude_performance,
    compute_nozzle_axial_profile,
)


def test_sonic_choke_and_area_mach_residual():
    params = RocketEngineParams()
    prof = compute_nozzle_axial_profile(params, n_pts=201)
    idx_t = int(prof["idx_throat"])
    mach = prof["mach"]
    ar = prof["area_ratio"]

    assert abs(float(mach[idx_t]) - 1.0) < 1e-9
    assert np.all(mach[:idx_t] < 1.0)
    assert np.all(mach[idx_t + 1 :] > 1.0)
    assert float(prof["mach_exit"]) > 4.0

    max_res = 0.0
    for m_val, ar_val in zip(mach, ar):
        res = abs(_area_mach_relation(float(m_val), params.gamma) - float(ar_val))
        max_res = max(max_res, res)
    assert max_res < 1e-10, f"Area-Mach residual too large: {max_res}"


def test_mass_flow_continuity_conservation():
    params = RocketEngineParams()
    prof = compute_nozzle_axial_profile(params, n_pts=201)
    m_dot_ref = float(prof["m_dot_total_kgs"])
    rel_err = np.max(np.abs(prof["m_dot_local"] - m_dot_ref)) / m_dot_ref
    assert rel_err < 1e-3, f"Mass continuity drifted: {rel_err:.6f}"


def test_conjugate_regenerative_cooling_survival():
    params = RocketEngineParams()
    prof = compute_nozzle_axial_profile(params, n_pts=201)
    assert prof["peak_heat_flux_mw_m2"] > 65.0
    assert prof["t_aw_throat_k"] > 3200.0
    assert prof["peak_wall_temp_k"] < params.t_melt_copper_k
    assert prof["wall_margin_k"] > 200.0
    assert prof["coolant_outlet_k"] > params.t_coolant_in_k


def test_turbopump_and_altitude_thrust_performance():
    params = RocketEngineParams()
    prof = compute_nozzle_axial_profile(params, n_pts=201)
    assert prof["pump_power_mw"] > 40.0
    assert prof["thrust_vac_kn"] > 2000.0
    assert prof["isp_vac_s"] > 340.0

    alt = compute_altitude_performance(params, np.array([0.0, 40.0, 100.0]), profile=prof)
    assert alt["thrust_kn"][2] > alt["thrust_kn"][0]
    assert math.isclose(float(alt["thrust_kn"][2]), float(prof["thrust_vac_kn"]), rel_tol=1e-6)


def test_excel_benchmark_dynamic_formulas(tmp_path):
    xlsx_path = generate_rocket_benchmark_excel(tmp_path / "rocket_bench.xlsx")
    assert xlsx_path.exists()
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws_sum = wb["Rocket Engine Summary"]
    ws_ax = wb["Axial Nozzle & Cooling Profile"]
    ws_alt = wb["Altitude & Propellant Benchmark"]

    assert str(ws_sum["C19"].value).startswith("=PI()*C9^2")
    assert str(ws_sum["C20"].value).startswith("=C19*C10")
    assert str(ws_sum["C26"].value).startswith("=MAX('Axial Nozzle & Cooling Profile'!G4:G54)")
    assert str(ws_sum["C27"].value).startswith("=MAX('Axial Nozzle & Cooling Profile'!H4:H54)")
    assert str(ws_sum["C28"].value).startswith("=C14-C27")
    assert str(ws_ax["C4"].value).startswith("=(PI()*B4^2)/'Rocket Engine Summary'!$C$19")
    assert str(ws_alt["D4"].value).startswith("=(C4*1000)/('Rocket Engine Summary'!$C$21*9.80665)")


def test_audio_synthesizer_produces_finite_stereo():
    dummy_timeline = {
        "total_duration_s": 12.0,
        "scenes": [
            {"scene_id": "01_hook_paradox", "start_s": 0.0, "end_s": 2.0, "cues": {"flame_cue": 1.1}},
            {"scene_id": "02_turbopump_heart", "start_s": 2.0, "end_s": 4.0, "cues": {"pump_cue": 3.0}},
            {"scene_id": "03_regen_cooling_wall", "start_s": 4.0, "end_s": 6.0, "cues": {"coolant_cue": 5.0}},
            {"scene_id": "04_injector_combustion", "start_s": 6.0, "end_s": 8.0, "cues": {"ignite_cue": 7.0}},
            {"scene_id": "05_delaval_throat_mach", "start_s": 8.0, "end_s": 10.0, "cues": {"mach_cue": 9.0}},
            {"scene_id": "06_isp_cta", "start_s": 10.0, "end_s": 12.0, "cues": {"thrust_cue": 11.0}},
        ],
    }
    sfx, music = synthesize_rocket_audio_layers(dummy_timeline, sr=44100)
    assert sfx.shape == music.shape
    assert sfx.shape[1] == 2
    assert np.all(np.isfinite(sfx))
    assert np.all(np.isfinite(music))
    assert np.max(np.abs(sfx)) <= 0.95
    assert np.max(np.abs(music)) <= 0.95
