"""
Continuum Lab - 01 Mecánica de Fluidos
Módulo 11: Inestabilidad de Plateau-Rayleigh
Test Suite: tests/test_plateau_rayleigh.py
"""

import os
import sys
import math
from pathlib import Path
import pytest
import numpy as np

# Rutas de importación
current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.plateau_rayleigh_sim import PlateauRayleighSim
from src.physics.export_excel_benchmark import generate_plateau_rayleigh_excel_benchmark
from src.visualization.render_rayleigh_video import MasterPlateauRayleighRenderer
from core import assert_frame_layout, VideoLayoutInspector


def test_plateau_rayleigh_optimal_mode():
    """Valida que el modo de máxima inestabilidad coincida con la solución de Rayleigh (1878)."""
    sim = PlateauRayleighSim()
    # Rayleigh (1878) derivó k * R0 ~ 0.6970 y lambda_opt / R0 ~ 9.015
    assert abs(sim.x_opt - 0.6970) < 0.015, f"Wavenumber x_opt {sim.x_opt} difiere del valor teórico 0.6970"
    lambda_ratio = sim.lambda_opt / sim.R0
    assert abs(lambda_ratio - 9.015) < 0.15, f"Relación lambda/R0 {lambda_ratio} difiere de 9.015"


def test_plateau_cutoff_stability():
    """Valida que para k*R0 >= 1.0 (lambda <= 2*pi*R0) el chorro sea capilarmente estable (omega = 0)."""
    sim = PlateauRayleighSim()
    xs, _, omegas = sim.get_dispersion_curve(n_pts=80)
    for x, om in zip(xs, omegas):
        if x >= 1.0:
            assert om == 0.0, f"Para x={x} >= 1.0, omega debería ser 0.0 pero es {om}"


def test_mass_conservation():
    """Valida la conservación exacta de masa entre el cilindro y las gotas resultantes."""
    sim = PlateauRayleighSim()
    v_cyl = sim.V_segment
    v_drops = (4.0 / 3.0) * math.pi * (sim.R_primary ** 3) + (4.0 / 3.0) * math.pi * (sim.R_satellite ** 3)
    error_rel = abs(v_cyl - v_drops) / v_cyl
    assert error_rel < 1e-4, f"Discrepancia de volumen en conservación de masa: {error_rel:.2e}"


def test_kelvin_oscillation_frequency():
    """Valida la frecuencia modal de Kelvin para gotas esféricas l=2."""
    sim = PlateauRayleighSim()
    omega_teorica = math.sqrt(8.0 * sim.gamma / (sim.rho * (sim.R_primary ** 3)))
    assert abs(sim.omega_kelvin - omega_teorica) < 1e-3, "Frecuencia de oscilación de Kelvin no coincide"
    assert 15.0 < sim.f_kelvin_hz < 50.0, f"Frecuencia Kelvin fuera de rango físico: {sim.f_kelvin_hz} Hz"


def test_layout_qa_certification():
    """Certifica mediante Visión Artificial que el fotograma renderizado no tiene textos fuera de lugar."""
    renderer = MasterPlateauRayleighRenderer(width=1080, height=1920, fps=60, lang="ES")
    frame = renderer.render_frame(5.5)

    cards = [
        (60, 195, 460, 165),
        (560, 195, 460, 165),
        (60, 1520, 960, 180),
        (120, 1340, 840, 145)
    ]

    inspector = VideoLayoutInspector()
    report = inspector.inspect_frame(frame, cards=cards)
    assert report["passed"], f"Falla de layout en el fotograma: {report}"


def test_excel_benchmark_generation(tmp_path):
    """Valida la generación del libro Excel sin errores."""
    out_xlsx = str(tmp_path / "test_benchmark.xlsx")
    generate_plateau_rayleigh_excel_benchmark(out_xlsx)
    assert os.path.exists(out_xlsx)
    assert os.path.getsize(out_xlsx) > 5000
