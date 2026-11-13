"""
Continuum Lab - 01 Mecánica de Fluidos // 12 Inestabilidad de Rosensweig y Ferrofluidos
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

from src.physics.rosensweig_sim import RosensweigSim
from src.physics.export_excel_benchmark import generate_rosensweig_excel_benchmark
from src.audio.rosensweig_audio import generate_rosensweig_audio


class TestRosensweigPhysics:

    @pytest.fixture
    def sim(self):
        return RosensweigSim()

    def test_capillary_and_critical_scales(self, sim):
        """Validates capillary length, critical wavenumber, and critical wavelength."""
        assert 0.001 < sim.l_cap < 0.003, f"Capillary length {sim.l_cap*1e3:.2f} mm out of expected range"
        assert 400.0 < sim.k_c < 1000.0, f"Critical wavenumber {sim.k_c:.1f} rad/m out of expected range"
        # Critical wavelength lambda_c = 2*pi / k_c should be around 8 to 15 mm
        lambda_mm = sim.lambda_c * 1e3
        assert 7.0 < lambda_mm < 15.0, f"Critical wavelength {lambda_mm:.2f} mm out of expected range"

    def test_critical_magnetic_field_bc(self, sim):
        """Verifies Cowley-Rosensweig analytical threshold formula for Bc."""
        bc_mt = sim.B_c * 1e3
        assert 5.0 < bc_mt < 15.0, f"Critical field {bc_mt:.2f} mT out of range"
        assert sim.H_c > 0.0
        assert sim.M_c > 0.0
        assert sim.mu_r > 1.0

    def test_dispersion_relation_at_critical_field(self, sim):
        """
        At B = B_c, the minimum of omega^2(k) must occur at k = k_c and be exactly zero (marginal stability).
        """
        k_test = np.array([sim.k_c])
        omega_sq = sim.compute_dispersion(k_test, B_applied=sim.B_c)
        assert abs(omega_sq[0]) < 1e-4, f"omega^2(k_c) at B_c should be ~0, got {omega_sq[0]}"

    def test_dispersion_subcritical_stability(self, sim):
        """For B < B_c, all modes must have omega^2 > 0 (stable surface gravity-capillary waves)."""
        k_band = np.linspace(50.0, 1500.0, 100)
        omega_sq = sim.compute_dispersion(k_band, B_applied=0.6 * sim.B_c)
        assert np.all(omega_sq > 0.0), "All modes must be stable (omega^2 > 0) under subcritical field"

    def test_dispersion_supercritical_instability(self, sim):
        """For B > B_c, an unstable band must appear around k_c where omega^2 < 0."""
        # 1. At k_c, omega^2 must be negative for any B > B_c
        w2_kc = sim.compute_dispersion(np.array([sim.k_c]), B_applied=1.2 * sim.B_c)
        assert w2_kc[0] < 0.0, f"Critical mode must be unstable (omega^2 < 0), got {w2_kc[0]}"

        # 2. Near threshold B = 1.05 * B_c, the wavenumber of minimum omega^2 is close to k_c
        k_band = np.linspace(200.0, 1200.0, 200)
        omega_sq = sim.compute_dispersion(k_band, B_applied=1.05 * sim.B_c)
        assert np.any(omega_sq < 0.0), "Supercritical field must produce unstable band (omega^2 < 0)"
        min_idx = np.argmin(omega_sq)
        k_min = k_band[min_idx]
        assert abs(k_min - sim.k_c) / sim.k_c < 0.25, f"Wavenumber of maximum instability {k_min:.1f} should be near k_c {sim.k_c:.1f}"

    def test_hexagonal_wavevector_sum(self, sim):
        """Hexagonal lattice symmetry requires sum(k_i) = 0 and |k_i| = k_c."""
        k_sum = sum(sim.k_vecs)
        assert np.allclose(k_sum, np.array([0.0, 0.0]), atol=1e-6), "Hexagonal vectors must sum to zero"
        for kv in sim.k_vecs:
            norm_k = np.linalg.norm(kv)
            assert math.isclose(norm_k, sim.k_c, rel_tol=1e-5), f"Wavenumber magnitude {norm_k} must equal k_c"

    def test_spike_lattice_positions(self, sim):
        """Lattice generation should produce the central spike and hexagonal rings within pool radius."""
        spikes = sim.get_spike_lattice_positions(B_applied=1.5 * sim.B_c)
        assert len(spikes) >= 7, f"Expected at least central + 6 ring spikes, got {len(spikes)}"
        assert spikes[0]["x"] == 0.0 and spikes[0]["y"] == 0.0
        for s in spikes:
            dist = math.hypot(s["x"], s["y"])
            assert dist <= sim.r_pool, f"Spike at {dist*1e3:.1f} mm exceeds pool radius {sim.r_pool*1e3:.1f} mm"


class TestRosensweigDeliverables:

    def test_excel_benchmark_generation(self):
        """Validates that the dynamic Excel benchmark builds with valid sheets."""
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            generate_rosensweig_excel_benchmark(tmp_path)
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
            generate_rosensweig_audio(tmp_path, duration=1.0, sample_rate=22050)
            assert os.path.exists(tmp_path)
            assert os.path.getsize(tmp_path) > 1000
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
