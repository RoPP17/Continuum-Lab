"""
Continuum Lab — Manual Transmission & Brass Cone Synchromesh Physics
Module: src/physics/synchromesh_sim.py

Analytical + RK4 rotational synchronization dynamics for a 5-speed constant-mesh
manual gearbox with brass blocker-ring baulk mechanism:
  - Constant-mesh gear ratios & output/free-gear speed mismatch
  - 7-degree tapered brass-on-steel cone clutch wedge amplification (1 / sin alpha)
  - Non-self-locking safety condition (mu_cone < tan alpha)
  - Blocker-ring chamfer indexing torque vs cone friction baulk inequality
  - 4th-order Runge-Kutta (RK4) synchronization integration with 2 ms axial ramp-in
  - Worn-cone baulk failure (dog-tooth clash) vs heel-toe rev-matched downshift energy
"""

from dataclasses import dataclass
import math
from typing import Any, Dict, List

import numpy as np


@dataclass(frozen=True)
class SynchroParams:
    # Constant-mesh 5-speed gear ratios
    i1: float = 3.16
    i2: float = 2.05
    i3: float = 1.38
    i4: float = 1.00
    i5: float = 0.78

    # Upshift operating point (2nd -> 3rd at 4,000 RPM)
    n_in_rpm: float = 4000.0
    j_in_kgm2: float = 0.0042       # Reflected input shaft + clutch disc inertia
    b_oil_nms: float = 0.0008       # Viscous oil drag coefficient (N*m*s/rad)

    # Synchromesh cone & driver lever geometry
    f_hand_n: float = 45.0          # Driver hand force on shift knob (N)
    lever_ratio: float = 4.0        # Mechanical shifter + fork leverage
    cone_angle_deg: float = 7.0     # Tapered cone half-angle alpha (deg)
    r_cone_m: float = 0.034         # Mean friction cone radius (m)
    mu_cone: float = 0.11           # Healthy brass-on-steel lubricated friction
    mu_cone_worn: float = 0.055     # Worn/glazed brass cone friction

    # Blocker ring chamfer geometry
    r_baulk_m: float = 0.040        # Blocker ring & dog teeth pitch radius (m)
    chamfer_angle_deg: float = 55.0 # Half-angle of 110-deg pointed dog chamfer (deg)
    mu_baulk: float = 0.08          # Chamfer steel-on-brass friction

    # Downshift & rev-match benchmark (4th -> 2nd at 6,000 RPM target in 2nd)
    downshift_target_2nd_rpm: float = 6000.0
    revmatch_residual_rpm: float = 80.0

    @property
    def f_axial_n(self) -> float:
        return self.f_hand_n * self.lever_ratio

    @property
    def cone_alpha_rad(self) -> float:
        return math.radians(self.cone_angle_deg)

    @property
    def chamfer_phi_rad(self) -> float:
        return math.radians(self.chamfer_angle_deg)

    @property
    def wedge_gain(self) -> float:
        return 1.0 / math.sin(self.cone_alpha_rad)

    @property
    def j_eff_3rd(self) -> float:
        return self.j_in_kgm2 * (self.i3 ** 2)

    @property
    def j_eff_2nd(self) -> float:
        return self.j_in_kgm2 * (self.i2 ** 2)


def cone_friction_torque_nm(
    f_axial_n: float,
    mu_c: float | None = None,
    p: SynchroParams | None = None,
) -> float:
    """Tapered friction cone synchronizing torque: T_c = mu_c * F_a * r_c / sin(alpha)."""
    prm = p or SynchroParams()
    mu = prm.mu_cone if mu_c is None else float(mu_c)
    return float(mu * f_axial_n * prm.r_cone_m / math.sin(prm.cone_alpha_rad))


def baulk_index_torque_nm(
    f_axial_n: float,
    p: SynchroParams | None = None,
) -> float:
    """Blocker-ring chamfer indexing torque attempting to push the ring aside."""
    prm = p or SynchroParams()
    tan_phi = math.tan(prm.chamfer_phi_rad)
    num = 1.0 - prm.mu_baulk * tan_phi
    den = tan_phi + prm.mu_baulk
    return float(max(0.0, f_axial_n * prm.r_baulk_m * (num / den)))


def baulk_safety_factor(
    mu_c: float | None = None,
    p: SynchroParams | None = None,
) -> float:
    """Baulking ratio S_B = T_c / T_I (> 1.0 blocks sleeve safely, < 1.0 grinds)."""
    prm = p or SynchroParams()
    t_c = cone_friction_torque_nm(prm.f_axial_n, mu_c=mu_c, p=prm)
    t_i = baulk_index_torque_nm(prm.f_axial_n, p=prm)
    return float(t_c / max(1e-9, t_i))


def is_self_locking(
    mu_c: float | None = None,
    p: SynchroParams | None = None,
) -> bool:
    """Returns True if cone friction coefficient >= tan(alpha) (sticking risk)."""
    prm = p or SynchroParams()
    mu = prm.mu_cone if mu_c is None else float(mu_c)
    return bool(mu >= math.tan(prm.cone_alpha_rad))


def simulate_synchro_shift(
    p: SynchroParams | None = None,
    dt: float = 0.0005,
    t_end: float = 0.24,
    ramp_s: float = 0.002,
    mu_c: float | None = None,
) -> Dict[str, Any]:
    """
    Integrates 2nd -> 3rd gear synchronization using 4th-order Runge-Kutta (RK4):
      J_eff,3 * d(delta_omega)/dt = -sign(delta_omega) * T_c(t) - b_oil * delta_omega
    Includes a smooth 2 ms driver axial force ramp-in and clean lock-up transition.
    """
    prm = p or SynchroParams()
    mu = prm.mu_cone if mu_c is None else float(mu_c)
    rpm_to_rad = 2.0 * math.pi / 60.0
    rad_to_rpm = 60.0 / (2.0 * math.pi)

    omega_in_0 = prm.n_in_rpm * rpm_to_rad
    omega_out = omega_in_0 / prm.i2
    omega_g3_0 = omega_in_0 / prm.i3
    dw_0 = omega_g3_0 - omega_out

    t_c_max = cone_friction_torque_nm(prm.f_axial_n, mu_c=mu, p=prm)
    j_eff = prm.j_eff_3rd

    n_steps = int(round(t_end / dt)) + 1
    t_arr = np.zeros(n_steps, dtype=np.float64)
    dw_arr = np.zeros(n_steps, dtype=np.float64)
    omega_g3_rpm_arr = np.zeros(n_steps, dtype=np.float64)
    omega_out_rpm_arr = np.zeros(n_steps, dtype=np.float64)
    omega_in_rpm_arr = np.zeros(n_steps, dtype=np.float64)
    tc_arr = np.zeros(n_steps, dtype=np.float64)
    power_arr = np.zeros(n_steps, dtype=np.float64)
    energy_arr = np.zeros(n_steps, dtype=np.float64)
    phase_list: List[str] = []

    def _axial_scale(t_cur: float) -> float:
        if ramp_s <= 0.0 or t_cur >= ramp_s:
            return 1.0
        u = max(0.0, t_cur / ramp_s)
        return 0.5 * (1.0 - math.cos(math.pi * u))

    def _deriv(t_cur: float, dw_val: float) -> float:
        if abs(dw_val) <= 0.05:
            return 0.0
        sign_dw = 1.0 if dw_val > 0.0 else -1.0
        tc_cur = t_c_max * _axial_scale(t_cur)
        return (-sign_dw * tc_cur - prm.b_oil_nms * dw_val) / j_eff

    dw = dw_0
    e_cum = 0.0
    t_sync_s = t_end
    locked = False
    lock_hold_end_s = None

    for i in range(n_steps):
        t_cur = i * dt
        if not locked and abs(dw) <= 0.10:
            dw = 0.0
            locked = True
            t_sync_s = t_cur
            lock_hold_end_s = t_cur + 0.012

        tc_now = 0.0 if locked else t_c_max * _axial_scale(t_cur)
        p_now = abs(tc_now * dw) if not locked else 0.0
        if i > 0:
            e_cum += 0.5 * (p_now + power_arr[i - 1]) * dt

        omega_g3 = omega_out + dw
        omega_in = omega_g3 * prm.i3

        t_arr[i] = t_cur
        dw_arr[i] = dw
        omega_g3_rpm_arr[i] = omega_g3 * rad_to_rpm
        omega_out_rpm_arr[i] = omega_out * rad_to_rpm
        omega_in_rpm_arr[i] = omega_in * rad_to_rpm
        tc_arr[i] = tc_now
        power_arr[i] = p_now
        energy_arr[i] = e_cum

        if not locked:
            phase_list.append("baulking")
        elif lock_hold_end_s is not None and t_cur <= lock_hold_end_s:
            phase_list.append("indexing")
        else:
            phase_list.append("locked")

        if i < n_steps - 1 and not locked:
            k1 = _deriv(t_cur, dw)
            k2 = _deriv(t_cur + 0.5 * dt, dw + 0.5 * dt * k1)
            k3 = _deriv(t_cur + 0.5 * dt, dw + 0.5 * dt * k2)
            k4 = _deriv(t_cur + dt, dw + dt * k3)
            dw_next = dw + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            if dw * dw_next <= 0.0:
                # Exact linear sub-step crossing time
                frac = abs(dw) / max(1e-12, abs(dw) + abs(dw_next))
                t_sync_s = t_cur + frac * dt
                dw = 0.0
                locked = True
                lock_hold_end_s = t_sync_s + 0.012
            else:
                dw = dw_next

    return {
        "t": t_arr,
        "delta_omega_rad_s": dw_arr,
        "omega_gear_rpm": omega_g3_rpm_arr,
        "omega_out_rpm": omega_out_rpm_arr,
        "omega_in_rpm": omega_in_rpm_arr,
        "torque_cone_nm": tc_arr,
        "power_w": power_arr,
        "energy_j": energy_arr,
        "sleeve_phase": phase_list,
        "t_sync_s": float(t_sync_s),
    }


def compute_synchromesh_summary(p: SynchroParams | None = None) -> Dict[str, Any]:
    """Computes complete analytical + RK4 metrics for rendering, tests, and publishing."""
    prm = p or SynchroParams()
    rpm_to_rad = 2.0 * math.pi / 60.0
    rad_to_rpm = 60.0 / (2.0 * math.pi)

    omega_in_0 = prm.n_in_rpm * rpm_to_rad
    omega_out = omega_in_0 / prm.i2
    omega_g3 = omega_in_0 / prm.i3
    dw_0 = omega_g3 - omega_out

    n_out_rpm = omega_out * rad_to_rpm
    n_g3_rpm = omega_g3 * rad_to_rpm
    delta_n_rpm = dw_0 * rad_to_rpm
    n_in_after_rpm = n_out_rpm * prm.i3
    delta_n_in_rpm = prm.n_in_rpm - n_in_after_rpm

    t_cone_nm = cone_friction_torque_nm(prm.f_axial_n, mu_c=prm.mu_cone, p=prm)
    t_index_nm = baulk_index_torque_nm(prm.f_axial_n, p=prm)
    sb_healthy = baulk_safety_factor(mu_c=prm.mu_cone, p=prm)

    t_cone_worn_nm = cone_friction_torque_nm(prm.f_axial_n, mu_c=prm.mu_cone_worn, p=prm)
    sb_worn = baulk_safety_factor(mu_c=prm.mu_cone_worn, p=prm)

    v_tip_grind_m_s = abs(dw_0) * prm.r_baulk_m

    traj = simulate_synchro_shift(prm)
    t_sync_ms = traj["t_sync_s"] * 1000.0
    t_sync_analytical_ms = (prm.j_eff_3rd * abs(dw_0) / t_cone_nm) * 1000.0
    p_peak_w = float(np.max(traj["power_w"]))
    e_sync_j = float(traj["energy_j"][-1])

    # Aggressive downshift (4th -> 2nd at 6,000 RPM target in 2nd) vs rev-matched shift
    omega_out_down = (prm.downshift_target_2nd_rpm * rpm_to_rad) / prm.i2
    omega_in_4th = omega_out_down * prm.i4
    omega_g2_from_4th = omega_in_4th / prm.i2
    dw_down = abs(omega_out_down - omega_g2_from_4th)
    e_downshift_j = 0.5 * prm.j_eff_2nd * (dw_down ** 2)

    dw_revmatch = prm.revmatch_residual_rpm * rpm_to_rad
    e_revmatch_j = 0.5 * prm.j_eff_2nd * (dw_revmatch ** 2)
    t_revmatch_ms = (prm.j_eff_2nd * dw_revmatch / t_cone_nm) * 1000.0
    revmatch_heat_reduction_pct = 100.0 * (1.0 - e_revmatch_j / max(1e-9, e_downshift_j))

    return {
        "n_in_rpm": float(prm.n_in_rpm),
        "n_out_rpm": float(n_out_rpm),
        "n_g3_rpm": float(n_g3_rpm),
        "delta_n_rpm": float(delta_n_rpm),
        "n_in_after_rpm": float(n_in_after_rpm),
        "delta_n_in_rpm": float(delta_n_in_rpm),
        "f_axial_n": float(prm.f_axial_n),
        "wedge_gain": float(prm.wedge_gain),
        "tan_alpha": float(math.tan(prm.cone_alpha_rad)),
        "self_locking_healthy": is_self_locking(prm.mu_cone, prm),
        "t_cone_nm": float(t_cone_nm),
        "t_index_nm": float(t_index_nm),
        "baulk_sf": float(sb_healthy),
        "t_cone_worn_nm": float(t_cone_worn_nm),
        "baulk_sf_worn": float(sb_worn),
        "v_tip_grind_m_s": float(v_tip_grind_m_s),
        "j_eff_3rd": float(prm.j_eff_3rd),
        "t_sync_ms": float(t_sync_ms),
        "t_sync_analytical_ms": float(t_sync_analytical_ms),
        "p_peak_w": float(p_peak_w),
        "e_sync_j": float(e_sync_j),
        "e_downshift_j": float(e_downshift_j),
        "e_revmatch_j": float(e_revmatch_j),
        "t_revmatch_ms": float(t_revmatch_ms),
        "revmatch_heat_reduction_pct": float(revmatch_heat_reduction_pct),
        "trajectory": traj,
    }
