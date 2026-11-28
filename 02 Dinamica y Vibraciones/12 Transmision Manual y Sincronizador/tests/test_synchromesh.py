"""Unit tests for Manual Transmission & Brass Cone Synchromesh Physics."""

import math
from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.synchromesh_sim import (
    SynchroParams,
    baulk_index_torque_nm,
    baulk_safety_factor,
    compute_synchromesh_summary,
    cone_friction_torque_nm,
    is_self_locking,
)


def test_constant_mesh_speeds_and_post_shift_drop():
    p = SynchroParams()
    summary = compute_synchromesh_summary(p)

    assert math.isclose(summary["n_out_rpm"], p.n_in_rpm / p.i2, rel_tol=1e-6)
    assert math.isclose(summary["n_g3_rpm"], p.n_in_rpm / p.i3, rel_tol=1e-6)
    assert summary["delta_n_rpm"] > 900.0
    assert summary["n_in_after_rpm"] < p.n_in_rpm
    assert math.isclose(summary["n_in_after_rpm"], summary["n_out_rpm"] * p.i3, rel_tol=1e-6)


def test_cone_wedge_gain_non_self_locking_and_baulk_inequality():
    p = SynchroParams()
    summary = compute_synchromesh_summary(p)

    assert summary["wedge_gain"] > 8.0
    assert not is_self_locking(p.mu_cone, p)

    t_c = cone_friction_torque_nm(p.f_axial_n, p.mu_cone, p)
    t_i = baulk_index_torque_nm(p.f_axial_n, p)
    assert t_c > t_i
    assert baulk_safety_factor(p.mu_cone, p) > 1.2
    assert baulk_safety_factor(p.mu_cone_worn, p) < 0.8


def test_rk4_sync_time_energy_and_revmatch_reduction():
    p = SynchroParams()
    summary = compute_synchromesh_summary(p)

    # RK4 sync time matches analytical J_eff * dw_0 / T_c within 5%
    rel_err_t = abs(summary["t_sync_ms"] - summary["t_sync_analytical_ms"]) / summary["t_sync_analytical_ms"]
    assert rel_err_t < 0.05

    # Dissipated energy matches rotational kinetic energy delta within 3%
    dw_0 = summary["delta_n_rpm"] * (2.0 * math.pi / 60.0)
    e_analytic = 0.5 * p.j_eff_3rd * (dw_0 ** 2)
    rel_err_e = abs(summary["e_sync_j"] - e_analytic) / e_analytic
    assert rel_err_e < 0.03

    assert summary["p_peak_w"] > 450.0
    assert summary["revmatch_heat_reduction_pct"] > 95.0
