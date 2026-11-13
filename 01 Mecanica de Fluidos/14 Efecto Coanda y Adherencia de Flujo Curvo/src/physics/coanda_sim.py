"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Coandă y Adherencia de Flujo Curvo
Physical Model & Curved Wall Jet Dynamics
File: src/physics/coanda_sim.py

Rigorous Fluid Mechanics Model based on:
  - Curvilinear boundary layer equations (Navier-Stokes normal momentum balance)
  - Centrifugal pressure gradient across curved streamlines: dp/dn = rho * u^2 / R(s)
  - Subambient suction pocket: Delta p_wall = -int_0^inf (rho * u^2 / (R + n)) dn < 0
  - Curved turbulent wall jet growth & velocity decay (Newman 1961 / Glauert 1956)
  - Control volume momentum deflection & reaction aerodynamic forces (Lift & Drag)
"""

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple, Any
import numpy as np


@dataclass
class CoandaParameters:
    # Cylinder obstacle geometry
    cylinder_radius: float = 0.120      # m (R = 120 mm)
    slot_height: float = 0.015          # m (b_0 = 15 mm, b_0 / R = 0.125)
    span_width: float = 1.000           # m (unit span W = 1.0 m)

    # Inflow Jet Conditions (Air at 20 deg C, 1 atm)
    u_0: float = 32.50                  # m/s (Inflow jet core velocity)
    rho: float = 1.204                  # kg/m^3 (Air density)
    nu: float = 1.511e-5                # m^2/s (Kinematic viscosity)
    p_inf: float = 101325.0             # Pa (Ambient atmospheric pressure)

    # Jet spreading and decay constants for convex walls
    c_b: float = 0.095                  # Jet spreading rate db/ds
    c_u: float = 0.075                  # Velocity decay factor
    max_deflection_deg: float = 84.5    # deg (Separation angle theta_sep)


class CoandaSim:
    """
    Solves the coupled kinematics, pressure depression, and aerodynamic forces
    for a high-speed fluid jet adhering to a convex curved cylinder via the Coandă effect.
    """

    def __init__(self, params: CoandaParameters = None):
        self.p = params or CoandaParameters()
        self.r = self.p.cylinder_radius
        self.b_0 = self.p.slot_height
        self.u_0 = self.p.u_0
        self.rho = self.p.rho
        self.nu = self.p.nu

        # Reynolds number based on jet slot height
        self.re_b0 = (self.u_0 * self.b_0) / self.nu

        # Mass flow rate per unit span: m_dot = rho * b_0 * W * u_0
        self.m_dot = self.rho * self.b_0 * self.p.span_width * self.u_0

        # Characteristic subambient pressure depression at nozzle exit
        self.delta_p_char = (self.rho * (self.u_0 ** 2) * self.b_0) / self.r

    def get_jet_properties(self, theta_rad: float) -> Dict[str, float]:
        """
        Calculates local jet thickness, maximum velocity, and suction pressure at angle theta.
        """
        s = self.r * theta_rad  # Arc length along cylinder surface

        # Jet width growth due to turbulent entrainment
        b_s = self.b_0 * (1.0 + self.p.c_b * (s / self.b_0))

        # Maximum velocity decay by momentum balance
        u_m = self.u_0 / math.sqrt(1.0 + self.p.c_u * (s / self.b_0))

        # Wall pressure depression from centrifugal equilibrium:
        # dp/dn = rho * u^2 / (R + n) => Delta p_wall = - integral rho * u^2 / (R + n) dn
        # Using self-similar profile u(n) = u_m * (n/b)^(1/7) * exp(-0.693 * (n/b)^2)
        # Analytical integration gives: Delta p_wall = - alpha * rho * u_m^2 * (b_s / R)
        alpha_coeff = 0.885
        delta_p_wall = - alpha_coeff * self.rho * (u_m ** 2) * (b_s / self.r)
        p_wall = self.p.p_inf + delta_p_wall

        # Local pressure coefficient: C_p = (p_wall - p_inf) / (0.5 * rho * u_0^2)
        q_0 = 0.5 * self.rho * (self.u_0 ** 2)
        c_p = delta_p_wall / q_0

        return {
            "theta_rad": theta_rad,
            "theta_deg": math.degrees(theta_rad),
            "s_m": s,
            "b_s": b_s,
            "u_m": u_m,
            "delta_p_wall": delta_p_wall,
            "p_wall": p_wall,
            "c_p": c_p
        }

    def get_state_at_time(self, t: float, period: float = 16.0) -> Dict[str, Any]:
        """
        Returns dynamic state at time t in [0, period] for the 16.0s video sequence.
        Transitions smoothly from straight jet nucleation to full conformal adherence.
        """
        t_norm = (t % period) / period  # [0.0, 1.0]

        # Deflection angle development:
        # 0.0 - 0.25 (0-4s): Straight jet to initial suction adherence (10 deg -> 45 deg)
        # 0.25 - 0.50 (4-8s): Full roll-up adherence (45 deg -> 84.5 deg)
        # 0.50 - 0.85 (8-13.6s): Stable maximum adherence with gentle aerodynamic oscillation
        # 0.85 - 1.00 (13.6-16s): Seamless cyclic loop transition
        if t_norm < 0.25:
            xi = t_norm / 0.25
            s_curve = 0.5 * (1.0 - math.cos(math.pi * xi))
            theta_deg = 5.0 + 40.0 * s_curve
        elif t_norm < 0.55:
            xi = (t_norm - 0.25) / 0.30
            s_curve = 0.5 * (1.0 - math.cos(math.pi * xi))
            theta_deg = 45.0 + 39.5 * s_curve
        elif t_norm < 0.88:
            # Steady peak deflection with micro-turbulence breathing (+- 1.2 deg)
            micro_osc = 1.2 * math.sin(2.0 * math.pi * 3.5 * t)
            theta_deg = self.p.max_deflection_deg + micro_osc
        else:
            xi = (t_norm - 0.88) / 0.12
            s_curve = 0.5 * (1.0 - math.cos(math.pi * xi))
            theta_deg = self.p.max_deflection_deg * (1.0 - s_curve) + 5.0 * s_curve

        theta_rad = math.radians(theta_deg)
        jet_props = self.get_jet_properties(theta_rad * 0.5)

        # Suction peak at mid-curvature
        peak_props = self.get_jet_properties(theta_rad * 0.40)

        # Control Volume Aerodynamic Forces (Integrated Wall Suction + Momentum Deflection):
        # Exit jet velocity magnitude
        u_exit = self.get_jet_properties(theta_rad)["u_m"]
        f_suct_lift = abs(peak_props["delta_p_wall"]) * self.r * math.sin(theta_rad) * 0.45
        f_suct_drag = abs(peak_props["delta_p_wall"]) * self.r * (1.0 - math.cos(theta_rad)) * 0.45

        f_lift = f_suct_lift + self.m_dot * u_exit * math.sin(theta_rad)
        f_drag = f_suct_drag + self.m_dot * (self.u_0 - u_exit * math.cos(theta_rad))
        c_l = f_lift / (0.5 * self.rho * (self.u_0 ** 2) * (2.0 * self.r * self.p.span_width))

        return {
            "time": t,
            "theta_deg": theta_deg,
            "theta_rad": theta_rad,
            "u_0": self.u_0,
            "u_exit": u_exit,
            "b_0": self.b_0,
            "b_exit": self.get_jet_properties(theta_rad)["b_s"],
            "delta_p_peak": peak_props["delta_p_wall"],
            "c_p_peak": peak_props["c_p"],
            "f_lift": f_lift,
            "f_drag": f_drag,
            "c_l": c_l,
            "re_b0": self.re_b0,
            "m_dot": self.m_dot
        }

    def compute_streamline(self, n_offset: float, theta_max_rad: float, num_pts: int = 100) -> List[Tuple[float, float, float]]:
        """
        Computes 2D physical coordinates (x, y, u_mag) of a streamline at normal offset n_offset from wall.
        Coordinate system: Cylinder centered at (0, 0), top apex at (0, R).
        Jet enters horizontally from x = -0.35m towards x = 0 at y = R + n_offset.
        """
        points = []

        # Inflow straight section (x from -0.35 to 0)
        num_straight = int(num_pts * 0.35)
        for x in np.linspace(-0.35, 0.0, num_straight):
            y = self.r + n_offset
            points.append((float(x), float(y), self.u_0))

        # Curved attached section around cylinder
        num_curved = num_pts - num_straight
        for th in np.linspace(0.0, theta_max_rad, num_curved):
            # Angle 0 is at apex (x = 0, y = R)
            # Angle rotates clockwise: theta = 0 => (0, R), theta = pi/2 => (R, 0)
            r_curr = self.r + n_offset
            x = r_curr * math.sin(th)
            y = r_curr * math.cos(th)
            props = self.get_jet_properties(th)
            # Velocity at offset n: u(n) = u_m * (n/b)^(1/7) * exp(-0.693*(n/b)^2)
            eta = n_offset / max(props["b_s"], 1e-4)
            u_mag = props["u_m"] * (eta ** (1.0 / 7.0)) * math.exp(-0.693 * (eta ** 2))
            points.append((float(x), float(y), float(u_mag)))

        # Exhaust straight tangent section after detachment
        tangent_x = math.cos(theta_max_rad)
        tangent_y = -math.sin(theta_max_rad)
        last_x, last_y, last_u = points[-1]
        for dist in np.linspace(0.01, 0.28, 25):
            x = last_x + dist * tangent_x
            y = last_y + dist * tangent_y
            points.append((float(x), float(y), last_u * 0.95))

        return points

    def compute_pressure_field_grid(
        self,
        grid_x: np.ndarray,
        grid_y: np.ndarray,
        theta_deflection_rad: float
    ) -> np.ndarray:
        """
        Computes 2D relative pressure field Delta p(x, y) = p(x, y) - p_inf in Pa.
        Creates the distinctive subambient suction depression pocket between jet and cylinder.
        """
        # Distance from cylinder center
        r_dist = np.sqrt(grid_x ** 2 + grid_y ** 2)
        angle_rad = np.arctan2(grid_x, grid_y)  # 0 at top apex (+Y), positive clockwise towards +X

        # Mask inside cylinder
        solid_mask = (r_dist < self.r)

        # Jet normal distance from cylinder surface
        n_dist = r_dist - self.r

        # Angular mask: active between apex (0) and detachment (theta_deflection_rad)
        angle_weight = np.clip(1.0 - (angle_rad - theta_deflection_rad) / 0.35, 0.0, 1.0)
        angle_weight[angle_rad < -0.05] = 0.0

        # Radial decay of suction depression
        # Delta p is maximum near wall (n_dist ~ 0.2 * b_0) and decays towards p_inf as n_dist >> b_0
        props = self.get_jet_properties(theta_deflection_rad * 0.5)
        b_eff = props["b_s"]
        radial_shape = np.exp(-((n_dist - 0.003) / (b_eff * 1.5)) ** 2)
        radial_shape[n_dist < 0] = 0.0

        suction_p = props["delta_p_wall"] * radial_shape * angle_weight

        # Also account for straight inflow section before apex
        inflow_mask = (grid_x < 0) & (grid_x > -0.35) & (grid_y >= self.r) & (grid_y <= self.r + self.b_0 * 1.8)
        inflow_decay = np.exp(-((grid_y - (self.r + self.b_0 * 0.5)) / (self.b_0 * 0.8)) ** 2)
        inflow_suction = -0.35 * self.delta_p_char * inflow_decay * (grid_x > -0.15)
        suction_p[inflow_mask] += inflow_suction[inflow_mask]

        suction_p[solid_mask] = 0.0
        return suction_p
