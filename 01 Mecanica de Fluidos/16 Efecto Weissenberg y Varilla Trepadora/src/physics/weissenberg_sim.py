"""
Continuum Lab // 01 Mecánica de Fluidos
16 Efecto Weissenberg y Varilla Trepadora (Weissenberg Effect & Rod Climbing)
Módulo de Simulación Física Analítico-Numérica (Purdue ME 50900 / Bird-Armstrong-Hassager)

Modela el flujo de un fluido viscoelástico (Oldroyd-B / Fluido de Segundo Orden) alrededor
de una varilla cilíndrica vertical giratoria de radio R_1 a velocidad angular Omega.
Calcula el perfil de elevación de superficie libre h(r), la primera diferencia de tensiones
normales N_1(r) = tau_theta_theta - tau_rr, el número de Weissenberg Wi, el estrangulamiento
elástico ('elastic hoop stress') y la cinemática de trazadores lagrangianos en 3D.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
import numpy as np


@dataclass
class WeissenbergParameters:
    # Geometría del sistema cilíndrico
    r_rod_mm: float = 8.0          # Radio de la varilla giratoria R_1 [mm]
    r_cup_mm: float = 65.0         # Radio del recipiente exterior R_2 [mm]
    h_bath_mm: float = 60.0        # Profundidad inicial del baño de fluido [mm]
    
    # Cinemática de rotación
    omega_rad_s: float = 28.0      # Velocidad angular nominal Omega_1 [rad/s] (~267 RPM)
    
    # Propiedades del fluido polimérico (ej. Solución Boger / Poliacrilamida al 0.5% en glicerol)
    density_kg_m3: float = 1045.0  # Densidad rho [kg/m³]
    eta_0_pa_s: float = 1.85       # Viscosidad de cizalla a deformación cero eta_0 [Pa*s]
    relaxation_time_s: float = 0.22 # Tiempo de relajación viscoelástico lambda_1 [s]
    psi_1_pa_s2: float = 0.48      # Primer coeficiente de tensiones normales Psi_1 = 2*eta_0*lambda_1 [Pa*s²]
    psi_2_ratio: float = -0.10     # Razón Psi_2 / Psi_1 (habitualmente entre -0.05 y -0.15)
    surface_tension_n_m: float = 0.058 # Tensión superficial gamma [N/m]
    gravity_m_s2: float = 9.80665  # Aceleración gravitatoria g [m/s²]


class WeissenbergSim:
    """
    Solucionador analítico-numérico del Efecto Weissenberg basado en la solución exacta
    de Joseph & Fosdick (1973) y Bird et al. (Dynamics of Polymeric Liquids).
    """

    def __init__(self, params: WeissenbergParameters = None):
        self.p = params or WeissenbergParameters()
        self.r_rod = self.p.r_rod_mm * 1e-3
        self.r_cup = self.p.r_cup_mm * 1e-3
        self.psi_2 = self.p.psi_1_pa_s2 * self.p.psi_2_ratio
        
        # Malla radial para cálculos analíticos
        self.r_grid = np.linspace(self.r_rod, self.r_cup, 500)

    @property
    def psi_1(self) -> float:
        return self.p.psi_1_pa_s2

    def shear_rate(self, r: np.ndarray, omega: float = None) -> np.ndarray:
        """
        Tasa de deformación por cizalla azimutal dot{gamma}(r) en flujo entre cilindros concéntricos:
        dot{gamma}(r) = r * d/dr (v_theta / r) = -2 * B / r^2
        """
        w = omega if omega is not None else self.p.omega_rad_s
        b_coeff = w * (self.r_rod**2 * self.r_cup**2) / (self.r_cup**2 - self.r_rod**2)
        return 2.0 * b_coeff / (r**2)

    def azimuthal_velocity(self, r: np.ndarray, omega: float = None) -> np.ndarray:
        """Perfil de velocidad azimutal v_theta(r) = A * r + B / r."""
        w = omega if omega is not None else self.p.omega_rad_s
        r1_sq = self.r_rod**2
        r2_sq = self.r_cup**2
        a_coeff = -w * r1_sq / (r2_sq - r1_sq)
        b_coeff = w * (r1_sq * r2_sq) / (r2_sq - r1_sq)
        return a_coeff * r + b_coeff / r

    def normal_stresses(self, r: np.ndarray, omega: float = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calcula las diferencias de tensiones normales:
        N_1(r) = tau_theta_theta - tau_rr = Psi_1 * dot{gamma}(r)^2
        N_2(r) = tau_rr - tau_zz = Psi_2 * dot{gamma}(r)^2
        """
        gamma_dot = self.shear_rate(r, omega)
        n1 = self.psi_1 * (gamma_dot**2)
        n2 = self.psi_2 * (gamma_dot**2)
        return n1, n2

    def surface_profile(self, r: np.ndarray, omega: float = None) -> np.ndarray:
        """
        Calcula el perfil de elevación de superficie libre h(r) [m] respecto al nivel estático (h=0 a r->R_2).
        Solución de Joseph & Fosdick (1973) para fluido de segundo orden:
        rho * g * h(r) = - (1/2) * rho * [v_theta(r)^2 - v_theta(R_2)^2] (inercia centrífuga descendente)
                         + int_r^{R_2} [ (N_1(r') + N_2(r')) / r' ] dr' (estrangulamiento elástico ascendente)
                         + N_2(r) - N_2(R_2)
        """
        w = omega if omega is not None else self.p.omega_rad_s
        rho = self.p.density_kg_m3
        g = self.p.gravity_m_s2

        # Inercia centrífuga (tiende a deprimir el centro, como un vórtice newtoniano)
        v_theta = self.azimuthal_velocity(r, w)
        v_theta_cup = self.azimuthal_velocity(np.array([self.r_cup]), w)[0]
        h_inertia = - (v_theta**2 - v_theta_cup**2) / (2.0 * g)

        # Estrangulamiento elástico ('hoop stress' acumulado):
        # dot{gamma}(r') = 2 B / r'^2 => N_1 + N_2 = (Psi_1 + Psi_2) * 4 B^2 / r'^4
        # int_r^{R_2} [4 B^2 (Psi_1 + Psi_2) / r'^5] dr' = B^2 (Psi_1 + Psi_2) * (1/r^4 - 1/R_2^4)
        r1_sq = self.r_rod**2
        r2_sq = self.r_cup**2
        b_coeff = w * (r1_sq * r2_sq) / (r2_sq - r1_sq)

        hoop_integral = (b_coeff**2) * (self.psi_1 + self.psi_2) * (1.0 / (r**4) - 1.0 / (self.r_cup**4))
        
        gamma_dot_r = self.shear_rate(r, w)
        gamma_dot_cup = self.shear_rate(np.array([self.r_cup]), w)[0]
        n2_jump = self.psi_2 * (gamma_dot_r**2 - gamma_dot_cup**2)

        h_elastic = (hoop_integral + n2_jump) / (rho * g)

        return h_inertia + h_elastic

    def newtonian_profile(self, r: np.ndarray, omega: float = None) -> np.ndarray:
        """Calcula el perfil hipotético si el fluido fuera puramente newtoniano (depresión parabólica)."""
        w = omega if omega is not None else self.p.omega_rad_s
        g = self.p.gravity_m_s2
        v_theta = self.azimuthal_velocity(r, w)
        v_theta_cup = self.azimuthal_velocity(np.array([self.r_cup]), w)[0]
        return - (v_theta**2 - v_theta_cup**2) / (2.0 * g)

    def climbing_height_at_rod(self, omega: float = None) -> float:
        """Altura máxima de trepado h(R_1) sobre la varilla [m]."""
        return float(self.surface_profile(np.array([self.r_rod]), omega)[0])

    def critical_climbing_condition(self) -> Dict[str, Any]:
        """
        Verifica el criterio analítico de trepado:
        El fluido trepa si d h/dr en la pared es negativo (h(R_1) > 0),
        lo que exige: Psi_1 + 2 * Psi_2 > (1/4) * rho * R_1^2
        """
        rho = self.p.density_kg_m3
        r1 = self.r_rod
        lhs = self.psi_1 + 2.0 * self.psi_2
        rhs = 0.25 * rho * (r1**2)
        ratio = lhs / rhs if rhs > 0 else 999.0
        return {
            "elastic_normal_factor": lhs,
            "inertial_threshold": rhs,
            "elasticity_ratio": ratio,
            "climbs_up": bool(lhs > rhs)
        }

    def get_summary_metrics(self, omega: float = None) -> Dict[str, Any]:
        """Extrae la telemetría fundamental para visualización y HUD TeX."""
        w = omega if omega is not None else self.p.omega_rad_s
        gamma_dot_max = float(self.shear_rate(np.array([self.r_rod]), w)[0])
        n1_max, n2_max = self.normal_stresses(np.array([self.r_rod]), w)
        n1_val = float(n1_max[0])
        n2_val = float(n2_max[0])
        
        weissenberg_num = self.p.relaxation_time_s * gamma_dot_max
        reynolds_num = (self.p.density_kg_m3 * w * (self.r_rod**2)) / self.p.eta_0_pa_s
        elasticity_num = weissenberg_num / reynolds_num if reynolds_num > 0 else 0.0
        
        h_climb_m = self.climbing_height_at_rod(w)
        h_newton_dip_m = float(self.newtonian_profile(np.array([self.r_rod]), w)[0])
        
        crit = self.critical_climbing_condition()

        return {
            "r_rod_mm": self.p.r_rod_mm,
            "r_cup_mm": self.p.r_cup_mm,
            "omega_rad_s": w,
            "rpm": w * 60.0 / (2.0 * np.pi),
            "gamma_dot_max_s_inv": gamma_dot_max,
            "weissenberg_number": weissenberg_num,
            "reynolds_number": reynolds_num,
            "elasticity_number": elasticity_num,
            "n1_max_pa": n1_val,
            "n2_max_pa": n2_val,
            "psi_1": self.psi_1,
            "psi_2": self.psi_2,
            "eta_0": self.p.eta_0_pa_s,
            "lambda_s": self.p.relaxation_time_s,
            "h_climb_mm": h_climb_m * 1e3,
            "h_newton_dip_mm": h_newton_dip_m * 1e3,
            "elasticity_ratio": crit["elasticity_ratio"],
            "climbs": crit["climbs_up"]
        }
