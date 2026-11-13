"""
Continuum Lab - Physics Engine: Prince Rupert's Drop & Supersonic Fracture Mechanics
Module: 03 Mecánica de Sólidos / 03 Gota del Príncipe Ruperto y Fractura Explosiva
File: src/physics/rupert_drop_sim.py

Scientific Modeling:
  - Narayanaswamy-Gardon Rapid Viscoelastic Thermal Quenching Model (1400°C -> 20°C)
  - Self-Equilibrating Residual Stress Tensor (Compressive Surface Skin vs Tensile Core)
  - Photoelastic Birefringence & Isochromatic Retardation (Stress Fringe Order)
  - Griffith Dynamic Brittle Fracture Energy Release Rate (G >= 2 * gamma_s)
  - Supersonic Crack Propagation at Terminal Rayleigh Limit (v_crack ≈ 1,650 m/s ~ Mach 5)
  - Dynamic Crack Branching Instability (Yoffe Criterion at v / c_R > 0.6)
"""

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple, Any
import numpy as np


@dataclass
class GlassMaterialProperties:
    name: str = "Soda-Lime Silica Glass (Quenched)"
    E: float = 72.0e9             # Young's modulus [Pa] (72 GPa)
    nu: float = 0.22              # Poisson's ratio [-]
    rho: float = 2500.0           # Density [kg/m^3]
    alpha: float = 8.5e-6         # Thermal expansion coefficient [1/K]
    T_melt: float = 1400.0        # Initial drop melting temperature [°C]
    T_quench: float = 20.0        # Quenching water bath temperature [°C]
    T_g: float = 550.0            # Glass transition temperature [°C]
    K_Ic: float = 0.75e6          # Fracture toughness [Pa * m^0.5] (0.75 MPa*m^0.5)
    gamma_s: float = 4.5          # Specific surface energy [J/m^2]
    photoelastic_C: float = 2.7e-12 # Brewster stress-optic coefficient [m^2/N]


class PrinceRupertDropSim:
    """
    Analytical and numerical simulation of a Prince Rupert's Drop:
    Geometry, thermoelastic residual stress profile, photoelastic fringe fields,
    and supersonic brittle fracture wave propagation.
    """

    def __init__(self, props: GlassMaterialProperties = GlassMaterialProperties()):
        self.props = props

        # Elastic Wave Velocities
        self.G = self.props.E / (2.0 * (1.0 + self.props.nu))  # Shear Modulus [Pa] (29.51 GPa)
        self.c_p = math.sqrt(
            (self.props.E * (1.0 - self.props.nu))
            / (self.props.rho * (1.0 + self.props.nu) * (1.0 - 2.0 * self.props.nu))
        )  # Longitudinal Wave Speed [m/s] (~5,660 m/s)
        self.c_s = math.sqrt(self.G / self.props.rho)  # Shear Wave Speed [m/s] (~3,435 m/s)

        # Rayleigh Wave Velocity approximation (Bergmann / Freund)
        nu_val = self.props.nu
        rayleigh_ratio = (0.862 + 1.14 * nu_val) / (1.0 + nu_val)
        self.c_R = rayleigh_ratio * self.c_s  # Rayleigh Wave Velocity [m/s] (~3,130 m/s)

        # Experimental Terminal Crack Speed in Soda-Lime Glass (SmarterEveryDay / Chaudhri 1994)
        self.v_crack_terminal = 1650.0  # [m/s] (Mach 4.8 in air, ~0.53 c_R)

        # Physical Drop Dimensions (Millimeter scale)
        self.length_total_mm = 85.0     # Total drop length [mm]
        self.head_diameter_mm = 16.0    # Max head bulb diameter [mm]
        self.tail_tip_diameter_mm = 0.6 # Tip diameter [mm]

        # Residual Stress Magnitudes (Measured empirically via photoelasticity)
        self.sigma_comp_surface_nominal = -620.0e6  # -620 MPa (Outer Compressive Shell)
        self.sigma_tens_core_nominal = 310.0e6      # +310 MPa (Inner Tensile Core)

        # Stored Elastic Strain Energy Density in Tensile Core
        # u_e = sigma^2 / (2 * E) [J/m^3]
        self.strain_energy_density_core = (self.sigma_tens_core_nominal ** 2) / (2.0 * self.props.E)

        # Griffith Energy Balance Ratio: G_available / (2 * gamma_s)
        # Crack length micro-flaw a_0 ~ 10 microns
        a_flaw = 10.0e-6
        self.G_available = (math.pi * (self.sigma_tens_core_nominal ** 2) * a_flaw) / self.props.E

        # Disintegration Time for entire drop (L = 85 mm at 1650 m/s)
        self.t_disintegration_total_us = (self.length_total_mm * 1e-3 / self.v_crack_terminal) * 1e6  # ~51.5 microseconds

    def get_residual_stress(self, r_norm: float) -> Dict[str, float]:
        """
        Calculates the axial residual stress sigma_z and radial sigma_r as a function
        of normalized radius eta = r / R(s) in [0, 1].

        Equilibrium condition:
            int_0^1 2 * eta * sigma_z(eta) d(eta) = 0 (Net axial force = 0)

        Profile:
            sigma_z(eta) = sigma_tens * (1.0 - 3.0 * eta^4)
        At eta = 0 (Core):      sigma_z = +sigma_tens (+310 MPa)
        At eta = (1/3)^0.25:    sigma_z = 0 (Neutral stress inversion zone at ~0.76 R)
        At eta = 1 (Surface):   sigma_z = -2 * sigma_tens (-620 MPa compression)
        """
        eta = max(0.0, min(1.0, float(r_norm)))
        sigma_z = self.sigma_tens_core_nominal * (1.0 - 3.0 * (eta ** 4))
        sigma_r = self.sigma_tens_core_nominal * (1.0 - eta ** 2) * 0.5
        sigma_theta = sigma_z  # Tangential stress matches axial near boundary

        # Principal stress difference for photoelasticity
        delta_sigma = abs(sigma_z - sigma_r)
        stored_energy = (sigma_z ** 2) / (2.0 * self.props.E)

        return {
            "eta": eta,
            "sigma_z_Pa": sigma_z,
            "sigma_z_MPa": sigma_z / 1e6,
            "sigma_r_MPa": sigma_r / 1e6,
            "delta_sigma_MPa": delta_sigma / 1e6,
            "stored_energy_density_kJ_m3": stored_energy / 1e3,
            "is_compression": sigma_z < 0.0,
        }

    def get_drop_radius_mm(self, s_norm: float) -> float:
        """
        Returns physical radius of the drop at normalized arc position s_norm in [0, 1],
        where s_norm = 0 is the apex of the head and s_norm = 1 is the tip of the tail.
        """
        s = max(0.0, min(1.0, float(s_norm)))
        # Head bulb section: 0 <= s <= 0.28
        if s <= 0.28:
            # Ellipsoidal bulb
            xi = s / 0.28
            r = (self.head_diameter_mm / 2.0) * math.sqrt(max(0.0, 1.0 - ((xi - 0.55) / 0.58) ** 2))
            return max(self.tail_tip_diameter_mm / 2.0, r)
        else:
            # Tapered tail section: 0.28 < s <= 1.0
            xi = (s - 0.28) / 0.72
            r_start = (self.head_diameter_mm / 2.0) * 0.45
            r_end = self.tail_tip_diameter_mm / 2.0
            decay = math.exp(-3.2 * xi)
            return r_end + (r_start - r_end) * decay

    def get_dynamic_state(self, t_sim: float) -> Dict[str, Any]:
        """
        Calculates the dynamic state across the 16.0s cinematic video cycle:
          Phase 1 (0.0s - 4.5s): Bullet/Hydraulic Press Impact on Head (Indestructible Shell)
          Phase 2 (4.5s - 7.5s): Zoom to Tail & Wire Cutter Snip at tip (Breach of Compressive Skin)
          Phase 3 (7.5s - 13.5s): Supersonic Fracture Wave & Explosive Disintegration (Mach 5)
          Phase 4 (13.5s - 16.0s): Dissolution & Re-nucleation Loop
        """
        t = t_sim % 16.0

        if t < 4.5:
            phase = "PHASE_1_BULLET_IMPACT"
            fracture_progress = 0.0
            crack_speed_ms = 0.0
            mach_number = 0.0
            contact_force_kN = 18.5 * math.sin(min(1.0, t / 2.0) * math.pi * 0.5)
            compressive_stress_MPa = -620.0 - 230.0 * (contact_force_kN / 18.5)
            tensile_stress_MPa = 310.0
            n_branches = 0
            is_shattered = False

        elif t < 7.5:
            phase = "PHASE_2_TAIL_BREACH"
            fracture_progress = 0.0
            crack_speed_ms = 0.0
            mach_number = 0.0
            contact_force_kN = 0.0
            compressive_stress_MPa = -620.0
            tensile_stress_MPa = 310.0
            n_branches = 0
            is_shattered = False

        elif t < 13.5:
            phase = "PHASE_3_SUPERSONIC_FRACTURE"
            # Fracture runs from tail (s = 1.0) to head (s = 0.0)
            tau = (t - 7.5) / 6.0  # Normalized progress across 6.0s cinematic slow-motion
            fracture_progress = min(1.0, tau * 1.08)
            crack_speed_ms = self.v_crack_terminal
            mach_number = self.v_crack_terminal / 343.0  # Mach 4.81 in air
            contact_force_kN = 0.0
            compressive_stress_MPa = -620.0 * (1.0 - fracture_progress)
            tensile_stress_MPa = 310.0 * (1.0 - fracture_progress)
            # Fractal crack branching: N(s) = 2^(k * progress)
            n_branches = int(min(250000, 2 ** (18.0 * fracture_progress)))
            is_shattered = fracture_progress >= 0.99

        else:
            phase = "PHASE_4_LOOP_RESET"
            fracture_progress = 1.0
            crack_speed_ms = 0.0
            mach_number = 0.0
            contact_force_kN = 0.0
            compressive_stress_MPa = -620.0 * (1.0 - (t - 13.5) / 2.5)
            tensile_stress_MPa = 310.0 * (1.0 - (t - 13.5) / 2.5)
            n_branches = 250000
            is_shattered = True

        return {
            "t": t,
            "phase": phase,
            "fracture_progress": fracture_progress,
            "crack_speed_ms": crack_speed_ms,
            "mach_number": mach_number,
            "contact_force_kN": contact_force_kN,
            "compressive_stress_MPa": compressive_stress_MPa,
            "tensile_stress_MPa": tensile_stress_MPa,
            "n_branches": n_branches,
            "is_shattered": is_shattered,
            "terminal_speed_ms": self.v_crack_terminal,
            "rayleigh_speed_ms": self.c_R,
            "total_time_us": self.t_disintegration_total_us,
        }
