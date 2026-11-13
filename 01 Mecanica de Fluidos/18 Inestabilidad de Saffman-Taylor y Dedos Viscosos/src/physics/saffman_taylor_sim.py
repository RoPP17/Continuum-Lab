"""
Continuum Lab // 01 Mecánica de Fluidos
18 Inestabilidad de Saffman-Taylor y Dedos Viscosos en Celda de Hele-Shaw
(Saffman-Taylor Instability & Viscous Fingering in Hele-Shaw Flow)
Módulo de Simulación Física Analítico-Numérica (Purdue ME 50900 / Paterson 1981 / Homsy 1987)

Modela la inyección radial de un fluido de baja viscosidad (mu_1) en una celda de Hele-Shaw
confinada por un espacio capilar b, desplazando a un fluido incompresible altamente viscoso (mu_2).
Calcula:
  1. Permeabilidad de Darcy: k = b² / 12
  2. Ley de Darcy: u = -(b² / 12*mu) * grad(p)
  3. Relación de dispersión lineal de Paterson (1981) para modos azimutales m:
     sigma(m) = (U/R)*(m-1)*(M-1)/(M+1) - [b²*gamma / (12*(mu_1+mu_2)*R³)] * m*(m²-1)
  4. Modo crítico de corte m_c y modo de máximo crecimiento m*
  5. Longitud de onda crítica de bifurcación de puntas (tip-splitting):
     lambda_c = 2*pi*b * sqrt(gamma / (12 * mu_2 * U_tip))
  6. Árbol fractal de dedos dendríticos laplacianos (D_f ≈ 1.71)
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
import numpy as np


@dataclass
class SaffmanTaylorParameters:
    # Geometría de la Celda de Hele-Shaw
    gap_b_mm: float = 0.50                # Espaciamiento entre placas de vidrio b [mm]
    cell_radius_mm: float = 140.0         # Radio útil de la celda de Hele-Shaw R_cell [mm]
    nozzle_radius_mm: float = 3.50        # Radio del orificio central de inyección r_0 [mm]

    # Propiedades Reológicas y de Interfaz (Agua teñida desplazando Aceite de Silicona)
    mu_1_mPa_s: float = 1.00              # Viscosidad del fluido inyectado (baja viscosidad) [mPa*s]
    mu_2_Pa_s: float = 1.25               # Viscosidad del fluido ambiente desplazado (alta viscosidad) [Pa*s]
    rho_1_kg_m3: float = 1000.0           # Densidad del fluido 1 [kg/m³]
    rho_2_kg_m3: float = 1260.0           # Densidad del fluido 2 [kg/m³]
    surface_tension_mN_m: float = 28.0    # Tensión interfacial gamma [mN/m]

    # Condiciones Operativas de Inyección
    flow_rate_mL_s: float = 2.40          # Caudal volumétrico de inyección Q [mL/s]
    fractal_dimension_d_f: float = 1.71   # Dimensión fractal D_f esperada (Witten-Sander / Paterson)


class SaffmanTaylorSim:
    """
    Solucionador analítico y cinemático de la inestabilidad de Saffman-Taylor,
    flujo potencial de Darcy en celda de Hele-Shaw, bifurcación de dedos y árbol fractal.
    """

    def __init__(self, params: SaffmanTaylorParameters = None):
        self.p = params or SaffmanTaylorParameters()

        # Conversión a unidades SI
        self.b = self.p.gap_b_mm * 1e-3                     # [m]
        self.r_cell = self.p.cell_radius_mm * 1e-3          # [m]
        self.r_0 = self.p.nozzle_radius_mm * 1e-3           # [m]
        self.mu_1 = self.p.mu_1_mPa_s * 1e-3                # [Pa*s]
        self.mu_2 = self.p.mu_2_Pa_s                        # [Pa*s]
        self.gamma = self.p.surface_tension_mN_m * 1e-3     # [N/m]
        self.q_flow = self.p.flow_rate_mL_s * 1e-6          # [m³/s]

        # Contrastes adimensionales
        self.viscosity_ratio_m = self.mu_2 / self.mu_1      # M = mu_2 / mu_1 (~1250)
        self.darcy_permeability = (self.b ** 2) / 12.0      # k = b² / 12 [m²]

    def mean_interface_radius(self, t: float) -> float:
        """
        Radio medio del frente inyectado en régimen no perturbado por balance de volumen:
        pi * (R^2 - r_0^2) * b = Q * t  =>  R(t) = sqrt(r_0^2 + Q*t / (pi * b))
        """
        t_clamped = max(0.0, t)
        area_injected = (self.q_flow * t_clamped) / self.b
        return float(np.sqrt(self.r_0 ** 2 + area_injected / np.pi))

    def mean_radial_velocity(self, r: float) -> float:
        """
        Velocidad radial media de Darcy en el radio r: U(r) = Q / (2 * pi * b * r).
        """
        r_safe = max(1e-4, r)
        return float(self.q_flow / (2.0 * np.pi * self.b * r_safe))

    def capillary_number(self, r: float) -> float:
        """
        Número Capilar Ca = mu_2 * U(r) / gamma.
        Razón entre fuerzas viscosas desestabilizantes y fuerzas capilares estabilizantes.
        """
        u = self.mean_radial_velocity(r)
        return float(self.mu_2 * u / self.gamma)

    def modified_capillary_number(self, r: float) -> float:
        """
        Número Capilar Modificado Ca* = 12 * mu_2 * U(r) * (r/b)^2 / gamma.
        """
        u = self.mean_radial_velocity(r)
        return float(12.0 * self.mu_2 * u * ((r / self.b) ** 2) / self.gamma)

    def dispersion_growth_rate(self, m: int, r: float) -> float:
        """
        Tasa de crecimiento lineal sigma(m) para la perturbación azimutal cos(m*theta)
        según la solución analítica de Paterson (1981):
          sigma(m) = (U/R)*(m-1)*((M-1)/(M+1)) - [b²*gamma / (12*(mu_1+mu_2)*R³)] * m*(m²-1)
        """
        if m < 2:
            return 0.0

        u = self.mean_radial_velocity(r)
        m_float = float(m)
        mu_sum = self.mu_1 + self.mu_2
        visc_factor = (self.mu_2 - self.mu_1) / mu_sum

        destabilizing = (u / r) * (m_float - 1.0) * visc_factor
        stabilizing = (self.b ** 2 * self.gamma / (12.0 * mu_sum * (r ** 3))) * m_float * (m_float ** 2 - 1.0)

        return float(destabilizing - stabilizing)

    def cutoff_wavenumber(self, r: float) -> float:
        """
        Número de onda de corte azimutal m_c donde sigma(m_c) = 0:
        m_c ≈ sqrt( 1 + 12 * (mu_2 - mu_1) * U * R² / (b² * gamma) )
        """
        u = self.mean_radial_velocity(r)
        mu_diff = max(0.0, self.mu_2 - self.mu_1)
        radicand = 1.0 + (12.0 * mu_diff * u * (r ** 2)) / ((self.b ** 2) * self.gamma)
        return float(np.sqrt(max(1.0, radicand)))

    def most_dangerous_mode(self, r: float) -> int:
        """
        Modo de máximo crecimiento m* = round(m_c / sqrt(3)).
        Determina el número inicial de dedos viscosos principales.
        """
        m_c = self.cutoff_wavenumber(r)
        m_star = m_c / np.sqrt(3.0)
        return max(3, int(np.round(m_star)))

    def critical_tip_splitting_wavelength(self, u_tip: float) -> float:
        """
        Longitud de onda crítica de bifurcación de punta (tip-splitting) lambda_c:
        lambda_c = 2 * pi * b * sqrt( gamma / (12 * mu_2 * U_tip) )
        """
        u_safe = max(1e-4, u_tip)
        return float(2.0 * np.pi * self.b * np.sqrt(self.gamma / (12.0 * self.mu_2 * u_safe)))

    def darcy_pressure_drop(self, r_inner: float, r_outer: float) -> float:
        """
        Caída de presión hidrodinámica radial en el fluido viscoso:
        Delta_p = [ mu_2 * Q / (2 * pi * k * b) ] * ln(r_outer / r_inner)
        """
        r_in = max(1e-4, r_inner)
        r_out = max(r_in + 1e-4, r_outer)
        coeff = (self.mu_2 * self.q_flow) / (2.0 * np.pi * self.darcy_permeability * self.b)
        return float(coeff * np.log(r_out / r_in))

    def generate_dendritic_tree_skeleton(self, t: float) -> Dict[str, Any]:
        """
        Genera la estructura de ramificación fractal de la inestabilidad de Saffman-Taylor
        para el tiempo t in [0, 16] s con 3 generaciones de bifurcación (tip-splitting):
          Gen 0: Tronco inicial (m* = 8 brazos principales)
          Gen 1: Primera bifurcación de puntas (16 brazos)
          Gen 2: Segunda bifurcación fina (32 micro-brazos dendríticos)
        """
        t_norm = np.clip(t / 16.0, 0.0, 1.0)
        # Factor cinemático continuo C1
        growth_extent = float(np.sin(0.5 * np.pi * t_norm) ** 1.35)

        r_base_vis = 25.0                                    # Radio visual central [px]
        r_max_vis = 390.0                                    # Radio visual máximo [px]
        r_current_outer = r_base_vis + (r_max_vis - r_base_vis) * growth_extent

        # Modo dominante inicial
        n_trunks = 8
        branches = []

        base_angles = np.linspace(0.0, 2.0 * np.pi, n_trunks, endpoint=False)
        # Pequeña modulación azimutal orgánica
        angle_offsets = [0.03, -0.04, 0.02, -0.01, 0.04, -0.03, 0.01, -0.02]

        for i, th0 in enumerate(base_angles):
            th_trunk = th0 + angle_offsets[i]
            # Longitud del tronco primario
            l_trunk = min(r_current_outer, r_base_vis + (r_max_vis - r_base_vis) * 0.45 * growth_extent)

            p0 = (0.0, 0.0)
            p1 = (l_trunk * np.cos(th_trunk), l_trunk * np.sin(th_trunk))
            branches.append({
                "gen": 0,
                "p_start": p0,
                "p_end": p1,
                "angle": th_trunk,
                "width_px": 28.0 * (1.0 - 0.3 * (l_trunk / r_max_vis)),
                "active": True
            })

            # Bifurcación Generación 1 (si el crecimiento superó el 40%)
            if growth_extent > 0.35 and l_trunk > r_base_vis + 30.0:
                gen1_growth = np.clip((growth_extent - 0.35) / 0.35, 0.0, 1.0)
                l_gen1 = (r_max_vis - r_base_vis) * 0.32 * gen1_growth
                d_th1 = 0.22  # Ángulo de apertura de tip-splitting

                for sgn in [-1.0, 1.0]:
                    th_child = th_trunk + sgn * d_th1
                    p2 = (
                        p1[0] + l_gen1 * np.cos(th_child),
                        p1[1] + l_gen1 * np.sin(th_child)
                    )
                    branches.append({
                        "gen": 1,
                        "p_start": p1,
                        "p_end": p2,
                        "angle": th_child,
                        "width_px": 16.0 * (1.0 - 0.35 * gen1_growth),
                        "active": gen1_growth > 0.01
                    })

                    # Bifurcación Generación 2 (si el crecimiento superó el 70%)
                    if growth_extent > 0.70 and gen1_growth > 0.85:
                        gen2_growth = np.clip((growth_extent - 0.70) / 0.30, 0.0, 1.0)
                        l_gen2 = (r_max_vis - r_base_vis) * 0.23 * gen2_growth
                        d_th2 = 0.28

                        for sgn2 in [-1.0, 1.0]:
                            th_child2 = th_child + sgn2 * d_th2
                            p3 = (
                                p2[0] + l_gen2 * np.cos(th_child2),
                                p2[1] + l_gen2 * np.sin(th_child2)
                            )
                            branches.append({
                                "gen": 2,
                                "p_start": p2,
                                "p_end": p3,
                                "angle": th_child2,
                                "width_px": 9.0 * (1.0 - 0.4 * gen2_growth),
                                "active": gen2_growth > 0.01
                            })

        return {
            "t": t,
            "growth_extent": growth_extent,
            "r_current_outer_px": r_current_outer,
            "n_trunks": n_trunks,
            "total_branches": len(branches),
            "branches": branches
        }

    def get_summary_metrics(self) -> Dict[str, Any]:
        """
        Retorna las métricas cuantitativas clave del sistema en el instante medio t = 8.0 s.
        """
        t_ref = 8.0
        r_ref = self.mean_interface_radius(t_ref)
        u_ref = self.mean_radial_velocity(r_ref)
        ca_ref = self.capillary_number(r_ref)
        m_c = self.cutoff_wavenumber(r_ref)
        m_star = self.most_dangerous_mode(r_ref)
        lambda_c = self.critical_tip_splitting_wavelength(u_ref)
        delta_p = self.darcy_pressure_drop(self.r_0, self.r_cell)

        return {
            "gap_b_mm": self.p.gap_b_mm,
            "cell_radius_mm": self.p.cell_radius_mm,
            "nozzle_radius_mm": self.p.nozzle_radius_mm,
            "darcy_permeability_k_m2": self.darcy_permeability,
            "mu_1_mPa_s": self.p.mu_1_mPa_s,
            "mu_2_Pa_s": self.p.mu_2_Pa_s,
            "viscosity_contrast_M": self.viscosity_ratio_m,
            "surface_tension_mN_m": self.p.surface_tension_mN_m,
            "flow_rate_mL_s": self.p.flow_rate_mL_s,
            "mean_radius_ref_mm": r_ref * 1e3,
            "radial_velocity_ref_m_s": u_ref,
            "capillary_number_Ca": ca_ref,
            "cutoff_mode_m_c": m_c,
            "dominant_mode_m_star": m_star,
            "critical_wavelength_lambda_c_mm": lambda_c * 1e3,
            "darcy_pressure_drop_kPa": delta_p * 1e-3,
            "fractal_dimension_D_f": self.p.fractal_dimension_d_f
        }
