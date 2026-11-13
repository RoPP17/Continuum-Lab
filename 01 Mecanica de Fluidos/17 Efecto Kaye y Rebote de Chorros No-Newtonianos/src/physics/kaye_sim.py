"""
Continuum Lab // 01 Mecánica de Fluidos
17 Efecto Kaye y Rebote de Chorros No-Newtonianos (The Kaye Effect & Leaping Liquid Stream)
Módulo de Simulación Física Analítico-Numérica (Versluis et al. Nature 2006 / Bird et al.)

Modela el chorro descendente de un fluido adelgazante por cizalla (shear-thinning power-law),
la formación del hoyuelo de impacto lubricado por una película microscópica de aire (delta_air ~ 1-2 um),
la caída colosal de viscosidad por alta tasa de cizalla (eta_0 / eta_slip > 100x),
la catapulta hidrodinámica y la trayectoria parabólica del chorro eyectado hacia arriba.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
import numpy as np


@dataclass
class KayeParameters:
    # Geometría del chorro y altura de caída
    nozzle_height_mm: float = 220.0       # Altura de caída H [mm]
    nozzle_radius_mm: float = 1.80        # Radio inicial del chorro r_0 [mm]
    v_0_m_s: float = 0.65                 # Velocidad inicial a la salida de la boquilla [m/s]
    
    # Propiedades del fluido no-newtoniano (shampoo / solución viscoelástica)
    density_kg_m3: float = 1025.0         # Densidad rho [kg/m³]
    eta_0_pa_s: float = 4.50              # Viscosidad a tasa de cizalla nula eta_0 [Pa*s]
    consistency_k: float = 4.50           # Índice de consistencia de ley de potencia K [Pa*s^n]
    flow_index_n: float = 0.38            # Índice de flujo n (n < 1 => adelgazamiento por cizalla)
    relaxation_time_s: float = 0.16       # Tiempo de relajación viscoelástica lambda [s]
    
    # Capa de lubricación de aire y cizalla de fondo (Versluis et al. Nature 2006)
    delta_air_um: float = 1.40            # Espesor de película de aire atrapada [um]
    delta_slip_um: float = 45.0           # Espesor de capa de cizalla en el hoyuelo [um]
    dimple_radius_mm: float = 12.0        # Radio de curvatura del cráter / hoyuelo [mm]
    
    # Cinemática de eyección y rebote
    leap_angle_deg: float = 54.0          # Ángulo de despegue del chorro eyectado theta_leap [grados]
    restitution_slip: float = 0.88        # Coeficiente de restitución por deslizamiento C_slip
    gravity_m_s2: float = 9.80665         # Aceleración gravitatoria g [m/s²]


class KayeSim:
    """
    Solucionador analítico de la dinámica del Efecto Kaye, caída por gravedad,
    lubricación de película de aire y balística del chorro saltarín no-newtoniano.
    """

    def __init__(self, params: KayeParameters = None):
        self.p = params or KayeParameters()
        self.g = self.p.gravity_m_s2
        self.h_fall = self.p.nozzle_height_mm * 1e-3
        self.r_0 = self.p.nozzle_radius_mm * 1e-3
        self.v_0 = self.p.v_0_m_s
        self.delta_slip = self.p.delta_slip_um * 1e-6
        self.theta_rad = np.radians(self.p.leap_angle_deg)

    def impact_velocity(self) -> float:
        """Velocidad de impacto del chorro sobre el charco: v_impact = sqrt(v_0^2 + 2*g*H)."""
        return float(np.sqrt(self.v_0**2 + 2.0 * self.g * self.h_fall))

    def jet_impact_radius(self) -> float:
        """Radio del chorro al impacto por conservación de masa: r_imp = r_0 * sqrt(v_0 / v_imp)."""
        v_imp = self.impact_velocity()
        return float(self.r_0 * np.sqrt(self.v_0 / v_imp))

    def shear_rate_dimple(self) -> float:
        """Tasa de cizalla en la capa de deslizamiento del hoyuelo: dot{gamma} = v_impact / delta_slip."""
        v_imp = self.impact_velocity()
        return float(v_imp / self.delta_slip)

    def apparent_viscosity(self, gamma_dot: float) -> float:
        """Viscosidad aparente según la ley de potencia de Ostwald-de Waele: eta(gamma_dot) = K * gamma_dot^(n-1)."""
        if gamma_dot <= 1e-4:
            return float(self.p.eta_0_pa_s)
        eta_pow = self.p.consistency_k * (gamma_dot ** (self.p.flow_index_n - 1.0))
        return float(np.clip(eta_pow, 1e-3, self.p.eta_0_pa_s))

    def slip_viscosity(self) -> float:
        """Viscosidad aparente en la capa de deslizamiento durante el rebote."""
        return self.apparent_viscosity(self.shear_rate_dimple())

    def viscosity_drop_ratio(self) -> float:
        """Razón de reducción de viscosidad: eta_0 / eta_slip."""
        return float(self.p.eta_0_pa_s / self.slip_viscosity())

    def leap_velocity(self) -> float:
        """Velocidad inicial del chorro eyectado hacia arriba: v_leap = C_slip * v_impact."""
        return float(self.p.restitution_slip * self.impact_velocity())

    def max_leap_height(self) -> float:
        """Altura máxima del chorro eyectado por encima del punto de lanzamiento: h_max = (v_leap*sin(theta))^2 / (2*g)."""
        v_l = self.leap_velocity()
        v_y = v_l * np.sin(self.theta_rad)
        return float((v_y ** 2) / (2.0 * self.g))

    def ballistic_range(self) -> float:
        """Alcance horizontal del chorro eyectado: R = v_leap^2 * sin(2*theta) / g."""
        v_l = self.leap_velocity()
        return float((v_l ** 2) * np.sin(2.0 * self.theta_rad) / self.g)

    def flight_duration(self) -> float:
        """Tiempo de vuelo de la parábola del chorro: T = 2 * v_leap * sin(theta) / g."""
        v_l = self.leap_velocity()
        return float(2.0 * v_l * np.sin(self.theta_rad) / self.g)

    def reynolds_numbers(self) -> Tuple[float, float]:
        """Calcula el número de Reynolds en reposo (Re_0) y en la capa de deslizamiento (Re_slip)."""
        v_imp = self.impact_velocity()
        d_imp = 2.0 * self.jet_impact_radius()
        re_0 = (self.p.density_kg_m3 * v_imp * d_imp) / self.p.eta_0_pa_s
        re_slip = (self.p.density_kg_m3 * v_imp * d_imp) / self.slip_viscosity()
        return float(re_0), float(re_slip)

    def deborah_number(self) -> float:
        """Número de Deborah: De = lambda * (v_impact / d_impact). Mide la coherencia elástica del chorro."""
        v_imp = self.impact_velocity()
        d_imp = 2.0 * self.jet_impact_radius()
        strain_rate = v_imp / d_imp
        return float(self.p.relaxation_time_s * strain_rate)

    def falling_jet_profile(self, n_points: int = 100) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Calcula el perfil de velocidad y radio del chorro descendente z in [0, H]:
        v(z) = sqrt(v_0^2 + 2*g*z), r(z) = r_0 * sqrt(v_0 / v(z)).
        """
        z_arr = np.linspace(0.0, self.h_fall, n_points)
        v_arr = np.sqrt(self.v_0**2 + 2.0 * self.g * z_arr)
        r_arr = self.r_0 * np.sqrt(self.v_0 / v_arr)
        return z_arr, v_arr, r_arr

    def leaping_trajectory_coords(self, n_points: int = 150) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calcula las coordenadas parabólicas (x, y) del chorro saltarín desde el lanzamiento (t=0)
        hasta el reimpacto (t = T_flight).
        x(t) = v_leap * cos(theta) * t
        y(t) = v_leap * sin(theta) * t - 0.5 * g * t^2
        """
        t_arr = np.linspace(0.0, self.flight_duration(), n_points)
        v_l = self.leap_velocity()
        x_m = v_l * np.cos(self.theta_rad) * t_arr
        y_m = v_l * np.sin(self.theta_rad) * t_arr - 0.5 * self.g * (t_arr ** 2)
        return x_m, y_m

    def get_summary_metrics(self) -> Dict[str, Any]:
        """Retorna el compendio de métricas rigurosas para telemetría, HUD y Excel."""
        v_imp = self.impact_velocity()
        r_imp = self.jet_impact_radius()
        gamma_dot = self.shear_rate_dimple()
        eta_sl = self.slip_viscosity()
        v_lp = self.leap_velocity()
        h_lp = self.max_leap_height()
        r_lp = self.ballistic_range()
        re_0, re_sl = self.reynolds_numbers()
        de = self.deborah_number()

        return {
            "h_fall_mm": self.p.nozzle_height_mm,
            "v_0_m_s": self.v_0,
            "v_impact_m_s": v_imp,
            "r_impact_mm": r_imp * 1e3,
            "flow_index_n": self.p.flow_index_n,
            "consistency_k": self.p.consistency_k,
            "eta_0_pa_s": self.p.eta_0_pa_s,
            "gamma_dot_s_inv": gamma_dot,
            "eta_slip_pa_s": eta_sl,
            "viscosity_drop_ratio": self.viscosity_drop_ratio(),
            "delta_air_um": self.p.delta_air_um,
            "delta_slip_um": self.p.delta_slip_um,
            "leap_angle_deg": self.p.leap_angle_deg,
            "v_leap_m_s": v_lp,
            "h_leap_mm": h_lp * 1e3,
            "range_leap_mm": r_lp * 1e3,
            "reynolds_zero": re_0,
            "reynolds_slip": re_sl,
            "deborah_number": de,
        }
