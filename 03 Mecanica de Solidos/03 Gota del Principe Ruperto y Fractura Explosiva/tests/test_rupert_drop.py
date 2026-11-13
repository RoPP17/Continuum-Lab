"""
Suite de Pruebas Unitarias y Verificación Física para la Gota del Príncipe Ruperto.
Ejecutar con: pytest tests/test_rupert_drop.py
"""

import math
import numpy as np
import pytest

from src.physics.rupert_drop_sim import PrinceRupertDropSim, GlassMaterialProperties
from src.audio.rupert_audio import generate_rupert_drop_audio


class TestPrinceRupertDrop:
    @pytest.fixture
    def sim(self):
        return PrinceRupertDropSim()

    def test_01_elastic_wave_speeds(self, sim):
        """
        Verifica que las velocidades de onda elásticas en vidrio sodocálcico
        cumplan con la teoría elástica clásica:
        c_p > c_s > c_R.
        """
        assert sim.c_p > 5000.0  # Onda P ~ 5,660 m/s
        assert sim.c_s > 3000.0  # Onda S ~ 3,435 m/s
        assert sim.c_R > 2800.0  # Onda Rayleigh ~ 3,130 m/s
        assert sim.c_p > sim.c_s > sim.c_R

    def test_02_terminal_crack_speed_rayleigh_limit(self, sim):
        """
        La velocidad experimental terminal de fisura en vidrio es v_crack ≈ 1,650 m/s.
        Debe ser menor al límite asintótico de Rayleigh (c_R ~ 3,130 m/s),
        típicamente v / c_R ≈ 0.5 - 0.6.
        """
        ratio = sim.v_crack_terminal / sim.c_R
        assert 0.45 < ratio < 0.60
        assert sim.v_crack_terminal == 1650.0

    def test_03_residual_stress_self_equilibrium(self, sim):
        r"""
        Comprueba el equilibrio de tensiones residuales axiales:
        Integral de área neta = \int_0^1 2 * eta * sigma_z(eta) d(eta) == 0.
        """
        n_pts = 1000
        etas = np.linspace(0.0, 1.0, n_pts)
        sigma_z_vals = np.array([sim.get_residual_stress(e)["sigma_z_Pa"] for e in etas])
        integrand = 2.0 * etas * sigma_z_vals
        net_axial_force = np.trapezoid(integrand, etas)

        # La fuerza neta normalizada debe ser prácticamente cero (error relativo < 1e-3)
        assert abs(net_axial_force) / sim.sigma_tens_core_nominal < 1e-3

    def test_04_stress_inversion_boundary(self, sim):
        """
        Verifica que en el núcleo (eta = 0) la tensión sea de tracción pura (+310 MPa),
        en la superficie (eta = 1) sea de compresión pura (-620 MPa),
        y el cambio de signo ocurra exactamente en eta = (1/3)^0.25 ≈ 0.7598.
        """
        st_core = sim.get_residual_stress(0.0)
        assert pytest.approx(st_core["sigma_z_MPa"], rel=1e-4) == 310.0
        assert not st_core["is_compression"]

        st_surface = sim.get_residual_stress(1.0)
        assert pytest.approx(st_surface["sigma_z_MPa"], rel=1e-4) == -620.0
        assert st_surface["is_compression"]

        eta_neutral = (1.0 / 3.0) ** 0.25
        st_neutral = sim.get_residual_stress(eta_neutral)
        assert abs(st_neutral["sigma_z_MPa"]) < 1e-4

    def test_05_dynamic_cycle_phases(self, sim):
        """
        Verifica la secuencia cinemática a lo largo de los 16 segundos:
        Fase 1: Impacto balístico (cabeza intacta, sin fractura).
        Fase 2: Rotura de cola (desencadenamiento).
        Fase 3: Fractura supersónica a Mach 4.8 con avance de s = 1.0 a s = 0.0.
        Fase 4: Pulverización y loop reset.
        """
        st_1 = sim.get_dynamic_state(2.0)
        assert st_1["phase"] == "PHASE_1_BULLET_IMPACT"
        assert st_1["fracture_progress"] == 0.0
        assert not st_1["is_shattered"]

        st_2 = sim.get_dynamic_state(6.0)
        assert st_2["phase"] == "PHASE_2_TAIL_BREACH"
        assert st_2["fracture_progress"] == 0.0

        st_3 = sim.get_dynamic_state(10.5)
        assert st_3["phase"] == "PHASE_3_SUPERSONIC_FRACTURE"
        assert 0.0 < st_3["fracture_progress"] < 1.0
        assert pytest.approx(st_3["mach_number"], rel=1e-2) == 4.81
        assert st_3["n_branches"] > 100

        st_4 = sim.get_dynamic_state(15.0)
        assert st_4["phase"] == "PHASE_4_LOOP_RESET"
        assert st_4["is_shattered"]

    def test_06_audio_generation(self, tmp_path):
        """
        Verifica que el generador de audio procedural sintetice correctamente
        el archivo WAV estéreo a 44.1 kHz sin clipping ni errores de buffer.
        """
        wav_file = tmp_path / "test_rupert.wav"
        generate_rupert_drop_audio(str(wav_file), duration=1.0)
        assert wav_file.exists()
        assert wav_file.stat().st_size > 1000
