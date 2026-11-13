"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Taylor-Couette y Vórtices Toroidales
Physical Model & Hydrodynamic Stability Dynamics
File: src/physics/taylor_couette_sim.py

Theoretical foundations:
  - Exact Navier-Stokes in cylindrical coordinates (r, theta, z)
  - Base Circular Couette Flow (CCF): v_theta(r) = A*r + B/r
  - Rayleigh Centrifugal Stability Criterion (1916): d/dr(r*v_theta)^2 < 0 => Instability
  - G.I. Taylor (1923, Phil. Trans. R. Soc. A): Viscous linear stability & Taylor number Ta = Omega_1^2 * R_1 * d^3 / nu^2
  - Supercritical pitchfork/Hopf bifurcation at Ta_c = 1708 (narrow gap limit)
  - Stacked toroidal counter-rotating Taylor vortex pairs (TVF) with lambda_z = 2*d
  - Transition to Wavy Vortex Flow (WVF) with azimuthal wave number m = 4
"""

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple, Any
import numpy as np


@dataclass
class TaylorCouetteParameters:
    # Concentric Cylinder Geometry
    r1: float = 0.0850                  # m (Inner cylinder radius R_1 = 85.0 mm)
    r2: float = 0.1000                  # m (Outer cylinder radius R_2 = 100.0 mm)
    height: float = 0.1800              # m (Axial cylinder height H = 180.0 mm)

    # Fluid Properties (Silicone oil / Glycol-water blend at 20 deg C)
    rho: float = 960.0                  # kg/m^3 (Fluid density)
    nu: float = 1.05e-5                 # m^2/s (Kinematic viscosity, 10.5 cSt)

    # Operational Kinematics
    omega1: float = 38.00               # rad/s (Inner cylinder angular speed ~ 363 RPM)
    omega2: float = 0.00                # rad/s (Outer cylinder stationary)

    # Secondary Wave Characteristics
    wavy_amplitude: float = 0.0028      # m (Azimuthal wavy displacement amplitude A_w)
    azimuthal_mode: int = 4             # m = 4 azimuthal traveling waves
    wave_drift_ratio: float = 0.340     # omega_w / omega1 (Azimuthal phase velocity)


class TaylorCouetteSim:
    """
    Simulates the exact base Circular Couette Flow, the Rayleigh centrifugal instability,
    the supercritical Taylor number bifurcation, and the secondary toroidal Taylor vortex flow (TVF/WVF).
    """

    def __init__(self, params: TaylorCouetteParameters = None):
        self.p = params or TaylorCouetteParameters()
        self.r1 = self.p.r1
        self.r2 = self.p.r2
        self.d = self.r2 - self.r1                     # Gap width d = 15.0 mm
        self.eta = self.r1 / self.r2                   # Radius ratio eta = 0.850
        self.nu = self.p.nu
        self.rho = self.p.rho
        self.omega1 = self.p.omega1
        self.omega2 = self.p.omega2

        # Base Couette flow coefficients: v_theta(r) = A*r + B/r
        # v(r1) = omega1*r1, v(r2) = omega2*r2 = 0
        denom = 1.0 - (self.eta ** 2)
        self.A = - self.omega1 * (self.eta ** 2) / denom
        self.B = self.omega1 * (self.r1 ** 2) / denom

        # Dimensional parameters
        self.lambda_z = 2.0 * self.d                   # Wavelength of a vortex pair = 30.0 mm
        self.kz = math.pi / self.d                     # Axial wavenumber k_z = pi / d
        self.num_pairs = int(round(self.p.height / self.lambda_z))  # 6 vortex pairs = 12 rolls

        # Dimensionless Taylor Number (Taylor 1923 definition)
        # Ta = (Omega_1^2 * R_1 * d^3) / nu^2
        self.ta = (self.omega1 ** 2 * self.r1 * (self.d ** 3)) / (self.nu ** 2)
        self.ta_c = 1708.0                             # Critical Taylor number
        self.ta_ratio = self.ta / self.ta_c            # Supercritical ratio ~ 2.425
        self.epsilon = max(0.0, (self.ta - self.ta_c) / self.ta_c)

        # Perturbation amplitude scale (Landau amplitude equation: A ~ sqrt(epsilon))
        self.psi_0 = 0.0016 * math.sqrt(self.epsilon)   # Streamfunction amplitude m^2/s
        self.v_prime_0 = 0.35 * self.omega1 * self.r1 * math.sqrt(self.epsilon) # Azimuthal swirl

        # Traveling wave frequency for Wavy Vortex Flow
        self.omega_wave = self.p.wave_drift_ratio * self.omega1

    def base_azimuthal_velocity(self, r: float) -> float:
        """Exact Circular Couette Flow velocity profile v_theta0(r) = A*r + B/r."""
        return self.A * r + self.B / r

    def rayleigh_stability_function(self, r: float) -> float:
        """
        Rayleigh centrifugal discriminant:
        Phi(r) = (1/r^3) * d/dr [ (r * v_theta)^2 ] = (4*A / r^2) * (A*r^2 + B)
        Negative everywhere when only inner cylinder rotates => Instability.
        """
        circ = self.A * (r ** 2) + self.B
        return (4.0 * self.A / (r ** 2)) * circ

    def streamfunction(self, r: float, z: float, t: float = 0.0, theta: float = 0.0) -> float:
        """
        Toroidal vortex streamfunction in the meridional plane (r, z):
        psi(r, z) = psi_0 * sin(pi*(r - r1)/d) * cos(kz * z_eff)
        """
        if r < self.r1 or r > self.r2:
            return 0.0
        # Wavy modulation in axial direction
        z_eff = z - self.p.wavy_amplitude * math.cos(self.p.azimuthal_mode * theta - self.omega_wave * t)
        rad_term = math.sin(math.pi * (r - self.r1) / self.d)
        axial_term = math.cos(self.kz * z_eff)
        return self.psi_0 * rad_term * axial_term

    def velocity_components(self, r: float, z: float, t: float = 0.0, theta: float = 0.0) -> Tuple[float, float, float]:
        """
        Returns full 3D velocity vector (u_r, u_theta, u_z) at coordinates (r, theta, z, t).
        Incompressible continuity strictly fulfilled: div(u) = 0.
        """
        if r < self.r1 or r > self.r2:
            return 0.0, 0.0, 0.0

        z_eff = z - self.p.wavy_amplitude * math.cos(self.p.azimuthal_mode * theta - self.omega_wave * t)
        xi = (r - self.r1) / self.d

        # u_r = - (1/r) * d(psi)/dz = (kz / r) * psi_0 * sin(pi*xi) * sin(kz * z_eff)
        u_r = (self.kz / r) * self.psi_0 * math.sin(math.pi * xi) * math.sin(self.kz * z_eff)

        # u_z = (1/r) * d(psi)/dr = (pi / (r * d)) * psi_0 * cos(pi*xi) * cos(kz * z_eff)
        u_z = (math.pi / (r * self.d)) * self.psi_0 * math.cos(math.pi * xi) * math.cos(self.kz * z_eff)

        # Base Couette flow + secondary convective swirl
        v_base = self.base_azimuthal_velocity(r)
        v_swirl = - self.v_prime_0 * math.sin(math.pi * xi) * math.cos(self.kz * z_eff)
        u_theta = v_base + v_swirl

        return u_r, u_theta, u_z

    def meridional_vorticity(self, r: float, z: float, t: float = 0.0, theta: float = 0.0) -> float:
        """
        Azimuthal vorticity omega_theta = du_r/dz - du_z/dr.
        Positive and negative cores define the counter-rotating toroidal cells.
        """
        if r <= self.r1 or r >= self.r2:
            return 0.0

        z_eff = z - self.p.wavy_amplitude * math.cos(self.p.azimuthal_mode * theta - self.omega_wave * t)
        xi = (r - self.r1) / self.d

        # du_r / dz = (kz^2 / r) * psi_0 * sin(pi*xi) * cos(kz * z_eff)
        dur_dz = ((self.kz ** 2) / r) * self.psi_0 * math.sin(math.pi * xi) * math.cos(self.kz * z_eff)

        # d(u_z) / dr = d/dr [ (pi/(r*d)) * psi_0 * cos(pi*xi) * cos(kz*z_eff) ]
        # = cos(kz*z_eff) * (psi_0 * pi / d) * [ - (pi/d)*sin(pi*xi)/r - cos(pi*xi)/(r^2) ]
        term1 = - (math.pi / self.d) * math.sin(math.pi * xi) / r
        term2 = - math.cos(math.pi * xi) / (r ** 2)
        duz_dr = math.cos(self.kz * z_eff) * (self.psi_0 * math.pi / self.d) * (term1 + term2)

        return dur_dz - duz_dr

    def get_summary_metrics(self) -> Dict[str, Any]:
        """Summary of governing numbers and physical metrics for HUD and Excel benchmarks."""
        u_inner = self.omega1 * self.r1
        re_inner = (self.omega1 * self.r1 * self.d) / self.nu
        v_outflow_max = (self.kz / ((self.r1 + self.r2) * 0.5)) * self.psi_0
        torque_viscous = 4.0 * math.pi * self.rho * self.nu * (self.r1 ** 2) * (self.r2 ** 2) * self.omega1 * self.p.height / (self.r2 ** 2 - self.r1 ** 2)

        return {
            "r1_mm": self.r1 * 1000.0,
            "r2_mm": self.r2 * 1000.0,
            "gap_d_mm": self.d * 1000.0,
            "eta": self.eta,
            "omega1_rad_s": self.omega1,
            "rpm_inner": self.omega1 * 60.0 / (2.0 * math.pi),
            "u_inner_m_s": u_inner,
            "nu_cst": self.nu * 1e6,
            "re_gap": re_inner,
            "ta": self.ta,
            "ta_c": self.ta_c,
            "ta_ratio": self.ta_ratio,
            "epsilon": self.epsilon,
            "lambda_z_mm": self.lambda_z * 1000.0,
            "kz_rad_m": self.kz,
            "v_outflow_max_cm_s": v_outflow_max * 100.0,
            "torque_n_m": torque_viscous,
            "azimuthal_waves": self.p.azimuthal_mode
        }
