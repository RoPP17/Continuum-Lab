"""
Continuum Lab - 01 Mecanica de Fluidos // 19 Efecto Marangoni y Lagrimas de Vino
Unit Test Suite: tests/test_marangoni.py
"""

import os
import sys
from pathlib import Path
import pytest
import numpy as np
import openpyxl

current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.marangoni_sim import MarangoniSim, MarangoniParameters
from src.physics.export_excel_benchmark import generate_marangoni_benchmark_excel
from src.visualization.render_marangoni_video import MasterMarangoniRenderer
from core import assert_frame_layout


class TestMarangoniPhysics:
    """Verifies thermophysical and hydrodynamic consistency of the model."""

    def setup_method(self):
        self.sim = MarangoniSim()
        self.m = self.sim.get_summary_metrics()

    def test_marangoni_stress_positive(self):
        """Surface tension gradient must pull liquid upwards against gravity."""
        assert self.m["delta_gamma_mn_m"] > 0.0
        assert self.m["tau_marangoni_pa"] > 0.15  # ~ 0.389 Pa
        assert self.m["tau_marangoni_pa"] < 1.0

    def test_climbing_condition(self):
        """Initial film thickness h_0 must be strictly less than critical thickness h_c."""
        h0 = self.m["film_thickness_h0_um"]
        hc = self.m["h_crit_um"]
        assert h0 < hc, f"Film h0={h0} um must be less than critical hc={hc} um for upward flow"
        assert self.m["u_surface_mm_s"] > 0.0
        assert self.m["flow_rate_q_mm2_s"] > 0.0

    def test_dimensionless_numbers(self):
        """Advection must dominate diffusion (Ma >> 1) and Bond number must be tiny."""
        assert self.m["marangoni_number"] > 1000.0
        assert self.m["capillary_number"] < 0.01
        assert self.m["bond_number_film"] < 0.001

    def test_capillary_instability(self):
        """Instability wavelength must yield physical droplet count around wine glass."""
        lambda_c = self.m["lambda_capillary_mm"]
        assert 3.0 < lambda_c < 12.0
        assert 15 <= self.m["n_tears_estimated"] <= 50

    def test_velocity_and_film_profiles(self):
        """Profiles must satisfy boundary conditions."""
        y, u = self.sim.compute_velocity_profile(50)
        assert len(y) == 50
        assert u[0] == pytest.approx(0.0, abs=1e-8)  # No-slip at wall
        assert u[-1] > 0.0  # Upward velocity at free surface

        z, h = self.sim.compute_film_profile(100)
        assert len(z) == 100
        assert np.all(h > 0.0)


class TestMarangoniExcelBenchmark:
    """Verifies openpyxl Excel benchmark workbook generation and structure."""

    def test_excel_export_and_integrity(self, tmp_path):
        xlsx_file = str(tmp_path / "Marangoni_Benchmark_Test.xlsx")
        generate_marangoni_benchmark_excel(xlsx_file)

        assert os.path.exists(xlsx_file)
        wb = openpyxl.load_workbook(xlsx_file, data_only=False)

        expected_sheets = ["Resumen_Fisico", "Perfil_Pelicula_Lubricacion", "Termodinamica_Evaporacion"]
        for s in expected_sheets:
            assert s in wb.sheetnames

        ws1 = wb["Resumen_Fisico"]
        assert ws1["A1"].value is not None
        # Verify dynamic formula presence
        assert str(ws1["C10"].value).startswith("=")
        assert str(ws1["C12"].value).startswith("=")
        assert str(ws1["C16"].value).startswith("=")


class TestMarangoniVisualQA:
    """Certifies computer vision mobile safe-zones and zero layout breaches."""

    def test_render_frame_safe_zones(self):
        renderer = MasterMarangoniRenderer(lang="ES")
        frame = renderer.render_frame(t=2.5, dt=1.0 / 60.0)
        assert frame.shape == (1920, 1080, 3)

        # Must pass full visual QA without raising LayoutIntegrityError
        assert_frame_layout(frame, name="test_marangoni_frame_qa")
