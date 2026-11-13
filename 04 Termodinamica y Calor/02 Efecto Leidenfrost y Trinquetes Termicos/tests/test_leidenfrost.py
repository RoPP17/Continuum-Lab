"""
Continuum Lab - 04 Termodinámica y Calor
Módulo 02: Efecto Leidenfrost y Trinquetes Térmicos
Test Suite: tests/test_leidenfrost.py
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

from src.physics.leidenfrost_sim import LeidenfrostSim
from src.physics.export_excel_benchmark import generate_leidenfrost_excel_benchmark
from src.visualization.render_leidenfrost_video import MasterLeidenfrostRenderer
from core import assert_frame_layout, VideoLayoutInspector


def test_leidenfrost_temperature_threshold():
    """Valida que la temperatura de Leidenfrost supere la temperatura de ebullición saturada."""
    sim = LeidenfrostSim()
    assert sim.T_leidenfrost > sim.T_sat, "T_L debe ser mayor que T_sat"
    assert 190.0 <= sim.T_leidenfrost <= 240.0, f"Punto de Leidenfrost {sim.T_leidenfrost} °C fuera de rango físico"
    assert sim.T_surface > sim.T_leidenfrost, "Régimen debe ser Film Boiling continuo"


def test_vapor_film_thickness_scaling():
    """Valida que el espesor analítico del colchón de vapor esté en el rango físico esperado (30-100 um)."""
    sim = LeidenfrostSim()
    h_microns = sim.h0 * 1e6
    assert 35.0 <= h_microns <= 95.0, f"Espesor de película {h_microns:.2f} um difiere del rango físico observado"


def test_ratchet_propulsion_force():
    """Valida que la fuerza de propulsión viscosa neta sea positiva y permita escalar rampas."""
    sim = LeidenfrostSim()
    F_uN = sim.F_propulsion * 1e6
    assert 20.0 <= F_uN <= 90.0, f"Fuerza de propulsión {F_uN:.2f} uN fuera de límites físicos"
    assert sim.max_climb_angle_deg > 5.0, f"Ángulo de escalada {sim.max_climb_angle_deg}° insuficiente"


def test_marangoni_convection_number():
    """Valida el régimen termocapilar de Marangoni (Ma >> 10^3)."""
    sim = LeidenfrostSim()
    assert sim.Ma > 1e4, f"Número de Marangoni {sim.Ma} debe ser superior a 10^4 para convección vigorosa"


def test_layout_qa_certification():
    """Certifica mediante Visión Artificial que el fotograma renderizado no tiene textos fuera de lugar."""
    renderer = MasterLeidenfrostRenderer(width=1080, height=1920, fps=60, lang="ES")
    frame = renderer.render_frame(6.5)

    cards = [
        (60, 195, 460, 165),
        (560, 195, 460, 165),
        (60, 1520, 960, 180),
        (100, 1335, 880, 160)
    ]

    inspector = VideoLayoutInspector()
    report = inspector.inspect_frame(frame, cards=cards)
    assert report["passed"], f"Falla de layout en el fotograma: {report}"


def test_excel_benchmark_generation(tmp_path):
    """Valida la generación del libro Excel sin errores."""
    out_xlsx = str(tmp_path / "test_benchmark.xlsx")
    generate_leidenfrost_excel_benchmark(out_xlsx)
    assert os.path.exists(out_xlsx)
    assert os.path.getsize(out_xlsx) > 5000
