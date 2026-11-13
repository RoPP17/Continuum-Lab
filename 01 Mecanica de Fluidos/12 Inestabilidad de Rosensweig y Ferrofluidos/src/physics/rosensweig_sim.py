"""
Continuum Lab - 01 Mecánica de Fluidos
Module: 12 Inestabilidad de Rosensweig y Ferrofluidos
Physics Engine: Ferrohydrodynamics, Surface Dispersion & Hexagonal Spike Pattern Formation

Governing Physics:
  1. Coupled Navier-Stokes + Maxwell Magnetostatics:
     rho * (du/dt + u·grad(u)) = -grad(p) + mu * grad^2(u) + rho * g + mu_0 * (M·grad)H
  2. Rosensweig Critical Magnetic Field (Cowley & Rosensweig, 1967):
     B_c = sqrt( 2 * mu_0 * (1 + 1/mu_r) * sqrt(rho * g * gamma) )
  3. Critical Wavenumber & Capillary Wavelength:
     k_c = sqrt(rho * g / gamma),  lambda_c = 2 * pi / k_c = 2 * pi * sqrt(gamma / (rho * g))
  4. Linear Dispersion Relation:
     omega^2(k) = g * k + (gamma / rho) * k^3 - (mu_0 * M^2 / (rho * (1 + 1/mu_r))) * k^2
  5. Hexagonal Nonlinear Lattice:
     Elevation eta(r) = A(t) * sum_{i=1}^3 cos(k_i · r) with conical tip sharpening.
"""

import math
from typing import Dict, List, Tuple
import numpy as np


class RosensweigSim:
    """
    Physical simulation and analytical solver for the Rosensweig normal-field
    instability in a magnetic fluid (ferrofluid).
    """

    def __init__(
        self,
        rho: float = 1220.0,       # Fluid density (kg/m^3)
        gamma: float = 0.028,      # Interfacial surface tension with air (N/m = 28 mN/m)
        mu_visc: float = 0.0065,   # Dynamic viscosity (Pa*s = 6.5 mPa*s)
        chi: float = 1.85,         # Magnetic susceptibility (dimensionless)
        g: float = 9.81,           # Gravitational acceleration (m/s^2)
        r_pool: float = 0.038,     # Pool radius (m = 38 mm)
    ):
        self.rho = rho
        self.gamma = gamma
        self.mu_visc = mu_visc
        self.chi = chi
        self.mu_r = 1.0 + chi      # Relative magnetic permeability
        self.g = g
        self.r_pool = r_pool
        self.mu_0 = 4.0 * math.pi * 1e-7  # Vacuum permeability (T*m/A)

        # Capillary and critical parameters (Rosensweig 1967)
        self.l_cap = math.sqrt(self.gamma / (self.rho * self.g))   # Capillary length (m)
        self.k_c = 1.0 / self.l_cap                                # Critical wavenumber (rad/m)
        self.lambda_c = 2.0 * math.pi / self.k_c                   # Critical wavelength (m)

        # Critical magnetic field B_c (Tesla) in ambient air
        # B_c = (mu_r / chi) * sqrt( 2 * mu_0 * (1 + 1/mu_r) * sqrt(rho * g * gamma) )
        laplace_grav_geom = math.sqrt(self.rho * self.g * self.gamma)
        permeability_factor = 1.0 + 1.0 / self.mu_r
        self.M_c = math.sqrt(2.0 * permeability_factor * laplace_grav_geom / self.mu_0)
        self.H_c = self.M_c / self.chi
        self.B_c = (self.mu_r / self.chi) * self.mu_0 * self.M_c

        # Hexagonal lattice vectors (|k_i| = k_c, sum k_i = 0)
        self.k_vecs = [
            np.array([self.k_c, 0.0]),
            np.array([-0.5 * self.k_c, 0.5 * math.sqrt(3.0) * self.k_c]),
            np.array([-0.5 * self.k_c, -0.5 * math.sqrt(3.0) * self.k_c]),
        ]

    def compute_dispersion(self, k: np.ndarray, B_applied: float) -> np.ndarray:
        """
        Computes omega^2(k) for an array of wavenumbers under applied field B_applied.
        When omega^2 < 0, waves are unstable with growth rate sigma = sqrt(-omega^2).
        """
        # Magnetization under linear regime: M = (chi / (1 + chi)) * (B / mu_0)
        # In terms of B_applied: M = (chi / mu_r) * (B_applied / mu_0)
        M = (self.chi / self.mu_r) * (B_applied / self.mu_0)
        mag_destabilizing = (self.mu_0 * (M ** 2.0)) / (self.rho * (1.0 + 1.0 / self.mu_r))

        omega_sq = self.g * k + (self.gamma / self.rho) * (k ** 3.0) - mag_destabilizing * (k ** 2.0)
        return omega_sq

    def get_magnetic_field_at_time(self, t: float, period: float = 16.0) -> float:
        """
        Smooth C^1 continuous magnetic field ramping across the critical threshold.
        Ranges from B_min = 0.55 * B_c (subcritical flat surface) to B_max = 1.85 * B_c (fully developed spikes).
        """
        phase = 2.0 * math.pi * t / period - 0.5 * math.pi
        osc = 0.5 * (1.0 + math.sin(phase))  # Smoothly goes 0 -> 1 -> 0
        b_min = 0.52 * self.B_c
        b_max = 1.95 * self.B_c
        return b_min + (b_max - b_min) * (osc ** 1.35)

    def compute_spike_amplitude(self, B_applied: float) -> float:
        """
        Nonlinear saturation amplitude of the hexagonal spikes:
        Supercritical bifurcation: A ~ sqrt( (B - B_c) / B_c ) for B > B_c.
        """
        if B_applied <= self.B_c:
            # Faint subcritical thermal capillary fluctuations
            return 0.05e-3 * (B_applied / self.B_c)
        else:
            reduced_b = (B_applied - self.B_c) / self.B_c
            # Maximum spike height ~ 6.8 mm at peak field
            max_height = 6.8e-3
            amp = max_height * math.sqrt(min(reduced_b, 1.2) / 1.0)
            return amp

    def generate_surface_mesh(
        self,
        nx: int = 140,
        ny: int = 140,
        B_applied: float = 0.012,
        t: float = 0.0,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Evaluates the 2D surface elevation eta(x, y) with hexagonal lattice symmetry
        and conical tip sharpening for the physical 3D visualization.
        """
        lim = self.r_pool * 1.15
        x = np.linspace(-lim, lim, nx)
        y = np.linspace(-lim, lim, ny)
        X, Y = np.meshgrid(x, y)
        R = np.sqrt(X ** 2 + Y ** 2)

        # Hexagonal pattern: sum of 3 planar waves oriented at 120 degrees
        eta_raw = np.zeros_like(X)
        for kv in self.k_vecs:
            phase = kv[0] * X + kv[1] * Y
            eta_raw += np.cos(phase)
        eta_raw = eta_raw / 3.0

        # Nonlinear tip sharpening: spikes are narrower than troughs (Rosensweig cone formation)
        amp = self.compute_spike_amplitude(B_applied)
        # Shift so peaks grow outward
        eta_norm = (eta_raw + 1.0) / 2.0  # 0 to 1
        eta_sharp = (np.exp(2.8 * eta_norm) - 1.0) / (math.exp(2.8) - 1.0)

        # Pool circular boundary mask (meniscus roll-off)
        pool_mask = np.clip(1.0 - (R / self.r_pool) ** 8.0, 0.0, 1.0)

        Z = amp * (2.0 * eta_sharp - 0.6) * pool_mask
        return X, Y, Z

    def get_spike_lattice_positions(self, B_applied: float) -> List[Dict[str, float]]:
        """
        Computes the discrete coordinates and properties of the primary hexagonal spikes.
        Central spike + 1st ring (6 spikes) + 2nd ring (12 spikes) = 19 main spikes.
        """
        amp = self.compute_spike_amplitude(B_applied)
        spikes = []

        # Central spike
        spikes.append({"x": 0.0, "y": 0.0, "height": amp, "ring": 0, "tip_b": B_applied * 1.45})

        # Ring 1: 6 spikes at distance lambda_c
        r1 = self.lambda_c
        for i in range(6):
            ang = i * (math.pi / 3.0)
            sx = r1 * math.cos(ang)
            sy = r1 * math.sin(ang)
            h = amp * 0.94
            spikes.append({"x": sx, "y": sy, "height": h, "ring": 1, "tip_b": B_applied * 1.38})

        # Ring 2: 12 spikes at distance sqrt(3)*lambda_c and 2*lambda_c
        for i in range(6):
            # Vertex spikes (distance 2*lambda_c)
            ang_v = i * (math.pi / 3.0)
            sx_v = 2.0 * r1 * math.cos(ang_v)
            sy_v = 2.0 * r1 * math.sin(ang_v)
            if math.hypot(sx_v, sy_v) < self.r_pool * 0.92:
                spikes.append({"x": sx_v, "y": sy_v, "height": amp * 0.78, "ring": 2, "tip_b": B_applied * 1.25})

            # Edge-centered spikes (distance sqrt(3)*lambda_c)
            ang_e = i * (math.pi / 3.0) + (math.pi / 6.0)
            r_e = math.sqrt(3.0) * r1
            sx_e = r_e * math.cos(ang_e)
            sy_e = r_e * math.sin(ang_e)
            if math.hypot(sx_e, sy_e) < self.r_pool * 0.92:
                spikes.append({"x": sx_e, "y": sy_e, "height": amp * 0.82, "ring": 2, "tip_b": B_applied * 1.28})

        return spikes
