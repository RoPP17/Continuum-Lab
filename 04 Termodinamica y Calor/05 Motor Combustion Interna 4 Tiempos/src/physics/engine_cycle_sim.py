"""
Continuum Lab - Thermodynamics & Internal Combustion Module
File: src/physics/engine_cycle_sim.py

Analytical 4-Stroke Otto Cycle Thermodynamics & Exact Slider-Crank Kinematics:
  - Bore B = 86 mm, Stroke S = 86 mm (0.50 L/cyl, 2.0 L Inline-4)
  - Compression ratio r_c = 10.5, gamma = 1.35
  - Wiebe combustion heat-release model around TDC (theta = 2*pi)
  - Exact slider-crank kinematics (position, rod angle, tangential torque)
"""

from dataclasses import dataclass
import math
from typing import Dict, Tuple
import numpy as np


@dataclass(frozen=True)
class EngineParameters:
    bore_m: float = 0.086
    stroke_m: float = 0.086
    rod_length_m: float = 0.144
    compression_ratio: float = 10.5
    gamma: float = 1.35
    p_atm_pa: float = 101_325.0
    t_intake_k: float = 310.0
    q_comb_j_per_cycle: float = 1_350.0  # Fuel energy per cylinder cycle
    n_cylinders: int = 4

    @property
    def crank_radius_m(self) -> float:
        return 0.5 * self.stroke_m

    @property
    def rod_ratio(self) -> float:
        return self.crank_radius_m / self.rod_length_m

    @property
    def piston_area_m2(self) -> float:
        return math.pi * (0.5 * self.bore_m) ** 2

    @property
    def swept_volume_m3(self) -> float:
        return self.piston_area_m2 * self.stroke_m

    @property
    def clearance_volume_m3(self) -> float:
        return self.swept_volume_m3 / (self.compression_ratio - 1.0)

    @property
    def ideal_otto_efficiency(self) -> float:
        return 1.0 - (self.compression_ratio ** (1.0 - self.gamma))


def slider_crank_kinematics(theta_rad: float, params: EngineParameters) -> Tuple[float, float, float]:
    """
    Returns (piston_disp_from_tdc_m, rod_angle_phi_rad, crank_lever_arm_m)
    for crank angle theta_rad where theta = 0 is TDC.
    """
    r = params.crank_radius_m
    lam = params.rod_ratio
    sin_t = math.sin(theta_rad)
    cos_t = math.cos(theta_rad)
    under_sqrt = max(1e-8, 1.0 - (lam * sin_t) ** 2)
    sqrt_term = math.sqrt(under_sqrt)

    disp = r * (1.0 - cos_t) + params.rod_length_m * (1.0 - sqrt_term)
    phi = math.asin(max(-0.99, min(0.99, lam * sin_t)))
    # Effective torque arm for downward piston force: r * sin(theta + phi) / cos(phi)
    torque_factor = r * math.sin(theta_rad + phi) / max(0.2, math.cos(phi))
    return disp, phi, torque_factor


def evaluate_four_stroke_state(cycle_angle_rad: float, params: EngineParameters) -> Dict[str, float]:
    """
    Evaluates exact 4-stroke cycle state for theta_cycle in [0, 4*pi):
      [0, pi):      Intake stroke
      [pi, 2*pi):   Compression stroke
      [2*pi, 3*pi): Power / Expansion stroke (combustion at 2*pi)
      [3*pi, 4*pi): Exhaust stroke
    """
    th = cycle_angle_rad % (4.0 * math.pi)
    disp, phi, torque_factor = slider_crank_kinematics(th, params)

    v_c = params.clearance_volume_m3
    v_d = params.swept_volume_m3
    v_max = v_c + v_d
    vol = v_c + params.piston_area_m2 * disp

    intake_valve = 0.0
    exhaust_valve = 0.0
    spark_intensity = 0.0
    flame_progress = 0.0

    # Reference compression end state at TDC (theta = 2*pi)
    p_comp_tdc = params.p_atm_pa * (params.compression_ratio ** params.gamma)
    t_comp_tdc = params.t_intake_k * (params.compression_ratio ** (params.gamma - 1.0))

    # Adiabatic combustion temperature rise estimate (Cv-weighted real cycle factor)
    delta_t_comb = 1_920.0
    p_peak_ref = p_comp_tdc * ((t_comp_tdc + delta_t_comb) / t_comp_tdc)

    if th < math.pi:
        # 1. INTAKE
        stroke_idx = 0
        intake_valve = math.sin(th) ** 1.4
        p_pa = params.p_atm_pa * (0.92 + 0.08 * math.cos(th) ** 2)
        t_k = params.t_intake_k
    elif th < 2.0 * math.pi:
        # 2. COMPRESSION (with slight ignition advance spark near 2*pi)
        stroke_idx = 1
        ratio = v_max / vol
        p_pa = params.p_atm_pa * (ratio ** params.gamma)
        t_k = params.t_intake_k * (ratio ** (params.gamma - 1.0))
        if th > 2.0 * math.pi - 0.22:
            spark_intensity = (th - (2.0 * math.pi - 0.22)) / 0.22
    elif th < 3.0 * math.pi:
        # 3. POWER / EXPANSION (Wiebe burn over ~0.48 rad after TDC)
        stroke_idx = 2
        d_th = th - 2.0 * math.pi
        burn_dur = 0.52
        if d_th < 0.20:
            spark_intensity = max(spark_intensity, 1.0 - d_th / 0.20)
        tau_burn = min(1.0, d_th / burn_dur)
        xb = 1.0 - math.exp(-5.0 * (tau_burn ** 2.6))
        flame_progress = xb

        ratio_exp = v_c / vol
        p_motored = p_comp_tdc * (ratio_exp ** params.gamma)
        p_fired = p_peak_ref * (ratio_exp ** params.gamma)
        p_pa = (1.0 - xb) * p_motored + xb * p_fired

        t_motored = t_comp_tdc * (ratio_exp ** (params.gamma - 1.0))
        t_fired = (t_comp_tdc + delta_t_comb) * (ratio_exp ** (params.gamma - 1.0))
        t_k = (1.0 - xb) * t_motored + xb * t_fired
    else:
        # 4. EXHAUST
        stroke_idx = 3
        d_ex = th - 3.0 * math.pi
        exhaust_valve = math.sin(d_ex) ** 1.4
        blowdown = math.exp(-d_ex / 0.35)
        p_end_exp = p_peak_ref * ((1.0 / params.compression_ratio) ** params.gamma)
        p_pa = params.p_atm_pa * 1.06 + (p_end_exp - params.p_atm_pa * 1.06) * blowdown
        t_k = 860.0 - 190.0 * (d_ex / math.pi)

    f_gas_n = (p_pa - params.p_atm_pa) * params.piston_area_m2
    torque_nm = f_gas_n * torque_factor

    return {
        "theta_rad": th,
        "stroke_idx": float(stroke_idx),
        "piston_disp_m": disp,
        "piston_norm": disp / params.stroke_m,  # 0 at TDC, 1 at BDC
        "rod_angle_rad": phi,
        "volume_l": vol * 1000.0,
        "pressure_mpa": p_pa / 1e6,
        "temperature_k": t_k,
        "force_kn": f_gas_n / 1000.0,
        "torque_nm": torque_nm,
        "intake_valve": intake_valve,
        "exhaust_valve": exhaust_valve,
        "spark_intensity": spark_intensity,
        "flame_progress": flame_progress,
    }


def generate_pv_curve(params: EngineParameters, n_points: int = 360) -> Tuple[np.ndarray, np.ndarray]:
    """Generates closed 4-stroke p-V indicator loop (volume in L, pressure in MPa)."""
    thetas = np.linspace(0.0, 4.0 * math.pi, num=n_points, endpoint=False)
    vols = np.zeros(n_points, dtype=np.float64)
    pressures = np.zeros(n_points, dtype=np.float64)
    for i, th in enumerate(thetas):
        st = evaluate_four_stroke_state(float(th), params)
        vols[i] = st["volume_l"]
        pressures[i] = st["pressure_mpa"]
    return vols, pressures
