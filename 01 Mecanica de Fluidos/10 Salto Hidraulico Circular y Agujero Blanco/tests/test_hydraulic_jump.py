"""
Suite de Pruebas Unitarias y Físicas: Continuum Lab // 01 Mecánica de Fluidos
10 Salto Hidráulico Circular y Agujero Blanco (Hydrodynamic White Hole & Thin-Film Shock)
"""

import os
import math
import pytest
import numpy as np
import openpyxl
import wave

from src.physics.hydraulic_jump_sim import CircularHydraulicJumpSim, FluidProperties, JetParameters
from src.physics.export_excel_benchmark import generate_hydraulic_jump_excel_benchmark
from src.audio.hydraulic_jump_audio import generate_hydraulic_jump_audio


@pytest.fixture
def sim():
    return CircularHydraulicJumpSim()


def test_mass_conservation(sim):
    """Verifica que la conservación de masa Q = 2*pi*r*h*u se cumpla en cualquier radio r."""
    r_tests = [0.015, 0.030, 0.050, 0.0685]
    for r in r_tests:
        h1 = sim.film_thickness_upstream(r)
        u1 = sim.mean_velocity_upstream(r, h1)
        q_calc = 2.0 * math.pi * r * h1 * u1
        assert np.isclose(q_calc, sim.Q, rtol=1e-5), f"Fallo de conservación de masa en r={r*1e3:.1f} mm"


def test_watson_boundary_layer(sim):
    """Verifica la escala de longitud de Watson y el crecimiento de la capa límite."""
    assert sim.r0 > 0.001, "La longitud de desarrollo de Watson r0 debe ser positiva."
    assert sim.r0 < sim.R_jump, "El salto hidráulico debe ubicarse más allá de la zona de desarrollo r0."
    # El espesor en r0 debe ser del orden sub-milimétrico
    h_r0 = sim.film_thickness_upstream(sim.r0)
    assert 0.0001 < h_r0 < 0.005, f"Espesor físico no realista en r0: {h_r0*1e3:.2f} mm"


def test_supercritical_upstream(sim):
    """Verifica que la lámina delgada aguas arriba del salto sea supercrítica (Fr1 > 1)."""
    metrics = sim.jump_metrics
    assert metrics["Fr1"] > 1.0, f"El número de Froude aguas arriba debe ser supercrítico: {metrics['Fr1']:.2f}"
    assert metrics["u1_mps"] > metrics["c1_mps"], "La velocidad del fluido debe superar la velocidad de onda."


def test_belanger_jump_condition(sim):
    """Verifica que la discontinuidad satisfaga la relación de Bélanger y que la salida sea subcrítica."""
    metrics = sim.jump_metrics
    assert metrics["h2_mm"] > metrics["h1_mm"], "El espesor aguas abajo debe ser mayor al espesor supercrítico."
    assert metrics["Fr2"] < 1.0, f"El flujo aguas abajo debe ser subcrítico: {metrics['Fr2']:.2f}"
    assert metrics["height_ratio"] > 2.0, "La relación de salto h2/h1 debe ser mayor a 2."


def test_mechanical_energy_dissipation(sim):
    """Verifica que la disipación de energía mecánica por turbulencia sea estrictamente positiva."""
    metrics = sim.jump_metrics
    assert metrics["delta_E_mJ_kg"] > 0.0, "La segunda ley exige disipación positiva de energía mecánica."


def test_acoustic_horizon_dispersion(sim):
    """Verifica la condición de horizonte de agujero blanco para ondas gravitatorias superficiales."""
    # En el radio de salto R_jump, u1 >= c1
    metrics = sim.jump_metrics
    assert metrics["u1_mps"] >= metrics["c1_mps"]
    # Para ondas capilares en lámina delgada
    c_phase = sim.dispersion_wave_speed(k=100.0, h=metrics["h1_mm"] * 1e-3)
    assert c_phase > 0.0, "La velocidad de onda debe ser positiva."


def test_excel_benchmark_generation(tmp_path):
    """Verifica la creación del archivo Excel benchmark y la presencia de fórmulas dinámicas."""
    excel_path = str(tmp_path / "test_jump_benchmark.xlsx")
    generate_hydraulic_jump_excel_benchmark(excel_path)

    assert os.path.exists(excel_path), "El archivo Excel no fue generado."
    wb = openpyxl.load_workbook(excel_path, data_only=False)
    assert "Perfil Radial y Salto" in wb.sheetnames
    assert "Horizonte Ondas Grav-Cap" in wb.sheetnames

    ws1 = wb["Perfil Radial y Salto"]
    # Verificar que las fórmulas dinámicas estén presentes y comiencen con '='
    assert str(ws1["D17"].value).startswith("="), "La celda D17 debe contener una fórmula dinámica."
    assert "ROUND" in str(ws1["D17"].value), "La fórmula debe usar funciones nativas en mayúsculas."
    wb.close()


def test_audio_generation(tmp_path):
    """Verifica la generación del archivo de audio cinematográfico WAV (44.1 kHz estéreo)."""
    wav_path = str(tmp_path / "test_jump_audio.wav")
    generate_hydraulic_jump_audio(wav_path, duration=1.0)

    assert os.path.exists(wav_path), "El archivo de audio no fue generado."
    with wave.open(wav_path, "rb") as wf:
        assert wf.getnchannels() == 2, "El audio debe ser estéreo (2 canales)."
        assert wf.getframerate() == 44100, "La tasa de muestreo debe ser 44.1 kHz."
        assert wf.getsampwidth() == 2, "La resolución debe ser 16-bit (2 bytes por muestra)."
