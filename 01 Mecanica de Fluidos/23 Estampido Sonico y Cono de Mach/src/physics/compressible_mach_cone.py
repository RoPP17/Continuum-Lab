"""
Continuum Lab — Sonic Boom & Compressible Mach Cone Physics Engine
File: src/physics/compressible_mach_cone.py

Exact compressible gas dynamics & acoustic wave propagation models:
  - Standard atmosphere speed of sound a_inf = sqrt(gamma * R * T_inf)
  - Mach angle mu = arcsin(1 / M)
  - Exact weak-branch oblique shock solver (theta-beta-M + Rankine-Hugoniot jumps)
  - Ground Whitham/Friedlander N-wave arrival delay & overpressure signature
  - Prandtl-Glauert transonic adiabatic cooling vs Magnus dew-point condensation
  - Vectorized Huygens acoustic pulse superposition field
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Tuple

import numpy as np
from scipy.optimize import brentq, minimize_scalar


@dataclass(frozen=True)
class AtmosphereConfig:
    """Sea-level standard atmosphere and supersonic fighter reference configuration."""

    T_inf: float = 288.15       # Ambient static temperature [K]
    p_inf: float = 101325.0     # Ambient static pressure [Pa]
    rho_inf: float = 1.225      # Ambient density [kg/m^3]
    gamma: float = 1.4          # Ratio of specific heats for diatomic air
    R_air: float = 287.05       # Specific gas constant for dry air [J/(kg*K)]
    L_jet: float = 16.0         # Fighter characteristic length [m]
    H_alt: float = 300.0        # Flyby altitude above ground observer [m]
    theta_deg: float = 10.0     # Nose half-wedge deflection angle [deg]

    @property
    def a_inf(self) -> float:
        """Ambient speed of sound [m/s]."""
        return math.sqrt(self.gamma * self.R_air * self.T_inf)


@dataclass(frozen=True)
class ObliqueShockSolution:
    """Exact weak-branch oblique shock wave solution across a 2D wedge."""

    M1: float
    theta_deg: float
    beta_deg: float
    mu_deg: float
    Mn1: float
    M2: float
    p2_p1: float
    rho2_rho1: float
    T2_T1: float
    ds_R: float
    theta_beta_m_residual: float


@dataclass(frozen=True)
class VaporConeMetrics:
    """Transonic Prandtl-Glauert adiabatic cooling & shock recompression condensation state."""

    M_inf: float
    M_local_peak: float
    T_inf: float
    rh: float
    T_dew: float
    T_local: float
    T_post_shock: float
    condenses: bool
    evaporates_post_shock: bool


def mach_angle_rad(mach: float) -> float:
    """Returns Mach cone half-angle mu = arcsin(1/M) in radians for M >= 1.0."""
    if mach < 1.0:
        raise ValueError(f"Mach angle is undefined for subsonic flow M={mach:.4f} < 1.0.")
    if mach == 1.0:
        return 0.5 * math.pi
    return math.asin(1.0 / float(mach))


def mach_angle_deg(mach: float) -> float:
    """Returns Mach cone half-angle mu in degrees for M >= 1.0."""
    return math.degrees(mach_angle_rad(mach))


def _theta_from_beta(M1: float, beta_rad: float, gamma: float) -> float:
    """Exact theta-beta-M relation returning flow deflection angle theta [rad]."""
    sin_b = math.sin(beta_rad)
    sin2_b = sin_b * sin_b
    num = (M1 * M1 * sin2_b - 1.0)
    den = M1 * M1 * (gamma + math.cos(2.0 * beta_rad)) + 2.0
    tan_theta = 2.0 * (math.cos(beta_rad) / sin_b) * (num / den)
    return math.atan(tan_theta)


def solve_oblique_shock(M1: float, theta_deg: float, gamma: float = 1.4) -> ObliqueShockSolution:
    """
    Solves the exact weak-branch oblique shock wave equations for supersonic flow
    over a wedge of half-angle `theta_deg`.
    """
    if M1 <= 1.0:
        raise ValueError(f"Upstream Mach M1={M1:.4f} must exceed 1.0 for an oblique shock.")
    theta_rad = math.radians(theta_deg)
    if theta_rad <= 0.0:
        raise ValueError(f"Deflection angle theta_deg={theta_deg} must be positive.")

    mu_rad = mach_angle_rad(M1)

    # Locate detachment boundary beta_max where theta(beta) reaches theta_max
    opt = minimize_scalar(
        lambda b: -_theta_from_beta(M1, b, gamma),
        bounds=(mu_rad + 1e-7, 0.5 * math.pi - 1e-6),
        method="bounded",
        options={"xatol": 1e-12},
    )
    beta_max = float(opt.x)
    theta_max = _theta_from_beta(M1, beta_max, gamma)
    if theta_rad > theta_max:
        raise ValueError(
            f"Deflection theta={theta_deg:.2f} deg exceeds detachment limit "
            f"theta_max={math.degrees(theta_max):.2f} deg at M1={M1:.2f}."
        )

    beta_rad = float(
        brentq(
            lambda b: _theta_from_beta(M1, b, gamma) - theta_rad,
            mu_rad + 1e-9,
            beta_max,
            xtol=1e-13,
            rtol=1e-13,
        )
    )

    Mn1 = M1 * math.sin(beta_rad)
    Mn1_sq = Mn1 * Mn1

    p2_p1 = 1.0 + (2.0 * gamma / (gamma + 1.0)) * (Mn1_sq - 1.0)
    rho2_rho1 = ((gamma + 1.0) * Mn1_sq) / ((gamma - 1.0) * Mn1_sq + 2.0)
    T2_T1 = p2_p1 / rho2_rho1

    Mn2 = math.sqrt(
        (Mn1_sq + 2.0 / (gamma - 1.0))
        / ((2.0 * gamma / (gamma - 1.0)) * Mn1_sq - 1.0)
    )
    M2 = Mn2 / math.sin(beta_rad - theta_rad)
    ds_R = (gamma / (gamma - 1.0)) * math.log(T2_T1) - math.log(p2_p1)
    residual = abs(_theta_from_beta(M1, beta_rad, gamma) - theta_rad)

    return ObliqueShockSolution(
        M1=float(M1),
        theta_deg=float(theta_deg),
        beta_deg=math.degrees(beta_rad),
        mu_deg=math.degrees(mu_rad),
        Mn1=float(Mn1),
        M2=float(M2),
        p2_p1=float(p2_p1),
        rho2_rho1=float(rho2_rho1),
        T2_T1=float(T2_T1),
        ds_R=float(ds_R),
        theta_beta_m_residual=float(residual),
    )


def ground_nwave_signature(
    t_arr: np.ndarray,
    M: float = 1.60,
    H_alt: float = 300.0,
    L_jet: float = 16.0,
    dp_max: float = 140.0,
    a_inf: float = 340.294,
    dt_N: float = 0.14,
) -> Tuple[np.ndarray, float, float]:
    """
    Computes ground observer overpressure Delta p(t) [Pa] for a supersonic flyby
    passing directly overhead at t = 0 s.

    Acoustic shock arrival delay:
      dt_delay = H_alt * sqrt(M^2 - 1) / (M * a_inf)
    Returns (dp_arr, dt_delay, dt_N).
    """
    if M <= 1.0:
        raise ValueError(f"Supersonic N-wave requires M > 1.0, got {M}.")
    t = np.asarray(t_arr, dtype=np.float64)
    dt_delay = H_alt * math.sqrt(M * M - 1.0) / (M * a_inf)
    _ = L_jet  # Kept in signature for geometric scaling parity

    dp = np.zeros_like(t, dtype=np.float64)
    active = (t >= dt_delay) & (t <= dt_delay + dt_N)
    u = (t[active] - dt_delay) / dt_N
    dp[active] = dp_max * (1.0 - 2.0 * u)
    return dp, float(dt_delay), float(dt_N)


def prandtl_glauert_condensation(
    M_inf: float = 0.98,
    M_local_peak: float = 1.24,
    T_inf: float = 295.0,
    rh: float = 0.85,
    gamma: float = 1.4,
) -> VaporConeMetrics:
    """
    Computes local isentropic expansion cooling over a transonic wing, compares against
    the Magnus dew-point temperature, and evaluates normal-shock recompression evaporation.
    """
    T_c = T_inf - 273.15
    alpha = math.log(max(1e-4, rh)) + (17.625 * T_c) / (243.04 + T_c)
    T_dew_c = (243.04 * alpha) / (17.625 - alpha)
    T_dew = T_dew_c + 273.15

    factor_inf = 1.0 + 0.5 * (gamma - 1.0) * M_inf * M_inf
    factor_loc = 1.0 + 0.5 * (gamma - 1.0) * M_local_peak * M_local_peak
    T_local = T_inf * (factor_inf / factor_loc)

    # Normal recompression shock at M_local_peak > 1 restores pressure & temperature
    m_sq = M_local_peak * M_local_peak
    if M_local_peak > 1.0:
        p_ratio = 1.0 + (2.0 * gamma / (gamma + 1.0)) * (m_sq - 1.0)
        rho_ratio = ((gamma + 1.0) * m_sq) / ((gamma - 1.0) * m_sq + 2.0)
        T_post = T_local * (p_ratio / rho_ratio)
    else:
        T_post = T_inf

    return VaporConeMetrics(
        M_inf=float(M_inf),
        M_local_peak=float(M_local_peak),
        T_inf=float(T_inf),
        rh=float(rh),
        T_dew=float(T_dew),
        T_local=float(T_local),
        T_post_shock=float(T_post),
        condenses=bool(T_local < T_dew),
        evaporates_post_shock=bool(T_post > T_dew),
    )


def compute_huygens_field(
    xx: np.ndarray,
    yy: np.ndarray,
    mach: float,
    phase_t: float,
    n_pulses: int = 42,
    direction: Tuple[float, float] = (0.0, -1.0),
    ring_spacing: float = 0.068,
    ring_sigma: float = 0.017,
) -> np.ndarray:
    """
    Fast vectorized Huygens acoustic pulse superposition field on a 2D coordinate grid
    where the aircraft nose sits at (0, 0) moving along unit vector `direction`.

    - Subsonic (M < 1): concentric circles expand ahead of the aircraft.
    - Sonic (M == 1): all wavefronts coalesce at (0, 0) into a high-amplitude normal wall.
    - Supersonic (M > 1): constructive envelope tangent forms the Mach cone sin(mu) = 1/M.
    """
    ux, uy = float(direction[0]), float(direction[1])
    norm_u = math.hypot(ux, uy)
    if norm_u > 1e-9:
        ux /= norm_u
        uy /= norm_u

    field = np.zeros(xx.shape, dtype=np.float32)
    inv_2sig2 = np.float32(1.0 / (2.0 * ring_sigma * ring_sigma))
    ph = float(phase_t) % 1.0

    for k in range(n_pulses):
        rk = float(k + ph) * ring_spacing
        if rk < 1e-4:
            rk = 1e-4
        cx = np.float32(-mach * rk * ux)
        cy = np.float32(-mach * rk * uy)
        dx = xx - cx
        dy = yy - cy
        dist = np.sqrt(dx * dx + dy * dy)
        diff = dist - np.float32(rk)
        # Smooth acoustic attenuation + cosine tail taper on oldest pulses to prevent dark cutoff edge
        tail_fade = 1.0
        if k >= n_pulses - 8:
            tail_fade = max(0.0, (n_pulses - (k + ph)) / 8.0)
        amp = np.float32(tail_fade / math.pow(rk + 0.14, 0.58))
        ring = np.exp(-(diff * diff) * inv_2sig2) * amp
        field += ring

    return field
