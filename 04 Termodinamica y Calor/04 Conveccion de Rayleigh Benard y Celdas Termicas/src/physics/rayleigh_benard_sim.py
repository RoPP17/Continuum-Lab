"""
Continuum Lab - 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
Physical Simulation Module: Rayleigh-Benard Convection, Boussinesq Navier-Stokes,
Thermal Boundary Layer Dynamics & Nusselt Number Scaling.
"""

import math
from dataclasses import dataclass
from typing import Dict, Any, Tuple, List
import numpy as np


@dataclass
class RayleighBenardParameters:
    # Geometry
    cell_height_d_mm: float = 12.0          # Fluid layer depth d = 12.0 mm
    aspect_ratio_gamma: float = 2.016       # W/d = 2.016 (two critical convection rolls)
    cell_width_w_mm: float = 24.192         # Width W = gamma * d

    # Temperatures & Fluid Properties (Silicone Oil / Glycerol-Water)
    t_cold_c: float = 20.0                  # Top chilled plate temperature
    t_hot_c: float = 45.0                   # Bottom heated plate temperature
    delta_t_k: float = 25.0                 # Delta T = T_hot - T_cold
    t_mean_c: float = 32.5                  # Mean reference temperature

    rho_0_kg_m3: float = 995.0              # Reference fluid density (kg/m^3)
    kinematic_visc_nu_m2_s: float = 1.20e-6 # Kinematic viscosity nu (m^2/s)
    thermal_diff_alpha_m2_s: float = 1.45e-7# Thermal diffusivity alpha (m^2/s)
    thermal_exp_beta_1_k: float = 3.20e-4   # Volumetric thermal expansion beta (1/K)
    thermal_cond_k_w_m_k: float = 0.615     # Thermal conductivity k (W/(m*K))
    gravity_g_m_s2: float = 9.80665         # Gravitational acceleration g (m/s^2)

    # Critical thresholds (Rigid-Rigid boundaries - Rayleigh 1916 / Chandrasekhar 1961)
    ra_critical: float = 1707.76            # Ra_c for no-slip rigid plates
    k_critical: float = 3.117               # Dimensionless critical wavenumber k_c
    target_rayleigh: float = 35000.0        # Operating convective Rayleigh number

    # Particle tracer swarm
    num_particles: int = 340


class RayleighBenardSim:
    """
    Solves 2D Rayleigh-Benard convective roll dynamics in the Boussinesq approximation.
    Produces divergence-free velocity fields, temperature distribution, convective heat flux,
    and advects Lagrangian tracer particles.
    """

    def __init__(self, params: RayleighBenardParameters = None):
        self.params = params or RayleighBenardParameters()
        self.p = self.params

        # Physical scales
        d_m = self.p.cell_height_d_mm * 1e-3
        self.d_m = d_m
        self.w_m = self.p.cell_width_w_mm * 1e-3

        # Dimensionless numbers
        self.prandtl = self.p.kinematic_visc_nu_m2_s / self.p.thermal_diff_alpha_m2_s
        self.ra_max = self.p.target_rayleigh

        # Critical wavelength: lambda_c = 2*pi*d / k_c ~= 2.016 * d
        self.lambda_crit_m = (2.0 * math.pi * d_m) / self.p.k_critical

        # Convective velocity scale U_c = sqrt(g * beta * delta_T * d / (Pr + 1))
        self.u_scale_m_s = math.sqrt(
            (self.p.gravity_g_m_s2 * self.p.thermal_exp_beta_1_k * self.p.delta_t_k * d_m)
            / (self.prandtl + 1.0)
        )
        self.u_max_mm_s = self.u_scale_m_s * 1e3

        # Initialize particles
        self.rng = np.random.RandomState(42)
        self.particles_x = self.rng.uniform(0.02 * self.w_m, 0.98 * self.w_m, self.p.num_particles)
        self.particles_z = self.rng.uniform(0.05 * d_m, 0.95 * d_m, self.p.num_particles)
        self.particles_age = self.rng.uniform(0.0, 5.0, self.p.num_particles)
        self.particles_trails: List[List[Tuple[float, float]]] = [[] for _ in range(self.p.num_particles)]

    def get_rayleigh_at_time(self, t: float, duration: float = 16.0) -> float:
        """
        Calculates time-dependent Rayleigh number demonstrating transition from conduction to convection.
        t in [0, 3.0]s: Subcritical conduction (Ra ramps 800 -> 1708)
        t in [3.0, 7.0]s: Supercritical bifurcation & plume emergence (Ra ramps 1708 -> 35000)
        t > 7.0s: Fully developed steady convective rolls (Ra = 35000)
        """
        if t < 3.0:
            # Subcritical conduction regime
            frac = t / 3.0
            return 800.0 + (self.p.ra_critical - 800.0) * (frac ** 1.5)
        elif t < 7.0:
            # Onset of instability and rapid convective roll spinup
            frac = (t - 3.0) / 4.0
            s_curve = 0.5 * (1.0 - math.cos(math.pi * frac))
            return self.p.ra_critical + (self.ra_max - self.p.ra_critical) * s_curve
        else:
            # Fully established convection
            osc = 400.0 * math.sin(1.8 * (t - 7.0))
            return self.ra_max + osc

    def get_convective_amplitude(self, ra: float) -> float:
        """
        Calculates dimensionless convective roll velocity amplitude via weakly nonlinear bifurcation:
        A ~ sqrt((Ra - Ra_c) / Ra_c) for Ra > Ra_c.
        """
        if ra <= self.p.ra_critical:
            return 0.0
        reduced_ra = (ra - self.p.ra_critical) / self.p.ra_critical
        # Saturation curve for finite Ra
        amp = math.sqrt(reduced_ra) / math.sqrt(1.0 + 0.12 * reduced_ra)
        return min(1.0, amp)

    def get_nusselt_number(self, ra: float) -> float:
        """
        Nusselt number Nu = q_conv / q_cond.
        For Ra <= Ra_c: Nu = 1.0 (pure conduction)
        For Ra > Ra_c: Malkus / Howard power law scaling Nu = 1 + 1.44*(1 - Ra_c/Ra) + 0.15*(Ra/Ra_c)^0.28
        """
        if ra <= self.p.ra_critical:
            return 1.0
        ratio = ra / self.p.ra_critical
        nu = 1.0 + 1.44 * (1.0 - 1.0 / ratio) + 0.38 * ((ratio - 1.0) ** 0.45)
        return nu

    def get_thermal_boundary_layer_thickness_mm(self, nu: float) -> float:
        """
        Thermal boundary layer thickness delta_T = d / (2 * Nu).
        """
        return self.p.cell_height_d_mm / (2.0 * max(1.0, nu))

    def get_heat_fluxes(self, nu: float) -> Tuple[float, float]:
        """
        Returns conduction heat flux q_cond (W/m^2) and total convective heat flux q_conv (W/m^2).
        q_cond = k * Delta_T / d
        q_conv = Nu * q_cond
        """
        d_m = self.d_m
        q_cond = self.p.thermal_cond_k_w_m_k * self.p.delta_t_k / d_m
        q_conv = nu * q_cond
        return q_cond, q_conv

    def get_velocity_field(
        self,
        x_mesh_m: np.ndarray,
        z_mesh_m: np.ndarray,
        t: float,
        duration: float = 16.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Computes 2D velocity components u(x,z) and w(x,z) in m/s across the cell domain.
        Strictly satisfies no-penetration at plates: w(x, 0) = w(x, d) = 0.
        Divergence-free via streamfunction psi(x,z) = Psi_0 * sin(2*pi*x / lambda_c) * sin(pi*z / d).
        """
        ra = self.get_rayleigh_at_time(t, duration)
        amp = self.get_convective_amplitude(ra)

        if amp < 1e-4:
            return np.zeros_like(x_mesh_m), np.zeros_like(x_mesh_m)

        # Wavenumber k_x = 2*pi / lambda_c (produces 2 counter-rotating rolls across width W)
        k_x = 2.0 * math.pi / self.lambda_crit_m
        k_z = math.pi / self.d_m

        # Peak streamfunction amplitude (m^2/s)
        psi_0 = (self.u_scale_m_s / k_z) * amp

        # Streamfunction derivatives:
        # u = d(psi)/dz = psi_0 * k_z * sin(k_x * x) * cos(k_z * z)
        # w = -d(psi)/dx = -psi_0 * k_x * cos(k_x * x) * sin(k_z * z)
        u = psi_0 * k_z * np.sin(k_x * x_mesh_m) * np.cos(k_z * z_mesh_m)
        w = -psi_0 * k_x * np.cos(k_x * x_mesh_m) * np.sin(k_z * z_mesh_m)

        # Second harmonic plume sharpening (mushrooms & narrowing plumes)
        if amp > 0.3:
            h2 = 0.22 * amp
            u += psi_0 * k_z * h2 * np.sin(2.0 * k_x * x_mesh_m) * np.cos(2.0 * k_z * z_mesh_m)
            w += -psi_0 * k_x * h2 * np.cos(2.0 * k_x * x_mesh_m) * np.sin(2.0 * k_z * z_mesh_m)

        return u, w

    def get_temperature_field(
        self,
        x_mesh_m: np.ndarray,
        z_mesh_m: np.ndarray,
        t: float,
        duration: float = 16.0
    ) -> np.ndarray:
        """
        Computes 2D temperature field T(x, z) in Celsius across the domain.
        Combines linear conduction profile + convective thermal distortion + boundary layer steepening.
        """
        ra = self.get_rayleigh_at_time(t, duration)
        amp = self.get_convective_amplitude(ra)
        nu = self.get_nusselt_number(ra)

        # Normalized vertical height eta in [0, 1] (0 at bottom hot plate, 1 at top cold plate)
        eta = np.clip(z_mesh_m / self.d_m, 0.0, 1.0)

        # 1. Base conductive profile: T_hot at z=0, T_cold at z=d
        t_base = self.p.t_hot_c - self.p.delta_t_k * eta

        if amp < 1e-4:
            return t_base

        # 2. Convective thermal distortion (hot rising plumes where w > 0, cold sinking where w < 0)
        k_x = 2.0 * math.pi / self.lambda_crit_m
        k_z = math.pi / self.d_m

        # Thermal plume amplitude
        theta_1 = 0.52 * self.p.delta_t_k * amp
        plume_distortion = -theta_1 * np.cos(k_x * x_mesh_m) * np.sin(k_z * z_mesh_m)

        # 3. Nonlinear mean temperature modification (boundary layer steepening)
        # As Nu increases, core fluid is well-mixed to mean temperature, gradients sharpen at walls
        theta_2 = 0.28 * self.p.delta_t_k * amp * (1.0 - 1.0 / nu)
        boundary_steepening = -theta_2 * np.sin(2.0 * math.pi * eta)

        t_total = t_base + plume_distortion + boundary_steepening
        return np.clip(t_total, self.p.t_cold_c, self.p.t_hot_c)

    def step_particles(self, dt: float, t: float, duration: float = 16.0):
        """
        Advects tracer particles along the instantaneous velocity field with 2nd order Runge-Kutta.
        Keeps trail buffer for smooth visual streamlines.
        """
        ra = self.get_rayleigh_at_time(t, duration)
        amp = self.get_convective_amplitude(ra)

        if amp < 1e-4:
            # Brownian jitter during pure conduction
            self.particles_x += self.rng.normal(0, 0.02 * self.d_m * dt, len(self.particles_x))
            self.particles_z += self.rng.normal(0, 0.02 * self.d_m * dt, len(self.particles_z))
        else:
            # RK2 Velocity integration
            u1, w1 = self.get_velocity_field(self.particles_x, self.particles_z, t, duration)
            x_mid = self.particles_x + 0.5 * dt * u1
            z_mid = self.particles_z + 0.5 * dt * w1

            x_mid = np.mod(x_mid, self.w_m)
            z_mid = np.clip(z_mid, 0.02 * self.d_m, 0.98 * self.d_m)

            u2, w2 = self.get_velocity_field(x_mid, z_mid, t + 0.5 * dt, duration)
            self.particles_x += dt * u2
            self.particles_z += dt * w2

        # Boundary enforcement
        self.particles_x = np.mod(self.particles_x, self.w_m)
        self.particles_z = np.clip(self.particles_z, 0.02 * self.d_m, 0.98 * self.d_m)

        # Update trails (keep last 8 points)
        for i in range(len(self.particles_x)):
            px = float(self.particles_x[i])
            pz = float(self.particles_z[i])
            trail = self.particles_trails[i]
            trail.append((px, pz))
            if len(trail) > 8:
                trail.pop(0)

    def get_summary_metrics(self) -> Dict[str, Any]:
        """
        Returns full physics parameter dictionary for console summaries,
        Excel benchmarks, and HUD telemetry.
        """
        d_m = self.d_m
        q_cond, q_conv = self.get_heat_fluxes(self.get_nusselt_number(self.ra_max))
        nu_max = self.get_nusselt_number(self.ra_max)
        delta_t_bl = self.get_thermal_boundary_layer_thickness_mm(nu_max)

        return {
            "cell_depth_d_mm": self.p.cell_height_d_mm,
            "cell_width_w_mm": self.p.cell_width_w_mm,
            "aspect_ratio_gamma": self.p.aspect_ratio_gamma,
            "t_cold_c": self.p.t_cold_c,
            "t_hot_c": self.p.t_hot_c,
            "delta_t_k": self.p.delta_t_k,
            "prandtl_number": self.prandtl,
            "rayleigh_critical": self.p.ra_critical,
            "rayleigh_max": self.ra_max,
            "nusselt_number_max": nu_max,
            "boundary_layer_thickness_mm": delta_t_bl,
            "u_max_mm_s": self.u_max_mm_s,
            "q_conduction_w_m2": q_cond,
            "q_convection_w_m2": q_conv,
            "critical_wavelength_mm": self.lambda_crit_m * 1e3,
            "k_critical": self.p.k_critical,
        }
