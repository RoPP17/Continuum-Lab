"""
Continuum Lab — Sonic Boom & Compressible Mach Cone
File: src/visualization/render_sonic_boom_video.py

Voiceover-First 6-Scene Full-Bleed Solar Incandescent Explainer (1080x1920 @ 60 FPS):
  - Exact compressible gas dynamics: Huygens acoustic superposition, theta-beta-M oblique
    shock solver, Whitham N-wave ground signature, Prandtl-Glauert dew-point flash
  - Dual-scale HDR bloom + ACES filmic tone mapping in THEME_SOLAR
  - Scene 1: Full-bleed Mach 1.60 upward flight & 38.7 deg Mach cone hook
  - Scene 2: Continuous Mach 0.55 -> 1.00 -> 1.75 sound barrier sweep
  - Scene 3: Ground flyby side-view & live double-bang N-wave overpressure signature
  - Scene 4: Transonic M = 0.98 Prandtl-Glauert vapor cone & shock evaporation cutoff
  - Scene 5: 2.5x macro nose wedge (theta = 10 deg, beta = 51.3 deg) Rankine-Hugoniot jump
  - Scene 6: Hypersonic Mach 1.30 -> 5.00 plasma needle & cockpit acoustics CTA
  - Automated visual_qa certification + 3-layer mastered English audio
"""

from __future__ import annotations

import math
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MODULE_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = MODULE_ROOT.parents[1]
CORE_ROOT = PROJECT_ROOT / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
if str(CORE_ROOT) not in sys.path:
    sys.path.insert(0, str(CORE_ROOT))
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from core.hud_components import CinematicHUDManager
from core.math_renderer import draw_latex
from core.narrator import ContinuumNarrator, SceneBeat, mix_narrated_audio
from core.palette import THEME_SOLAR, draw_frosted_card, hex_to_bgr, hex_to_rgb
from core.visual_qa import assert_frame_layout
from src.audio.sonic_boom_audio import synthesize_sonic_boom_soundscape
from src.physics.compressible_mach_cone import (
    AtmosphereConfig,
    compute_huygens_field,
    ground_nwave_signature,
    mach_angle_deg,
    prandtl_glauert_condensation,
    solve_oblique_shock,
)

W, H = 1080, 1920
FPS = 60

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}
_HOOK_CACHE: Dict[Tuple[str, str, str, int, int], Tuple[np.ndarray, np.ndarray]] = {}
_HALF_EDGE_SCRIM: Optional[np.ndarray] = None
_GAMMA_POW_LUT = (
    np.power(np.linspace(0.0, 1.0, 4096, dtype=np.float32), 1.0 / 2.2) * 255.0
).clip(0.0, 255.0).astype(np.uint8)


def _get_font(name: str, size: int) -> ImageFont.ImageFont:
    key = (name, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    for path in (f"C:/Windows/Fonts/{name}", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
        try:
            f = ImageFont.truetype(path, size)
            _FONT_CACHE[key] = f
            return f
        except Exception:
            continue
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def _get_half_edge_scrim(tw: int, th: int) -> np.ndarray:
    """Cached edge-safe scrim mask ensuring outer TikTok margins stay dark after tone-mapping."""
    global _HALF_EDGE_SCRIM
    if _HALF_EDGE_SCRIM is not None and _HALF_EDGE_SCRIM.shape[:2] == (th, tw):
        return _HALF_EDGE_SCRIM
    yy, xx = np.ogrid[:th, :tw]
    xf = xx.astype(np.float32) * (W / float(tw))
    yf = yy.astype(np.float32) * (H / float(th))

    lx = np.clip((xf - 44.0) / 54.0, 0.0, 1.0)
    rx = np.clip((W - 44.0 - xf) / 54.0, 0.0, 1.0)
    ty = np.clip((yf - 48.0) / 54.0, 0.0, 1.0)
    by = np.clip((H - 64.0 - yf) / 80.0, 0.0, 1.0)
    border = (lx * rx * ty * by) ** 1.35
    _HALF_EDGE_SCRIM = border[:, :, None].astype(np.float32)
    return _HALF_EDGE_SCRIM


def _aces_tonemap(hdr: np.ndarray, exposure: float = 1.35) -> np.ndarray:
    """ACES filmic curve from linear HDR BGR -> uint8 via 4096-entry gamma LUT."""
    x = np.maximum(0.0, hdr * exposure)
    mapped = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    idx = np.clip(mapped * 4095.0, 0.0, 4095.0).astype(np.int32)
    return _GAMMA_POW_LUT[idx]


def _draw_floating_hook(
    canvas_bgr: np.ndarray,
    line1: str,
    line2: str,
    accent_hex: str,
    top_y: int = 76,
    max_w: int = 910,
) -> None:
    """Draws a crisp floating 2-line hook title with soft drop shadow (cached RGBA strip)."""
    cache_key = (line1, line2, accent_hex, top_y, max_w)
    strip_h = 220
    if cache_key not in _HOOK_CACHE:
        shadow_layer = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))
        text_layer = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))

        s_draw = ImageDraw.Draw(shadow_layer)
        t_draw = ImageDraw.Draw(text_layer)

        def _fit_font(text: str, start_sz: int) -> ImageFont.ImageFont:
            sz = start_sz
            f = _get_font("segoeuib.ttf", sz)
            while sz > 22:
                bb = t_draw.textbbox((0, 0), text, font=f)
                if (bb[2] - bb[0]) <= max_w:
                    return f
                sz -= 2
                f = _get_font("segoeuib.ttf", sz)
            return f

        f1 = _fit_font(line1, 36)
        f2 = _fit_font(line2, 36)
        bb1 = t_draw.textbbox((0, 0), line1, font=f1)
        h1 = bb1[3] - bb1[1]
        y2 = top_y + max(46, h1 + 14)

        cx = W * 0.5
        acc_rgb = hex_to_rgb(accent_hex)

        for dx, dy in [(0, 3), (0, 5)]:
            s_draw.text((cx + dx, top_y + dy), line1, fill=(0, 0, 0, 225), font=f1, anchor="mt")
            s_draw.text((cx + dx, y2 + dy), line2, fill=(0, 0, 0, 225), font=f2, anchor="mt")
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=5))

        t_draw.text((cx, top_y), line1, fill=(255, 255, 255, 255), font=f1, anchor="mt")
        t_draw.text((cx, y2), line2, fill=(*acc_rgb, 255), font=f2, anchor="mt")

        rgba = np.array(Image.alpha_composite(shadow_layer, text_layer), dtype=np.float32)
        alpha = rgba[:, :, 3:4] / 255.0
        bgr = rgba[:, :, :3][:, :, ::-1]
        _HOOK_CACHE[cache_key] = (bgr, alpha)

    bgr, alpha = _HOOK_CACHE[cache_key]
    roi = canvas_bgr[:strip_h, :, :].astype(np.float32)
    canvas_bgr[:strip_h, :, :] = np.clip(bgr * alpha + roi * (1.0 - alpha), 0, 255).astype(np.uint8)


def _draw_top_pill(
    canvas_bgr: np.ndarray,
    latex_str: str,
    accent_hex: str,
    y: int = 186,
    width: int = 800,
    height: int = 58,
) -> Tuple[int, int, int, int]:
    """Draws a sleek floating glass telemetry pill with centered LaTeX."""
    x = (W - width) // 2
    draw_frosted_card(
        canvas_bgr,
        x=x,
        y=y,
        width=width,
        height=height,
        corner_radius=24,
        border_color_hex=accent_hex,
        border_width=1,
        opacity=0.82,
        card_bg_rgb=(20, 15, 28),
    )
    draw_latex(
        canvas_bgr,
        latex_str=latex_str,
        x=W // 2,
        y=y + height // 2,
        fontsize=15,
        color="#F8FAFC",
        anchor="center",
        max_width=width - 56,
        min_fontsize=10,
    )
    return (x, y, width, height)


def _draw_crisp_pil_text(
    canvas_bgr: np.ndarray,
    text: str,
    x: int,
    y: int,
    size: int = 22,
    color_rgb: Tuple[int, int, int] = (248, 250, 252),
    anchor: str = "mm",
    bold: bool = True,
) -> None:
    """Renders crisp anti-aliased PIL text on a small ROI patch for speed."""
    font = _get_font("segoeuib.ttf" if bold else "segoeui.ttf", size)
    dummy = Image.new("RGB", (4, 4))
    dd = ImageDraw.Draw(dummy)
    bb = dd.textbbox((0, 0), text, font=font)
    tw = max(4, bb[2] - bb[0] + 24)
    th = max(4, bb[3] - bb[1] + 20)

    if anchor == "mm":
        x0 = int(x - tw // 2)
        y0 = int(y - th // 2)
        tx, ty = tw // 2, th // 2
    elif anchor == "lm":
        x0 = int(x - 8)
        y0 = int(y - th // 2)
        tx, ty = 8, th // 2
    else:
        x0 = int(x - tw + 8)
        y0 = int(y - th // 2)
        tx, ty = tw - 8, th // 2

    x1 = min(W, x0 + tw)
    y1 = min(H, y0 + th)
    x0c = max(0, x0)
    y0c = max(0, y0)
    if x1 <= x0c or y1 <= y0c:
        return

    roi = canvas_bgr[y0c:y1, x0c:x1, :]
    pil_img = Image.fromarray(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)
    draw.text((tx - (x0c - x0), ty - (y0c - y0)), text, fill=color_rgb, font=font, anchor=anchor)
    roi[:] = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)


class MachConeRenderer:
    """High-speed vectorized Solar Incandescent HDR renderer for acoustic/shock fields."""

    def __init__(self, out_w: int = W, out_h: int = H) -> None:
        self.out_w = out_w
        self.out_h = out_h
        # 1/3 scale (360x640) yields crisp acoustic waves + smooth bloom at ~20+ fps
        self.hw = out_w // 3
        self.hh = out_h // 3

        yy, xx = np.ogrid[: self.hh, : self.hw]
        dx = (xx - self.hw * 0.5) / (self.hw * 0.58)
        dy = (yy - self.hh * 0.48) / (self.hh * 0.56)
        rad = np.exp(-0.92 * (dx * dx + dy * dy)).astype(np.float32)

        bg = np.zeros((self.hh, self.hw, 3), dtype=np.float32)
        # Solar Incandescent deep obsidian-violet sky core (#16121C -> #06070C)
        bg[:, :, 0] = 0.011 + 0.022 * rad  # B
        bg[:, :, 1] = 0.008 + 0.014 * rad  # G
        bg[:, :, 2] = 0.013 + 0.028 * rad  # R
        self.bg_half = bg

        # Subtle atmospheric high-altitude starlight dust
        rng = np.random.default_rng(1947)
        for _ in range(130):
            sx = int(rng.integers(22, self.hw - 22))
            sy = int(rng.integers(32, self.hh - 40))
            val = float(rng.uniform(0.05, 0.16))
            self.bg_half[sy, sx] += np.array([val * 1.05, val * 0.95, val * 0.85], dtype=np.float32)

        # Subsonic cyan -> plasma rose -> solar amber -> white-gold LUT (256 x 3 BGR HDR)
        stops = [
            (0.00, (0.02, 0.01, 0.02)),   # Deep obsidian
            (0.24, (0.68, 0.34, 0.05)),   # Electric acoustic cyan
            (0.50, (0.95, 0.65, 0.14)),   # Bright sky cyan
            (0.72, (0.42, 0.22, 0.95)),   # Plasma rose transition
            (0.88, (0.14, 0.68, 1.00)),   # Incandescent solar amber
            (1.00, (0.86, 0.96, 1.00)),   # White-gold shock core
        ]
        lut = np.zeros((256, 3), dtype=np.float32)
        for i in range(256):
            u = i / 255.0
            for k in range(len(stops) - 1):
                u0, c0 = stops[k]
                u1, c1 = stops[k + 1]
                if u0 <= u <= u1:
                    f = (u - u0) / max(1e-6, u1 - u0)
                    lut[i] = np.array(c0) * (1.0 - f) + np.array(c1) * f
                    break
        self.lut_bgr = lut

    def _coord_grid(self, nose_px: Tuple[float, float], scale_px: float = 340.0) -> Tuple[np.ndarray, np.ndarray]:
        """Builds normalized (xx, yy) coordinates at 1/3 resolution centered at `nose_px`."""
        nx = float(nose_px[0]) / 3.0
        ny = float(nose_px[1]) / 3.0
        inv_s = np.float32(3.0 / max(1.0, scale_px))
        x_vec = (np.arange(self.hw, dtype=np.float32) - np.float32(nx)) * inv_s
        y_vec = (np.arange(self.hh, dtype=np.float32) - np.float32(ny)) * inv_s
        xx, yy = np.meshgrid(x_vec, y_vec)
        return xx.astype(np.float32), yy.astype(np.float32)

    def render_huygens_canvas(
        self,
        nose_px: Tuple[float, float],
        mach: float,
        phase_t: float,
        direction: Tuple[float, float] = (0.0, -1.0),
        scale_px: float = 380.0,
        n_pulses: int = 58,
        ring_spacing: float = 0.068,
        ring_sigma: float = 0.018,
        exposure: float = 1.42,
        bloom_strength: float = 0.65,
        sonic_flash: float = 0.0,
    ) -> np.ndarray:
        """Evaluates Huygens wave superposition + dual-scale HDR bloom + ACES tonemap."""
        xx, yy = self._coord_grid(nose_px, scale_px=scale_px)
        field = compute_huygens_field(
            xx,
            yy,
            mach=mach,
            phase_t=phase_t,
            n_pulses=n_pulses,
            direction=direction,
            ring_spacing=ring_spacing,
            ring_sigma=ring_sigma,
        )

        # Normalize smoothly so subsonic rings stay visible cyan while Mach cones ignite amber/gold
        norm_scale = 2.85 if mach < 0.96 else (3.65 if mach < 1.15 else 4.25)
        u_field = np.clip(field / norm_scale, 0.0, 1.0)
        # Boost nonlinear shock envelope contrast when supersonic
        if mach >= 1.0:
            u_field = np.power(u_field, 0.86)
        else:
            u_field = np.power(u_field, 0.82) * 0.72

        # Soft vertical fade before lower caption zone so captions sit cleanly
        yf_half = np.arange(self.hh, dtype=np.float32)[:, None] * (H / float(self.hh))
        lower_fade = np.clip((1535.0 - yf_half) / 210.0, 0.18, 1.0)
        u_field = u_field * lower_fade

        lut_idx = np.clip((u_field * 255.0).astype(np.int32), 0, 255)
        hdr = self.bg_half + self.lut_bgr[lut_idx] * (0.28 + 1.45 * u_field[:, :, None])

        # Sonic wall / Mach cone crisp luminous core
        if sonic_flash > 1e-3:
            wall = np.exp(-(yy * yy) / (2.0 * 0.045 * 0.045)) * np.exp(-(xx * xx) / (2.0 * 0.85 * 0.85))
            hdr += wall[:, :, None] * np.array([0.85, 0.96, 1.05], dtype=np.float32) * (1.8 * sonic_flash)

        # Dual-scale HDR bloom
        glow_tight = cv2.GaussianBlur(hdr, (0, 0), sigmaX=4.5, sigmaY=4.5)
        glow_wide = cv2.GaussianBlur(hdr, (0, 0), sigmaX=14.0, sigmaY=14.0)
        hdr = hdr + bloom_strength * (0.58 * glow_tight + 0.42 * glow_wide)

        # Apply edge-safe scrim before tone mapping
        hdr = hdr * _get_half_edge_scrim(self.hw, self.hh)
        ldr_half = _aces_tonemap(hdr, exposure=exposure)
        return cv2.resize(ldr_half, (self.out_w, self.out_h), interpolation=cv2.INTER_CUBIC)

    def render_background_canvas(self) -> np.ndarray:
        """Returns clean Solar Incandescent studio sky canvas at full 1080x1920."""
        hdr = self.bg_half * _get_half_edge_scrim(self.hw, self.hh)
        ldr = _aces_tonemap(hdr, exposure=1.35)
        return cv2.resize(ldr, (self.out_w, self.out_h), interpolation=cv2.INTER_CUBIC)


def _draw_fighter_topdown(
    frame: np.ndarray,
    cx: int,
    nose_y: int,
    scale: float = 1.0,
    t_s: float = 0.0,
    afterburner: float = 1.0,
    accent_bgr: Tuple[int, int, int] = (28, 159, 255),
) -> None:
    """
    Draws a sleek supersonic delta-wing fighter jet pointing UPWARD (`-y`),
    with metallic fuselage shading, glass canopy, twin tails, and flickering
    afterburner shock diamonds.
    """
    def p(dx: float, dy: float) -> Tuple[int, int]:
        return (int(round(cx + dx * scale)), int(round(nose_y + dy * scale)))

    # 1. Twin afterburner exhaust plumes & Mach diamonds
    if afterburner > 0.05:
        flick = 0.88 + 0.12 * math.sin(t_s * 54.0)
        plume_len = 86.0 * scale * afterburner * flick
        for ex_x in (-11.0, 11.0):
            ex_px = int(round(cx + ex_x * scale))
            ey0 = int(round(nose_y + 132.0 * scale))
            # Soft outer glow
            overlay = frame.copy()
            pts_plume = np.array(
                [
                    [int(ex_px - 8 * scale), ey0],
                    [int(ex_px + 8 * scale), ey0],
                    [ex_px, int(ey0 + plume_len)],
                ],
                dtype=np.int32,
            )
            cv2.fillPoly(overlay, [pts_plume], (45, 130, 255), cv2.LINE_AA)
            cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)
            # Shock diamonds inside plume
            for d_idx in range(3):
                dy_d = ey0 + int((0.18 + 0.24 * d_idx) * plume_len)
                r_d = max(2, int((5.5 - d_idx * 1.1) * scale))
                cv2.ellipse(frame, (ex_px, dy_d), (r_d, r_d * 2), 0, 0, 360, (195, 240, 255), -1, cv2.LINE_AA)

    # 2. Swept delta main wings & LERX strakes
    wing_pts = np.array(
        [
            p(0, 18),
            p(10, 42),
            p(18, 56),
            p(68, 102),
            p(68, 116),
            p(22, 118),
            p(36, 134),
            p(16, 134),
            p(14, 128),
            p(-14, 128),
            p(-16, 134),
            p(-36, 134),
            p(-22, 118),
            p(-68, 116),
            p(-68, 102),
            p(-18, 56),
            p(-10, 42),
        ],
        dtype=np.int32,
    )
    cv2.fillPoly(frame, [wing_pts], (48, 54, 68), cv2.LINE_AA)
    cv2.polylines(frame, [wing_pts], True, accent_bgr, max(2, int(2 * scale)), cv2.LINE_AA)

    # 3. Central fuselage spine & engine nacelles
    body_pts = np.array(
        [
            p(0, 0),
            p(9, 28),
            p(16, 62),
            p(17, 132),
            p(6, 132),
            p(3, 124),
            p(-3, 124),
            p(-6, 132),
            p(-17, 132),
            p(-16, 62),
            p(-9, 28),
        ],
        dtype=np.int32,
    )
    cv2.fillPoly(frame, [body_pts], (92, 102, 120), cv2.LINE_AA)
    cv2.polylines(frame, [body_pts], True, (220, 232, 245), max(1, int(1.6 * scale)), cv2.LINE_AA)

    # 4. Twin vertical stabilizers
    for side in (-1.0, 1.0):
        tail = np.array(
            [p(side * 12, 92), p(side * 24, 128), p(side * 15, 132), p(side * 10, 108)],
            dtype=np.int32,
        )
        cv2.fillPoly(frame, [tail], (32, 36, 48), cv2.LINE_AA)

    # 5. Bubble cockpit canopy + specular highlight
    canopy = np.array(
        [p(0, 20), p(5.5, 36), p(4.5, 56), p(0, 62), p(-4.5, 56), p(-5.5, 36)],
        dtype=np.int32,
    )
    cv2.fillPoly(frame, [canopy], (190, 145, 45), cv2.LINE_AA)
    cv2.line(frame, p(-1.8, 28), p(-1.5, 48), (255, 248, 220), max(1, int(1.5 * scale)), cv2.LINE_AA)


def _draw_fighter_sideview(
    frame: np.ndarray,
    nose_x: int,
    cy: int,
    scale: float = 0.85,
    t_s: float = 0.0,
) -> None:
    """Draws a crisp sleek supersonic fighter jet in side profile flying LEFT -> RIGHT."""
    def p(dx: float, dy: float) -> Tuple[int, int]:
        return (int(round(nose_x + dx * scale)), int(round(cy + dy * scale)))

    # Afterburner plume trailing left (-x)
    flick = 0.90 + 0.10 * math.sin(t_s * 50.0)
    plen = 68.0 * scale * flick
    plume = np.array([p(-104, -5), p(-104, 5), (int(nose_x - 104 * scale - plen), cy)], dtype=np.int32)
    cv2.fillPoly(frame, [plume], (65, 175, 255), cv2.LINE_AA)
    cv2.circle(frame, (int(nose_x - 118 * scale), cy), max(2, int(4 * scale)), (215, 248, 255), -1, cv2.LINE_AA)

    # Side fuselage + swept tail fin + ventral intake
    body = np.array(
        [
            p(0, 0),
            p(-24, -7),
            p(-36, -13),
            p(-52, -13),
            p(-66, -7),
            p(-86, -8),
            p(-102, -32),
            p(-112, -32),
            p(-104, -7),
            p(-106, 6),
            p(-84, 9),
            p(-38, 9),
            p(-26, 4),
        ],
        dtype=np.int32,
    )
    cv2.fillPoly(frame, [body], (88, 98, 118), cv2.LINE_AA)
    cv2.polylines(frame, [body], True, (235, 244, 255), max(1, int(1.6 * scale)), cv2.LINE_AA)

    # Canopy
    canopy = np.array([p(-24, -7), p(-35, -13), p(-49, -13), p(-56, -7)], dtype=np.int32)
    cv2.fillPoly(frame, [canopy], (235, 185, 70), cv2.LINE_AA)


def _draw_mach_cone_lines(
    frame: np.ndarray,
    nose: Tuple[int, int],
    mu_rad: float,
    length: float,
    color_bgr: Tuple[int, int, int],
    thickness: int = 3,
) -> None:
    """Draws glowing tangent Mach cone rays trailing downward from `nose`, clipped to safe zones."""
    nx, ny = nose
    sin_mu = max(1e-4, math.sin(mu_rad))
    cos_mu = max(1e-4, math.cos(mu_rad))
    # Keep ray endpoints strictly inside [62, W - 62] and below Y = 1485
    max_len_x = min(nx - 62.0, (W - 62.0) - nx) / sin_mu
    max_len_y = max(10.0, 1485.0 - ny) / cos_mu
    eff_len = min(length, max_len_x, max_len_y)
    dx = eff_len * sin_mu
    dy = eff_len * cos_mu
    left_end = (int(round(nx - dx)), int(round(ny + dy)))
    right_end = (int(round(nx + dx)), int(round(ny + dy)))

    overlay = frame.copy()
    cv2.line(overlay, (nx, ny), left_end, color_bgr, thickness + 6, cv2.LINE_AA)
    cv2.line(overlay, (nx, ny), right_end, color_bgr, thickness + 6, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.35, frame, 0.65, 0, frame)

    cv2.line(frame, (nx, ny), left_end, (230, 246, 255), thickness, cv2.LINE_AA)
    cv2.line(frame, (nx, ny), right_end, (230, 246, 255), thickness, cv2.LINE_AA)


def _render_scene3_ground_nwave(
    renderer: MachConeRenderer,
    cfg: AtmosphereConfig,
    prog: float,
    t_s: float,
) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]]]:
    """
    Scene 3: Horizon side-view at M = 1.60 showing silent overhead flyby followed
    by bow + tail shock impacts and live Whitham N-wave overpressure signature.
    """
    frame = renderer.render_background_canvas()
    cards: List[Tuple[int, int, int, int]] = []

    mach = 1.60
    mu = math.asin(1.0 / mach)
    tan_mu = math.tan(mu)

    y_jet = 500
    y_ground = 980
    x_obs = 320
    jet_len_px = 96.0

    # Travel from x_jet = 120 -> 1020 across prog in [0, 1]
    x_jet = 120.0 + 910.0 * prog
    dy_sky = float(y_ground - y_jet)
    x_bow_ground = x_jet - dy_sky / tan_mu
    x_tail_ground = (x_jet - jet_len_px) - dy_sky / tan_mu

    # Subtle horizon atmospheric band
    sky_overlay = frame.copy()
    cv2.rectangle(sky_overlay, (56, y_ground - 6), (W - 56, y_ground + 6), (80, 95, 130), -1)
    cv2.addWeighted(sky_overlay, 0.35, frame, 0.65, 0, frame)
    cv2.line(frame, (60, y_ground), (W - 60, y_ground), (140, 165, 205), 2, cv2.LINE_AA)

    # Vertical dashed overhead reference line at observer
    for yy in range(y_jet + 30, y_ground - 20, 24):
        cv2.line(frame, (x_obs, yy), (x_obs, min(y_ground - 20, yy + 10)), (95, 110, 145), 1, cv2.LINE_AA)

    # Shaded N-wave pressure cone band between bow and tail shocks (clipped cleanly to canvas)
    def _clip_ray_to_sky(x_top: float) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        x_bot = x_top - dy_sky / tan_mu
        if x_bot < 62.0:
            frac = max(0.0, (x_top - 62.0) / max(1e-5, x_top - x_bot))
            p_end = (62, int(round(y_jet + dy_sky * frac)))
        else:
            p_end = (int(round(x_bot)), y_ground)
        p_start = (int(round(np.clip(x_top, 62, W - 62))), y_jet)
        return p_start, p_end

    bow_p0, bow_p1 = _clip_ray_to_sky(x_jet)
    tail_p0, tail_p1 = _clip_ray_to_sky(x_jet - jet_len_px)

    if x_jet > 125.0:
        # Glowing bow & tail shock lines
        ov = frame.copy()
        cv2.line(ov, bow_p0, bow_p1, (38, 165, 255), 10, cv2.LINE_AA)
        cv2.line(ov, tail_p0, tail_p1, (102, 51, 255), 10, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.42, frame, 0.58, 0, frame)
        cv2.line(frame, bow_p0, bow_p1, (195, 242, 255), 3, cv2.LINE_AA)
        cv2.line(frame, tail_p0, tail_p1, (165, 175, 255), 3, cv2.LINE_AA)

    # Draw ground impact shock ripples when bow/tail hit observer
    bow_hit = x_bow_ground >= x_obs
    tail_hit = x_tail_ground >= x_obs

    if bow_hit:
        age_b = np.clip((x_bow_ground - x_obs) / 260.0, 0.0, 1.0)
        rad_b = int(16 + 115 * age_b)
        alpha_b = 1.0 - age_b
        if alpha_b > 0.05:
            ov = frame.copy()
            cv2.ellipse(ov, (x_obs, y_ground), (rad_b, max(8, rad_b // 2)), 0, 180, 360, (38, 170, 255), 4, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.85 * alpha_b, frame, 1.0 - 0.85 * alpha_b, 0, frame)
    if tail_hit:
        age_t = np.clip((x_tail_ground - x_obs) / 260.0, 0.0, 1.0)
        rad_t = int(14 + 100 * age_t)
        alpha_t = 1.0 - age_t
        if alpha_t > 0.05:
            ov = frame.copy()
            cv2.ellipse(ov, (x_obs, y_ground), (rad_t, max(8, rad_t // 2)), 0, 180, 360, (102, 51, 255), 4, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.85 * alpha_t, frame, 1.0 - 0.85 * alpha_t, 0, frame)

    # Draw sleek side-profile fighter jet
    if 80 <= x_jet <= W - 65:
        _draw_fighter_sideview(frame, int(round(x_jet)), y_jet, scale=0.88, t_s=t_s)

    # Ground observer silhouette at (x_obs, y_ground)
    obs_col = (248, 250, 252) if not bow_hit else (85, 225, 255)
    cv2.circle(frame, (x_obs, y_ground - 36), 8, obs_col, -1, cv2.LINE_AA)
    cv2.line(frame, (x_obs, y_ground - 28), (x_obs, y_ground - 10), obs_col, 4, cv2.LINE_AA)
    cv2.line(frame, (x_obs - 10, y_ground - 20), (x_obs + 10, y_ground - 20), obs_col, 3, cv2.LINE_AA)
    cv2.line(frame, (x_obs, y_ground - 10), (x_obs - 8, y_ground), obs_col, 3, cv2.LINE_AA)
    cv2.line(frame, (x_obs, y_ground - 10), (x_obs + 8, y_ground), obs_col, 3, cv2.LINE_AA)

    # Status label near observer
    if not bow_hit:
        obs_msg = "OVERHEAD: SILENT" if x_jet >= x_obs else "APPROACHING: SILENT"
        obs_rgb = (148, 163, 184)
    elif not tail_hit:
        obs_msg = "BOW SHOCK IMPACT!"
        obs_rgb = (255, 175, 45)
    else:
        obs_msg = "DOUBLE BANG COMPLETE"
        obs_rgb = (255, 85, 130)
    _draw_crisp_pil_text(frame, obs_msg, x_obs, y_ground + 34, size=21, color_rgb=obs_rgb)

    # --- Frosted Telemetry & Live N-Wave Signature Plot Cards (Y in [1110, 1410]) ---
    cx1, cy1, cw1, ch1 = 76, 1105, 430, 280
    cx2, cy2, cw2, ch2 = 532, 1105, 472, 280
    draw_frosted_card(frame, cx1, cy1, cw1, ch1, 18, "#FF9F1C", 2, 0.86, (18, 15, 28))
    draw_frosted_card(frame, cx2, cy2, cw2, ch2, 18, "#FF3366", 2, 0.86, (18, 15, 28))
    cards.extend([(cx1, cy1, cw1, ch1), (cx2, cy2, cw2, ch2)])

    # Left card: Physical Flyby Telemetry in crisp LaTeX
    draw_latex(
        frame, r"$\mathrm{GROUND\ DELAY\ PHYSICS}$",
        cx1 + cw1 // 2, cy1 + 38, fontsize=14, color="#FF9F1C", anchor="center", max_width=cw1 - 44,
    )
    draw_latex(
        frame, r"$M = 1.60\ \cdot\ H = 300\ \mathrm{m}$",
        cx1 + cw1 // 2, cy1 + 104, fontsize=14, color="#F8FAFC", anchor="center", max_width=cw1 - 44,
    )
    draw_latex(
        frame, r"$\Delta t_{\mathrm{delay}} = \frac{H\sqrt{M^2 - 1}}{M\,a_\infty} = 0.69\ \mathrm{s}$",
        cx1 + cw1 // 2, cy1 + 178, fontsize=13, color="#CBD5E1", anchor="center", max_width=cw1 - 44,
    )
    draw_latex(
        frame, r"$\Delta p_{\mathrm{peak}} = \pm 140\ \mathrm{Pa}$",
        cx1 + cw1 // 2, cy1 + 242, fontsize=14, color="#38BDF8", anchor="center", max_width=cw1 - 44,
    )

    # Right card: Live Whitham N-Wave Overpressure Signature
    draw_latex(
        frame, r"$\mathrm{N\text{-}WAVE\ PRESSURE}\ \Delta p(t)$",
        cx2 + cw2 // 2, cy2 + 38, fontsize=14, color="#FF3366", anchor="center", max_width=cw2 - 44,
    )
    px0 = cx2 + 42
    px1 = cx2 + cw2 - 36
    py_mid = cy2 + 168
    py_amp = 68
    cv2.line(frame, (px0, py_mid), (px1, py_mid), (100, 116, 139), 1, cv2.LINE_AA)
    cv2.line(frame, (px0, py_mid - py_amp - 6), (px0, py_mid + py_amp + 6), (100, 116, 139), 1, cv2.LINE_AA)

    # Map prog in [0.0, 1.0] to physical time around overhead pass t in [-0.35, +1.35] s
    t_arr = np.linspace(-0.35, 1.35, 220, dtype=np.float64)
    dp_arr, dt_delay, dt_N = ground_nwave_signature(t_arr, M=mach, H_alt=cfg.H_alt, L_jet=cfg.L_jet, dp_max=140.0, a_inf=cfg.a_inf, dt_N=0.14)
    # Sync prog = 0.56 with dt_delay (0.688 s) -> linear time map
    t_now = -0.35 + prog * 1.65
    # Align visual bow hit at prog=0.56 by shifting display sample window
    t_bow_prog = (dt_delay + 0.35) / 1.65  # ~0.629 -> scale t_arr slightly so bow aligns with shock line
    t_vis_now = -0.25 + prog * (dt_delay + 0.65) / 0.56 * 0.56
    _ = t_now, t_bow_prog, t_vis_now

    # Exact synchronization: prog=0.22 overhead (t=0), prog=0.56 bow shock (t=dt_delay), prog=0.65 tail shock
    if prog <= 0.56:
        t_cur = (prog - 0.22) / (0.56 - 0.22) * dt_delay
    else:
        t_cur = dt_delay + (prog - 0.56) / (0.65 - 0.56) * dt_N

    t_plot_min = -0.45
    t_plot_max = dt_delay + dt_N + 0.45
    ts = np.linspace(t_plot_min, t_plot_max, 240, dtype=np.float64)
    dps, _, _ = ground_nwave_signature(ts, M=mach, H_alt=cfg.H_alt, L_jet=cfg.L_jet, dp_max=140.0, a_inf=cfg.a_inf, dt_N=dt_N)

    pts_bg = []
    pts_live = []
    for t_val, dp_val in zip(ts, dps):
        ux = (t_val - t_plot_min) / (t_plot_max - t_plot_min)
        gx = int(round(px0 + ux * (px1 - px0)))
        gy = int(round(py_mid - (dp_val / 140.0) * py_amp))
        pts_bg.append([gx, gy])
        if t_val <= t_cur:
            pts_live.append([gx, gy])

    cv2.polylines(frame, [np.array(pts_bg, dtype=np.int32)], False, (70, 62, 92), 2, cv2.LINE_AA)
    if len(pts_live) >= 2:
        cv2.polylines(frame, [np.array(pts_live, dtype=np.int32)], False, (45, 175, 255), 4, cv2.LINE_AA)
        hx, hy = pts_live[-1]
        cv2.circle(frame, (hx, hy), 7, (120, 230, 255), -1, cv2.LINE_AA)

    _draw_crisp_pil_text(frame, "+140 Pa", px0 + 46, py_mid - py_amp - 12, size=16, color_rgb=(255, 175, 55))
    _draw_crisp_pil_text(frame, "-140 Pa", px0 + 46, py_mid + py_amp + 12, size=16, color_rgb=(255, 85, 130))

    return frame, cards


def _render_scene4_vapor_cone(
    renderer: MachConeRenderer,
    prog: float,
    t_s: float,
) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]]]:
    """
    Scene 4: Transonic M = 0.98 close-up of the Prandtl-Glauert condensation vapor cloud
    bounded sharply at the aft normal recompression shock plane.
    """
    metrics = prandtl_glauert_condensation(M_inf=0.98, M_local_peak=1.24, T_inf=295.0, rh=0.85)
    cards: List[Tuple[int, int, int, int]] = []

    cx = W // 2
    nose_y = 500
    shock_y = 890  # Normal recompression shock across aft fuselage

    # Volumetric Prandtl-Glauert condensation cone at 1/3 scale -> HDR glow
    xx, yy = renderer._coord_grid((cx, shock_y), scale_px=340.0)
    # Cloud exists ONLY upstream of the shock (yy < 0, i.e., above shock_y) in a conical expansion skirt
    dy_up = np.maximum(0.0, -yy)
    r_cone = 0.05 + 0.88 * dy_up
    in_cone = np.exp(-((np.abs(xx) / np.maximum(0.05, r_cone)) ** 2.4))
    # Rich multi-layered turbulent mist filaments tapering upward & cutting DEAD-SHARP at yy = 0
    axial = np.where(
        yy < 0.0,
        np.exp(-((dy_up - 0.12) / 0.36) ** 2) * (0.45 + 0.55 * np.exp(-dy_up * 1.4)),
        np.exp(-(yy * yy) / (2.0 * 0.010 * 0.010)) * 0.02,
    )
    swirl = (
        0.74
        + 0.16 * np.sin(dy_up * 22.0 + t_s * 12.0 + np.abs(xx) * 11.0)
        + 0.10 * np.cos(dy_up * 36.0 - t_s * 16.0 - np.abs(xx) * 18.0)
    )
    vapor = np.clip(in_cone * axial * swirl, 0.0, 1.0)

    # Normal shock disk glow right at yy = 0
    shock_disk = np.exp(-(yy * yy) / (2.0 * 0.014 * 0.014)) * np.exp(-(xx * xx) / (2.0 * 0.66 * 0.66))

    hdr = renderer.bg_half.copy()
    hdr += vapor[:, :, None] * np.array([1.35, 1.25, 1.08], dtype=np.float32) * 1.35
    hdr += shock_disk[:, :, None] * np.array([0.45, 0.68, 1.25], dtype=np.float32) * 1.75

    glow = cv2.GaussianBlur(hdr, (0, 0), sigmaX=7.5, sigmaY=7.5)
    hdr = (hdr + 0.58 * glow) * _get_half_edge_scrim(renderer.hw, renderer.hh)
    frame = cv2.resize(_aces_tonemap(hdr, exposure=1.42), (W, H), interpolation=cv2.INTER_CUBIC)

    # Crisp vector fighter jet centered inside the vapor skirt
    _draw_fighter_topdown(frame, cx, nose_y, scale=2.15, t_s=t_s, afterburner=0.85, accent_bgr=(248, 210, 110))

    # Soft translucent inner mist wisps hugging the wing-root expansion zone (no hard triangle edges)
    mist_ov = frame.copy()
    cv2.ellipse(mist_ov, (cx, shock_y - 75), (215, 70), 0, 180, 360, (242, 236, 224), -1, cv2.LINE_AA)
    cv2.ellipse(mist_ov, (cx, shock_y - 30), (265, 36), 0, 180, 360, (245, 240, 232), -1, cv2.LINE_AA)
    cv2.addWeighted(mist_ov, 0.24 + 0.05 * math.sin(prog * 2.0 * math.pi), frame, 0.76, 0, frame)

    # Razor-sharp recompression shock line across y = shock_y
    cv2.line(frame, (cx - 290, shock_y), (cx + 290, shock_y), (80, 165, 255), 5, cv2.LINE_AA)
    cv2.line(frame, (cx - 275, shock_y), (cx + 275, shock_y), (235, 248, 255), 2, cv2.LINE_AA)

    # Clean floating region callouts positioned well clear of the jet silhouette
    _draw_crisp_pil_text(frame, "EXPANSION COOLING  (M > 1.0)", cx, nose_y - 52, size=22, color_rgb=(135, 230, 255))
    _draw_crisp_pil_text(frame, "NORMAL RECOMPRESSION SHOCK", cx, shock_y + 42, size=22, color_rgb=(255, 165, 65))

    # Frosted thermodynamic comparison card above captions
    cx_card, cy_card, cw_card, ch_card = 95, 1215, 890, 170
    draw_frosted_card(frame, cx_card, cy_card, cw_card, ch_card, 20, "#38BDF8", 2, 0.88, (16, 15, 30))
    cards.append((cx_card, cy_card, cw_card, ch_card))

    draw_latex(
        frame,
        rf"$T_{{\mathrm{{local}}}} = {metrics.T_local:.0f}\ \mathrm{{K}}\ <\ T_{{\mathrm{{dew}}}} = {metrics.T_dew:.0f}\ \mathrm{{K}}\ \longrightarrow\ \mathrm{{VAPOR\ FLASH}}$",
        cx_card + cw_card // 2, cy_card + 56, fontsize=14, color="#38BDF8", anchor="center", max_width=cw_card - 52,
    )
    draw_latex(
        frame,
        rf"$T_{{\mathrm{{post\text{{-}}shock}}}} = {metrics.T_post_shock:.0f}\ \mathrm{{K}}\ >\ T_{{\mathrm{{dew}}}}\ \longrightarrow\ \mathrm{{INSTANT\ CUTOFF}}$",
        cx_card + cw_card // 2, cy_card + 118, fontsize=14, color="#FF9F1C", anchor="center", max_width=cw_card - 52,
    )

    return frame, cards


def _render_scene5_macro_shock_jump(
    renderer: MachConeRenderer,
    prog: float,
    t_s: float,
) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]]]:
    """
    Scene 5: 2.5x Macro zoom onto the 10 deg nose wedge & weak oblique shock (beta = 51.3 deg).
    Shows incoming cyan streamlines snapping abruptly across the shock by theta = 10 deg
    into compressed solar-amber flow (rho2/rho1 = 1.42, p2/p1 = 1.65).
    """
    sol = solve_oblique_shock(M1=1.60, theta_deg=10.0, gamma=1.4)
    beta = math.radians(sol.beta_deg)
    theta = math.radians(sol.theta_deg)
    tan_b = math.tan(beta)
    tan_t = math.tan(theta)

    frame = renderer.render_background_canvas()
    cards: List[Tuple[int, int, int, int]] = []

    x_nose = 240
    y_nose = 790
    x_right = 975
    x_left = 82

    # Shade post-shock compressed region lightly in warm amber
    dx_max = x_right - x_nose
    y_shock_top = int(round(y_nose - dx_max * tan_b))
    y_shock_bot = int(round(y_nose + dx_max * tan_b))
    # Clip shock line to vertical bounds [300, 1230]
    y_top_clip = 300
    y_bot_clip = 1235
    x_shock_top = int(round(x_nose + (y_nose - y_top_clip) / tan_b))
    x_shock_bot = int(round(x_nose + (y_bot_clip - y_nose) / tan_b))

    y_wedge_top = int(round(y_nose - dx_max * tan_t))
    y_wedge_bot = int(round(y_nose + dx_max * tan_t))

    amber_ov = frame.copy()
    post_poly = np.array(
        [
            [x_nose, y_nose],
            [x_shock_top, y_top_clip],
            [x_right, y_top_clip],
            [x_right, y_wedge_top],
        ],
        dtype=np.int32,
    )
    post_poly_bot = np.array(
        [
            [x_nose, y_nose],
            [x_shock_bot, y_bot_clip],
            [x_right, y_bot_clip],
            [x_right, y_wedge_bot],
        ],
        dtype=np.int32,
    )
    cv2.fillPoly(amber_ov, [post_poly, post_poly_bot], (18, 62, 130), cv2.LINE_AA)
    cv2.addWeighted(amber_ov, 0.35, frame, 0.65, 0, frame)

    # Draw incoming cyan streamlines -> sharp kink across shock -> compressed amber streamlines
    y_offsets = [-360, -290, -220, -150, -80, -22, 22, 80, 150, 220, 290, 360]
    for idx, dy0 in enumerate(y_offsets):
        y_in = y_nose + dy0
        # Intersection with upper or lower oblique shock: |dy0| = (x_hit - x_nose) * tan(beta)
        x_hit = x_nose + abs(dy0) / tan_b
        if x_hit >= x_right:
            continue
        sgn = -1.0 if dy0 < 0 else 1.0
        # Upstream streamline (cyan)
        p0 = (x_left, int(round(y_in)))
        p1 = (int(round(x_hit)), int(round(y_in)))
        cv2.line(frame, p0, p1, (245, 190, 65), 2, cv2.LINE_AA)

        # Downstream streamline bends outward by theta = 10 deg
        rem_x = x_right - x_hit
        y_end = y_in + sgn * rem_x * tan_t
        p2 = (x_right, int(round(np.clip(y_end, y_top_clip, y_bot_clip))))
        cv2.line(frame, p1, p2, (42, 165, 255), 3, cv2.LINE_AA)

        # Animated luminous fluid tracer bead along the streamline
        u = (t_s * 0.95 + idx * 0.19) % 1.0
        len1 = x_hit - x_left
        len2 = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        tot_l = len1 + len2
        s_pos = u * tot_l
        if s_pos <= len1:
            bx = int(round(x_left + s_pos))
            by = int(round(y_in))
            bcol = (255, 235, 140)
        else:
            f2 = (s_pos - len1) / max(1.0, len2)
            bx = int(round(p1[0] + f2 * (p2[0] - p1[0])))
            by = int(round(p1[1] + f2 * (p2[1] - p1[1])))
            bcol = (130, 220, 255)
        cv2.circle(frame, (bx, by), 5, bcol, -1, cv2.LINE_AA)

    # Metallic titanium 10 deg nose wedge body
    wedge_pts = np.array(
        [[x_nose, y_nose], [x_right, y_wedge_top], [x_right, y_wedge_bot]],
        dtype=np.int32,
    )
    cv2.fillPoly(frame, [wedge_pts], (56, 64, 82), cv2.LINE_AA)
    cv2.polylines(frame, [wedge_pts], True, (220, 232, 248), 3, cv2.LINE_AA)

    # Incandescent oblique shock front line
    ov_sh = frame.copy()
    cv2.line(ov_sh, (x_nose, y_nose), (x_shock_top, y_top_clip), (45, 160, 255), 14, cv2.LINE_AA)
    cv2.line(ov_sh, (x_nose, y_nose), (x_shock_bot, y_bot_clip), (45, 160, 255), 14, cv2.LINE_AA)
    cv2.addWeighted(ov_sh, 0.45, frame, 0.55, 0, frame)
    cv2.line(frame, (x_nose, y_nose), (x_shock_top, y_top_clip), (235, 248, 255), 4, cv2.LINE_AA)
    cv2.line(frame, (x_nose, y_nose), (x_shock_bot, y_bot_clip), (235, 248, 255), 4, cv2.LINE_AA)

    # Centerline & geometric angle arcs for beta = 51.3 deg and theta = 10 deg
    cv2.line(frame, (x_left, y_nose), (x_nose, y_nose), (148, 163, 184), 1, cv2.LINE_AA)
    cv2.line(frame, (x_nose, y_nose), (x_nose + 210, y_nose), (148, 163, 184), 1, cv2.LINE_AA)
    cv2.ellipse(frame, (x_nose, y_nose), (115, 115), 0, -sol.beta_deg, 0, (255, 195, 70), 3, cv2.LINE_AA)
    cv2.ellipse(frame, (x_nose, y_nose), (165, 165), 0, 0, sol.theta_deg, (130, 230, 255), 3, cv2.LINE_AA)

    draw_latex(frame, rf"$\beta = {sol.beta_deg:.1f}^\circ$", x_nose + 150, y_nose - 66, fontsize=14, color="#FF9F1C", anchor="center", max_width=180)
    draw_latex(frame, rf"$\theta = {sol.theta_deg:.0f}^\circ$", x_nose + 275, y_nose + 22, fontsize=14, color="#38BDF8", anchor="center", max_width=160)

    # Single compact Rankine-Hugoniot frosted summary card above captions
    cx_c, cy_c, cw_c, ch_c = 88, 1265, 904, 150
    draw_frosted_card(frame, cx_c, cy_c, cw_c, ch_c, 20, "#FF9F1C", 2, 0.88, (18, 14, 28))
    cards.append((cx_c, cy_c, cw_c, ch_c))

    draw_latex(
        frame,
        rf"$M_1 = {sol.M1:.2f}\ \longrightarrow\ M_2 = {sol.M2:.2f}\ \cdot\ \frac{{p_2}}{{p_1}} = {sol.p2_p1:.2f}$",
        cx_c + cw_c // 2, cy_c + 50, fontsize=15, color="#FFFFFF", anchor="center", max_width=cw_c - 56,
    )
    draw_latex(
        frame,
        rf"$\frac{{\rho_2}}{{\rho_1}} = {sol.rho2_rho1:.2f}\ \cdot\ \frac{{T_2}}{{T_1}} = {sol.T2_T1:.2f}\ \cdot\ \Delta s / R > 0$",
        cx_c + cw_c // 2, cy_c + 106, fontsize=14, color="#FF9F1C", anchor="center", max_width=cw_c - 56,
    )

    return frame, cards


def build_sonic_boom_beats() -> List[SceneBeat]:
    """Builds the 6 Voiceover-First English narrative beats for Sonic Boom & Mach Cone."""
    return [
        SceneBeat(
            scene_id="scene_01_hook_mach_cone",
            narration_text=(
                "A fighter jet rockets past you in total silence, then one second later, the sky explodes. "
                "Almost everyone thinks a sonic boom only happens once when you break the sound barrier. It doesn't."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_02_mach_barrier_sweep",
            narration_text=(
                "Below Mach one, sound waves outrun the jet like ripples ahead of a boat. "
                "Push right to Mach one, and every single wave piles into one blinding wall of compressed air. "
                "Punch past it, and those waves fold behind you into a razor-sharp Mach cone."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_03_ground_nwave_myth",
            narration_text=(
                "That cone drags across the ground the entire time the jet stays supersonic. "
                "When it passes right over your head, you hear nothing, until the bow shock and tail shock "
                "slam across you in an N-shaped double bang."
            ),
            pause_after_s=0.38,
        ),
        SceneBeat(
            scene_id="scene_04_vapor_cone_condensation",
            narration_text=(
                "And that famous white cloud cone? You don't even have to be supersonic. "
                "Near Mach zero point nine eight, air whipping over the wings drops below the dew point, "
                "flashing water vapor into mist, until the shock wave instantly erases it."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_05_macro_shock_jump",
            narration_text=(
                "Zoom two point five times into the nose shock, and air slams across a boundary thinner than a hair. "
                "In a millionth of a second, pressure leaps sixty-five percent, air bends sharply outward, "
                "and kinetic energy turns straight into heat."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_06_hypersonic_cta",
            narration_text=(
                "Push faster, Mach two, Mach three, Mach five, and the shock cone folds into a glowing plasma needle. "
                "Now here's a puzzle: if a fighter jet cruises at Mach two, can the pilot inside the cockpit "
                "still hear the engines? Drop your answer below."
            ),
            pause_after_s=0.50,
        ),
    ]


def _compose_scene_frame(
    scene_id: str,
    prog: float,
    t_s: float,
    hud: CinematicHUDManager,
    captions: List[Dict[str, Any]],
    cfg: AtmosphereConfig,
    renderer: MachConeRenderer,
    state: Dict[str, Any],
) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]], List[str]]:
    """Composes one complete 1080x1920 frame, returning (frame_bgr, cards, strings)."""
    cards: List[Tuple[int, int, int, int]] = []
    strings: List[str] = []

    if scene_id == "scene_01_hook_mach_cone":
        mach = 1.60
        mu_deg = mach_angle_deg(mach)
        nose = (W // 2, 540)
        frame = renderer.render_huygens_canvas(
            nose_px=nose, mach=mach, phase_t=(t_s * 1.45), direction=(0.0, -1.0),
            scale_px=400.0, exposure=1.45, bloom_strength=0.68,
        )
        _draw_mach_cone_lines(frame, nose, math.radians(mu_deg), length=820.0, color_bgr=(28, 159, 255), thickness=3)
        _draw_fighter_topdown(frame, nose[0], nose[1], scale=1.18, t_s=t_s, afterburner=1.10)

        l1, l2 = "IT PASSES IN TOTAL SILENCE", "THEN THE SKY EXPLODES"
        accent = "#FF9F1C"
        _draw_floating_hook(frame, l1, l2, accent)
        cards.append(_draw_top_pill(frame, rf"$\sin\mu = \frac{{1}}{{M}}\ \cdot\ M = {mach:.2f}\ \cdot\ \mu = {mu_deg:.1f}^\circ$", accent))
        strings.extend([l1, l2])
        state["intensity"] = 0.72 + 0.25 * math.sin(prog * math.pi)

    elif scene_id == "scene_02_mach_barrier_sweep":
        # Continuous sweep M = 0.55 -> 1.00 (at prog=0.44) -> 1.75 (at prog=1.00)
        if prog <= 0.44:
            u = prog / 0.44
            mach = 0.55 + 0.45 * (u ** 0.92)
            regime = r"\mathrm{SUBSONIC}"
            accent = "#38BDF8"
            flash = max(0.0, (u - 0.88) / 0.12) * 0.7
        elif prog <= 0.52:
            u = (prog - 0.44) / 0.08
            mach = 1.00 + 0.08 * u
            regime = r"\mathrm{SONIC\ WALL}"
            accent = "#FFE8D6"
            flash = math.sin(u * math.pi) * 1.1
        else:
            u = (prog - 0.52) / 0.48
            mach = 1.08 + 0.67 * u
            regime = r"\mathrm{SUPERSONIC}"
            accent = "#FF9F1C"
            flash = max(0.0, 1.0 - u * 4.5) * 0.5

        nose = (W // 2, 740)
        frame = renderer.render_huygens_canvas(
            nose_px=nose, mach=mach, phase_t=(t_s * 1.55), direction=(0.0, -1.0),
            scale_px=370.0, exposure=1.44, bloom_strength=0.68, sonic_flash=flash,
        )
        if mach >= 1.04:
            mu_rad = math.asin(1.0 / mach)
            _draw_mach_cone_lines(frame, nose, mu_rad, length=680.0, color_bgr=(28, 159, 255), thickness=3)
        _draw_fighter_topdown(frame, nose[0], nose[1], scale=1.10, t_s=t_s, afterburner=0.75 + 0.45 * min(1.0, mach / 1.5))

        l1, l2 = "CRUSHING THE SOUND BARRIER", "FROM RIPPLES TO A SHOCK CONE"
        _draw_floating_hook(frame, l1, l2, "#FF9F1C")
        cards.append(_draw_top_pill(frame, rf"$M = {mach:.2f}\ \cdot\ {regime}$", accent))
        strings.extend([l1, l2])
        state["intensity"] = min(1.0, 0.45 + 0.55 * (mach / 1.75))

    elif scene_id == "scene_03_ground_nwave_myth":
        frame, s3_cards = _render_scene3_ground_nwave(renderer, cfg, prog, t_s)
        cards.extend(s3_cards)
        l1, l2 = "SILENT DIRECTLY OVERHEAD", "THE DOUBLE-BANG N-WAVE"
        accent = "#FF3366"
        _draw_floating_hook(frame, l1, l2, accent)
        cards.append(_draw_top_pill(frame, r"$\Delta t_{\mathrm{delay}} = 0.69\ \mathrm{s}\ \cdot\ \Delta p_{\max} = 140\ \mathrm{Pa}$", accent))
        strings.extend([l1, l2])
        state["intensity"] = 0.45 + (0.55 if 0.54 <= prog <= 0.74 else 0.15)

    elif scene_id == "scene_04_vapor_cone_condensation":
        frame, s4_cards = _render_scene4_vapor_cone(renderer, prog, t_s)
        cards.extend(s4_cards)
        l1, l2 = "WHY THE CLOUD CONE APPEARS", "ADIABATIC DEW-POINT FLASH"
        accent = "#38BDF8"
        _draw_floating_hook(frame, l1, l2, accent)
        cards.append(_draw_top_pill(frame, r"$M_\infty = 0.98\ \cdot\ T_{\mathrm{local}} = 269\ \mathrm{K} < T_{\mathrm{dew}}$", accent))
        strings.extend([l1, l2])
        state["intensity"] = 0.72 + 0.18 * math.sin(prog * math.pi)

    elif scene_id == "scene_05_macro_shock_jump":
        frame, s5_cards = _render_scene5_macro_shock_jump(renderer, prog, t_s)
        cards.extend(s5_cards)
        sol_macro = solve_oblique_shock(M1=1.60, theta_deg=cfg.theta_deg, gamma=cfg.gamma)
        l1, l2 = "2.5x MACRO SHOCK FRONT", "INSTANT RANKINE-HUGONIOT JUMP"
        accent = "#FF9F1C"
        _draw_floating_hook(frame, l1, l2, accent)
        cards.append(_draw_top_pill(frame, rf"$p_2 / p_1 = {sol_macro.p2_p1:.2f}\ \cdot\ \beta = {sol_macro.beta_deg:.1f}^\circ\ \cdot\ \theta = {sol_macro.theta_deg:.0f}^\circ$", accent))
        strings.extend([l1, l2])
        state["intensity"] = 0.84 + 0.14 * prog

    else:  # scene_06_hypersonic_cta
        # Dramatic sweep M = 1.30 -> 5.00 folding cone into a hypersonic plasma needle
        mach = 1.30 + 3.70 * min(1.0, prog * 1.15)
        mu_deg = mach_angle_deg(mach)
        nose = (W // 2, 500)
        frame = renderer.render_huygens_canvas(
            nose_px=nose, mach=mach, phase_t=(t_s * 1.85), direction=(0.0, -1.0),
            scale_px=410.0, n_pulses=56, ring_spacing=0.072, ring_sigma=0.016,
            exposure=1.52, bloom_strength=0.72,
        )
        _draw_mach_cone_lines(frame, nose, math.radians(mu_deg), length=990.0, color_bgr=(92, 62, 255), thickness=3)
        # Incandescent plasma sparks streaming along hypersonic cone boundary
        mu_r = math.radians(mu_deg)
        for sp_i in range(18):
            s_frac = ((t_s * 1.35 + sp_i * 0.13) % 1.0)
            s_dist = 80.0 + s_frac * 860.0
            side_sgn = -1.0 if sp_i % 2 == 0 else 1.0
            sx = int(round(nose[0] + side_sgn * s_dist * math.sin(mu_r)))
            sy = int(round(nose[1] + s_dist * math.cos(mu_r)))
            if 64 <= sx <= W - 64 and sy <= 1475:
                r_sp = 4 if s_frac < 0.5 else 3
                cv2.circle(frame, (sx, sy), r_sp + 3, (45, 130, 255), -1, cv2.LINE_AA)
                cv2.circle(frame, (sx, sy), r_sp, (215, 248, 255), -1, cv2.LINE_AA)
        _draw_fighter_topdown(frame, nose[0], nose[1], scale=1.18, t_s=t_s, afterburner=1.22, accent_bgr=(95, 195, 255))

        l1, l2 = "MACH 5 HYPERSONIC NEEDLE", "CAN THE PILOT HEAR THE ENGINES?"
        accent = "#FF3366"
        _draw_floating_hook(frame, l1, l2, accent)
        cards.append(_draw_top_pill(frame, rf"$\mu = \arcsin(1/M)\ \cdot\ M = {mach:.2f}\ \cdot\ \mu = {mu_deg:.1f}^\circ$", accent))
        strings.extend([l1, l2])
        state["intensity"] = 0.78 + 0.22 * min(1.0, prog * 1.2)

    # Word-synced English kinetic captions on lower ROI strip
    cap_y0 = 1515
    cap_roi = frame[cap_y0:1695, :, :]
    cap_box = hud.draw_kinetic_captions(
        cap_roi,
        captions=captions,
        current_time_s=t_s,
        accent_color_hex=accent,
        box_y1=15,
        box_y2=160,
        font_size=34,
    )
    if cap_box is not None:
        cards.append((cap_box[0], cap_box[1] + cap_y0, cap_box[2], cap_box[3]))

    return frame, cards, strings


def render_sonic_boom_explainer(
    output_mp4: Path,
    work_dir: Path,
    capturas_dir: Path,
    preview_only: bool = False,
) -> Dict[str, Any]:
    """
    Runs the complete Voiceover-First pipeline:
      1. Synthesizes English narration & word-level timestamps (`ContinuumNarrator`)
      2. Initializes compressible physics config & Solar Incandescent HDR renderer
      3. Exports & QA-certifies all 6 scene keyframes (+ hero capture)
      4. Unless `preview_only=True`, pipes 1080x1920 @ 60 FPS frames into FFmpeg + 3-layer audio.
    """
    work_dir = Path(work_dir)
    capturas_dir = Path(capturas_dir)
    output_mp4 = Path(output_mp4)
    work_dir.mkdir(parents=True, exist_ok=True)
    capturas_dir.mkdir(parents=True, exist_ok=True)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    print("[1/4] Synthesizing English Voiceover & Word Timestamps...")
    narrator = ContinuumNarrator(work_dir=work_dir, voice_engine="auto", speech_rate="+5%")
    beats = build_sonic_boom_beats()
    timeline = narrator.build_timeline(beats)
    total_s = float(timeline["total_duration_s"])
    total_frames = int(round(total_s * FPS))
    scenes = timeline["scenes"]
    captions = timeline["captions"]
    print(
        f"      Voice engine: {timeline.get('engine_used')} | "
        f"Duration: {total_s:.2f}s ({total_frames} frames @ {FPS} FPS)"
    )

    print("[2/4] Initializing Exact Compressible Gas Dynamics & Solar HDR Renderer...")
    cfg = AtmosphereConfig()
    sol = solve_oblique_shock(M1=1.60, theta_deg=cfg.theta_deg, gamma=cfg.gamma)
    print(
        f"      a_inf={cfg.a_inf:.2f} m/s | M=1.60 mu={sol.mu_deg:.2f} deg | "
        f"beta={sol.beta_deg:.2f} deg | p2/p1={sol.p2_p1:.3f}"
    )

    renderer = MachConeRenderer(out_w=W, out_h=H)
    hud = CinematicHUDManager(width=W, height=H, theme=THEME_SOLAR)
    state: Dict[str, Any] = {"intensity": 0.7}
    captures: List[str] = []

    if preview_only:
        for idx, sc in enumerate(scenes):
            sc_id = sc["scene_id"]
            prog = 0.58 if sc_id != "scene_02_mach_barrier_sweep" else 0.72
            t_mid = float(sc["start_s"]) + prog * float(sc["speech_duration_s"])
            frame, cards, strings = _compose_scene_frame(
                sc_id, prog, t_mid, hud, captions, cfg, renderer, state
            )
            assert_frame_layout(frame, name=sc_id, cards=cards, strings=strings, save_diagnostic_on_fail=True)
            cap_path = capturas_dir / f"{sc_id}.png"
            cv2.imwrite(str(cap_path), frame)
            captures.append(str(cap_path))
            if idx == 0:
                hero_path = capturas_dir / "sonic_boom_hero_en.png"
                cv2.imwrite(str(hero_path), frame)
                captures.append(str(hero_path))
        print(f"      Preview captures saved & QA-certified ({len(captures)} files).")
        return {
            "output_mp4": str(output_mp4),
            "total_duration_s": total_s,
            "total_frames": total_frames,
            "captures": captures,
        }

    print("[3/4] Rendering 1080x1920 @ 60 FPS Solar Incandescent stream via FFmpeg rawvideo pipe...")
    raw_video_mp4 = work_dir / "sonic_boom_video_silent.mp4"
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-s",
        f"{W}x{H}",
        "-pix_fmt",
        "bgr24",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        str(raw_video_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    intensity_curve = np.zeros(total_frames, dtype=np.float32)
    scene_capture_frames: Dict[str, int] = {}
    for sc in scenes:
        frac_cap = 0.72 if sc["scene_id"] == "scene_02_mach_barrier_sweep" else 0.58
        mid_t = float(sc["start_s"]) + frac_cap * float(sc["duration_s"])
        scene_capture_frames[sc["scene_id"]] = min(total_frames - 1, max(0, int(round(mid_t * FPS))))

    t0 = time.time()
    sc_idx = 0
    for f_idx in range(total_frames):
        t_s = f_idx / float(FPS)
        while sc_idx + 1 < len(scenes) and t_s >= float(scenes[sc_idx]["end_s"]):
            sc_idx += 1
        sc = scenes[sc_idx]
        sc_id = sc["scene_id"]
        dur = max(1e-4, float(sc["duration_s"]))
        prog = float(np.clip((t_s - float(sc["start_s"])) / dur, 0.0, 1.0))

        frame, cards, strings = _compose_scene_frame(
            sc_id, prog, t_s, hud, captions, cfg, renderer, state
        )
        intensity_curve[f_idx] = float(state.get("intensity", 0.7))

        if f_idx == scene_capture_frames.get(sc_id):
            assert_frame_layout(frame, name=sc_id, cards=cards, strings=strings, save_diagnostic_on_fail=True)
            cap_path = capturas_dir / f"{sc_id}.png"
            cv2.imwrite(str(cap_path), frame)
            captures.append(str(cap_path))
            if sc_idx == 0:
                hero_path = capturas_dir / "sonic_boom_hero_en.png"
                cv2.imwrite(str(hero_path), frame)
                captures.append(str(hero_path))

        proc.stdin.write(frame.tobytes())
        if (f_idx + 1) % 300 == 0 or f_idx + 1 == total_frames:
            elapsed = time.time() - t0
            fps_rate = (f_idx + 1) / max(1e-3, elapsed)
            print(f"      Frame {f_idx + 1}/{total_frames} ({100.0 * (f_idx + 1) / total_frames:.1f}%) | {elapsed:.1f}s ({fps_rate:.1f} fps)")

    proc.stdin.close()
    stderr_bytes = proc.stderr.read() if proc.stderr else b""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg video encode failed ({ret}): {stderr_bytes.decode('utf-8', 'ignore')}")

    print("[4/4] Synthesizing 3-layer aerodynamic soundscape & muxing mastered AAC audio...")
    sfx_stereo, music_stereo = synthesize_sonic_boom_soundscape(
        timeline=timeline, intensity_curve=intensity_curve, sr=44100
    )
    mixed_wav = work_dir / "sonic_boom_master_mix_44k.wav"
    mix_narrated_audio(
        voice_wav_path=timeline["master_voice_wav"],
        out_wav_path=mixed_wav,
        sfx_stereo=sfx_stereo,
        music_stereo=music_stereo,
        sfx_gain=0.60,
        music_gain=0.28,
        sr=44100,
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_video_mp4),
            "-i",
            str(mixed_wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(output_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    return {
        "output_mp4": str(output_mp4),
        "total_duration_s": total_s,
        "total_frames": total_frames,
        "captures": captures,
    }
