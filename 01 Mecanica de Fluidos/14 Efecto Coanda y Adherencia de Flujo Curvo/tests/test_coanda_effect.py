"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Coandă y Adherencia de Flujo Curvo
Unit & Physical Verification Test Suite
File: tests/test_coanda_effect.py
"""

import os
import sys
import math
from pathlib import Path
import numpy as np
import pytest

test_dir = Path(__file__).resolve().parent
module_dir = test_dir.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.coanda_sim import CoandaSim, CoandaParameters
from src.physics.export_excel_benchmark import generate_coanda_benchmark_excel
from src.audio.coanda_audio import generate_coanda_audio
from src.visualization.render_coanda_video import MasterCoandaRenderer
from core import assert_frame_layout


def test_coanda_parameters_and_reynolds():
    """Validates baseline physical parameters and turbulent Reynolds number."""
    sim = CoandaSim()
    assert sim.r == 0.120
    assert sim.b_0 == 0.015
    assert sim.u_0 == 32.50
    assert sim.re_b0 > 30000.0, f"Expected Re > 30000, got {sim.re_b0}"
    assert sim.m_dot > 0.50, f"Expected mass flow > 0.5 kg/s, got {sim.m_dot}"


def test_centrifugal_suction_depression():
    """Validates that wall pressure is strictly subambient (Delta p < 0) due to centrifugal curvature."""
    sim = CoandaSim()
    # At apex (theta = 0) and along curvature
    props_0 = sim.get_jet_properties(0.0)
    props_mid = sim.get_jet_properties(math.radians(45.0))
    props_exit = sim.get_jet_properties(math.radians(80.0))

    assert props_0["delta_p_wall"] < 0.0, "Delta p must be strictly negative (suction)"
    assert props_mid["delta_p_wall"] < 0.0, "Delta p must remain negative along curved surface"
    assert props_0["c_p"] < 0.0, "Pressure coefficient Cp must be negative"
    assert props_mid["b_s"] > sim.b_0, "Jet width must expand due to turbulent entrainment"
    assert props_exit["u_m"] < sim.u_0, "Core velocity must decay along path"


def test_dynamic_state_and_reaction_lift():
    """Validates dynamic state progression and reaction lift force generation."""
    sim = CoandaSim()
    # At t = 1.0s (nucleation, small angle)
    st_early = sim.get_state_at_time(1.0)
    # At t = 9.0s (steady peak deflection)
    st_peak = sim.get_state_at_time(9.0)

    assert st_early["theta_deg"] < st_peak["theta_deg"]
    assert st_peak["f_lift"] > st_early["f_lift"]
    assert st_peak["f_lift"] > 18.0, f"Expected peak lift > 18 N/m, got {st_peak['f_lift']}"
    assert st_peak["c_l"] > 0.10, f"Expected lift coefficient CL > 0.1, got {st_peak['c_l']}"


def test_streamline_and_pressure_grid():
    """Validates streamline computation and 2D relative pressure grid."""
    sim = CoandaSim()
    pts = sim.compute_streamline(sim.b_0 * 0.5, math.radians(75.0), num_pts=50)
    assert len(pts) > 50
    # Last point should be deflected downwards (y < R)
    last_pt = pts[-1]
    assert last_pt[0] > 0.0, "Streamline must exit in forward positive X"

    gx = np.linspace(-0.2, 0.2, 20)
    gy = np.linspace(0.0, 0.25, 20)
    mx, my = np.meshgrid(gx, gy)
    p_grid = sim.compute_pressure_field_grid(mx, my, math.radians(75.0))
    assert np.min(p_grid) < -100.0, "Grid must register significant suction depression"


def test_excel_benchmark_generation(tmp_path):
    """Validates generation of professional Excel benchmark file."""
    excel_path = tmp_path / "test_coanda_benchmark.xlsx"
    out = generate_coanda_benchmark_excel(str(excel_path))
    assert os.path.exists(out)
    assert os.path.getsize(out) > 5000


def test_audio_generation(tmp_path):
    """Validates procedural 44.1 kHz stereo audio generation."""
    audio_path = tmp_path / "test_coanda_audio.wav"
    out = generate_coanda_audio(str(audio_path), duration=2.0)
    assert os.path.exists(out)
    assert os.path.getsize(out) > 100000


def test_visual_layout_qa():
    """Validates single frame rendering and mobile safe-zone layout compliance."""
    renderer = MasterCoandaRenderer(lang="ES")
    frame = renderer.render_frame(t=6.0)
    assert frame.shape == (1920, 1080, 3)

    cards = [
        (60, 185, 460, 165),
        (560, 185, 460, 165),
        (60, 1520, 960, 180)
    ]
    # Layout inspection
    assert_frame_layout(frame, name="Test_Coanda_Frame_t6.0", cards=cards)
