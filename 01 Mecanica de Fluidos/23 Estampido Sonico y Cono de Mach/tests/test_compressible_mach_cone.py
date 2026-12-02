"""
Continuum Lab — Sonic Boom & Compressible Mach Cone
File: tests/test_compressible_mach_cone.py

Physical & layout verification suite:
  1. Speed of sound & exact Mach angle sin(mu) = 1 / M across M >= 1
  2. Weak-branch oblique shock theta-beta-M solver, Rankine-Hugoniot jumps & 2nd Law ds/R > 0
  3. Ground N-wave acoustic arrival delay, pre-arrival silence, and bow/tail antisymmetry
  4. Prandtl-Glauert transonic cooling below dew point & normal-shock evaporation cutoff
  5. Visual QA layout integrity across Scenes 1, 3, 4, and 5
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.compressible_mach_cone import (
    AtmosphereConfig,
    ground_nwave_signature,
    mach_angle_deg,
    mach_angle_rad,
    prandtl_glauert_condensation,
    solve_oblique_shock,
)


def test_speed_of_sound_and_mach_angle() -> None:
    """Sea-level speed of sound ~340.29 m/s and exact sin(mu) = 1/M across Mach >= 1."""
    cfg = AtmosphereConfig()
    assert abs(cfg.a_inf - 340.294) < 0.05

    assert abs(mach_angle_deg(1.0) - 90.0) < 1e-12
    for mach in (1.0, 1.6, 2.0, 5.0):
        mu = mach_angle_rad(mach)
        assert abs(math.sin(mu) - (1.0 / mach)) < 1e-12


def test_oblique_shock_solver_and_conservation() -> None:
    """Oblique shock solver satisfies theta-beta-M, Rankine-Hugoniot jumps, and ds/R > 0."""
    sol = solve_oblique_shock(M1=1.60, theta_deg=10.0, gamma=1.4)

    assert sol.theta_beta_m_residual < 1e-9
    assert sol.beta_deg > sol.mu_deg
    assert 50.5 < sol.beta_deg < 52.0
    assert abs(sol.p2_p1 - 1.65) < 0.02
    assert sol.rho2_rho1 > 1.35
    assert sol.T2_T1 > 1.10
    assert sol.M2 < sol.M1
    assert sol.ds_R > 0.0

    # Normal momentum + continuity conservation across the shock:
    # p1 + rho1 * un1^2 == p2 + rho2 * un2^2
    cfg = AtmosphereConfig()
    gamma = cfg.gamma
    un1_sq = sol.Mn1 ** 2
    p2_norm = sol.p2_p1
    rho2_norm = sol.rho2_rho1
    un2_sq = (un1_sq) / (rho2_norm ** 2)  # from rho1 * un1 == rho2 * un2
    lhs = 1.0 + gamma * un1_sq
    rhs = p2_norm + gamma * rho2_norm * un2_sq
    assert abs(lhs - rhs) < 1e-10


def test_ground_nwave_delay_and_antisymmetry() -> None:
    """Ground N-wave arrives after exact Mach delay ~0.688 s with zero signal beforehand."""
    cfg = AtmosphereConfig()
    t = np.linspace(-0.5, 1.5, 4001, dtype=np.float64)
    dp, dt_delay, dt_N = ground_nwave_signature(
        t, M=1.60, H_alt=cfg.H_alt, L_jet=cfg.L_jet, dp_max=140.0, a_inf=cfg.a_inf, dt_N=0.14
    )

    assert abs(dt_delay - 0.688) < 0.005
    assert np.all(dp[t < dt_delay] == 0.0)
    assert np.all(dp[t > dt_delay + dt_N] == 0.0)

    # Bow and tail peaks are +140 Pa / -140 Pa antisymmetric (within 0.5 ms sampling step)
    active_dp = dp[(t >= dt_delay) & (t <= dt_delay + dt_N)]
    assert abs(float(np.max(active_dp)) - 140.0) < 1.5
    assert abs(float(np.min(active_dp)) + 140.0) < 1.5
    assert abs(float(np.mean(active_dp))) < 1.0


def test_prandtl_glauert_vapor_condensation_and_cutoff() -> None:
    """Adiabatic expansion cools below dew point while normal shock recompression evaporates."""
    metrics = prandtl_glauert_condensation(M_inf=0.98, M_local_peak=1.24, T_inf=295.0, rh=0.85)
    assert metrics.condenses is True
    assert metrics.evaporates_post_shock is True
    assert metrics.T_local < metrics.T_dew
    assert metrics.T_post_shock > metrics.T_dew


def test_visual_qa_pass_on_scenes() -> None:
    """Renders representative keyframes from Scenes 1, 3, 4, and 5 and passes visual_qa."""
    CORE_ROOT = MODULE_ROOT.parents[1] / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
    if str(CORE_ROOT) not in sys.path:
        sys.path.insert(0, str(CORE_ROOT))
    from core.hud_components import CinematicHUDManager
    from core.palette import THEME_SOLAR
    from core.visual_qa import assert_frame_layout
    from src.visualization.render_sonic_boom_video import (
        MachConeRenderer,
        _compose_scene_frame,
    )

    cfg = AtmosphereConfig()
    renderer = MachConeRenderer()
    hud = CinematicHUDManager(width=1080, height=1920, theme=THEME_SOLAR)
    captions = [
        {
            "text": "then the sky explodes",
            "start_s": 0.0,
            "end_s": 5.0,
            "words": [
                {"word": "then", "start_s": 0.0, "end_s": 0.5},
                {"word": "the", "start_s": 0.5, "end_s": 0.8},
                {"word": "sky", "start_s": 0.8, "end_s": 1.3},
                {"word": "explodes", "start_s": 1.3, "end_s": 2.2},
            ],
        }
    ]
    state = {"intensity": 0.8}

    for sc_id, prog in [
        ("scene_01_hook_mach_cone", 0.58),
        ("scene_03_ground_nwave_myth", 0.62),
        ("scene_04_vapor_cone_condensation", 0.58),
        ("scene_05_macro_shock_jump", 0.58),
    ]:
        frame, cards, strings = _compose_scene_frame(
            sc_id, prog, 1.0, hud, captions, cfg, renderer, state
        )
        assert_frame_layout(frame, name=sc_id, cards=cards, strings=strings, save_diagnostic_on_fail=False)
