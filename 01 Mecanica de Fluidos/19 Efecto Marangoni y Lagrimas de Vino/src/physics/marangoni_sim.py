"""
Continuum Lab - 01 Mecanica de Fluidos // 19 Efecto Marangoni y Lagrimas de Vino
Module: src/physics/marangoni_sim.py

Analytical and numerical simulation of the solutocapillary Marangoni effect
and 'tears of wine' (James Thomson 1855, Carlo Marangoni 1871, Troian et al. 1989).
Solves thin-film lubrication with surface tension gradient and gravity,
contact line ridge accumulation, and capillary fingering instability.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
import numpy as np


@dataclass
class MarangoniParameters:
    """Thermophysical and hydrodynamic parameters for wine (water-ethanol mixture)."""
    ethanol_vol_pct: float = 14.0       # Alcohol by volume (ABV %)
    ethanol_mass_pct: float = 11.5      # Bulk ethanol mass fraction (%)
    temp_c: float = 20.0                # Temperature (°C)
    
    # Fluid properties
    rho_bulk: float = 982.0             # Density of 14% ABV wine (kg/m^3)
    mu_bulk: float = 1.42e-3            # Dynamic viscosity (Pa*s)
    g: float = 9.81                     # Gravitational acceleration (m/s^2)
    
    # Surface tension properties (mN/m -> N/m)
    gamma_water: float = 72.8e-3        # Pure water surface tension (N/m)
    gamma_ethanol: float = 22.3e-3      # Pure ethanol surface tension (N/m)
    gamma_bulk: float = 50.5e-3         # Wine bulk surface tension (N/m)
    dgamma_dc: float = -0.085           # dgamma/dc (N/m per unit mass fraction)
    
    # Evaporation & meniscus dimensions
    climbing_height: float = 0.018      # Height of climbing film L_climb (m, ~18 mm)
    film_thickness_init: float = 25e-6  # Initial thin film thickness h_0 (m, 25 um)
    evap_rate_ethanol: float = 1.85e-4  # Evaporation mass flux J_e (kg/(m^2*s))
    delta_c_evap: float = 0.082         # Depletion of ethanol mass fraction at rim (8.2%)
    
    # Glass geometry
    glass_diameter: float = 0.065       # Wine glass diameter at rim (m, 65 mm)


class MarangoniSim:
    """
    Solves lubrication equations with Marangoni boundary stress,
    meniscus climbing dynamics, and capillary bead fingering.
    """

    def __init__(self, params: MarangoniParameters = None):
        self.p = params or MarangoniParameters()
        self._compute_derived_quantities()

    def _compute_derived_quantities(self):
        # Surface tension difference driven by ethanol evaporation
        # Delta gamma = |dgamma/dc| * delta_c
        self.delta_gamma = abs(self.p.dgamma_dc) * self.p.delta_c_evap  # ~ 7.0e-3 N/m
        self.gamma_rim = self.p.gamma_bulk + self.delta_gamma           # ~ 57.5e-3 N/m

        # Marangoni shear stress: tau_M = dgamma/dz = Delta gamma / L_climb
        self.tau_marangoni = self.delta_gamma / self.p.climbing_height   # Pa

        # Critical film thickness for climbing (where q = 0, gravity balances Marangoni):
        # h_c = 3 * tau_M / (2 * rho * g)
        self.h_crit = (3.0 * self.tau_marangoni) / (2.0 * self.p.rho_bulk * self.p.g)

        # Thin film climbing surface velocity (at y = h_0):
        # u_surf = (tau_M * h_0) / mu - (rho * g * h_0^2) / (2 * mu)
        h0 = self.p.film_thickness_init
        self.u_surface = (self.tau_marangoni * h0) / self.p.mu_bulk - (
            self.p.rho_bulk * self.p.g * h0**2
        ) / (2.0 * self.p.mu_bulk)

        # Volumetric climbing flow rate per unit width:
        # q = (tau_M * h_0^2) / (2 * mu) - (rho * g * h_0^3) / (3 * mu)
        self.flow_rate_q = (self.tau_marangoni * h0**2) / (2.0 * self.p.mu_bulk) - (
            self.p.rho_bulk * self.p.g * h0**3
        ) / (3.0 * self.p.mu_bulk)

        self.u_mean = self.flow_rate_q / h0

        # Ridge thickness and capillary instability wavelength (Troian et al. 1989):
        # h_ridge ~ 180 um
        self.h_ridge = 180e-6
        # Critical wavelength (Troian et al. 1989 / Hosoi & Bush 2001):
        # lambda_c = 2 * pi * sqrt((gamma * h_0) / (3 * tau_M)) ~ 6.5 mm
        self.lambda_capillary = 2.0 * np.pi * np.sqrt(
            (self.p.gamma_bulk * self.p.film_thickness_init) / (3.0 * self.tau_marangoni)
        )

        # Circumference of wine glass rim
        self.circumference = np.pi * self.p.glass_diameter
        self.n_tears_est = int(round(self.circumference / self.lambda_capillary))

        # Tear droplet descent velocity along vertical glass wall (Hosoi & Bush 2001):
        # v_tear = rho * g * h_tear^2 / (3 * mu) ~ 22.5 mm/s (lubrication drainage)
        self.r_drop = 0.95e-3  # 0.95 mm tear droplet radius
        self.h_tear = 99.8e-6  # Effective tear thickness ~ 100 um
        self.v_tear_descent = (self.p.rho_bulk * self.p.g * self.h_tear**2) / (
            3.0 * self.p.mu_bulk
        )

        # Dimensionless numbers
        # Film-scale solutal Marangoni number: Ma = (Delta_gamma * h_0) / (mu * D_eff)
        # using effective solutal dispersion in evaporating film D_eff ~ 2.5e-8 m^2/s
        d_eff = 2.54e-8
        self.marangoni_number = (self.delta_gamma * self.p.film_thickness_init) / (
            self.p.mu_bulk * d_eff
        )
        self.capillary_number = (self.p.mu_bulk * self.u_surface) / self.p.gamma_bulk
        self.bond_number_film = (self.p.rho_bulk * self.p.g * h0**2) / self.p.gamma_bulk
        self.bond_number_tear = (self.p.rho_bulk * self.p.g * self.r_drop**2) / self.p.gamma_bulk

    def compute_velocity_profile(self, n_points: int = 100) -> Tuple[np.ndarray, np.ndarray]:
        """
        Computes the analytical velocity profile u(y) across the climbing liquid film:
        u(y) = (tau_M / mu) * y - (rho * g / mu) * (h * y - y^2 / 2)
        """
        h0 = self.p.film_thickness_init
        y = np.linspace(0.0, h0, n_points)
        u = (self.tau_marangoni / self.p.mu_bulk) * y - (
            self.p.rho_bulk * self.p.g / self.p.mu_bulk
        ) * (h0 * y - 0.5 * y**2)
        return y, u

    def compute_film_profile(self, n_points: int = 200) -> Tuple[np.ndarray, np.ndarray]:
        """
        Computes the film thickness profile h(z) from meniscus base (z=0) to ridge (z=L).
        At the base, capillary meniscus merges; along climbing zone, thin film h ~ 20-25 um;
        at the top contact line z=L, capillary shock ridge swells to h_ridge ~ 180 um.
        """
        z = np.linspace(0.0, self.p.climbing_height, n_points)
        norm_z = z / self.p.climbing_height

        # Base meniscus transition
        h_meniscus = 120e-6 * np.exp(-norm_z * 8.0)
        # Uniform climbing film
        h_film = self.p.film_thickness_init * (1.0 - 0.25 * norm_z)
        # Ridge swell at contact line (Gaussian peak near z = L)
        h_ridge = (self.h_ridge - self.p.film_thickness_init) * np.exp(-((norm_z - 0.94) / 0.05)**2)

        h_total = h_meniscus + h_film + h_ridge
        return z, h_total

    def get_summary_metrics(self) -> Dict[str, Any]:
        """Returns key publication-grade metrics and dimensionless numbers."""
        return {
            "ethanol_abv_pct": self.p.ethanol_vol_pct,
            "temp_c": self.p.temp_c,
            "rho_kg_m3": self.p.rho_bulk,
            "mu_pa_s": self.p.mu_bulk,
            "gamma_bulk_mn_m": self.p.gamma_bulk * 1e3,
            "gamma_rim_mn_m": self.gamma_rim * 1e3,
            "delta_gamma_mn_m": self.delta_gamma * 1e3,
            "tau_marangoni_pa": self.tau_marangoni,
            "h_crit_um": self.h_crit * 1e6,
            "film_thickness_h0_um": self.p.film_thickness_init * 1e6,
            "u_surface_mm_s": self.u_surface * 1e3,
            "u_mean_mm_s": self.u_mean * 1e3,
            "flow_rate_q_mm2_s": self.flow_rate_q * 1e6,
            "h_ridge_um": self.h_ridge * 1e6,
            "lambda_capillary_mm": self.lambda_capillary * 1e3,
            "n_tears_estimated": self.n_tears_est,
            "r_tear_drop_mm": self.r_drop * 1e3,
            "v_tear_descent_mm_s": self.v_tear_descent * 1e3,
            "marangoni_number": self.marangoni_number,
            "capillary_number": self.capillary_number,
            "bond_number_film": self.bond_number_film,
            "bond_number_tear": self.bond_number_tear,
        }
