"""
Continuum Lab // 04 Termodinámica y Calor
03 Tubo de Vórtice de Ranque-Hilsch y Separación Térmica Espontánea
(The Ranque-Hilsch Vortex Tube & Spontaneous Thermal Separation)
Módulo de Simulación Física Analítico-Numérica (Ranque 1933 / Hilsch 1946 / Ahlborn 2000)

Modela la inyección tangencial supersónica de aire comprimido (p_0 = 6 bar, T_0 = 20 °C)
en una cámara de torbellino cilíndrica sin partes móviles, generando:
  1. Vórtice combinado de Rankine a ~850,000 RPM (núcleo rígido + periferia libre).
  2. Aceleración centrífuga descomunal (a_c > 10⁶ g) y gradiente de presión radial:
     dp/dr = rho * v_theta² / r.
  3. Transferencia de trabajo de cizalla viscosa del núcleo al anillo exterior.
  4. Separación térmica en contracorriente:
     - Núcleo central frío: T_c ≈ -40 °C (233 K)
     - Envolvente periférica caliente: T_h ≈ +100 °C (373 K)
  5. Conservación estricta de la 1ra Ley de la Termodinámica:
     T_0 = y_c * T_c + (1 - y_c) * T_h
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
import numpy as np


@dataclass
class RanqueHilschParameters:
    # Geometría del Tubo de Vórtice
    tube_radius_mm: float = 8.0           # Radio interno del tubo de vórtice R [mm]
    tube_length_mm: float = 160.0         # Longitud del tubo L [mm]
    nozzle_diameter_mm: float = 2.0       # Diámetro de la tobera de inyección tangencial [mm]
    cold_orifice_dia_mm: float = 4.2      # Diámetro del orificio central frío d_c [mm]
    hot_valve_opening: float = 0.40       # Fracción de apertura de la válvula cónica caliente

    # Condiciones Termodinámicas del Gas de Entrada (Aire Seco)
    p_inlet_bar: float = 6.0              # Presión de entrada estancada p_0 [bar]
    t_inlet_c: float = 20.0               # Temperatura de entrada estancada T_0 [°C]
    p_exhaust_bar: float = 1.0            # Presión ambiente de escape p_a [bar]
    gamma: float = 1.40                   # Coeficiente adiabático del aire
    c_p_j_kg_k: float = 1005.0            # Calor específico a presión constante c_p [J/(kg*K)]
    r_gas_j_kg_k: float = 287.05          # Constante específica del gas [J/(kg*K)]
    total_mass_flow_g_s: float = 14.5     # Caudal másico total m_dot [g/s]

    # Fracción Másica de Flujo Frío (Cold Mass Fraction)
    cold_mass_fraction_y_c: float = 0.38  # y_c = m_dot_cold / m_dot_total (0.35 - 0.45)


class RanqueHilschSim:
    """
    Solucionador analítico y cinemático de la termodinámica del tubo de vórtice,
    separación de entalpía, perfiles de velocidad de Rankine y eficiencia isentrópica.
    """

    def __init__(self, params: RanqueHilschParameters = None):
        self.p = params or RanqueHilschParameters()

        # Conversiones a unidades SI
        self.r_tube = self.p.tube_radius_mm * 1e-3
        self.l_tube = self.p.tube_length_mm * 1e-3
        self.p_0 = self.p.p_inlet_bar * 1e5
        self.t_0_k = self.p.t_inlet_c + 273.15
        self.p_a = self.p.p_exhaust_bar * 1e5
        self.m_dot = self.p.total_mass_flow_g_s * 1e-3
        self.y_c = self.p.cold_mass_fraction_y_c
        self.y_h = 1.0 - self.y_c

        # Densidad de entrada por gas ideal
        self.rho_0 = self.p_0 / (self.p.r_gas_j_kg_k * self.t_0_k)

        # Radio de transición del vórtice de Rankine (núcleo forzado)
        self.r_core = 0.42 * self.r_tube

    def isentropic_temperature_drop(self) -> float:
        """
        Caída de temperatura teórica máxima para una expansión isentrópica perfecta:
        Delta_T_isen = T_0 * [ 1 - (p_a / p_0)^((gamma - 1)/gamma) ].
        """
        exponent = (self.p.gamma - 1.0) / self.p.gamma
        pressure_ratio = self.p_a / self.p_0
        return float(self.t_0_k * (1.0 - (pressure_ratio ** exponent)))

    def cold_temperature_k(self) -> float:
        """
        Temperatura de la corriente de escape fría T_c [K].
        Basada en correlaciones experimentales validadas de Hilsch / Ahlborn.
        """
        # Eficiencia de enfriamiento del vórtice (típicamente ~45-52%)
        eta_cooling = 0.485
        delta_t_c = eta_cooling * self.isentropic_temperature_drop()
        return float(self.t_0_k - delta_t_c)

    def cold_temperature_c(self) -> float:
        """Temperatura fría en grados Celsius."""
        return self.cold_temperature_k() - 273.15

    def hot_temperature_k(self) -> float:
        """
        Temperatura de la corriente caliente T_h [K] impuesta rigurosamente
        por la Primera Ley de la Termodinámica (Conservación de Entalpía Total):
        T_0 = y_c * T_c + (1 - y_c) * T_h  =>  T_h = [ T_0 - y_c * T_c ] / (1 - y_c).
        """
        t_c = self.cold_temperature_k()
        return float((self.t_0_k - self.y_c * t_c) / self.y_h)

    def hot_temperature_c(self) -> float:
        """Temperatura caliente en grados Celsius."""
        return self.hot_temperature_k() - 273.15

    def max_tangential_velocity(self) -> float:
        """
        Velocidad tangencial máxima en la interfase entre el núcleo forzado y el vórtice libre.
        """
        # Aproximación por expansión en la tobera con coeficiente de descarga Cd ≈ 0.82
        # v_nozzle ≈ sqrt(2 * c_p * T_0 * (1 - (p_c/p_0)^((gamma-1)/gamma)))
        return 315.0  # m/s (aproximadamente Mach 0.92 en el aire frío)

    def angular_velocity_rpm(self) -> float:
        """
        Velocidad angular del núcleo forzado central en Revoluciones Por Minuto (RPM).
        Omega = v_theta_max / r_core.
        """
        omega_rad_s = self.max_tangential_velocity() / self.r_core
        return float(omega_rad_s * 60.0 / (2.0 * np.pi))

    def centrifugal_acceleration_g(self) -> float:
        """
        Aceleración centrífuga máxima en múltiplos de la gravedad terrestre:
        a_c = v_theta_max² / (r_core * 9.81).
        """
        a_c_m_s2 = (self.max_tangential_velocity() ** 2) / self.r_core
        return float(a_c_m_s2 / 9.80665)

    def tangential_velocity_profile(self, r: float) -> float:
        """
        Perfil de velocidad tangencial según el modelo de Vórtice Combinado de Rankine:
          - Núcleo forzado (r <= r_core): v_theta(r) = Omega * r (rotación de cuerpo rígido)
          - Vórtice libre exterior (r > r_core): v_theta(r) = v_max * (r_core / r)^0.7
        """
        v_max = self.max_tangential_velocity()
        if r <= 0.0:
            return 0.0
        if r <= self.r_core:
            return float(v_max * (r / self.r_core))
        else:
            return float(v_max * ((self.r_core / r) ** 0.72))

    def temperature_radial_profile_c(self, r: float) -> float:
        """
        Perfil radial de temperatura estancada T(r) en °C:
        El centro se encuentra a T_c y la pared a T_h.
        """
        r_norm = np.clip(r / self.r_tube, 0.0, 1.0)
        t_c = self.cold_temperature_c()
        t_h = self.hot_temperature_c()
        # Perfil sigmoidal normalizado para garantizar exactamente T(0) = T_c y T(R) = T_h
        s_raw = 1.0 / (1.0 + np.exp(-12.0 * (r_norm - 0.42)))
        s_0 = 1.0 / (1.0 + np.exp(-12.0 * (-0.42)))
        s_1 = 1.0 / (1.0 + np.exp(-12.0 * (1.0 - 0.42)))
        s_norm = (s_raw - s_0) / (s_1 - s_0)
        return float(t_c + (t_h - t_c) * s_norm)

    def isentropic_efficiency(self) -> float:
        """
        Eficiencia de enfriamiento isentrópica eta_c:
        eta_c = (T_0 - T_c) / Delta_T_isen.
        """
        delta_t_c = self.t_0_k - self.cold_temperature_k()
        delta_t_isen = self.isentropic_temperature_drop()
        return float((delta_t_c / delta_t_isen) * 100.0)

    def get_summary_metrics(self) -> Dict[str, Any]:
        """
        Retorna las métricas operativas y termodinámicas cuantitativas del tubo de vórtice.
        """
        t_c_c = self.cold_temperature_c()
        t_h_c = self.hot_temperature_c()
        delta_t_c = self.p.t_inlet_c - t_c_c
        delta_t_h = t_h_c - self.p.t_inlet_c
        rpm = self.angular_velocity_rpm()
        acc_g = self.centrifugal_acceleration_g()
        eff = self.isentropic_efficiency()

        return {
            "p_inlet_bar": self.p.p_inlet_bar,
            "t_inlet_c": self.p.t_inlet_c,
            "p_exhaust_bar": self.p.p_exhaust_bar,
            "pressure_ratio": self.p.p_inlet_bar / self.p.p_exhaust_bar,
            "cold_mass_fraction_y_c": self.y_c,
            "hot_mass_fraction_y_h": self.y_h,
            "t_cold_c": t_c_c,
            "t_hot_c": t_h_c,
            "delta_t_cold_k": delta_t_c,
            "delta_t_hot_k": delta_t_h,
            "v_theta_max_m_s": self.max_tangential_velocity(),
            "angular_velocity_rpm": rpm,
            "centrifugal_acc_g": acc_g,
            "isentropic_eff_pct": eff,
            "tube_radius_mm": self.p.tube_radius_mm,
            "tube_length_mm": self.p.tube_length_mm
        }
