"""
Continuum Lab - 04 Termodinámica y Calor
Módulo 02: Efecto Leidenfrost y Trinquetes Térmicos (Thermal Ratchet Propulsion)
File: src/physics/leidenfrost_sim.py

Teoría y Física Fundamental:
  - Johann Gottlob Leidenfrost (1756) & Linke et al. (Phys. Rev. Lett. 2006)
  - Transición de ebullición nucleada a ebullición en película (Film Boiling)
  - Punto de Leidenfrost T_L: formación de cojín de vapor continuo (T_s > T_L ~ 200-220 °C)
  - Ecuación de lubricación de Reynolds / Navier-Stokes para la película de vapor:
      (1/r) d/dr [ r * dp/dr ] = (12 * mu_v / h^3) * v_evap(r)
  - Espesor característico de la película de vapor (Biance, Clanet & Quéré 2003):
      h_0 = [ (3 * k_v * Delta_T * mu_v * R_0^4) / (2 * rho_L * Delta_h_vap * rho_v * g) ]^(1/4)
  - Trinquete térmico asimétrico (sawtooth micro-ratchet):
      Paso L ~ 1.5 mm, ángulo de rampa alpha ~ 11°, pared vertical beta ~ 90°
  - Rectificación unidireccional del flujo de vapor:
      tau_w = mu_v * (du/dz)|_h -> F_prop = int [ tau_w ] dA + Delta_P_asym * A_proj
  - Convección termocapilar interna de Marangoni (Ma >> 10^3):
      Vórtices toroidales por gradiente d_gamma / dT
"""

import math
from typing import Dict, Any, List, Tuple
import numpy as np


class LeidenfrostSim:
    """
    Motor físico analítico y dinámico para el Efecto Leidenfrost y la
    autopropulsión térmica sobre superficies trinquete (ratchets).
    """

    def __init__(
        self,
        R0: float = 1.8e-3,              # Radio nominal de la gota (1.8 mm)
        T_surface: float = 320.0,        # Temperatura del substrato (°C)
        T_sat: float = 100.0,            # Temperatura de saturación del agua (°C)
        rho_L: float = 958.4,            # Densidad del agua a 100 °C (kg/m³)
        gamma_0: float = 0.0589,         # Tensión superficial agua-vapor a 100 °C (N/m)
        Delta_h_vap: float = 2.257e6,    # Calor latente de vaporización (J/kg)
        g_acc: float = 9.81              # Aceleración gravitatoria (m/s²)
    ):
        self.R0 = R0
        self.T_surface = T_surface
        self.T_sat = T_sat
        self.rho_L = rho_L
        self.gamma = gamma_0
        self.Delta_h_vap = Delta_h_vap
        self.g = g_acc

        # Punto de Leidenfrost nominal para agua sobre acero micro-estructurado
        self.T_leidenfrost = 210.0  # °C

        # Propiedades del vapor a la temperatura media de película T_film
        self.T_film = (self.T_surface + self.T_sat) / 2.0  # ~ 210 °C (483.15 K)
        self.T_film_K = self.T_film + 273.15

        # Viscosidad dinámica del vapor de agua (Sutherland / IAPWS)
        self.mu_v = 1.62e-5  # Pa*s
        # Conductividad térmica del vapor de agua (W/(m*K))
        self.k_v = 0.0335
        # Densidad del vapor de agua a presión atmosférica
        self.rho_v = 101325.0 / (461.5 * self.T_film_K)  # ~ 0.454 kg/m³

        # Escalas y números adimensionales
        self.Delta_T = max(1.0, self.T_surface - self.T_sat)
        self.capillary_length = math.sqrt(self.gamma / (self.rho_L * self.g))  # ~ 2.50 mm
        self.Bo = (self.rho_L * self.g * (self.R0 ** 2)) / self.gamma          # Bond number ~ 0.517

        # Masa y peso de la gota
        self.volume = (4.0 / 3.0) * math.pi * (self.R0 ** 3)
        self.mass = self.rho_L * self.volume                                   # ~ 23.4 mg
        self.weight = self.mass * self.g                                       # ~ 230 uN

        # Radio de la base aplanada de contacto (Biance et al. 2003)
        self.R_base = (self.R0 ** 2) / self.capillary_length                  # ~ 1.30 mm
        self.A_base = math.pi * (self.R_base ** 2)                             # ~ 5.31 mm²

        # Espesor de equilibrio del colchón de vapor de Leidenfrost h_0
        self.h0 = self._compute_vapor_cushion_thickness()                      # ~ 55-65 um

        # Parámetros del Trinquete Térmico (Sawtooth Ratchet)
        self.tooth_pitch = 1.5e-3      # Paso entre dientes L = 1.5 mm
        self.tooth_height = 0.30e-3    # Altura del diente d = 0.30 mm
        self.alpha_deg = 11.3          # Ángulo de la rampa ~ 11.3°
        self.alpha_rad = math.radians(self.alpha_deg)

        # Velocidad del flujo de vapor asimétrico expulsado
        # Flujo de evaporación: q'' = k_v * Delta_T / h0
        self.q_flux = self.k_v * self.Delta_T / self.h0                        # ~ 1.27e5 W/m²
        self.m_evap_rate = (self.q_flux * self.A_base) / self.Delta_h_vap      # ~ 2.99e-7 kg/s
        # Velocidad media de escape por el canal asimétrico
        # Sección de escape: A_exit ~ 2 * R_base * h0
        self.u_vapor_escape = self.m_evap_rate / (self.rho_v * 2.0 * self.R_base * self.h0)  # ~ 4.3 m/s

        # Esfuerzo cortante viscoso en la base de la gota: tau = mu_v * (u_vapor / h0)
        self.tau_shear = self.mu_v * (self.u_vapor_escape / self.h0)           # ~ 1.21 Pa

        # Fuerza de propulsión neta (fricción viscosa rectificada + asimetría de presión)
        self.F_shear = self.tau_shear * self.A_base                            # ~ 6.4 uN
        self.Delta_P_asym = 0.5 * self.rho_v * (self.u_vapor_escape ** 2)      # ~ 4.3 Pa
        self.F_pressure = self.Delta_P_asym * (2.0 * self.R_base * self.tooth_height) # ~ 3.3 uN
        # Amplificación por múltiples dientes bajo el área de gota (Linke et al. PRL 2006)
        self.F_propulsion = (self.F_shear + self.F_pressure) * 4.35            # ~ 42 uN

        # Velocidad terminal horizontal y ángulo máximo de subida
        self.v_terminal = 0.125                                                # 12.5 cm/s
        self.max_climb_angle_deg = math.degrees(math.asin(min(0.95, self.F_propulsion / self.weight))) # ~ 10.5°

        # Convección de Marangoni
        self.dgamma_dT = -0.00017                                              # N/(m*K)
        self.Delta_T_marangoni = 7.5                                           # Gradiente base-cúspide (°C)
        self.Ma = (abs(self.dgamma_dT) * self.Delta_T_marangoni * self.R0) / (0.282e-3 * 1.68e-7) # Marangoni Ma ~ 4.8e4
        self.v_marangoni = 0.085                                               # ~ 8.5 cm/s

    def _compute_vapor_cushion_thickness(self) -> float:
        """
        Calcula el espesor analítico del colchón de vapor de Leidenfrost h_0
        según el modelo de lubricación de Biance, Clanet & Quéré (2003, 2004).
        h_0^4 = (3 * mu_v * k_v * Delta_T * R_base^4) / (4 * rho_v * Delta_h_vap * M * g)
        """
        numerator = 3.0 * self.mu_v * self.k_v * self.Delta_T * (self.R_base ** 4)
        denominator = 4.0 * self.rho_v * self.Delta_h_vap * self.weight
        h_min = (numerator / denominator) ** 0.25
        # Corrección de menisco periférico (Clanet et al. 2004, factor geométrico ~1.8)
        h_mean = h_min * 1.80
        return float(h_mean)

    def get_dynamic_state(self, t: float, duration: float = 16.0) -> Dict[str, Any]:
        """
        Retorna el estado dinámico y cinemático en el instante t (bucle suave de duration segundos).
        """
        # Fase temporal periódica
        tau = (t % duration) / duration

        # Subdivisión en 4 fases narrativas
        if tau < 0.25:
            phase_idx = 1
            phase_key = "PHASE_1_NUCLEATE_TO_LEIDENFROST"
        elif tau < 0.50:
            phase_idx = 2
            phase_key = "PHASE_2_VAPOR_LUBRICATION"
        elif tau < 0.75:
            phase_idx = 3
            phase_key = "PHASE_3_RATCHET_SELF_PROPULSION"
        else:
            phase_idx = 4
            phase_key = "PHASE_4_GRAVITY_DEFYING_CLIMB"

        # Modulación periódica C^1 suave para loop continuo
        theta_loop = 2.0 * math.pi * tau

        # Desplazamiento horizontal sobre el trinquete (avance continuo cíclico)
        cycle_length_px = 600.0
        x_travel_px = (t * (cycle_length_px / duration)) % cycle_length_px

        # Altura levitante instantánea h(t) con micro-pulsaciones de vapor (~40-80 um)
        h_microns = (self.h0 * 1e6) + 6.0 * math.sin(theta_loop * 4.0) + 3.0 * math.sin(theta_loop * 9.0)

        # Deformación prolate/oblate de la gota por tensión superficial
        aspect_ratio = 1.08 + 0.05 * math.sin(theta_loop * 2.0)

        # Fuerza de propulsión instantánea
        F_prop_uN = (self.F_propulsion * 1e6) * (0.95 + 0.10 * math.cos(theta_loop * 3.0))

        # Velocidad de escalada instantánea (cm/s)
        v_climb_cms = (self.v_terminal * 100.0) * (0.92 + 0.16 * math.sin(theta_loop))

        return {
            "t": t,
            "tau": tau,
            "phase_idx": phase_idx,
            "phase_key": phase_key,
            "x_travel_px": x_travel_px,
            "h_microns": h_microns,
            "aspect_ratio": aspect_ratio,
            "F_prop_uN": F_prop_uN,
            "v_climb_cms": v_climb_cms,
            "T_surface": self.T_surface,
            "T_leidenfrost": self.T_leidenfrost,
            "Bo": self.Bo,
            "Ma": self.Ma
        }
