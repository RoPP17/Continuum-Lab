"""
Continuum Lab - 01 Mecánica de Fluidos // 13 Gotas Caminantes y Ondas Piloto de Couder
Unit Test Suite: Mathematical, Physical and Benchmark Invariants
"""

import math
import os
import sys
import tempfile
from pathlib import Path
import numpy as np
import pytest

# Setup path resolution
current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.couder_sim import CouderWalkerSim
from src.physics.export_excel_benchmark import generate_couder_excel_benchmark
from src.audio.couder_audio import generate_couder_audio


class TestCouderWalkerPhysics:

    @pytest.fixture
    def sim(self):
        return CouderWalkerSim()

    def test_fluid_and_capillary_scales(self, sim):
        """Validates capillary length, droplet mass, and subharmonic frequency."""
        l_cap_mm = sim.l_cap * 1e3
        assert 1.2 < l_cap_mm < 1.8, f"Capillary length {l_cap_mm:.2f} mm out of expected range"
        assert 1e-8 < sim.m_d < 1e-6, f"Droplet mass {sim.m_d} kg out of expected range"
        assert sim.f_F == 40.0, f"Faraday frequency must be half of 80 Hz, got {sim.f_F}"

    def test_faraday_resonance_and_dispersion(self, sim):
        """Validates that k_F satisfies the gravity-capillary dispersion relation exactly at omega_F."""
        lambda_mm = sim.lambda_F * 1e3
        assert 4.0 < lambda_mm < 5.5, f"Faraday wavelength {lambda_mm:.2f} mm out of range"
        assert 1100.0 < sim.k_F < 1500.0, f"Faraday wavenumber {sim.k_F:.1f} rad/m out of range"

        # Check omega(k_F) == omega_F
        omega_arr, cp_arr, cg_arr = sim.compute_dispersion(np.array([sim.k_F]))
        assert math.isclose(omega_arr[0], sim.omega_F, rel_tol=1e-4), (
            f"Dispersion omega {omega_arr[0]:.2f} does not match omega_F {sim.omega_F:.2f}"
        )
        assert cp_arr[0] > 0.15, "Phase speed should be physical"
        assert cg_arr[0] > 0.15, "Group speed should be physical"

    def test_memory_parameter_and_timescales(self, sim):
        """Tests memory parameter scaling and memory decay timescale."""
        m_low = sim.compute_memory_parameter(0.50)
        assert math.isclose(m_low, 2.0, rel_tol=1e-3)

        m_high = sim.compute_memory_parameter(0.985)
        assert 60.0 < m_high < 70.0, f"High memory parameter {m_high:.1f} out of expected range"

        tau_m = sim.compute_memory_time(0.985)
        assert 0.4 < tau_m < 0.7, f"Memory decay time {tau_m:.2f} s out of expected range"

    def test_bessel_zeros_and_quantized_radii(self, sim):
        """Verifies Bohr-Sommerfeld quantization radii R_n from Bessel J_1 zeros."""
        radii_mm = sim.quantized_radii * 1e3
        assert len(radii_mm) >= 3
        assert 2.0 < radii_mm[0] < 4.5, f"Ground state radius R_1 {radii_mm[0]:.2f} mm out of range"
        assert 4.5 < radii_mm[1] < 7.5, f"Second quantized radius R_2 {radii_mm[1]:.2f} mm out of range"
        assert radii_mm[0] < radii_mm[1] < radii_mm[2], "Quantized radii must be strictly monotonic"

    def test_seamless_loop_trajectory(self, sim):
        """Verifies that the trajectory forms a seamless C^1 loop over the 16.0s duration."""
        s0 = sim.get_droplet_trajectory(0.0, period=16.0)
        s16 = sim.get_droplet_trajectory(16.0, period=16.0)

        assert math.isclose(s0["x"], s16["x"], abs_tol=1e-5), "X position not periodic"
        assert math.isclose(s0["y"], s16["y"], abs_tol=1e-5), "Y position not periodic"
        assert math.isclose(s0["vx"], s16["vx"], abs_tol=1e-5), "X velocity not periodic"
        assert math.isclose(s0["vy"], s16["vy"], abs_tol=1e-5), "Y velocity not periodic"
        assert math.isclose(s0["orbit_r"], s16["orbit_r"], abs_tol=1e-5), "Orbital radius not periodic"

    def test_wavefield_computation(self, sim):
        """Tests that the vectorised 2D wavefield computes finite non-empty surface elevation."""
        gx = np.linspace(-0.02, 0.02, 20, dtype=np.float32)
        gy = np.linspace(-0.02, 0.02, 20, dtype=np.float32)
        mx, my = np.meshgrid(gx, gy)
        field = sim.compute_wavefield_grid(mx, my, t=4.0, num_past_bounces=10, period=16.0)

        assert field.shape == (20, 20)
        assert not np.isnan(field).any(), "Wavefield contains NaNs"
        assert not np.isinf(field).any(), "Wavefield contains Infs"
        assert np.max(np.abs(field)) > 0.0, "Wavefield cannot be uniformly zero"


class TestCouderDeliverables:

    def test_excel_benchmark_generation(self):
        """Validates that the dynamic Excel benchmark builds with valid sheets."""
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            generate_couder_excel_benchmark(tmp_path)
            assert os.path.exists(tmp_path)
            assert os.path.getsize(tmp_path) > 5000
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_audio_synthesis(self):
        """Validates that the procedural audio engine produces a valid stereo WAV file."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            generate_couder_audio(tmp_path, duration=1.0, sample_rate=22050)
            assert os.path.exists(tmp_path)
            assert os.path.getsize(tmp_path) > 1000
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
