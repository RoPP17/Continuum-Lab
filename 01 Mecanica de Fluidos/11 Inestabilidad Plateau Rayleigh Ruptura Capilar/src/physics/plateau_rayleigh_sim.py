"""
Continuum Lab - 01 Mecánica de Fluidos
Módulo 11: Inestabilidad de Plateau-Rayleigh y Ruptura Capilar de Chorros Líquidos
File: src/physics/plateau_rayleigh_sim.py

Teoría y Física Fundamental:
  - Joseph Plateau (1873) & Lord Rayleigh (1878)
  - Curvatura media H y presión capilar de Young-Laplace: Delta p = gamma * (kappa_axial + kappa_radial)
  - Relación de dispersión exacta para chorro cilíndrico libre no viscoso:
      omega^2(x) = (gamma / (rho * R0^3)) * x * (1 - x^2) * [I_1(x) / I_0(x)], con x = k * R0
  - Número de onda crítico: x_c = 1.0 (lambda_c = 2*pi*R0)
  - Longitud de onda más inestable: lambda_opt = 9.015 * R0 (x_opt = 0.6970)
  - Tasa de crecimiento máxima: omega_max = 0.3433 * sqrt(gamma / (rho * R0^3))
  - Dinámica no lineal de pellizco (Eggers 1997): cuellos filamentosos y gotas satélite secundarias
  - Oscilaciones modales de gotas esféricas de Kelvin (l = 2 prolate/oblate)
"""

import math
from typing import Dict, Any, List, Tuple
import numpy as np
from scipy.special import iv  # Modified Bessel functions I_v(x)


class PlateauRayleighSim:
    """
    Motor físico analítico y dinámico para la inestabilidad capilar de Plateau-Rayleigh.
    """

    def __init__(
        self,
        R0: float = 1.5e-3,          # Radio nominal del chorro (1.5 mm)
        v_jet: float = 1.20,         # Velocidad del chorro en la tobera (1.2 m/s)
        density: float = 998.2,      # Densidad del agua (kg/m^3)
        surface_tension: float = 0.0728,  # Tensión superficial agua-aire (N/m)
        viscosity: float = 1.002e-3  # Viscosidad dinámica (Pa*s)
    ):
        self.R0 = R0
        self.v_jet = v_jet
        self.rho = density
        self.gamma = surface_tension
        self.mu = viscosity

        # Escalas y números adimensionales
        self.tau_cap = math.sqrt(self.rho * (self.R0 ** 3) / self.gamma)  # Escala de tiempo capilar (~6.81 ms)
        self.Oh = self.mu / math.sqrt(self.rho * self.gamma * self.R0)    # Ohnesorge Oh (~0.0031 << 1)
        self.We = (self.rho * (self.v_jet ** 2) * (2.0 * self.R0)) / self.gamma  # Weber We (~59.2)
        self.Q = math.pi * (self.R0 ** 2) * self.v_jet                    # Caudal m^3/s

        # Cálculo analítico del modo óptimo de Rayleigh
        self.x_opt, self.omega_max, self.lambda_opt = self._compute_optimal_mode()

        # Dimensiones de gotas primarias y satélites por conservación de masa
        # Volumen de un período cilíndrico: V = pi * R0^2 * lambda_opt
        self.V_segment = math.pi * (self.R0 ** 2) * self.lambda_opt
        # Fracción volumétrica: 92% gota principal, 8% gota satélite
        self.V_primary = 0.92 * self.V_segment
        self.V_satellite = 0.08 * self.V_segment
        self.R_primary = (3.0 * self.V_primary / (4.0 * math.pi)) ** (1.0 / 3.0)      # ~2.76 mm
        self.R_satellite = (3.0 * self.V_satellite / (4.0 * math.pi)) ** (1.0 / 3.0)  # ~1.20 mm

        # Frecuencia de oscilación natural de Kelvin (modo l=2)
        self.omega_kelvin = math.sqrt(8.0 * self.gamma / (self.rho * (self.R_primary ** 3)))
        self.f_kelvin_hz = self.omega_kelvin / (2.0 * math.pi)

        # Tiempo y longitud de ruptura (pinch-off)
        # Amplitud de perturbación de ruido acústico en tobera: eps0 / R0 ~ 0.015
        self.eps0_ratio = 0.015
        self.t_breakup = math.log(1.0 / self.eps0_ratio) / self.omega_max
        self.L_breakup = self.v_jet * self.t_breakup

    def _compute_optimal_mode(self) -> Tuple[float, float, float]:
        """
        Calcula con alta precisión el máximo de la relación de dispersión de Rayleigh.
        omega^2(x) = (gamma / rho R0^3) * x * (1 - x^2) * I_1(x) / I_0(x)
        """
        xs = np.linspace(0.01, 0.999, 1000)
        I1 = iv(1, xs)
        I0 = iv(0, xs)
        # Pre-factor dimensional
        C = self.gamma / (self.rho * (self.R0 ** 3))
        omega_sq = C * xs * (1.0 - xs ** 2) * (I1 / I0)
        omega = np.sqrt(np.maximum(0.0, omega_sq))

        idx_max = np.argmax(omega)
        x_opt = float(xs[idx_max])          # ~ 0.6970
        omega_max = float(omega[idx_max])    # ~ 50.4 s^-1
        lambda_opt = float(2.0 * math.pi * self.R0 / x_opt)  # ~ 13.52 mm

        return x_opt, omega_max, lambda_opt

    def get_dispersion_curve(self, n_pts: int = 100) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Retorna la curva de dispersión completa (k*R0, lambda/R0, omega/omega_max).
        """
        xs = np.linspace(0.01, 1.05, n_pts)
        I1 = iv(1, np.minimum(xs, 0.9999))
        I0 = iv(0, np.minimum(xs, 0.9999))
        C = self.gamma / (self.rho * (self.R0 ** 3))
        omega_sq = np.where(xs < 1.0, C * xs * (1.0 - xs ** 2) * (I1 / I0), 0.0)
        omega = np.sqrt(np.maximum(0.0, omega_sq))
        lambdas_ratio = np.where(xs > 0.01, 2.0 * math.pi / xs, 0.0)

        return xs, lambdas_ratio, omega

    def get_dynamic_state(self, t: float, duration: float = 16.0) -> Dict[str, Any]:
        """
        Retorna el estado físico continuo y cinemático para el instante t en el ciclo de 16.0s.
        Garantiza continuidad de bucle perfecto C^1.
        """
        phase_ang = 2.0 * math.pi * t / duration

        # Modulación periódica de perturbación armónica acústica
        amp_mod = 1.0 + 0.18 * math.sin(phase_ang)
        v_flow = self.v_jet * (1.0 + 0.05 * math.cos(phase_ang))

        # Longitud de ruptura instantánea
        L_b_dyn = self.L_breakup / amp_mod

        # Fases pedagógicas para el guion visual
        t_norm = t % duration
        if t_norm < 3.8:
            phase_name = "PHASE_1_CYLINDRICAL_INSTABILITY"
            desc = "PERTURBACIÓN AXIAL Y PRESIÓN DE LAPLACE"
        elif t_norm < 8.2:
            phase_name = "PHASE_2_CAPILLARY_PINCHOFF"
            desc = "SINGULARIDAD DE PELLIZCO Y FORMACIÓN DE CUELLOS"
        elif t_norm < 12.5:
            phase_name = "PHASE_3_SATELLITE_DROPLETS"
            desc = "EXPULSIÓN DE GOTAS SATÉLITE SECUNDARIAS"
        else:
            phase_name = "PHASE_4_KELVIN_OSCILLATION"
            desc = "OSCILACIÓN DE FORMA Y MÍNIMO DE ENERGÍA"

        return {
            "time": t,
            "phase": phase_name,
            "phase_desc": desc,
            "R0_mm": self.R0 * 1e3,
            "v_jet_mps": v_flow,
            "lambda_opt_mm": self.lambda_opt * 1e3,
            "lambda_ratio": self.lambda_opt / self.R0,
            "omega_max_s1": self.omega_max * amp_mod,
            "tau_cap_ms": self.tau_cap * 1e3,
            "Ohnesorge": self.Oh,
            "Weber": self.We,
            "Q_lpm": self.Q * 6e4,
            "R_primary_mm": self.R_primary * 1e3,
            "R_satellite_mm": self.R_satellite * 1e3,
            "L_breakup_mm": L_b_dyn * 1e3,
            "f_kelvin_hz": self.f_kelvin_hz,
            "amp_factor": amp_mod
        }
