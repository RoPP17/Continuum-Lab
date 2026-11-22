"""
Continuum Lab — Planetary Gearset & Epicyclic Transmission Physics Engine
File: src/physics/planetary_gearset_sim.py

Implements exact analytical mechanics & involute gear geometry:
  - Willis Epicyclic Kinematics: omega_S * Z_S + omega_R * Z_R = omega_C * (Z_S + Z_R)
  - Exact Sun-Planet and Planet-Ring phase lock with involute tooth meshing
  - Merritt / Tuplin epicyclic mesh efficiency across Underdrive, Overdrive, Reverse, Direct Drive
  - Multi-planet load sharing (Lewis bending + AGMA Hertzian contact stress)
  - 120-degree radial bearing force cancellation (||sum F_r|| = 0)
  - Hybrid e-CVT Power-Split Nomogram sweep (zero clutch launch -> overdrive)
  - Parametric external and internal involute gear tooth geometry
"""

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple

import numpy as np


@dataclass
class PlanetaryGearParams:
    """Reference engineering parameters for a 3-planet epicyclic gearset (k = 3.0)."""

    module_mm: float = 2.5
    pressure_angle_deg: float = 20.0
    z_sun: int = 24
    z_planet: int = 24
    z_ring: int = 72
    n_planets: int = 3
    face_width_mm: float = 22.0
    omega_in_rpm: float = 3000.0
    torque_in_nm: float = 200.0
    mesh_friction_mu: float = 0.06
    lewis_form_y: float = 0.337
    elastic_coeff_ze: float = 191.0  # sqrt(MPa) for steel-on-steel

    def __post_init__(self) -> None:
        if self.z_ring != self.z_sun + 2 * self.z_planet:
            raise ValueError(
                f"Coaxial assembly constraint violated: Z_R ({self.z_ring}) != Z_S + 2*Z_P ({self.z_sun + 2 * self.z_planet})"
            )
        if (self.z_sun + self.z_ring) % self.n_planets != 0:
            raise ValueError(
                f"Equal-spacing assembly constraint violated: (Z_S + Z_R) % N_P != 0"
            )
        min_center_chord = 2.0 * (self.r_sun_mm + self.r_planet_mm) * math.sin(math.pi / self.n_planets)
        planet_outer_dia = 2.0 * (self.r_planet_mm + self.module_mm)
        if min_center_chord <= planet_outer_dia:
            raise ValueError(
                f"Planet interference detected: chord {min_center_chord:.2f} mm <= outer dia {planet_outer_dia:.2f} mm"
            )

    @property
    def alpha_rad(self) -> float:
        return math.radians(self.pressure_angle_deg)

    @property
    def k_ratio(self) -> float:
        """Basic epicyclic ratio k = Z_R / Z_S."""
        return float(self.z_ring) / float(self.z_sun)

    @property
    def d_sun_mm(self) -> float:
        return self.module_mm * self.z_sun

    @property
    def d_planet_mm(self) -> float:
        return self.module_mm * self.z_planet

    @property
    def d_ring_mm(self) -> float:
        return self.module_mm * self.z_ring

    @property
    def r_sun_mm(self) -> float:
        return 0.5 * self.d_sun_mm

    @property
    def r_planet_mm(self) -> float:
        return 0.5 * self.d_planet_mm

    @property
    def r_ring_mm(self) -> float:
        return 0.5 * self.d_ring_mm

    @property
    def center_distance_mm(self) -> float:
        return self.r_sun_mm + self.r_planet_mm

    @property
    def assembly_index(self) -> int:
        return (self.z_sun + self.z_ring) // self.n_planets

    @property
    def planet_clearance_mm(self) -> float:
        chord = 2.0 * self.center_distance_mm * math.sin(math.pi / self.n_planets)
        planet_od = 2.0 * (self.r_planet_mm + self.module_mm)
        return chord - planet_od


@dataclass
class OperatingModeState:
    mode_id: str
    label: str
    fixed_member: str
    input_member: str
    output_member: str
    ratio: float
    omega_sun_rpm: float
    omega_carrier_rpm: float
    omega_ring_rpm: float
    omega_planet_abs_rpm: float
    omega_planet_rel_rpm: float
    efficiency: float
    torque_sun_nm: float
    torque_carrier_nm: float
    torque_ring_nm: float
    torque_out_ideal_nm: float
    torque_out_actual_nm: float
    power_in_kw: float
    power_out_kw: float
    power_loss_kw: float


@dataclass
class StressBalanceResult:
    ft_single_n: float
    ft_per_planet_n: float
    fr_per_planet_n: float
    fn_per_planet_n: float
    radial_sum_vec_n: Tuple[float, float]
    radial_sum_mag_n: float
    sigma_b_single_mpa: float
    sigma_b_planet_mpa: float
    bending_reduction_factor: float
    sigma_h_single_mpa: float
    sigma_h_planet_mpa: float
    contact_reduction_factor: float


def _involute(phi_rad: float) -> float:
    return math.tan(phi_rad) - phi_rad


def compute_contact_ratios(params: PlanetaryGearParams) -> Tuple[float, float]:
    """
    Computes exact analytical transverse contact ratios:
      - eps_sp: external Sun-Planet mesh
      - eps_pr: internal Planet-Ring mesh
    """
    alpha = params.alpha_rad
    m = params.module_mm
    pb = math.pi * m * math.cos(alpha)

    rs = params.r_sun_mm
    rp = params.r_planet_mm
    rr = params.r_ring_mm

    rbs = rs * math.cos(alpha)
    rbp = rp * math.cos(alpha)
    rbr = rr * math.cos(alpha)

    ras = rs + m
    rap = rp + m
    rar = rr - m  # Internal gear tip (addendum) radius is inside pitch circle

    eps_sp = (
        math.sqrt(max(0.0, ras * ras - rbs * rbs))
        + math.sqrt(max(0.0, rap * rap - rbp * rbp))
        - (rs + rp) * math.sin(alpha)
    ) / pb

    eps_pr = (
        math.sqrt(max(0.0, rap * rap - rbp * rbp))
        - math.sqrt(max(0.0, rar * rar - rbr * rbr))
        + (rr - rp) * math.sin(alpha)
    ) / pb

    return eps_sp, eps_pr


def compute_mesh_efficiency(params: PlanetaryGearParams) -> Dict[str, float]:
    """
    Computes Merritt / Tuplin gear-mesh efficiency in carrier-fixed frame:
      eta_0 = eta_SP * eta_PR
    """
    eps_sp, eps_pr = compute_contact_ratios(params)
    mu = params.mesh_friction_mu

    # Loss factor H_v = pi * (1/Z1 +/- 1/Z2) * (1 - eps + 2*(eps/2)^2)
    hv_sp = math.pi * (1.0 / params.z_sun + 1.0 / params.z_planet) * (1.0 - eps_sp + 0.5 * (eps_sp ** 2))
    hv_pr = math.pi * (1.0 / params.z_planet - 1.0 / params.z_ring) * (1.0 - eps_pr + 0.5 * (eps_pr ** 2))

    eta_sp = 1.0 - mu * hv_sp
    eta_pr = 1.0 - mu * hv_pr
    eta_0 = eta_sp * eta_pr
    return {
        "eps_sp": eps_sp,
        "eps_pr": eps_pr,
        "hv_sp": hv_sp,
        "hv_pr": hv_pr,
        "eta_sp": eta_sp,
        "eta_pr": eta_pr,
        "eta_0": eta_0,
    }


def solve_willis_speeds(
    params: PlanetaryGearParams,
    omega_sun_rpm: Optional[float] = None,
    omega_carrier_rpm: Optional[float] = None,
    omega_ring_rpm: Optional[float] = None,
) -> Dict[str, float]:
    """
    Solves Willis epicyclic speed relation given any two of (omega_S, omega_C, omega_R):
      omega_S * Z_S + omega_R * Z_R = omega_C * (Z_S + Z_R)
    Also returns absolute and relative planet spin rates and exact pitch-line residual.
    """
    zs = float(params.z_sun)
    zp = float(params.z_planet)
    zr = float(params.z_ring)

    known = [omega_sun_rpm is not None, omega_carrier_rpm is not None, omega_ring_rpm is not None]
    if sum(known) != 2:
        raise ValueError("Provide exactly two of omega_sun_rpm, omega_carrier_rpm, omega_ring_rpm.")

    if omega_sun_rpm is None:
        wc = float(omega_carrier_rpm)
        wr = float(omega_ring_rpm)
        ws = ((zs + zr) * wc - zr * wr) / zs
    elif omega_carrier_rpm is None:
        ws = float(omega_sun_rpm)
        wr = float(omega_ring_rpm)
        wc = (zs * ws + zr * wr) / (zs + zr)
    else:
        ws = float(omega_sun_rpm)
        wc = float(omega_carrier_rpm)
        wr = ((zs + zr) * wc - zs * ws) / zr

    wp_rel = -(zs / zp) * (ws - wc)
    wp_abs = wc + wp_rel

    # Verify pitch-line tangential speeds match at both interfaces (mm/s equivalent ratio check)
    v_sp_sun = params.r_sun_mm * (ws - wc)
    v_sp_planet = -params.r_planet_mm * wp_rel
    v_pr_planet = params.r_planet_mm * wp_rel
    v_pr_ring = params.r_ring_mm * (wr - wc)
    pitch_residual = max(abs(v_sp_sun - v_sp_planet), abs(v_pr_planet - v_pr_ring))

    return {
        "omega_sun_rpm": ws,
        "omega_carrier_rpm": wc,
        "omega_ring_rpm": wr,
        "omega_planet_abs_rpm": wp_abs,
        "omega_planet_rel_rpm": wp_rel,
        "pitch_residual": pitch_residual,
    }


def solve_willis_kinematics(
    params: PlanetaryGearParams,
    theta_sun_rad: float,
    theta_carrier_rad: float,
) -> Dict[str, object]:
    """
    Computes exact instantaneous angles for Sun, Carrier, Ring, and all N_P planets
    with guaranteed phase-locked involute meshing in mathematical (x, y) coordinates.
    """
    zs = float(params.z_sun)
    zp = float(params.z_planet)
    zr = float(params.z_ring)

    theta_ring_rad = ((zs + zr) * theta_carrier_rad - zs * theta_sun_rad) / zr

    planet_angles_rad: List[float] = []
    carrier_arm_angles_rad: List[float] = []
    for k in range(params.n_planets):
        phi_k = k * (2.0 * math.pi / float(params.n_planets))
        beta_k = theta_carrier_rad + phi_k
        carrier_arm_angles_rad.append(beta_k)
        # Exact phase lock: Sun tooth aligns cleanly into Planet valley at pitch point,
        # and Planet tooth aligns cleanly into Ring valley at outer pitch point.
        theta_pk = (
            beta_k
            + math.pi
            - (math.pi / zp)
            + (zs / zp) * (beta_k - theta_sun_rad)
        )
        planet_angles_rad.append(theta_pk)

    return {
        "theta_sun_rad": float(theta_sun_rad),
        "theta_carrier_rad": float(theta_carrier_rad),
        "theta_ring_rad": float(theta_ring_rad),
        "carrier_arm_angles_rad": carrier_arm_angles_rad,
        "planet_angles_rad": planet_angles_rad,
    }


def compute_operating_modes(params: PlanetaryGearParams) -> Dict[str, OperatingModeState]:
    """
    Evaluates the 4 classical epicyclic operating modes with Merritt efficiency and torque balance:
      1. underdrive:   Ring fixed, Sun input -> Carrier output (i = 1 + k = 4.00)
      2. overdrive:    Sun fixed, Carrier input -> Ring output (i = k/(1+k) = 0.75)
      3. reverse:      Carrier fixed, Sun input -> Ring output (i = -k = -3.00)
      4. direct_drive: Sun locked to Carrier (i = 1.00, eta = 100%)
    """
    k = params.k_ratio
    mesh_info = compute_mesh_efficiency(params)
    eta0 = mesh_info["eta_0"]
    w_in = params.omega_in_rpm
    t_in = params.torque_in_nm
    p_in_kw = t_in * (w_in * 2.0 * math.pi / 60.0) / 1000.0

    modes: Dict[str, OperatingModeState] = {}

    # 1. Underdrive: Ring fixed (omega_R = 0), Sun in -> Carrier out
    sp_ud = solve_willis_speeds(params, omega_sun_rpm=w_in, omega_ring_rpm=0.0)
    i_ud = 1.0 + k
    eta_ud = (1.0 + k * eta0) / (1.0 + k)
    t_out_ud_ideal = t_in * i_ud
    t_out_ud_act = t_out_ud_ideal * eta_ud
    modes["underdrive"] = OperatingModeState(
        mode_id="underdrive",
        label="UNDERDRIVE 4.0×",
        fixed_member="Ring",
        input_member="Sun",
        output_member="Carrier",
        ratio=i_ud,
        omega_sun_rpm=sp_ud["omega_sun_rpm"],
        omega_carrier_rpm=sp_ud["omega_carrier_rpm"],
        omega_ring_rpm=sp_ud["omega_ring_rpm"],
        omega_planet_abs_rpm=sp_ud["omega_planet_abs_rpm"],
        omega_planet_rel_rpm=sp_ud["omega_planet_rel_rpm"],
        efficiency=eta_ud,
        torque_sun_nm=t_in,
        torque_carrier_nm=-t_in * (1.0 + k),
        torque_ring_nm=t_in * k,
        torque_out_ideal_nm=t_out_ud_ideal,
        torque_out_actual_nm=t_out_ud_act,
        power_in_kw=p_in_kw,
        power_out_kw=p_in_kw * eta_ud,
        power_loss_kw=p_in_kw * (1.0 - eta_ud),
    )

    # 2. Overdrive: Sun fixed (omega_S = 0), Carrier in -> Ring out
    sp_od = solve_willis_speeds(params, omega_sun_rpm=0.0, omega_carrier_rpm=w_in)
    i_od = k / (1.0 + k)
    eta_od = ((1.0 + k) * eta0) / (1.0 + k * eta0)
    t_out_od_ideal = t_in * i_od
    t_out_od_act = t_out_od_ideal * eta_od
    modes["overdrive"] = OperatingModeState(
        mode_id="overdrive",
        label="OVERDRIVE 0.75×",
        fixed_member="Sun",
        input_member="Carrier",
        output_member="Ring",
        ratio=i_od,
        omega_sun_rpm=sp_od["omega_sun_rpm"],
        omega_carrier_rpm=sp_od["omega_carrier_rpm"],
        omega_ring_rpm=sp_od["omega_ring_rpm"],
        omega_planet_abs_rpm=sp_od["omega_planet_abs_rpm"],
        omega_planet_rel_rpm=sp_od["omega_planet_rel_rpm"],
        efficiency=eta_od,
        torque_sun_nm=-t_in / (1.0 + k),
        torque_carrier_nm=t_in,
        torque_ring_nm=-t_in * (k / (1.0 + k)),
        torque_out_ideal_nm=t_out_od_ideal,
        torque_out_actual_nm=t_out_od_act,
        power_in_kw=p_in_kw,
        power_out_kw=p_in_kw * eta_od,
        power_loss_kw=p_in_kw * (1.0 - eta_od),
    )

    # 3. Reverse: Carrier fixed (omega_C = 0), Sun in -> Ring out
    sp_rv = solve_willis_speeds(params, omega_sun_rpm=w_in, omega_carrier_rpm=0.0)
    i_rv = -k
    eta_rv = eta0
    t_out_rv_ideal = t_in * i_rv
    t_out_rv_act = t_out_rv_ideal * eta_rv
    modes["reverse"] = OperatingModeState(
        mode_id="reverse",
        label="REVERSE −3.0×",
        fixed_member="Carrier",
        input_member="Sun",
        output_member="Ring",
        ratio=i_rv,
        omega_sun_rpm=sp_rv["omega_sun_rpm"],
        omega_carrier_rpm=sp_rv["omega_carrier_rpm"],
        omega_ring_rpm=sp_rv["omega_ring_rpm"],
        omega_planet_abs_rpm=sp_rv["omega_planet_abs_rpm"],
        omega_planet_rel_rpm=sp_rv["omega_planet_rel_rpm"],
        efficiency=eta_rv,
        torque_sun_nm=t_in,
        torque_carrier_nm=-t_in * (1.0 + k),
        torque_ring_nm=t_in * k,
        torque_out_ideal_nm=t_out_rv_ideal,
        torque_out_actual_nm=t_out_rv_act,
        power_in_kw=p_in_kw,
        power_out_kw=p_in_kw * eta_rv,
        power_loss_kw=p_in_kw * (1.0 - eta_rv),
    )

    # 4. Direct Drive: Sun locked to Carrier (all members spin at w_in, 0 relative mesh speed)
    sp_dd = solve_willis_speeds(params, omega_sun_rpm=w_in, omega_carrier_rpm=w_in)
    modes["direct_drive"] = OperatingModeState(
        mode_id="direct_drive",
        label="DIRECT 1.0×",
        fixed_member="Sun-Carrier Lock",
        input_member="Sun+Carrier",
        output_member="All",
        ratio=1.0,
        omega_sun_rpm=sp_dd["omega_sun_rpm"],
        omega_carrier_rpm=sp_dd["omega_carrier_rpm"],
        omega_ring_rpm=sp_dd["omega_ring_rpm"],
        omega_planet_abs_rpm=sp_dd["omega_planet_abs_rpm"],
        omega_planet_rel_rpm=sp_dd["omega_planet_rel_rpm"],
        efficiency=1.0,
        torque_sun_nm=t_in / (1.0 + k),
        torque_carrier_nm=-t_in,
        torque_ring_nm=t_in * (k / (1.0 + k)),
        torque_out_ideal_nm=t_in,
        torque_out_actual_nm=t_in,
        power_in_kw=p_in_kw,
        power_out_kw=p_in_kw,
        power_loss_kw=0.0,
    )

    return modes


def compute_stress_and_balance(params: PlanetaryGearParams) -> StressBalanceResult:
    """
    Computes multi-planet load sharing, Lewis bending stress, AGMA Hertzian contact stress,
    and explicit vector cancellation of the 3 radial forces at 120 deg spacing.
    """
    r_sun_m = params.r_sun_mm * 1e-3
    ft_single = params.torque_in_nm / r_sun_m
    ft_planet = ft_single / float(params.n_planets)
    alpha = params.alpha_rad
    fr_planet = ft_planet * math.tan(alpha)
    fn_planet = ft_planet / math.cos(alpha)

    # Explicit radial force vector sum on central Sun shaft across N_P evenly spaced planets
    sum_fx = 0.0
    sum_fy = 0.0
    for k in range(params.n_planets):
        ang = k * (2.0 * math.pi / float(params.n_planets))
        # Radial force on Sun pushes inward along (-cos(ang), -sin(ang))
        sum_fx += -fr_planet * math.cos(ang)
        sum_fy += -fr_planet * math.sin(ang)
    rad_mag = math.hypot(sum_fx, sum_fy)

    # Lewis Bending Stress: sigma_b = F_t / (b * m * Y) [MPa when F in N, b,m in mm]
    denom_lewis = params.face_width_mm * params.module_mm * params.lewis_form_y
    sigma_b_single = ft_single / denom_lewis
    sigma_b_planet = ft_planet / denom_lewis

    # AGMA Hertzian Contact Stress: sigma_H = Z_E * sqrt( F_t*(u+1) / (b * d_s * u * cos(a) * sin(a)) )
    u_ratio = float(params.z_planet) / float(params.z_sun)
    geom_factor = (u_ratio + 1.0) / (
        params.face_width_mm * params.d_sun_mm * u_ratio * math.cos(alpha) * math.sin(alpha)
    )
    sigma_h_single = params.elastic_coeff_ze * math.sqrt(ft_single * geom_factor)
    sigma_h_planet = params.elastic_coeff_ze * math.sqrt(ft_planet * geom_factor)

    return StressBalanceResult(
        ft_single_n=ft_single,
        ft_per_planet_n=ft_planet,
        fr_per_planet_n=fr_planet,
        fn_per_planet_n=fn_planet,
        radial_sum_vec_n=(sum_fx, sum_fy),
        radial_sum_mag_n=rad_mag,
        sigma_b_single_mpa=sigma_b_single,
        sigma_b_planet_mpa=sigma_b_planet,
        bending_reduction_factor=sigma_b_single / sigma_b_planet,
        sigma_h_single_mpa=sigma_h_single,
        sigma_h_planet_mpa=sigma_h_planet,
        contact_reduction_factor=sigma_h_single / sigma_h_planet,
    )


def compute_hybrid_ecvt_sweep(
    params: PlanetaryGearParams,
    omega_carrier_rpm: float = 1500.0,
    omega_sun_start: float = 6000.0,
    omega_sun_end: float = -2400.0,
    n_points: int = 25,
) -> Dict[str, np.ndarray]:
    """
    Computes continuous e-CVT Power-Split Nomogram sweep at constant engine speed omega_C:
      - omega_S (MG1) sweeps from +6,000 RPM (0 wheel speed launch) to -2,400 RPM (overdrive)
      - omega_R (wheels) climbs linearly from 0.0 RPM to +2,800.0 RPM with zero clutch shifts
    """
    ws_arr = np.linspace(omega_sun_start, omega_sun_end, n_points, dtype=np.float64)
    wc_arr = np.full_like(ws_arr, float(omega_carrier_rpm))
    wr_arr = np.empty_like(ws_arr)
    wp_arr = np.empty_like(ws_arr)
    power_ratio_ring = np.empty_like(ws_arr)

    k = params.k_ratio
    for idx, ws in enumerate(ws_arr):
        sp = solve_willis_speeds(params, omega_sun_rpm=float(ws), omega_carrier_rpm=omega_carrier_rpm)
        wr = sp["omega_ring_rpm"]
        wr_arr[idx] = wr
        wp_arr[idx] = sp["omega_planet_abs_rpm"]
        # Ideal Ring-to-Carrier power split fraction: P_R / P_C = (k/(1+k)) * (omega_R / omega_C)
        power_ratio_ring[idx] = (k / (1.0 + k)) * (wr / omega_carrier_rpm)

    return {
        "omega_sun_rpm": ws_arr,
        "omega_carrier_rpm": wc_arr,
        "omega_ring_rpm": wr_arr,
        "omega_planet_abs_rpm": wp_arr,
        "ring_power_fraction": power_ratio_ring,
    }


def generate_external_gear_polygon(
    z_teeth: int,
    module_mm: float,
    pressure_angle_deg: float = 20.0,
    n_inv_pts: int = 7,
    backlash_frac: float = 0.06,
) -> np.ndarray:
    """
    Generates exact closed 2D polygon vertices (N, 2) in mm for an external involute spur gear
    centered at (0, 0), with tooth #0 centered at angle theta = 0.0 rad.
    """
    alpha = math.radians(pressure_angle_deg)
    r_p = 0.5 * module_mm * float(z_teeth)
    r_b = r_p * math.cos(alpha)
    r_a = r_p + module_mm
    r_f = max(0.5 * module_mm, r_p - 1.25 * module_mm)

    inv_alpha = _involute(alpha)
    psi_p = (math.pi / (2.0 * float(z_teeth))) * (1.0 - backlash_frac)
    r_start = max(r_b, r_f)

    r_vals = np.linspace(r_start, r_a, n_inv_pts)
    psi_vals = np.empty_like(r_vals)
    for i, r_val in enumerate(r_vals):
        cos_phi = max(-1.0, min(1.0, r_b / float(r_val)))
        phi = math.acos(cos_phi)
        psi_vals[i] = psi_p + inv_alpha - _involute(phi)

    pts: List[Tuple[float, float]] = []
    tooth_pitch = 2.0 * math.pi / float(z_teeth)

    for k in range(z_teeth):
        c_ang = k * tooth_pitch
        # Root fillet approach
        ang_root_start = c_ang - 0.5 * tooth_pitch + 0.25 * (0.5 * tooth_pitch - psi_vals[0])
        pts.append((r_f * math.cos(ang_root_start), r_f * math.sin(ang_root_start)))

        if r_f < r_b:
            ang_rf = c_ang - psi_vals[0]
            pts.append((r_f * math.cos(ang_rf), r_f * math.sin(ang_rf)))

        # Rising flank (right-hand side of tooth when looking outward from -psi -> +psi)
        for rv, pv in zip(r_vals, psi_vals):
            ang = c_ang - pv
            pts.append((float(rv) * math.cos(ang), float(rv) * math.sin(ang)))

        # Tip arc midpoint
        pts.append((r_a * math.cos(c_ang), r_a * math.sin(c_ang)))

        # Falling flank (from tip down to root on +psi side)
        for rv, pv in zip(r_vals[::-1], psi_vals[::-1]):
            ang = c_ang + pv
            pts.append((float(rv) * math.cos(ang), float(rv) * math.sin(ang)))

        if r_f < r_b:
            ang_rf2 = c_ang + psi_vals[0]
            pts.append((r_f * math.cos(ang_rf2), r_f * math.sin(ang_rf2)))

        ang_root_end = c_ang + 0.5 * tooth_pitch - 0.25 * (0.5 * tooth_pitch - psi_vals[0])
        pts.append((r_f * math.cos(ang_root_end), r_f * math.sin(ang_root_end)))

    return np.asarray(pts, dtype=np.float64)


def generate_internal_ring_polygon(
    z_teeth: int,
    module_mm: float,
    pressure_angle_deg: float = 20.0,
    n_inv_pts: int = 7,
    backlash_frac: float = 0.06,
) -> np.ndarray:
    """
    Generates exact closed inner boundary polygon vertices (N, 2) in mm for an internal
    involute ring gear centered at (0, 0), with inward tooth #0 centered at theta = 0.0 rad.
    Note: For internal gears, tooth half-thickness INCREASES radially outward toward r_f.
    """
    alpha = math.radians(pressure_angle_deg)
    r_p = 0.5 * module_mm * float(z_teeth)
    r_b = r_p * math.cos(alpha)
    r_a = max(r_b + 0.1 * module_mm, r_p - module_mm)  # Inner tip radius (inside pitch circle)
    r_f = r_p + 1.25 * module_mm  # Outer root radius (outside pitch circle)

    inv_alpha = _involute(alpha)
    psi_p = (math.pi / (2.0 * float(z_teeth))) * (1.0 - backlash_frac)

    r_vals = np.linspace(r_a, r_f, n_inv_pts)
    psi_vals = np.empty_like(r_vals)
    for i, r_val in enumerate(r_vals):
        cos_phi = max(-1.0, min(1.0, r_b / float(r_val)))
        phi = math.acos(cos_phi)
        # Internal tooth: half-width increases as r increases toward root
        psi_vals[i] = max(0.0005, psi_p - inv_alpha + _involute(phi))

    pts: List[Tuple[float, float]] = []
    tooth_pitch = 2.0 * math.pi / float(z_teeth)

    for k in range(z_teeth):
        c_ang = k * tooth_pitch
        # Outer root valley approach
        ang_root_start = c_ang - 0.5 * tooth_pitch + 0.25 * (0.5 * tooth_pitch - psi_vals[-1])
        pts.append((r_f * math.cos(ang_root_start), r_f * math.sin(ang_root_start)))

        # Downward flank from root (r_f) inward to tip (r_a) on -psi side
        for rv, pv in zip(r_vals[::-1], psi_vals[::-1]):
            ang = c_ang - pv
            pts.append((float(rv) * math.cos(ang), float(rv) * math.sin(ang)))

        # Inner tooth tip midpoint
        pts.append((r_a * math.cos(c_ang), r_a * math.sin(c_ang)))

        # Upward flank from tip (r_a) outward to root (r_f) on +psi side
        for rv, pv in zip(r_vals, psi_vals):
            ang = c_ang + pv
            pts.append((float(rv) * math.cos(ang), float(rv) * math.sin(ang)))

        ang_root_end = c_ang + 0.5 * tooth_pitch - 0.25 * (0.5 * tooth_pitch - psi_vals[-1])
        pts.append((r_f * math.cos(ang_root_end), r_f * math.sin(ang_root_end)))

    return np.asarray(pts, dtype=np.float64)


def generate_carrier_spider_polygon(
    center_dist_mm: float,
    arm_width_mm: float = 13.0,
    hub_radius_mm: float = 16.0,
    n_planets: int = 3,
    pts_per_arc: int = 12,
) -> np.ndarray:
    """
    Generates a smooth symmetric tri-arm carrier spider contour (N, 2) in mm connecting the
    central axis to each planet pin journal at center_dist_mm.
    """
    r_tip = center_dist_mm + 0.5 * arm_width_mm
    half_arm = 0.5 * arm_width_mm
    all_pts: List[Tuple[float, float]] = []

    for k in range(n_planets):
        ang_k = k * (2.0 * math.pi / float(n_planets))
        ang_next = (k + 1) * (2.0 * math.pi / float(n_planets))

        # Arm tip arc around planet journal
        tip_cx = center_dist_mm * math.cos(ang_k)
        tip_cy = center_dist_mm * math.sin(ang_k)
        for j in range(pts_per_arc):
            a = (ang_k - 0.5 * math.pi) + (j / float(pts_per_arc - 1)) * math.pi
            all_pts.append((tip_cx + half_arm * math.cos(a), tip_cy + half_arm * math.sin(a)))

        # Smooth fillet back into central hub arc to next arm
        ang_hub_start = ang_k + math.asin(min(0.95, half_arm / max(hub_radius_mm, half_arm + 1.0)))
        ang_hub_end = ang_next - math.asin(min(0.95, half_arm / max(hub_radius_mm, half_arm + 1.0)))
        for j in range(pts_per_arc):
            u = j / float(pts_per_arc - 1)
            a = ang_hub_start + u * (ang_hub_end - ang_hub_start)
            all_pts.append((hub_radius_mm * math.cos(a), hub_radius_mm * math.sin(a)))

    return np.asarray(all_pts, dtype=np.float64)
