"""
Continuum Lab — Black Hole Gravitational Lensing & Photon Rings
File: src/visualization/render_black_hole_video.py

Voiceover-First 6-Scene Full-Bleed Relativistic Ray-Traced Explainer (1080x1920 @ 60 FPS):
  - Exact Schwarzschild null geodesics integrated with vectorized RK4
  - Full-bleed Gargantua-grade blackbody accretion disk + dual-scale HDR bloom + ACES tone mapping
  - Relativistic Doppler beaming (I_obs = g^4 I_emit) and n=1,2 photon rings
  - Scene 2 vertical split: Flat Euclidean Space vs Curved Schwarzschild Spacetime
  - Scene 3 animated 26-ray RK4 geodesic capture bundle (r_s, r_ph = 1.5 r_s, b_c = 2.60 r_s)
  - Scene 5 2.5x macro zoom onto shadow boundary, n=1 photon ring & Einstein ring
  - Automated visual_qa layout certification + 3-layer mastered English audio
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
from src.audio.black_hole_audio import synthesize_black_hole_soundscape
from src.physics.schwarzschild_geodesics import (
    B_CRIT,
    R_PHOTON,
    R_S,
    BlackHoleRayTracer,
    SchwarzschildGeodesicSolver,
)

W, H = 1080, 1920
FPS = 60

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}
_HOOK_CACHE: Dict[Tuple[str, str, str, int, int], Tuple[np.ndarray, np.ndarray]] = {}
_FULL_EDGE_SCRIM: Optional[np.ndarray] = None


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


def _get_full_edge_scrim() -> np.ndarray:
    """Cached 1080x1920 edge-safe scrim mask for 2D geodesic diagram scenes."""
    global _FULL_EDGE_SCRIM
    if _FULL_EDGE_SCRIM is not None:
        return _FULL_EDGE_SCRIM
    yy, xx = np.ogrid[:H, :W]
    xf = xx.astype(np.float32)
    yf = yy.astype(np.float32)

    lx = np.clip((xf - 20.0) / 48.0, 0.0, 1.0)
    rx = np.clip((W - 20.0 - xf) / 48.0, 0.0, 1.0)
    ty = np.clip((yf - 24.0) / 56.0, 0.0, 1.0)
    by = np.clip((H - 28.0 - yf) / 62.0, 0.0, 1.0)
    border = (lx * rx * ty * by) ** 0.85
    _FULL_EDGE_SCRIM = (0.08 + 0.92 * border)[:, :, None].astype(np.float32)
    return _FULL_EDGE_SCRIM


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
            s_draw.text((cx + dx, top_y + dy), line1, fill=(0, 0, 0, 215), font=f1, anchor="mt")
            s_draw.text((cx + dx, y2 + dy), line2, fill=(0, 0, 0, 215), font=f2, anchor="mt")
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
    width: int = 740,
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
        opacity=0.76,
        card_bg_rgb=(10, 12, 22),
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


def _draw_split_badges_scene2(canvas_bgr: np.ndarray) -> List[Tuple[int, int, int, int]]:
    """Draws luminous horizontal split divider at Y=885 and sleek top/bottom badges."""
    y_split = 885
    cv2.line(canvas_bgr, (72, y_split), (W - 72, y_split), (248, 180, 72), 2, cv2.LINE_AA)

    cards: List[Tuple[int, int, int, int]] = []
    # Top half badge: Flat Euclidean Space
    tx, ty, tw, th = 72, 266, 370, 54
    draw_frosted_card(
        canvas_bgr, tx, ty, tw, th, corner_radius=14,
        border_color_hex="#94A3B8", border_width=1, opacity=0.82, card_bg_rgb=(10, 12, 22),
    )
    draw_latex(
        canvas_bgr, r"$\mathrm{FLAT\ EUCLIDEAN\ SPACE}$",
        tx + tw // 2, ty + th // 2, fontsize=13, color="#E2E8F0", anchor="center", max_width=tw - 36,
    )
    cards.append((tx, ty, tw, th))

    # Bottom half badge: Curved Spacetime
    bx, by, bw, bh = 72, y_split + 18, 370, 54
    draw_frosted_card(
        canvas_bgr, bx, by, bw, bh, corner_radius=14,
        border_color_hex="#FF9F1C", border_width=2, opacity=0.84, card_bg_rgb=(14, 12, 20),
    )
    draw_latex(
        canvas_bgr, r"$\mathrm{CURVED\ SPACETIME}$",
        bx + bw // 2, by + bh // 2, fontsize=13, color="#FBBF24", anchor="center", max_width=bw - 36,
    )
    cards.append((bx, by, bw, bh))
    return cards


def _init_scene3_diagram(solver: SchwarzschildGeodesicSolver) -> Dict[str, Any]:
    """Precomputes the 26 RK4 equatorial photon trajectories and static cosmic backdrop for Scene 3."""
    cx, cy = W // 2, 800
    px_per_m = 27.0

    # Deep space radial background
    yy, xx = np.ogrid[:H, :W]
    dx = (xx - cx) / 540.0
    dy = (yy - cy) / 680.0
    rad = np.exp(-0.85 * (dx * dx + dy * dy))
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = 10.0 + 20.0 * rad   # B
    bg[:, :, 1] = 10.0 + 16.0 * rad   # G
    bg[:, :, 2] = 18.0 + 12.0 * rad   # R

    rng = np.random.default_rng(1919)
    for _ in range(280):
        sx = int(rng.integers(65, W - 65))
        sy = int(rng.integers(260, 1460))
        if math.hypot(sx - cx, sy - cy) > 155:
            b_val = float(rng.uniform(70, 165))
            bg[sy, sx] = (b_val, b_val * 0.95, b_val * 0.85)

    bg_u8 = np.clip(bg, 0, 255).astype(np.uint8)

    # Subtle metric circles on backdrop
    # Event horizon glow halo
    r_eh = int(round(R_S * px_per_m))
    r_ph = int(round(R_PHOTON * px_per_m))
    r_bc = int(round(B_CRIT * px_per_m))

    # Faint coordinate rings
    for r_m in (8.0, 12.0):
        cv2.circle(bg_u8, (cx, cy), int(round(r_m * px_per_m)), (32, 38, 56), 1, cv2.LINE_AA)

    # Impact parameters for 26 symmetric rays arriving from the left (-X)
    b_captured = [-4.95, -4.40, -3.60, -2.60, -1.50, -0.55, 0.55, 1.50, 2.60, 3.60, 4.40, 4.95]
    b_grazing = [-5.55, -5.28, 5.28, 5.55]
    b_escaping = [-12.2, -10.2, -8.4, -7.0, -6.15, 6.15, 7.0, 8.4, 10.2, 12.2]

    rays: List[Dict[str, Any]] = []
    for group_name, b_list, col_hex in [
        ("captured", b_captured, "#FB7185"),
        ("grazing", b_grazing, "#FBBF24"),
        ("escaping", b_escaping, "#38BDF8"),
    ]:
        col_bgr = hex_to_bgr(col_hex)
        for b_val in b_list:
            xs_m, ys_m, is_cap, defl = solver.compute_equatorial_ray(b_val, r_start=16.5, psi_max=3.2 * math.pi, n_steps=850)
            pts_px = np.stack(
                [cx + xs_m * px_per_m, cy - ys_m * px_per_m], axis=1
            ).astype(np.float32)
            # Clip points cleanly to diagram frame [80, 1000] x [340, 1240]
            mask = (
                (pts_px[:, 0] >= 78.0)
                & (pts_px[:, 0] <= W - 78.0)
                & (pts_px[:, 1] >= 325.0)
                & (pts_px[:, 1] <= 1235.0)
            )
            if np.sum(mask) < 4:
                continue
            pts_vis = pts_px[mask]
            # Cumulative arc length for smooth animated wave-packets
            diffs = np.diff(pts_vis, axis=0)
            seg_len = np.sqrt(np.sum(diffs * diffs, axis=1))
            cum_s = np.concatenate([[0.0], np.cumsum(seg_len)])
            rays.append(
                {
                    "group": group_name,
                    "b": b_val,
                    "pts_i32": pts_vis.astype(np.int32).reshape(-1, 1, 2),
                    "pts_f": pts_vis,
                    "cum_s": cum_s,
                    "total_len": float(cum_s[-1]),
                    "col_bgr": col_bgr,
                    "captured": is_cap,
                }
            )

    return {
        "bg_u8": bg_u8,
        "cx": cx,
        "cy": cy,
        "r_eh": r_eh,
        "r_ph": r_ph,
        "r_bc": r_bc,
        "rays": rays,
    }


def _render_scene3_ray_diagram(diag: Dict[str, Any], prog: float, t_s: float) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]]]:
    """Draws the animated 26-ray RK4 geodesic diagram + lower formula card."""
    frame = diag["bg_u8"].copy()
    cx, cy = diag["cx"], diag["cy"]
    r_eh, r_ph, r_bc = diag["r_eh"], diag["r_ph"], diag["r_bc"]

    # Draw shadow boundary circle (b_c = 2.60 r_s)
    cv2.circle(frame, (cx, cy), r_bc, hex_to_bgr("#38BDF8"), 2, cv2.LINE_AA)

    # Draw rays + animated glowing photon pulses
    glow_layer = np.zeros_like(frame, dtype=np.float32)
    reveal = min(1.0, prog * 2.2)

    for idx, ray in enumerate(diag["rays"]):
        pts_i = ray["pts_i32"]
        n_pts = len(pts_i)
        n_draw = max(2, int(round(n_pts * reveal)))
        col = ray["col_bgr"]
        thickness = 2 if ray["group"] == "grazing" else 1
        cv2.polylines(frame, [pts_i[:n_draw]], False, tuple(int(c * 0.65) for c in col), thickness, cv2.LINE_AA)
        cv2.polylines(glow_layer, [pts_i[:n_draw]], False, col, thickness + 1, cv2.LINE_AA)

        # Animated photon wave-packet along ray
        tot = max(1.0, ray["total_len"])
        s_pos = ((t_s * 240.0 + idx * 57.0) % tot) * min(1.0, reveal * 1.15)
        p_idx = int(np.searchsorted(ray["cum_s"], s_pos))
        p_idx = min(n_draw - 1, max(0, p_idx))
        px, py = int(ray["pts_f"][p_idx, 0]), int(ray["pts_f"][p_idx, 1])
        cv2.circle(glow_layer, (px, py), 6, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(glow_layer, (px, py), 10, col, 2, cv2.LINE_AA)

    # Dashed amber photon sphere (r_ph = 1.5 r_s)
    n_dashes = 36
    amber = hex_to_bgr("#FBBF24")
    for k in range(0, n_dashes, 2):
        a0 = 360.0 * k / n_dashes
        a1 = 360.0 * (k + 1.15) / n_dashes
        cv2.ellipse(frame, (cx, cy), (r_ph, r_ph), 0.0, a0, a1, amber, 2, cv2.LINE_AA)
        cv2.ellipse(glow_layer, (cx, cy), (r_ph, r_ph), 0.0, a0, a1, amber, 2, cv2.LINE_AA)

    # Composite glow
    bloom = cv2.GaussianBlur(glow_layer, (0, 0), 5.0)
    frame = np.clip(frame.astype(np.float32) + bloom * 0.55, 0, 255).astype(np.uint8)

    # Solid black Event Horizon (r_s) on top with subtle crimson rim
    cv2.circle(frame, (cx, cy), r_eh + 2, hex_to_bgr("#FB7185"), 2, cv2.LINE_AA)
    cv2.circle(frame, (cx, cy), r_eh, (4, 4, 8), -1, cv2.LINE_AA)

    # Apply safe-zone edge scrim
    frame = np.clip(frame.astype(np.float32) * _get_full_edge_scrim(), 0, 255).astype(np.uint8)

    # Crisp inline labels kept well inside safe area on dark backdrop
    draw_latex(frame, r"$r_s$", cx, cy, fontsize=14, color="#FDA4AF", anchor="center", max_width=70)
    draw_latex(
        frame,
        r"$r_{\mathrm{ph}} = 1.5\,r_s$",
        cx + 215,
        cy - 185,
        fontsize=14,
        color="#FBBF24",
        anchor="mid_left",
        max_width=210,
    )
    draw_latex(
        frame,
        r"$b_c = 2.60\,r_s$",
        cx + 215,
        cy + 185,
        fontsize=14,
        color="#38BDF8",
        anchor="mid_left",
        max_width=210,
    )

    # Clean lower formula + legend card (Y=1265, h=155)
    cards: List[Tuple[int, int, int, int]] = []
    cw, ch = 900, 155
    cx_card, cy_card = (W - cw) // 2, 1265
    draw_frosted_card(
        frame, cx_card, cy_card, cw, ch, corner_radius=20,
        border_color_hex="#38BDF8", border_width=1, opacity=0.84, card_bg_rgb=(10, 12, 22),
    )
    draw_latex(
        frame,
        r"$r_{\mathrm{ph}} = 1.5\,r_s \quad \longrightarrow \quad b_c = \frac{3\sqrt{3}}{2}\,r_s \approx 2.60\,r_s$",
        W // 2,
        cy_card + 50,
        fontsize=17,
        color="#FFFFFF",
        anchor="center",
        max_width=cw - 56,
    )
    # 3 color-coded legend dots + labels with generous spacing (zero overlap)
    legend_items = [
        (cx_card + 44, cx_card + 62, "#FB7185", r"$\mathrm{Captured}\ (b < b_c)$"),
        (cx_card + 312, cx_card + 330, "#FBBF24", r"$\mathrm{Photon\ Sphere}\ (1.5\,r_s)$"),
        (cx_card + 634, cx_card + 652, "#38BDF8", r"$\mathrm{Escaping}\ (b > b_c)$"),
    ]
    for dot_x, text_x, lhex, ltex in legend_items:
        cv2.circle(frame, (dot_x, cy_card + 116), 6, hex_to_bgr(lhex), -1, cv2.LINE_AA)
        draw_latex(frame, ltex, text_x, cy_card + 116, fontsize=12, color=lhex, anchor="mid_left", max_width=245)

    cards.append((cx_card, cy_card, cw, ch))
    return frame, cards


def _draw_doppler_boost_card_scene4(
    canvas_bgr: np.ndarray,
    doppler_strength: float,
    accent_hex: str,
) -> Tuple[int, int, int, int]:
    """Draws a compact translucent Doppler beaming intensity curve I_obs / I_emit = g^4."""
    w, h = 330, 215
    x, y = W - 70 - w, 1255
    draw_frosted_card(
        canvas_bgr, x=x, y=y, width=w, height=h, corner_radius=18,
        border_color_hex=accent_hex, border_width=1, opacity=0.84, card_bg_rgb=(10, 12, 22),
    )

    px0, px1 = x + 32, x + w - 28
    py0, py1 = y + 54, y + h - 44

    # Baseline g^4 = 1.0 reference line
    xs = np.linspace(-1.0, 1.0, 140)
    # Approaching side (x < 0) boosted; receding side (x > 0) dimmed
    beta = 0.50 * float(doppler_strength)
    g_curve = 1.0 / np.maximum(0.38, 1.0 + beta * xs * 0.92)
    i_ratio = g_curve ** 4.0
    max_i = 12.0

    pxs = np.linspace(px0, px1, len(xs)).astype(np.int32)
    pys = (py1 - np.clip(i_ratio / max_i, 0.0, 1.0) * (py1 - py0)).astype(np.int32)

    cv2.line(canvas_bgr, (px0, py1), (px1, py1), (95, 108, 130), 1, cv2.LINE_AA)
    cv2.line(canvas_bgr, ((px0 + px1) // 2, py0), ((px0 + px1) // 2, py1), (65, 76, 98), 1, cv2.LINE_AA)

    pts = np.stack([pxs, pys], axis=1).reshape(-1, 1, 2)
    cv2.polylines(canvas_bgr, [pts], False, hex_to_bgr("#38BDF8"), 3, cv2.LINE_AA)
    # Highlight approaching peak dot
    cv2.circle(canvas_bgr, (pxs[0], pys[0]), 6, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas_bgr, (pxs[0], pys[0]), 10, hex_to_bgr("#38BDF8"), 1, cv2.LINE_AA)

    peak_boost = float(i_ratio[0])
    draw_latex(
        canvas_bgr,
        r"$\mathrm{Doppler\ Boost}\ (g^4)$",
        x + w // 2,
        y + 26,
        fontsize=12,
        color="#E2E8F0",
        anchor="center",
        max_width=w - 36,
    )
    draw_latex(
        canvas_bgr,
        rf"$\mathrm{{APPROACH}}\ {peak_boost:.1f}\times\ \cdot\ \mathrm{{RECEDE}}$",
        x + w // 2,
        y + h - 20,
        fontsize=11,
        color="#38BDF8",
        anchor="center",
        max_width=w - 32,
    )
    return (x, y, w, h)


def _draw_macro_callouts_scene5(
    canvas_bgr: np.ndarray,
    zoom: float,
    center_offset_m: Tuple[float, float],
    fov_half_width_m: float,
    progress: float,
) -> List[Tuple[int, int, int, int]]:
    """
    Projects exact physical landmarks (Shadow Boundary b_c, n=1 Photon Ring, Einstein Ring)
    through the Scene 5 macro camera and draws crisp non-overlapping frosted callouts.
    """
    cards: List[Tuple[int, int, int, int]] = []
    if progress < 0.14:
        return cards

    scale_m = fov_half_width_m / max(0.5, float(zoom))
    ox, oy = center_offset_m

    def _bh_to_px(mx: float, my: float) -> Tuple[int, int]:
        nx = (mx - ox) / scale_m
        ny = (my - oy) / scale_m
        px = int(round((nx + 1.0) * 0.5 * W))
        py = int(round((H / float(W) - ny) * 0.5 * W))
        return px, py

    # 3 distinct landmarks: Shadow Edge (b_c), n=1 Photon Ring, and Einstein Ring (b_E ~ 7.33M)
    ang1 = math.radians(146.0)  # Upper-left shadow boundary
    ang2 = math.radians(102.0)  # Upper photon ring (n=1)
    ang3 = math.radians(-50.0)  # Lower-right Einstein ring arc (b_E ~ 7.33M)

    targets = [
        (
            _bh_to_px(B_CRIT * math.cos(ang1), B_CRIT * math.sin(ang1)),
            (235, 345),
            r"$\mathrm{SHADOW\ EDGE}\ (2.60\,r_s)$",
            "#FB7185",
        ),
        (
            _bh_to_px((B_CRIT + 0.16) * math.cos(ang2), (B_CRIT + 0.16) * math.sin(ang2)),
            (765, 395),
            r"$n = 1\ \mathrm{PHOTON\ RING}$",
            "#FBBF24",
        ),
        (
            _bh_to_px(7.33 * math.cos(ang3), 7.33 * math.sin(ang3)),
            (775, 1345),
            r"$\mathrm{EINSTEIN\ RING}$",
            "#38BDF8",
        ),
    ]

    for (tx, ty), (lx, ly), label_tex, col_hex in targets:
        tx_c = int(np.clip(tx, 90, W - 90))
        ty_c = int(np.clip(ty, 270, 1440))
        col_bgr = hex_to_bgr(col_hex)

        cv2.circle(canvas_bgr, (tx_c, ty_c), 24, col_bgr, 2, cv2.LINE_AA)
        cv2.circle(canvas_bgr, (tx_c, ty_c), 5, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.line(canvas_bgr, (tx_c, ty_c), (lx, ly), col_bgr, 2, cv2.LINE_AA)

        pw, ph = 290, 44
        cx0 = int(np.clip(lx - pw // 2, 70, W - 70 - pw))
        cy0 = int(np.clip(ly - ph // 2, 265, 1435 - ph))
        draw_frosted_card(
            canvas_bgr, cx0, cy0, pw, ph, corner_radius=14,
            border_color_hex=col_hex, border_width=1, opacity=0.88, card_bg_rgb=(10, 12, 22),
        )
        draw_latex(
            canvas_bgr, label_tex, cx0 + pw // 2, cy0 + ph // 2,
            fontsize=12, color="#FFFFFF", anchor="center", max_width=pw - 28,
        )
        cards.append((cx0, cy0, pw, ph))

    return cards


def build_black_hole_beats() -> List[SceneBeat]:
    """Voiceover-First 6-scene narrative script in English."""
    return [
        SceneBeat(
            scene_id="scene_01_hook_see_the_back",
            narration_text=(
                "A black hole traps all light. "
                "So why are you staring straight at the back side of its glowing disk right now?"
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_02_flat_vs_curved",
            narration_text=(
                "In flat space, light travels in straight lines, hiding the back of the disk behind the sphere. "
                "Near a black hole, spacetime curves so violently that light from behind bends up and over the top, straight into your eyes."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_03_shadow_paradox",
            narration_text=(
                "Even stranger, the black shadow you see isn't the event horizon. "
                "Gravity pulls passing photons inward so hard that any light within two point six Schwarzschild radii gets captured, "
                "making the shadow nearly three times wider than the horizon itself."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_04_doppler_beaming",
            narration_text=(
                "Now watch why one side blinds you while the other fades. "
                "That superheated gas whips around at half the speed of light. "
                "Relativistic Doppler beaming boosts approaching light to the fourth power, creating the lopsided crescent seen in real telescope images."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_05_macro_photon_ring",
            narration_text=(
                "Zoom in two and a half times to the shadow's razor edge. "
                "That hair-thin glowing ring is light that orbited the black hole once, twice, even infinitely many times before escaping, "
                "while distant stars behind it warp into a perfect Einstein ring."
            ),
            pause_after_s=0.35,
        ),
        SceneBeat(
            scene_id="scene_06_payoff_cta",
            narration_text=(
                "If you hovered just outside the photon sphere and looked straight sideways, "
                "would you see the back of your own head? Drop your answer below."
            ),
            pause_after_s=0.45,
        ),
    ]


def _compose_scene_frame(
    scene_id: str,
    prog: float,
    t_s: float,
    hud: CinematicHUDManager,
    captions: List[Dict[str, Any]],
    tracer: BlackHoleRayTracer,
    diag_s3: Dict[str, Any],
    state: Dict[str, Any],
) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]], List[str]]:
    """
    Composes one 1080x1920 BGR frame for `scene_id` at normalized scene progress `prog` in [0, 1].
    """
    cards: List[Tuple[int, int, int, int]] = []
    strings: List[str] = []

    if scene_id == "scene_01_hook_see_the_back":
        theta_deg = 82.0 - 6.0 * prog
        frame = tracer.render_frame(
            theta_0_deg=theta_deg,
            t_anim=t_s,
            zoom=1.02 + 0.08 * prog,
            center_offset_m=(0.0, 0.35),
            doppler_strength=0.88,
            fov_half_width_m=10.8,
            bloom_strength=0.68,
            exposure=1.40,
        )
        l1, l2 = "A BLACK HOLE IS INVISIBLE", "SO WHY CAN YOU SEE ITS BACK?"
        _draw_floating_hook(frame, l1, l2, "#FF9F1C")
        cards.append(_draw_top_pill(frame, r"$\mathrm{SCHWARZSCHILD\ METRIC}\ \cdot\ r_s = 2GM/c^2$", "#FF9F1C"))
        strings.extend([l1, l2])
        accent = "#FF9F1C"
        state["intensity"] = 0.72 + 0.15 * math.sin(prog * math.pi)

    elif scene_id == "scene_02_flat_vs_curved":
        # Top half: Flat Euclidean Space (no lensing, sphere occludes back)
        top_bgr = tracer.render_frame(
            theta_0_deg=77.0,
            t_anim=t_s,
            zoom=1.0,
            center_offset_m=(0.0, -8.50),
            doppler_strength=0.60,
            flat_space=True,
            fov_half_width_m=12.4,
            bloom_strength=0.52,
            exposure=1.35,
        )
        # Bottom half: Curved Spacetime (full Schwarzschild bending reveals upper/lower arches)
        bot_bgr = tracer.render_frame(
            theta_0_deg=77.0,
            t_anim=t_s,
            zoom=1.0,
            center_offset_m=(0.0, 5.15),
            doppler_strength=0.82,
            flat_space=False,
            fov_half_width_m=12.4,
            bloom_strength=0.68,
            exposure=1.40,
        )
        frame = top_bgr
        frame[885:, :, :] = bot_bgr[885:, :, :]

        l1, l2 = "FLAT SPACE VS CURVED SPACETIME", "GRAVITY BENDS THE BACK INTO VIEW"
        _draw_floating_hook(frame, l1, l2, "#FBBF24")
        cards.append(_draw_top_pill(frame, r"$\frac{d^2 u}{d\phi^2} + u = \frac{3}{2}\,r_s\,u^2$", "#FBBF24"))
        cards.extend(_draw_split_badges_scene2(frame))
        strings.extend([l1, l2])
        accent = "#FBBF24"
        state["intensity"] = 0.65 + 0.20 * prog

    elif scene_id == "scene_03_shadow_paradox":
        frame, s3_cards = _render_scene3_ray_diagram(diag_s3, prog, t_s)
        cards.extend(s3_cards)
        l1, l2 = "THE SHADOW PARADOX", "2.6x BIGGER THAN THE HORIZON"
        _draw_floating_hook(frame, l1, l2, "#38BDF8")
        cards.append(_draw_top_pill(frame, r"$b_c = \frac{3\sqrt{3}}{2}\,r_s \approx 2.60\,r_s$", "#38BDF8"))
        strings.extend([l1, l2])
        accent = "#38BDF8"
        state["intensity"] = 0.58 + 0.25 * prog

    elif scene_id == "scene_04_doppler_beaming":
        # Smoothly ignite relativistic Doppler beaming from 0 -> 1
        s_ramp = float(np.clip(prog * 1.35, 0.0, 1.0))
        doppler = s_ramp * s_ramp * (3.0 - 2.0 * s_ramp)
        frame = tracer.render_frame(
            theta_0_deg=78.5,
            t_anim=t_s * 1.15,
            zoom=1.06 + 0.04 * prog,
            center_offset_m=(0.0, 0.50),
            doppler_strength=doppler,
            fov_half_width_m=10.6,
            bloom_strength=0.72,
            exposure=1.42,
        )
        l1, l2 = "RELATIVISTIC DOPPLER BEAMING", "HALF THE SPEED OF LIGHT"
        _draw_floating_hook(frame, l1, l2, "#38BDF8")
        cards.append(_draw_top_pill(frame, r"$I_{\mathrm{obs}} = g^4 I_{\mathrm{emit}}\ \cdot\ v_{\mathrm{ISCO}} = 0.50\,c$", "#38BDF8"))
        cards.append(_draw_doppler_boost_card_scene4(frame, doppler, "#38BDF8"))
        strings.extend([l1, l2])
        accent = "#38BDF8"
        state["intensity"] = 0.60 + 0.38 * doppler

    elif scene_id == "scene_05_macro_photon_ring":
        ease = prog * prog * (3.0 - 2.0 * prog)
        zoom = 1.0 + 0.85 * ease
        cx_m = -1.25 * ease
        cy_m = 0.25 * ease
        # Background quasar sweeps right behind BH to warp into a glowing cyan Einstein ring (b_E ~ 7.33M)
        qx = 0.03 * (1.0 - ease)
        qy = 0.02 * (1.0 - ease)
        fov_m = 11.0

        frame = tracer.render_frame(
            theta_0_deg=79.0,
            t_anim=t_s,
            zoom=zoom,
            center_offset_m=(cx_m, cy_m),
            doppler_strength=0.95,
            bg_source_offset=(qx, qy),
            bg_source_strength=3.4 * (0.35 + 0.65 * ease),
            fov_half_width_m=fov_m,
            bloom_strength=0.72,
            exposure=1.40,
        )
        cards.extend(_draw_macro_callouts_scene5(frame, zoom, (cx_m, cy_m), fov_m, prog))
        l1, l2 = "2.5x MACRO PHOTON RING", "LIGHT TRAPPED IN ORBIT"
        _draw_floating_hook(frame, l1, l2, "#FDE047")
        cards.append(_draw_top_pill(frame, rf"$\mathrm{{OPTICAL\ ZOOM}} = {zoom:.2f}\times\ \cdot\ n = 1, 2\ \mathrm{{RINGS}}$", "#FDE047"))
        strings.extend([l1, l2])
        accent = "#FDE047"
        state["intensity"] = 0.78 + 0.22 * ease

    else:  # scene_06_payoff_cta
        theta_deg = 78.0 - 18.0 * math.sin(math.pi * prog)
        zoom = 1.04 + 0.06 * math.sin(math.pi * prog)
        frame = tracer.render_frame(
            theta_0_deg=theta_deg,
            t_anim=t_s,
            zoom=zoom,
            center_offset_m=(0.0, 0.30),
            doppler_strength=1.0,
            bg_source_offset=None,
            bg_source_strength=0.0,
            fov_half_width_m=10.8,
            bloom_strength=0.72,
            exposure=1.42,
        )
        l1, l2 = "GRAVITY IS NOT A FORCE", "IT IS THE SHAPE OF SPACE"
        _draw_floating_hook(frame, l1, l2, "#FF9F1C")
        cards.append(_draw_top_pill(frame, r"$r_{\mathrm{ph}} = 1.5\,r_s\ \cdot\ \Delta\phi \approx 2 r_s / b$", "#FF9F1C"))
        strings.extend([l1, l2])
        accent = "#FF9F1C"
        state["intensity"] = 0.85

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


def render_black_hole_explainer(
    output_mp4: Path,
    work_dir: Path,
    capturas_dir: Path,
    preview_only: bool = False,
) -> Dict[str, Any]:
    """
    Runs the complete Voiceover-First pipeline:
      1. Synthesizes English narration & word-level timestamps (`ContinuumNarrator`)
      2. Precomputes Schwarzschild RK4 geodesic lookup table & Scene 3 ray bundle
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
    beats = build_black_hole_beats()
    timeline = narrator.build_timeline(beats)
    total_s = float(timeline["total_duration_s"])
    total_frames = int(round(total_s * FPS))
    scenes = timeline["scenes"]
    captions = timeline["captions"]
    print(
        f"      Voice engine: {timeline.get('engine_used')} | "
        f"Duration: {total_s:.2f}s ({total_frames} frames @ {FPS} FPS)"
    )

    print("[2/4] Precomputing Schwarzschild RK4 Null Geodesic Table & Ray Bundles...")
    solver = SchwarzschildGeodesicSolver()
    tracer = BlackHoleRayTracer(solver=solver, out_w=W, out_h=H, render_scale=0.5)
    diag_s3 = _init_scene3_diagram(solver)
    hud = CinematicHUDManager(width=W, height=H, theme=THEME_SOLAR)
    state: Dict[str, Any] = {"intensity": 0.7}
    captures: List[str] = []

    if preview_only:
        for idx, sc in enumerate(scenes):
            sc_id = sc["scene_id"]
            prog = 0.72 if sc_id == "scene_04_doppler_beaming" else 0.58
            t_mid = float(sc["start_s"]) + 0.52 * float(sc["speech_duration_s"])
            frame, cards, strings = _compose_scene_frame(
                sc_id, prog, t_mid, hud, captions, tracer, diag_s3, state
            )
            assert_frame_layout(frame, name=sc_id, cards=cards, strings=strings, save_diagnostic_on_fail=True)
            cap_path = capturas_dir / f"{sc_id}.png"
            cv2.imwrite(str(cap_path), frame)
            captures.append(str(cap_path))
            if idx == 3:
                hero_path = capturas_dir / "black_hole_hero_en.png"
                cv2.imwrite(str(hero_path), frame)
                captures.append(str(hero_path))
        print(f"      Preview captures saved & QA-certified ({len(captures)} files).")
        return {
            "output_mp4": str(output_mp4),
            "total_duration_s": total_s,
            "total_frames": total_frames,
            "captures": captures,
        }

    print("[3/4] Rendering 1080x1920 @ 60 FPS relativistic stream via FFmpeg rawvideo pipe...")
    raw_video_mp4 = work_dir / "black_hole_video_silent.mp4"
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
    for idx, sc in enumerate(scenes):
        frac_cap = 0.72 if sc["scene_id"] == "scene_04_doppler_beaming" else 0.58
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
            sc_id, prog, t_s, hud, captions, tracer, diag_s3, state
        )
        intensity_curve[f_idx] = float(state.get("intensity", 0.7))

        if f_idx == scene_capture_frames.get(sc_id):
            assert_frame_layout(frame, name=sc_id, cards=cards, strings=strings, save_diagnostic_on_fail=True)
            cap_path = capturas_dir / f"{sc_id}.png"
            cv2.imwrite(str(cap_path), frame)
            captures.append(str(cap_path))
            if sc_idx == 3:
                hero_path = capturas_dir / "black_hole_hero_en.png"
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

    print("[4/4] Synthesizing 3-layer cosmic soundscape & muxing mastered AAC audio...")
    sfx_stereo, music_stereo = synthesize_black_hole_soundscape(
        timeline=timeline, intensity_curve=intensity_curve, sr=44100
    )
    mixed_wav = work_dir / "black_hole_master_mix_44k.wav"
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
