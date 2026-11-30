"""
Continuum Lab — Black Hole Gravitational Lensing & Photon Rings
File: src/physics/schwarzschild_geodesics.py

Exact Schwarzschild Null Geodesics (G = c = M = 1) & Relativistic Ray-Tracer:
  - Integrates d^2u/dpsi^2 + u = 3*M*u^2 via vectorized 4th-order Runge-Kutta (RK4)
  - Resolves event horizon (r_s = 2M), photon sphere (r_ph = 1.5 r_s = 3M),
    critical shadow impact parameter (b_c = 3*sqrt(3)*M = 2.5981 r_s),
    and ISCO (r_ISCO = 3 r_s = 6M, v_ISCO = 0.50 c)
  - Computes primary (n=0), secondary (n=1), and tertiary (n=2) equatorial disk crossings
  - Applies relativistic Doppler + gravitational redshift (I_obs = g^4 I_emit, T_obs ~ g T_emit)
  - Renders lensed 3D celestial starfield + background quasar Einstein ring + dual-scale HDR bloom
"""

from __future__ import annotations

import math
from typing import Optional, Tuple

import cv2
import numpy as np


# Exact Schwarzschild Dimensionless Constants (G = c = M = 1)
M_BH: float = 1.0
R_S: float = 2.0 * M_BH                          # Event horizon: r_s = 2M
R_PHOTON: float = 3.0 * M_BH                     # Photon sphere: r_ph = 1.5 r_s = 3M
B_CRIT: float = 3.0 * math.sqrt(3.0) * M_BH      # Critical shadow radius: b_c = 3*sqrt(3) M ~ 5.196152
R_ISCO: float = 6.0 * M_BH                       # Innermost stable circular orbit: r_ISCO = 3 r_s = 6M
V_ISCO_C: float = 0.50                           # Local physical orbital speed at ISCO (0.50 c)
R_CAM_DEFAULT: float = 32.0 * M_BH               # Observer camera radius


def build_blackbody_lut(n_entries: int = 256) -> np.ndarray:
    """
    Builds a cinematic Planck-inspired relativistic plasma RGB LUT (n_entries, 3) float32 in [0, 1].
    Maps normalized temperature index [0..1] from deep Doppler-redshifted ember crimson
    through glowing amber-gold to incandescent white and relativistic blue-white.
    """
    anchors = np.array([0.00, 0.18, 0.38, 0.60, 0.80, 0.93, 1.00], dtype=np.float32)
    # RGB stops tuned for Gargantua / EHT high-dynamic-range plasma aesthetics
    rgb_stops = np.array(
        [
            [0.18, 0.02, 0.01],   # Deep redshifted ember
            [0.68, 0.14, 0.03],   # Crimson plasma
            [1.00, 0.48, 0.08],   # Fiery amber
            [1.00, 0.80, 0.34],   # Radiant solar gold
            [1.00, 0.96, 0.86],   # Incandescent white-gold
            [0.86, 0.94, 1.00],   # Doppler-boosted white-cyan
            [0.58, 0.84, 1.00],   # Relativistic blue-white
        ],
        dtype=np.float32,
    )
    xs = np.linspace(0.0, 1.0, n_entries, dtype=np.float32)
    lut = np.zeros((n_entries, 3), dtype=np.float32)
    for ch in range(3):
        lut[:, ch] = np.interp(xs, anchors, rgb_stops[:, ch])
    return lut


class SchwarzschildGeodesicSolver:
    """
    Precomputes and interpolates exact Schwarzschild null geodesics in polar orbital coordinates:
        du/dpsi = w
        dw/dpsi = 3*u^2 - u
    where u = M / r and psi is the deflection sweep angle from camera (psi = 0).
    """

    def __init__(
        self,
        r_cam: float = R_CAM_DEFAULT,
        n_b_inner: int = 512,
        n_b_outer: int = 1536,
        b_max: float = 28.0,
        psi_max: float = 4.0 * math.pi,
        n_psi: int = 1600,
    ) -> None:
        self.r_cam = float(r_cam)
        self.b_max = float(b_max)
        self.psi_max = float(psi_max)
        self.n_psi = int(n_psi)
        self.dpsi = self.psi_max / float(self.n_psi)

        # Non-uniform impact parameter grid heavily clustered around b_c = 3*sqrt(3)
        s_in = np.linspace(0.0, 1.0, n_b_inner, dtype=np.float64)
        b_inner = B_CRIT - 1e-4 - (B_CRIT - 0.05) * ((1.0 - s_in) ** 2.2)

        s_out = np.linspace(0.0, 1.0, n_b_outer, dtype=np.float64)
        b_outer = B_CRIT + 1e-5 + (self.b_max - B_CRIT - 1e-5) * (s_out ** 2.6)

        self.b_grid = np.concatenate([b_inner, b_outer]).astype(np.float64)
        self.n_b = len(self.b_grid)
        self.psi_grid = np.linspace(0.0, self.psi_max, self.n_psi + 1, dtype=np.float64)

        self.u_table, self.psi_exit, self.is_captured = self._integrate_table()

    # --- Exact Analytical Schwarzschild Properties ---
    @staticmethod
    def event_horizon_radius() -> float:
        return R_S

    @staticmethod
    def photon_sphere_radius() -> float:
        return R_PHOTON

    @staticmethod
    def shadow_radius() -> float:
        return B_CRIT

    @staticmethod
    def isco_radius() -> float:
        return R_ISCO

    @staticmethod
    def isco_local_velocity() -> float:
        return V_ISCO_C

    @staticmethod
    def doppler_factor(
        r: np.ndarray | float,
        screen_x: np.ndarray | float,
        theta_0: float,
        doppler_strength: float = 1.0,
    ) -> np.ndarray | float:
        """
        Relativistic frequency shift factor g = nu_obs / nu_emit combining
        Schwarzschild gravitational redshift sqrt(1 - 3M/r) and Doppler beaming
        for prograde Keplerian disk rotation (left screen X < 0 approaches observer).
        """
        r_safe = np.maximum(r, 3.05)
        g_grav = np.sqrt(np.clip(1.0 - 3.0 / r_safe, 0.05, 1.0))
        omega = r_safe ** (-1.5)
        # Prograde disk: left side (X < 0) moves toward camera -> denom < 1 -> g_dopp > 1
        denom = np.maximum(0.32, 1.0 + doppler_strength * omega * screen_x * math.sin(theta_0))
        g_dopp = 1.0 / denom
        return (1.0 - doppler_strength) * 0.88 + doppler_strength * (g_grav * g_dopp)

    def _integrate_table(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Vectorized RK4 integration of du/dpsi = w, dw/dpsi = 3u^2 - u across all b_grid."""
        u0 = 1.0 / self.r_cam
        inv_b2 = 1.0 / (self.b_grid ** 2)
        w0_sq = np.maximum(0.0, inv_b2 - (u0 ** 2) * (1.0 - 2.0 * u0))
        u = np.full(self.n_b, u0, dtype=np.float64)
        w = np.sqrt(w0_sq)

        u_table = np.empty((self.n_b, self.n_psi + 1), dtype=np.float32)
        u_table[:, 0] = u.astype(np.float32)

        captured = np.zeros(self.n_b, dtype=bool)
        escaped = np.zeros(self.n_b, dtype=bool)
        psi_exit = np.full(self.n_b, self.psi_max, dtype=np.float64)

        h = self.dpsi
        for i in range(self.n_psi):
            active = ~(captured | escaped)
            u_prev = u.copy()

            # RK4 stages (clamped safely on inactive rays)
            u_act = np.where(active, u, 0.0)
            w_act = np.where(active, w, 0.0)

            k1_u = w_act
            k1_w = 3.0 * u_act * u_act - u_act

            u2 = u_act + 0.5 * h * k1_u
            w2 = w_act + 0.5 * h * k1_w
            k2_u = w2
            k2_w = 3.0 * u2 * u2 - u2

            u3 = u_act + 0.5 * h * k2_u
            w3 = w_act + 0.5 * h * k2_w
            k3_u = w3
            k3_w = 3.0 * u3 * u3 - u3

            u4 = u_act + h * k3_u
            w4 = w_act + h * k3_w
            k4_u = w4
            k4_w = 3.0 * u4 * u4 - u4

            u_next = np.where(active, u_act + (h / 6.0) * (k1_u + 2.0 * k2_u + 2.0 * k3_u + k4_u), u)
            w_next = np.where(active, w_act + (h / 6.0) * (k1_w + 2.0 * k2_w + 2.0 * k3_w + k4_w), w)

            newly_cap = active & (u_next >= 0.499)
            newly_esc = active & (~newly_cap) & (u_next <= 0.0)

            if np.any(newly_esc):
                # Linear interpolation for exact u = 0 exit angle
                denom = np.maximum(1e-9, u_prev[newly_esc] - u_next[newly_esc])
                frac = np.clip(u_prev[newly_esc] / denom, 0.0, 1.0)
                psi_exit[newly_esc] = (i + frac) * h

            captured |= newly_cap
            escaped |= newly_esc

            u = np.where(captured, 1.0, np.where(escaped, -1.0, u_next))
            w = np.where(captured | escaped, 0.0, w_next)
            u_table[:, i + 1] = u.astype(np.float32)

        # Rays very close to b_c that haven't escaped by psi_max are treated by orbital radius
        still_orbiting = ~(captured | escaped)
        if np.any(still_orbiting):
            captured[still_orbiting] = self.b_grid[still_orbiting] < B_CRIT

        return u_table, psi_exit.astype(np.float32), captured

    def eval_u_at_psi(self, b_arr: np.ndarray, psi_arr: np.ndarray) -> np.ndarray:
        """
        Bilinear vectorized lookup of u(b, psi) on precomputed RK4 geodesic table.
        Returns -1.0 if ray has already escaped, +1.0 if ray has been captured by horizon.
        """
        b_clamped = np.clip(b_arr, self.b_grid[0], self.b_grid[-1] - 1e-6)
        idx_b = np.searchsorted(self.b_grid, b_clamped, side="right") - 1
        idx_b = np.clip(idx_b, 0, self.n_b - 2)
        b0 = self.b_grid[idx_b]
        b1 = self.b_grid[idx_b + 1]
        tb = ((b_clamped - b0) / np.maximum(1e-9, b1 - b0)).astype(np.float32)

        psi_clamped = np.clip(psi_arr, 0.0, self.psi_max - 1e-6)
        f_psi = psi_clamped / self.dpsi
        idx_p = np.clip(f_psi.astype(np.int32), 0, self.n_psi - 1)
        tp = (f_psi - idx_p).astype(np.float32)

        u00 = self.u_table[idx_b, idx_p]
        u10 = self.u_table[idx_b + 1, idx_p]
        u01 = self.u_table[idx_b, idx_p + 1]
        u11 = self.u_table[idx_b + 1, idx_p + 1]

        # Guard against interpolating across a captured/escaped boundary
        valid = (u00 > 0.0) & (u00 < 0.495) & (u10 > 0.0) & (u10 < 0.495) & (u01 > 0.0) & (u01 < 0.495) & (u11 > 0.0) & (u11 < 0.495)
        interp = (
            (1.0 - tb) * (1.0 - tp) * u00
            + tb * (1.0 - tp) * u10
            + (1.0 - tb) * tp * u01
            + tb * tp * u11
        )
        fallback = np.where((u00 >= 0.495) | (u10 >= 0.495) | (u01 >= 0.495) | (u11 >= 0.495), 1.0, -1.0)
        return np.where(valid, interp, fallback)

    def eval_exit_psi(self, b_arr: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Returns (psi_exit, is_captured) interpolated along b_grid."""
        b_clamped = np.clip(b_arr, self.b_grid[0], self.b_grid[-1] - 1e-6)
        idx_b = np.clip(np.searchsorted(self.b_grid, b_clamped, side="right") - 1, 0, self.n_b - 2)
        b0 = self.b_grid[idx_b]
        b1 = self.b_grid[idx_b + 1]
        tb = ((b_clamped - b0) / np.maximum(1e-9, b1 - b0)).astype(np.float32)
        psi_out = (1.0 - tb) * self.psi_exit[idx_b] + tb * self.psi_exit[idx_b + 1]
        cap = b_arr < B_CRIT
        return psi_out, cap

    def compute_equatorial_ray(
        self,
        b: float,
        r_start: float = 16.0,
        psi_max: float = 3.2 * math.pi,
        n_steps: int = 900,
    ) -> Tuple[np.ndarray, np.ndarray, bool, float]:
        """
        Integrates a single equatorial null geodesic arriving from the left (-x)
        with vertical impact parameter `b` (can be positive or negative).
        Returns (xs, ys, captured, deflection_rad) in M units.
        """
        sign_b = 1.0 if b >= 0.0 else -1.0
        b_abs = max(0.05, abs(float(b)))
        u0 = 1.0 / float(r_start)
        u = u0
        w = math.sqrt(max(0.0, 1.0 / (b_abs * b_abs) - u * u * (1.0 - 2.0 * u)))
        psi = 0.0
        h = float(psi_max) / float(n_steps)

        # Ray starts at (-sqrt(r_start^2 - b^2), b) -> polar angle phi_0 = pi - arcsin(b/r_start)
        phi_0 = math.pi - math.asin(min(0.999, b_abs / float(r_start)))

        xs = []
        ys = []
        captured = False
        psi_final = psi_max

        for _ in range(n_steps):
            r = 1.0 / max(1e-5, u)
            ang = phi_0 - psi
            xs.append(r * math.cos(ang))
            ys.append(sign_b * r * math.sin(ang))

            k1_u = w
            k1_w = 3.0 * u * u - u
            u2, w2 = u + 0.5 * h * k1_u, w + 0.5 * h * k1_w
            k2_u, k2_w = w2, 3.0 * u2 * u2 - u2
            u3, w3 = u + 0.5 * h * k2_u, w + 0.5 * h * k2_w
            k3_u, k3_w = w3, 3.0 * u3 * u3 - u3
            u4, w4 = u + h * k3_u, w + h * k3_w
            k4_u, k4_w = w4, 3.0 * u4 * u4 - u4

            u_next = u + (h / 6.0) * (k1_u + 2.0 * k2_u + 2.0 * k3_u + k4_u)
            w_next = w + (h / 6.0) * (k1_w + 2.0 * k2_w + 2.0 * k3_w + k4_w)
            u_prev = u
            psi += h
            u, w = u_next, w_next

            if u >= 0.499:
                r_end = R_S
                ang = phi_0 - psi
                xs.append(r_end * math.cos(ang))
                ys.append(sign_b * r_end * math.sin(ang))
                captured = True
                psi_final = psi
                break
            if w < 0.0 and u <= u0:
                # Exact linear interpolation for returning to r_start (u = u0)
                frac = (u_prev - u0) / max(1e-12, u_prev - u_next)
                psi_final = (psi - h) + max(0.0, min(1.0, frac)) * h
                ang = phi_0 - psi_final
                xs.append(float(r_start) * math.cos(ang))
                ys.append(sign_b * float(r_start) * math.sin(ang))
                break

        # Total asymptotic deflection angle relative to straight chord across r_start
        deflection = max(0.0, psi_final - (math.pi - 2.0 * math.asin(min(0.999, b_abs / float(r_start)))))
        return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32), captured, float(deflection)


class BlackHoleRayTracer:
    """
    High-speed vectorized relativistic black hole + accretion disk + lensed starfield renderer.
    Renders at 540x960 and post-processes with dual-scale HDR bloom, anamorphic highlight flare,
    ACES filmic tone mapping, and safe-zone edge scrims before upscaling to 1080x1920.
    """

    def __init__(
        self,
        solver: Optional[SchwarzschildGeodesicSolver] = None,
        out_w: int = 1080,
        out_h: int = 1920,
        render_scale: float = 0.5,
    ) -> None:
        self.solver = solver or SchwarzschildGeodesicSolver()
        self.out_w = int(out_w)
        self.out_h = int(out_h)
        self.rw = int(round(self.out_w * render_scale))
        self.rh = int(round(self.out_h * render_scale))
        self.bb_lut = build_blackbody_lut(256)

        # Normalized screen coordinates in [-1, 1] x [-aspect, aspect]
        xs = np.linspace(-1.0, 1.0, self.rw, dtype=np.float32)
        ys = np.linspace(self.rh / float(self.rw), -self.rh / float(self.rw), self.rh, dtype=np.float32)
        self.grid_nx, self.grid_ny = np.meshgrid(xs, ys)

        self._star_tex = self._build_starfield_equirect(2048, 1024)
        self._edge_scrim = self._build_edge_scrim()

    @staticmethod
    def _build_starfield_equirect(w: int, h: int) -> np.ndarray:
        """Builds a crisp deep-space celestial sphere equirectangular texture (h, w, 3) float32."""
        rng = np.random.default_rng(1915)  # Einstein 1915 GR year
        tex = np.zeros((h, w, 3), dtype=np.float32)

        # Subtle galactic dust band around equator
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 2.0 * math.pi, w, dtype=np.float32)[None, :]
        band = np.exp(-((yy - 0.14 * np.sin(xx + 0.7)) / 0.24) ** 2)
        nebula_mod = 0.55 + 0.45 * np.sin(3.0 * xx + 1.2) * np.cos(5.0 * yy)
        tex[:, :, 0] += 0.012 * band * nebula_mod
        tex[:, :, 1] += 0.016 * band * nebula_mod
        tex[:, :, 2] += 0.032 * band * nebula_mod

        # 3,200 crisp circular pinpoint stars (zero square bokeh)
        n_stars = 3200
        sx = rng.integers(3, w - 3, size=n_stars)
        sy = rng.integers(3, h - 3, size=n_stars)
        mag = (rng.random(n_stars) ** 4.5) * 1.9 + 0.10
        temps = rng.random(n_stars)
        colors = np.stack(
            [
                np.where(temps < 0.35, 1.0, np.where(temps < 0.7, 0.96, 0.72)),
                np.where(temps < 0.35, 0.78, np.where(temps < 0.7, 0.96, 0.88)),
                np.where(temps < 0.35, 0.58, np.where(temps < 0.7, 1.00, 1.00)),
            ],
            axis=1,
        ).astype(np.float32)
        for k in range(n_stars):
            c = colors[k] * mag[k]
            x0, y0 = int(sx[k]), int(sy[k])
            tex[y0, x0] += c
            if mag[k] > 0.95:
                tex[y0 - 1, x0] += c * 0.42
                tex[y0 + 1, x0] += c * 0.42
                tex[y0, x0 - 1] += c * 0.42
                tex[y0, x0 + 1] += c * 0.42

        tex = cv2.GaussianBlur(tex, (0, 0), 0.75)
        return tex

    def _build_edge_scrim(self) -> np.ndarray:
        """
        Half-resolution (rh, rw, 1) border vignette & UI scrim so bright plasma never breaches
        mobile safe zones (X < 40, X > 1040, Y < 45, Y > 1865) and top/bottom HUD stays legible.
        """
        yy, xx = np.ogrid[: self.rh, : self.rw]
        xf = xx.astype(np.float32) * (self.out_w / float(self.rw))
        yf = yy.astype(np.float32) * (self.out_h / float(self.rh))

        lx = np.clip((xf - 20.0) / 48.0, 0.0, 1.0)
        rx = np.clip((self.out_w - 20.0 - xf) / 48.0, 0.0, 1.0)
        ty = np.clip((yf - 24.0) / 56.0, 0.0, 1.0)
        by = np.clip((self.out_h - 28.0 - yf) / 62.0, 0.0, 1.0)
        border = (lx * rx * ty * by) ** 0.85

        top_scrim = 1.0 - 0.72 * np.clip((315.0 - yf) / 265.0, 0.0, 1.0) ** 1.25
        bot_scrim = 1.0 - 0.68 * np.clip((yf - 1445.0) / 255.0, 0.0, 1.0) ** 1.25
        mask = (0.08 + 0.92 * border) * top_scrim * bot_scrim
        return mask[:, :, None].astype(np.float32)

    def _sample_disk_crossing(
        self,
        psi: np.ndarray,
        b: np.ndarray,
        cos_a: np.ndarray,
        sin_a: np.ndarray,
        screen_x: np.ndarray,
        theta_0: float,
        t_anim: float,
        doppler_strength: float,
        flat_space: bool,
        ring_boost: float,
        order_idx: int = 0,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Evaluates disk intersection at deflection angle `psi`.
        Returns (rgb_contrib, opacity_alpha, is_occluded_by_horizon).
        """
        sin_t0 = math.sin(theta_0)
        cos_t0 = math.cos(theta_0)

        if flat_space:
            # Straight Euclidean ray: u_flat(psi) = sin(psi)/b + cos(psi)/r_cam
            valid_ang = (psi > 1e-3) & (psi < math.pi - 1e-3)
            u = np.where(valid_ang, np.sin(psi) / np.maximum(0.05, b) + np.cos(psi) / self.solver.r_cam, -1.0)
            occluded = (b <= R_S) & (psi >= math.pi * 0.5)
        else:
            u = self.solver.eval_u_at_psi(b, psi)
            # Captured rays (b < B_CRIT) fall straight into horizon and never produce higher-order lensed rings
            if order_idx >= 1:
                occluded = (u >= 0.495) | (b < B_CRIT)
            else:
                occluded = (u >= 0.495) | ((b < B_CRIT) & (psi >= math.pi * 0.5))

        hit = (u > 1.0 / 24.0) & (u < 0.495) & (~occluded)
        r = np.where(hit, 1.0 / np.maximum(u, 1e-4), 100.0)
        in_disk = hit & (r >= 5.3) & (r <= 18.8)

        rgb = np.zeros((*b.shape, 3), dtype=np.float32)
        alpha = np.zeros(b.shape, dtype=np.float32)
        if not np.any(in_disk):
            return rgb, alpha, occluded

        r_d = r[in_disk]
        psi_d = psi[in_disk]
        ca_d = cos_a[in_disk]
        sa_d = sin_a[in_disk]
        sx_d = screen_x[in_disk]

        # Disk coordinates & sheared Keplerian plasma spiral
        sin_p = np.sin(psi_d)
        cos_p = np.cos(psi_d)
        x_bh = sin_p * ca_d
        y_bh = cos_p * sin_t0 - sin_p * sa_d * cos_t0
        phi = np.arctan2(y_bh, x_bh)

        # Bounded-gradient Keplerian spiral modes (prevents radial windup moire at late timestamps)
        phase_shear = phi - 1.35 * t_anim - 2.1 * np.log(r_d / 5.4)
        aa_atten = 1.0 / (1.0 + 1.8 * order_idx)

        ring_mod = (
            0.62
            + aa_atten * 0.22 * np.sin(0.95 * r_d + 0.45 * np.cos(2.0 * phase_shear))
            + aa_atten * 0.12 * np.cos(3.0 * phase_shear + 0.70 * r_d)
            + aa_atten * 0.05 * np.sin(4.0 * phase_shear - 1.15 * r_d)
        )
        ring_mod = np.clip(ring_mod, 0.24, 1.15)

        # Novikov-Thorne style radial envelope peaking just outside ISCO (r ~ 6.4M)
        inner_fade = np.clip((r_d - 5.3) / 0.85, 0.0, 1.0) ** 1.4
        outer_fade = np.exp(-(np.maximum(0.0, r_d - 6.6) / 6.2) ** 1.75) * np.clip((18.8 - r_d) / 2.2, 0.0, 1.0)
        radial_profile = inner_fade * outer_fade * ((6.5 / np.maximum(r_d, 5.5)) ** 0.75)

        emissivity = radial_profile * ring_mod * ring_boost

        # Relativistic Doppler + gravitational redshift
        g = self.solver.doppler_factor(r_d, sx_d, theta_0, doppler_strength=doppler_strength)
        intensity = emissivity * (g ** 3.6)

        # Effective observed temperature mapped to Planck blackbody LUT
        t_base = np.clip(0.84 - 0.42 * ((r_d - 5.5) / 13.0), 0.18, 0.92)
        t_obs = np.clip(t_base * (g ** 1.15), 0.02, 0.995)
        lut_idx = np.clip((t_obs * 255.0).astype(np.int32), 0, 255)
        c_rgb = self.bb_lut[lut_idx] * intensity[:, None]

        # Optical depth (semi-transparent glowing plasma)
        op_d = np.clip(radial_profile * (0.48 + 0.45 * ring_mod), 0.0, 0.95)

        rgb[in_disk] = c_rgb
        alpha[in_disk] = op_d
        return rgb, alpha, occluded

    def render_frame(
        self,
        theta_0_deg: float = 80.0,
        t_anim: float = 0.0,
        zoom: float = 1.0,
        center_offset_m: Tuple[float, float] = (0.0, 0.0),
        doppler_strength: float = 1.0,
        flat_space: bool = False,
        bg_source_offset: Optional[Tuple[float, float]] = None,
        bg_source_strength: float = 0.0,
        fov_half_width_m: float = 11.2,
        bloom_strength: float = 0.65,
        exposure: float = 1.35,
    ) -> np.ndarray:
        """
        Renders a complete 1080x1920 uint8 BGR relativistic black hole frame.
        """
        theta_0 = math.radians(float(theta_0_deg))
        sin_t0 = math.sin(theta_0)
        cos_t0 = math.cos(theta_0)

        scale_m = fov_half_width_m / max(0.5, float(zoom))
        screen_x = self.grid_nx * scale_m + float(center_offset_m[0])
        screen_y = self.grid_ny * scale_m + float(center_offset_m[1])

        b = np.sqrt(screen_x * screen_x + screen_y * screen_y)
        b_safe = np.maximum(b, 1e-4)
        cos_a = screen_x / b_safe
        sin_a = screen_y / b_safe

        # Exact equatorial plane intersection deflection angles:
        # cos(psi)*cos(theta_0) + sin(psi)*sin(alpha)*sin(theta_0) = 0
        psi_1 = np.mod(np.arctan2(cos_t0, -sin_a * sin_t0), math.pi)
        psi_2 = psi_1 + math.pi
        psi_3 = psi_1 + 2.0 * math.pi

        # 1. Accumulate front-to-back disk crossings (n=0 primary, n=1 lensed arch, n=2 photon ring)
        accum_rgb = np.zeros((self.rh, self.rw, 3), dtype=np.float32)
        trans = np.ones((self.rh, self.rw), dtype=np.float32)

        if flat_space:
            rgb1, al1, occ1 = self._sample_disk_crossing(
                psi_1, b, cos_a, sin_a, screen_x, theta_0, t_anim, doppler_strength, True, 2.35, order_idx=0
            )
            accum_rgb += trans[:, :, None] * rgb1
            trans *= np.where(occ1, 0.0, 1.0 - al1)
            # In flat space, black sphere of radius R_S occludes anything behind it
            in_sphere = b <= R_S
            trans = np.where(in_sphere & (psi_1 >= math.pi * 0.5), 0.0, trans)
        else:
            # Order crossings chronologically by psi (psi_1 < psi_2 < psi_3)
            crossings = [(0, psi_1, 2.35), (1, psi_2, 1.85), (2, psi_3, 1.45)]
            for ord_k, psi_k, boost_k in crossings:
                rgb_k, al_k, occ_k = self._sample_disk_crossing(
                    psi_k, b, cos_a, sin_a, screen_x, theta_0, t_anim, doppler_strength, False, boost_k, order_idx=ord_k
                )
                accum_rgb += trans[:, :, None] * rgb_k
                trans *= np.where(occ_k, 0.0, 1.0 - al_k)

        # 2. Sample lensed 3D background celestial sphere + optional Einstein Ring quasar
        if flat_space:
            is_cap = b <= R_S
            psi_exit = math.pi - np.arctan(b / self.solver.r_cam)
        else:
            psi_exit, is_cap = self.solver.eval_exit_psi(b)

        # Exit vector d_out = cos(psi_exit)*u1 + sin(psi_exit)*u2
        cp_e = np.cos(psi_exit)
        sp_e = np.sin(psi_exit)
        dx = sp_e * cos_a
        dy = cp_e * sin_t0 - sp_e * sin_a * cos_t0
        dz = cp_e * cos_t0 + sp_e * sin_a * sin_t0

        # Background sky equirectangular lookup with slow cosmic drift
        lon = np.mod(np.arctan2(dy, dx) + 0.03 * t_anim, 2.0 * math.pi)
        lat = np.arcsin(np.clip(dz, -1.0, 1.0))
        sh, sw = self._star_tex.shape[:2]
        map_x = (lon / (2.0 * math.pi) * (sw - 1)).astype(np.float32)
        map_y = ((0.5 - lat / math.pi) * (sh - 1)).astype(np.float32)
        sky_rgb = cv2.remap(self._star_tex, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

        # Optional background bright blue-cyan quasar/galaxy aligned behind BH -> Finite-distance Einstein Ring!
        if bg_source_offset is not None and bg_source_strength > 0.01:
            # Thin-lens source plane at D_LS / D_S = 0.42 -> Einstein radius b_E = sqrt(0.42 * 4 * r_cam) ~ 7.33 M
            ox, oy = bg_source_offset
            defl = np.maximum(0.0, psi_exit - (math.pi - np.arctan(b / self.solver.r_cam)))
            beta_x = (b / self.solver.r_cam - 0.42 * defl) * cos_a - ox
            beta_y = (b / self.solver.r_cam - 0.42 * defl) * sin_a - oy
            ang_dist = np.sqrt(beta_x * beta_x + beta_y * beta_y)
            core = np.exp(-((ang_dist / 0.014) ** 2))
            halo = np.exp(-((ang_dist / 0.036) ** 2)) * 0.35
            quasar = (
                core[:, :, None] * np.array([0.45, 0.88, 1.0], dtype=np.float32)
                + halo[:, :, None] * np.array([0.18, 0.56, 1.0], dtype=np.float32)
            ) * float(bg_source_strength)
            sky_rgb = sky_rgb + np.where(is_cap[:, :, None], 0.0, quasar)

        # Razor-sharp anti-aliased asymptotic photon ring glow right at b_c+ (n >= 1 infinite winding)
        if not flat_space:
            shadow_aa = np.clip((b - (B_CRIT - 0.075)) / 0.125, 0.0, 1.0)
            dist_bc = np.maximum(0.0, b - B_CRIT)
            photon_ring = np.exp(-((dist_bc / 0.115) ** 1.35)) * shadow_aa
            ring_doppler = 0.72 + 0.45 * doppler_strength * np.clip(-cos_a * sin_t0, -0.6, 1.0)
            ring_col = np.array([1.0, 0.88, 0.68], dtype=np.float32) * (
                1.55 * photon_ring[:, :, None] * ring_doppler[:, :, None]
            )
            accum_rgb += trans[:, :, None] * ring_col

        sky_vis = np.where(is_cap[:, :, None], 0.0, trans[:, :, None])
        hdr_rgb = accum_rgb + sky_vis * sky_rgb

        # 3. Dual-scale HDR bloom + subtle horizontal anamorphic streak
        if bloom_strength > 0.01:
            bright = np.maximum(0.0, hdr_rgb - 0.42)
            qw, qh = max(64, self.rw // 2), max(64, self.rh // 2)
            glow_q = cv2.resize(bright, (qw, qh), interpolation=cv2.INTER_AREA)
            g_tight = cv2.GaussianBlur(glow_q, (0, 0), 4.0)
            g_wide = cv2.GaussianBlur(glow_q, (0, 0), 15.0)
            g_anam = cv2.GaussianBlur(glow_q, (0, 0), sigmaX=24.0, sigmaY=1.2) * 0.28
            bloom_q = g_tight * 0.62 + g_wide * 0.55 + g_anam
            bloom_full = cv2.resize(bloom_q, (self.rw, self.rh), interpolation=cv2.INTER_LINEAR)
            hdr_rgb = hdr_rgb + bloom_full * float(bloom_strength)

        # 4. ACES Filmic Tone Mapping + Safe-Zone Border Scrim
        c = hdr_rgb * float(exposure)
        aces = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14)
        ldr_rgb = np.clip(aces, 0.0, 1.0)
        ldr_rgb = np.power(ldr_rgb, 1.0 / 1.12) * self._edge_scrim

        half_bgr = np.clip(ldr_rgb[:, :, ::-1] * 255.0, 0.0, 255.0).astype(np.uint8)
        return cv2.resize(half_bgr, (self.out_w, self.out_h), interpolation=cv2.INTER_CUBIC)
