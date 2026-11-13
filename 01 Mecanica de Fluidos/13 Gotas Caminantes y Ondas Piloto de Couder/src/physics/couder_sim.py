"""
Continuum Lab // 01 Mecánica de Fluidos
13 Gotas Caminantes y Ondas Piloto de Couder (Couder Walking Droplets & Hydrodynamic Quantum Analogs)
Physical Simulation & Analytical Hydrodynamics Engine

References:
  - Couder, Y., Protière, S., Fort, E., & Boudaoud, A. (2005). Dynamical phenomena: Walking and orbiting droplets. Nature, 437(7056), 208-208.
  - Couder, Y., & Fort, E. (2006). Single-particle diffraction and interference at a macroscopic scale. Physical Review Letters, 97(15), 154101.
  - Fort, E., Eddi, A., Boudaoud, A., Moukhtar, J., & Couder, Y. (2010). Path-memory induced quantization of classical orbits. PNAS, 107(41), 17515-17520.
  - Bush, J. W. (2015). Pilot-wave hydrodynamics. Annual Review of Fluid Mechanics, 47, 269-292.
  - Moláček, J., & Bush, J. W. (2013). Droplets walking on a vibrating bath: towards a hydrodynamic pilot-wave theory. Journal of Fluid Mechanics, 727, 582-611.
"""

import math
from typing import Dict, List, Tuple, Any
import numpy as np
from scipy.special import j0, j1
from scipy.optimize import brentq


class CouderWalkerSim:
    """
    Analytical and numerical solver for hydrodynamic quantum analogs:
    A millimetric silicon oil droplet bouncing and walking on a vertically vibrating bath,
    guided by its self-generated Faraday pilot wave field.
    """

    def __init__(
        self,
        rho: float = 950.0,           # Fluid density (silicon oil 20 cSt) [kg/m^3]
        gamma_surf: float = 0.0209,   # Surface tension sigma [N/m]
        nu_visc: float = 2.0e-5,      # Kinematic viscosity [m^2/s] (20 cSt)
        h_depth: float = 0.006,       # Fluid layer depth [m] (6 mm)
        f_0: float = 80.0,            # Bath driving frequency [Hz]
        gamma_f_thresh: float = 4.2 * 9.81,  # Faraday instability threshold acceleration [m/s^2]
        r_droplet: float = 0.38e-3,   # Droplet radius [m] (0.38 mm)
        g_acc: float = 9.81           # Gravitational acceleration [m/s^2]
    ):
        self.rho = rho
        self.sigma = gamma_surf
        self.nu = nu_visc
        self.mu = self.rho * self.nu
        self.h_depth = h_depth
        self.f_0 = f_0
        self.omega_0 = 2.0 * math.pi * self.f_0
        self.gamma_f = gamma_f_thresh
        self.r_d = r_droplet
        self.g = g_acc

        # Subharmonic Faraday resonance: omega_F = omega_0 / 2
        self.f_F = self.f_0 / 2.0
        self.omega_F = 2.0 * math.pi * self.f_F
        self.T_F = 1.0 / self.f_F

        # Droplet properties
        self.m_d = (4.0 / 3.0) * math.pi * (self.r_d ** 3) * self.rho

        # Capillary length: l_cap = sqrt(sigma / (rho * g))
        self.l_cap = math.sqrt(self.sigma / (self.rho * self.g))

        # Solve Faraday wavenumber from dispersion relation:
        # omega_F^2 = (g*k + (sigma/rho)*k^3) * tanh(k * h_depth)
        self.k_F = self._solve_faraday_wavenumber()
        self.lambda_F = 2.0 * math.pi / self.k_F

        # Phase and group velocity at Faraday resonance
        self.c_phase = self.omega_F / self.k_F
        tanh_kh = math.tanh(self.k_F * self.h_depth)
        d_omega_sq_dk = (
            (self.g + 3.0 * (self.sigma / self.rho) * (self.k_F ** 2)) * tanh_kh
            + (self.g * self.k_F + (self.sigma / self.rho) * (self.k_F ** 3)) * self.h_depth * (1.0 - tanh_kh ** 2)
        )
        self.c_group = d_omega_sq_dk / (2.0 * self.omega_F)

        # Baseline free walking speed of droplet: v_0 ~ 11.5 mm/s
        self.v_0 = 0.0115  # m/s

        # First three positive zeros of J_1(z) corresponding to quantized orbital radii
        # J_1(j_1,n) = 0
        self.bessel_j1_zeros = np.array([3.83170597, 7.01558667, 10.17346814])
        self.quantized_radii = self.bessel_j1_zeros / self.k_F

        # Bath physical radius in simulation: 42 mm
        self.r_bath = 0.042

    def _solve_faraday_wavenumber(self) -> float:
        """Solves the gravity-capillary dispersion relation for k_F at omega_F."""
        def dispersion_residual(k: float) -> float:
            omega_sq = (self.g * k + (self.sigma / self.rho) * (k ** 3)) * math.tanh(k * self.h_depth)
            return omega_sq - (self.omega_F ** 2)

        k_sol = brentq(dispersion_residual, 10.0, 5000.0)
        return float(k_sol)

    def compute_dispersion(self, k_array: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Computes the dispersion curve omega(k), phase velocity c_p(k), and group velocity c_g(k).
        """
        tanh_kh = np.tanh(k_array * self.h_depth)
        omega_sq = (self.g * k_array + (self.sigma / self.rho) * (k_array ** 3)) * tanh_kh
        omega = np.sqrt(np.maximum(omega_sq, 0.0))
        c_phase = omega / np.maximum(k_array, 1e-6)

        d_omega_sq_dk = (
            (self.g + 3.0 * (self.sigma / self.rho) * (k_array ** 2)) * tanh_kh
            + (self.g * k_array + (self.sigma / self.rho) * (k_array ** 3)) * self.h_depth * (1.0 - tanh_kh ** 2)
        )
        c_group = d_omega_sq_dk / (2.0 * np.maximum(omega, 1e-6))
        return omega, c_phase, c_group

    def get_acceleration_ratio(self, t: float, period: float = 16.0) -> float:
        """
        Dynamic acceleration ratio Gamma(t) = gamma(t) / gamma_F in [0.70, 0.985].
        Modulates periodically over the 16.0s video loop:
          - Starts at subcritical bouncing (Gamma ~ 0.75, M ~ 4)
          - Rises smoothly across walking threshold Gamma_W ~ 0.80 to high-memory pilot-wave regime (Gamma = 0.985, M ~ 66.7)
          - Returns continuously for a seamless C^1 loop.
        """
        tau = 2.0 * math.pi * t / period
        # Smooth harmonic cycle with peak near center (t ~ 8s)
        norm_cycle = 0.5 * (1.0 - math.cos(tau))
        gamma_ratio = 0.75 + (0.985 - 0.75) * (norm_cycle ** 1.2)
        return float(gamma_ratio)

    def compute_memory_parameter(self, gamma_ratio: float) -> float:
        """
        Calculates the dimensionless memory parameter M = 1 / (1 - gamma/gamma_F).
        """
        clamped_ratio = min(max(gamma_ratio, 0.0), 0.992)
        return float(1.0 / (1.0 - clamped_ratio))

    def compute_memory_time(self, gamma_ratio: float) -> float:
        """
        Calculates the characteristic pilot-wave memory decay time tau_M [s].
        tau_M = T_F / (pi * (1 - gamma/gamma_F))
        """
        m_param = self.compute_memory_parameter(gamma_ratio)
        return float(self.T_F * m_param / math.pi)

    def get_droplet_trajectory(self, t: float, period: float = 16.0) -> Dict[str, Any]:
        """
        Calculates the droplet's 2D position (x, y), velocity, speed, vertical bouncing phase,
        and current orbital quantization state.
        Seamless C^1 periodic orbit:
          - Transitions smoothly between quantized radii R_1 (3.8 mm) and R_2 (6.4 mm)
          - Demonstrates Bohr-Sommerfeld quantization & pilot-wave orbital trapping.
        """
        tau = 2.0 * math.pi * t / period
        gamma_ratio = self.get_acceleration_ratio(t, period)
        m_param = self.compute_memory_parameter(gamma_ratio)

        # Quantized orbital radius smoothly modulated:
        # Lower memory -> tight ground state R_1; higher memory -> excited state R_2
        r_1 = self.quantized_radii[0]
        r_2 = self.quantized_radii[1]
        weight_r2 = 0.5 * (1.0 - math.cos(tau)) ** 2.0
        orbit_r = r_1 + (r_2 - r_1) * weight_r2

        # Angular orbital progression (counter-clockwise)
        # Total revolutions over 16s = 4 complete orbits for seamless loop
        omega_orbit = 4.0 * (2.0 * math.pi) / period
        # Add slight speed modulation for organic hydrodynamic realism
        theta = omega_orbit * t + 0.12 * math.sin(tau)

        x_p = orbit_r * math.cos(theta)
        y_p = orbit_r * math.sin(theta)

        # Velocities
        dr_dt = (r_2 - r_1) * 2.0 * 0.5 * (1.0 - math.cos(tau)) * (math.sin(tau) * (2.0 * math.pi / period))
        dtheta_dt = omega_orbit + 0.12 * (2.0 * math.pi / period) * math.cos(tau)

        vx = dr_dt * math.cos(theta) - orbit_r * math.sin(theta) * dtheta_dt
        vy = dr_dt * math.sin(theta) + orbit_r * math.cos(theta) * dtheta_dt
        speed = math.hypot(vx, vy)

        # Vertical bouncing displacement (subharmonic at f_F = 40 Hz)
        z_bounce = 0.45e-3 * abs(math.sin(2.0 * math.pi * self.f_F * t))

        # Effective hydrodynamic Planck constant and quantum action:
        # h_eff = m * v_0 * lambda_F / 2
        h_eff = self.m_d * self.v_0 * (self.lambda_F / 2.0)
        action_integral = self.m_d * speed * (2.0 * math.pi * orbit_r)
        quantum_n = action_integral / max(h_eff, 1e-12)

        return {
            "x": x_p,
            "y": y_p,
            "vx": vx,
            "vy": vy,
            "speed": speed,
            "orbit_r": orbit_r,
            "theta": theta,
            "z_bounce": z_bounce,
            "gamma_ratio": gamma_ratio,
            "memory": m_param,
            "quantum_n": quantum_n,
            "quantized_r1": r_1,
            "quantized_r2": r_2
        }

    def compute_wavefield_grid(
        self,
        grid_x: np.ndarray,
        grid_y: np.ndarray,
        t: float,
        num_past_bounces: int = 40,
        period: float = 16.0
    ) -> np.ndarray:
        """
        Fast vectorised calculation of the pilot-wave elevation field h(x, y, t) on a 2D mesh.
        Superposition of Bessel J_0 waves emitted at past impacts with memory decay envelope:
          h(x, y, t) = A_0 * sum_{k=1}^N J_0(k_F * d_k) * exp(-(t - t_k) / tau_M) * cos(omega_F * (t - t_k))
        """
        gamma_ratio = self.get_acceleration_ratio(t, period)
        tau_m = self.compute_memory_time(gamma_ratio)
        wave_amp = 1.6e-5 * (gamma_ratio ** 1.5)  # Wave amplitude in meters

        field = np.zeros_like(grid_x, dtype=np.float32)

        # Generate past impact history
        dt_bounce = self.T_F  # Every subharmonic period (25 ms)
        for k in range(num_past_bounces):
            t_past = t - k * dt_bounce
            # Age of impact
            age = t - t_past
            decay = math.exp(-age / max(tau_m, 1e-4))
            if decay < 0.02:
                continue

            phase = math.cos(self.omega_F * age)
            past_state = self.get_droplet_trajectory(t_past, period)
            dx = grid_x - past_state["x"]
            dy = grid_y - past_state["y"]
            dist = np.sqrt(dx * dx + dy * dy)

            # Bessel J_0 radial profile
            wave_contrib = j0(self.k_F * dist) * (decay * phase)
            field += wave_contrib.astype(np.float32)

        return field * float(wave_amp)
