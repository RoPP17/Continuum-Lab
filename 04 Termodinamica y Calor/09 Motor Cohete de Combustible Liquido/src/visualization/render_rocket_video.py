"""
Continuum Lab — Liquid Rocket Engine Multi-Scene Narrated Video Renderer
File: src/visualization/render_rocket_video.py

Voiceover-First 9:16 @ 60 FPS Production (English-Only, Solar Incandescent):
  - Driven by exact 1D isentropic de Laval compressible flow, Rao parabolic bell
    contour, Bartz conjugate regenerative cooling, and 36,000 RPM turbopump
    physics (liquid_rocket_sim.py)
  - 2x supersampled machined rocket engine cutaway with glowing regenerative cooling
    channels, coaxial swirl injectors, supersonic Mach shock diamonds, and
    2.5x macro sonic throat thermal cross-section
  - Pre-baked static scene canvases + half-res HDR Gaussian bloom for >10x speed
  - Validates all 6 scenes via visual_qa.assert_frame_layout and saves PNG captures
"""

import math
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

MODULE_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = MODULE_ROOT.parents[1]
SKILL_ROOT = PROJECT_ROOT / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

for p in (str(MODULE_ROOT), str(SKILL_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from core import (
    THEME_SOLAR,
    CinematicHUDManager,
    ContinuumNarrator,
    SceneBeat,
    assert_frame_layout,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    mix_narrated_audio,
)
from core.narrator import build_caption_chunks
from src.audio.rocket_audio import synthesize_rocket_audio_layers
from src.physics.liquid_rocket_sim import (
    RocketEngineParams,
    compute_nozzle_axial_profile,
    nozzle_radius_profile,
)

WIDTH, HEIGHT = 1080, 1920
FPS = 60

_ENGINE_SPRITE_CACHE: Dict[Tuple[int, int, float, float], Tuple[np.ndarray, np.ndarray]] = {}
_ENGINE_BASE_CACHE: Dict[Tuple[int, int, int, int, float], Dict[str, Any]] = {}


def build_rocket_storyboard() -> List[SceneBeat]:
    """6-scene English storyboard (curious hook, visual rhythm, debate CTA)."""
    return [
        SceneBeat(
            scene_id="01_hook_paradox",
            narration_text=(
                "Inside this rocket nozzle, the flame burns at thirty-five hundred Kelvin, "
                "twice the melting point of copper! So how does the metal survive without vaporizing in half a second?"
            ),
            pause_after_s=0.22,
            exaggeration=0.80,
            cues={"flame_cue": "flame"},
        ),
        SceneBeat(
            scene_id="02_turbopump_heart",
            narration_text=(
                "Meet the secret heart on top: a thirty-six thousand RPM turbopump! "
                "Small enough to fit in a backpack, yet packing fifty-five megawatts to blast six hundred fifty kilograms of icy propellant every second!"
            ),
            pause_after_s=0.22,
            exaggeration=0.78,
            cues={"pump_cue": "turbopump"},
        ),
        SceneBeat(
            scene_id="03_regen_cooling_wall",
            narration_text=(
                "Zoom into the nozzle throat wall! Before the cryogenic fuel ever burns, "
                "it races at minus one hundred sixty degrees through hundreds of micro-channels milled inside the copper skin, "
                "soaking up eighty-two megawatts per square meter!"
            ),
            pause_after_s=0.24,
            exaggeration=0.82,
            cues={"coolant_cue": "cryogenic"},
        ),
        SceneBeat(
            scene_id="04_injector_combustion",
            narration_text=(
                "Now that pre-heated fuel shoots into the injector dome, "
                "colliding with liquid oxygen at two hundred bar to unleash a thirty-five hundred Kelvin plasma fireball!"
            ),
            pause_after_s=0.22,
            exaggeration=0.82,
            cues={"ignite_cue": "unleash"},
        ),
        SceneBeat(
            scene_id="05_delaval_throat_mach",
            narration_text=(
                "As the gas squeezes through the narrow de Laval throat, it chokes at Mach one, "
                "then explodes down the parabolic bell to Mach four point two, over twelve thousand kilometers per hour!"
            ),
            pause_after_s=0.24,
            exaggeration=0.80,
            cues={"mach_cue": "explodes"},
        ),
        SceneBeat(
            scene_id="06_isp_cta",
            narration_text=(
                "Two point three meganewtons of thrust, kept alive by its own freezing fuel. "
                "For deep space missions, would you pick high-thrust methane or ultra-efficient liquid hydrogen?"
            ),
            pause_after_s=0.35,
            exaggeration=0.78,
            cues={"thrust_cue": "meganewtons"},
        ),
    ]


def _lerp(a: float, b: float, u: float) -> float:
    uc = max(0.0, min(1.0, u))
    return a + (b - a) * uc


def _lerp_bgr(c0: Tuple[int, int, int], c1: Tuple[int, int, int], u: float) -> Tuple[int, int, int]:
    uc = max(0.0, min(1.0, u))
    return (
        int(c0[0] + (c1[0] - c0[0]) * uc),
        int(c0[1] + (c1[1] - c0[1]) * uc),
        int(c0[2] + (c1[2] - c0[2]) * uc),
    )


def _get_vertical_engine_sprite(
    box_w: int,
    box_h: int,
    top_y_local: float,
    scale_px_per_m: float,
    params: RocketEngineParams,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Pre-renders a 2x supersampled machined aerospace cutaway sprite of the vertical
    rocket engine (turbopump dome + cryogenic manifolds + regenerative copper liner
    + Inconel structural bell ribs) and downsamples with INTER_AREA.
    """
    key = (box_w, box_h, round(top_y_local, 1), round(scale_px_per_m, 1))
    if key in _ENGINE_SPRITE_CACHE:
        return _ENGINE_SPRITE_CACHE[key]

    ss = 2
    sw, sh = box_w * ss, box_h * ss
    img = np.zeros((sh, sw, 3), dtype=np.uint8)
    mask = np.zeros((sh, sw), dtype=np.uint8)

    cx_s = sw * 0.5
    ty_s = top_y_local * ss
    sc_s = scale_px_per_m * ss

    x_m = np.linspace(0.0, params.x_length_m, 180)
    r_m, _, _ = nozzle_radius_profile(x_m, params)
    wall_vis = 0.044 + 0.012 * (x_m < params.x_throat_m)
    r_out_m = r_m + wall_vis

    pts_left_out = np.stack([cx_s - r_out_m * sc_s, ty_s + x_m * sc_s], axis=1)
    pts_right_out = np.stack([cx_s + r_out_m[::-1] * sc_s, ty_s + x_m[::-1] * sc_s], axis=1)
    shell_poly = np.round(np.vstack([pts_left_out, pts_right_out])).astype(np.int32)

    pts_left_in = np.stack([cx_s - r_m * sc_s, ty_s + x_m * sc_s], axis=1)
    pts_right_in = np.stack([cx_s + r_m[::-1] * sc_s, ty_s + x_m[::-1] * sc_s], axis=1)
    cav_poly = np.round(np.vstack([pts_left_in, pts_right_in])).astype(np.int32)

    cv2.fillPoly(mask, [shell_poly], 255)
    cv2.fillPoly(img, [shell_poly], (64, 70, 84))

    xs = np.linspace(-1.0, 1.0, sw, dtype=np.float32)[None, :]
    sheen = (0.78 + 0.28 * np.cos(xs * 2.4)).astype(np.float32)
    shell_m = np.zeros((sh, sw), dtype=np.uint8)
    cv2.fillPoly(shell_m, [shell_poly], 255)
    cv2.fillPoly(shell_m, [cav_poly], 0)
    sm_idx = shell_m > 0
    for ch_i, base_c in enumerate((66, 72, 86)):
        plane = np.clip(base_c * sheen, 20, 140).astype(np.uint8)
        plane_full = np.broadcast_to(plane, (sh, sw))
        img[:, :, ch_i] = np.where(sm_idx, plane_full, img[:, :, ch_i])

    cv2.fillPoly(mask, [cav_poly], 0)
    cv2.fillPoly(img, [cav_poly], (0, 0, 0))

    # Milled CuCrZr copper regenerative cooling channels along left and right wall
    n_ribs = 34
    x_rib = np.linspace(0.04, params.x_length_m - 0.04, n_ribs)
    r_rib, _, _ = nozzle_radius_profile(x_rib, params)
    for side in (-1.0, 1.0):
        liner_in = np.stack([cx_s + side * r_m * sc_s, ty_s + x_m * sc_s], axis=1)
        liner_out = np.stack([cx_s + side * (r_m + 0.015) * sc_s, ty_s + x_m * sc_s], axis=1)[::-1]
        liner_poly = np.round(np.vstack([liner_in, liner_out])).astype(np.int32)
        cv2.fillPoly(img, [liner_poly], (68, 125, 205))

        for idx_r, (xr, rr) in enumerate(zip(x_rib, r_rib)):
            u_warm = 1.0 - (idx_r / max(1, n_ribs - 1))
            ch_col = _lerp_bgr((245, 190, 55), (50, 175, 255), u_warm)
            px_c = int(round(cx_s + side * (rr + 0.024) * sc_s))
            py_c = int(round(ty_s + xr * sc_s))
            rw = max(5, int(0.011 * sc_s))
            rh = max(4, int(0.014 * sc_s))
            cv2.rectangle(img, (px_c - rw // 2, py_c - rh // 2), (px_c + rw // 2, py_c + rh // 2), ch_col, -1)

    # Structural Inconel stiffening hoop flanges ONLY on left/right walls (never across open plasma core!)
    for x_band in (0.14, 0.42, 0.82, 1.22, 1.56):
        rb_arr, _, _ = nozzle_radius_profile(np.array([x_band]), params)
        rb_in = float(rb_arr[0])
        rb_out = rb_in + (0.056 if x_band <= params.x_throat_m else 0.044)
        yb = int(round(ty_s + x_band * sc_s))
        xl_out = int(round(cx_s - rb_out * sc_s - 7))
        xl_in = int(round(cx_s - rb_in * sc_s))
        xr_in = int(round(cx_s + rb_in * sc_s))
        xr_out = int(round(cx_s + rb_out * sc_s + 7))
        cv2.line(mask, (xl_out, yb), (xl_in, yb), 255, 8)
        cv2.line(mask, (xr_in, yb), (xr_out, yb), 255, 8)
        cv2.line(img, (xl_out, yb), (xl_in, yb), (165, 175, 195), 8, lineType=cv2.LINE_AA)
        cv2.line(img, (xr_in, yb), (xr_out, yb), (165, 175, 195), 8, lineType=cv2.LINE_AA)

    # Top injector manifold & turbopump powerhead dome above x = 0
    dome_y0 = int(round(ty_s - 0.34 * sc_s))
    dome_y1 = int(round(ty_s + 0.01 * sc_s))
    r_ch_px = int(round((params.r_chamber_m + 0.056) * sc_s))
    inj_pts = np.array([
        [int(cx_s - r_ch_px), dome_y1],
        [int(cx_s - r_ch_px), dome_y1 - int(0.08 * sc_s)],
        [int(cx_s - int(0.18 * sc_s)), dome_y0 + int(0.08 * sc_s)],
        [int(cx_s + int(0.18 * sc_s)), dome_y0 + int(0.08 * sc_s)],
        [int(cx_s + r_ch_px), dome_y1 - int(0.08 * sc_s)],
        [int(cx_s + r_ch_px), dome_y1],
    ], dtype=np.int32)
    cv2.fillPoly(mask, [inj_pts], 255)
    cv2.fillPoly(img, [inj_pts], (56, 60, 74))
    cv2.polylines(img, [inj_pts], True, (185, 195, 212), 4, lineType=cv2.LINE_AA)

    pump_box = np.array([
        [int(cx_s - int(0.24 * sc_s)), dome_y0],
        [int(cx_s + int(0.24 * sc_s)), dome_y0],
        [int(cx_s + int(0.24 * sc_s)), dome_y0 + int(0.11 * sc_s)],
        [int(cx_s - int(0.24 * sc_s)), dome_y0 + int(0.11 * sc_s)],
    ], dtype=np.int32)
    cv2.fillPoly(mask, [pump_box], 255)
    cv2.fillPoly(img, [pump_box], (78, 84, 98))
    cv2.polylines(img, [pump_box], True, (215, 224, 238), 3, lineType=cv2.LINE_AA)

    # Cryogenic external regen downcomer pipe on right exterior
    x_pipe = np.linspace(0.04, params.x_length_m - 0.08, 22)
    r_pipe = nozzle_radius_profile(x_pipe, params)[0]
    pipe_pts = [[int(round(cx_s + (rr + 0.068) * sc_s)), int(round(ty_s + xr * sc_s))] for xr, rr in zip(x_pipe, r_pipe)]
    pipe_arr = np.array(pipe_pts, dtype=np.int32)
    cv2.polylines(mask, [pipe_arr], False, 255, 14, lineType=cv2.LINE_AA)
    cv2.polylines(img, [pipe_arr], False, (220, 170, 55), 10, lineType=cv2.LINE_AA)

    cv2.polylines(img, [np.round(pts_left_in).astype(np.int32)], False, (215, 228, 245), 4, lineType=cv2.LINE_AA)
    cv2.polylines(img, [np.round(pts_right_in[::-1]).astype(np.int32)], False, (215, 228, 245), 4, lineType=cv2.LINE_AA)
    cv2.polylines(img, [shell_poly], True, (170, 180, 198), 4, lineType=cv2.LINE_AA)

    img_1x = cv2.resize(img, (box_w, box_h), interpolation=cv2.INTER_AREA)
    mask_1x = cv2.resize(mask, (box_w, box_h), interpolation=cv2.INTER_AREA)
    _ENGINE_SPRITE_CACHE[key] = (img_1x, mask_1x)
    return img_1x, mask_1x


def _get_vertical_engine_base(
    bg_frame: np.ndarray,
    cx: int,
    top_y: int,
    scale_px_per_m: float,
    plume_bottom_y: int,
    params: RocketEngineParams,
) -> Dict[str, Any]:
    """Pre-bakes static plasma core, jet plume envelope, soft static bloom, and radius LUT."""
    box_w = 780
    box_h = max(300, plume_bottom_y - (top_y - 110))
    bx0 = max(60, cx - box_w // 2)
    by0 = max(360, top_y - 110)
    bx1 = min(1020, bx0 + box_w)
    by1 = min(plume_bottom_y, by0 + box_h)
    eff_w, eff_h = bx1 - bx0, by1 - by0
    key = (bx0, by0, eff_w, eff_h, round(scale_px_per_m, 1))
    if key in _ENGINE_BASE_CACHE:
        return _ENGINE_BASE_CACHE[key]

    local_cx = cx - bx0
    local_ty = top_y - by0
    sprite_bgr, sprite_mask = _get_vertical_engine_sprite(eff_w, eff_h, float(local_ty), scale_px_per_m, params)

    roi = bg_frame[by0:by1, bx0:bx1].astype(np.float32)
    static_glow = np.zeros_like(roi)

    x_m = np.linspace(0.0, params.x_length_m, 180)
    r_m, _, _ = nozzle_radius_profile(x_m, params)
    pts_l = np.stack([local_cx - r_m * scale_px_per_m, local_ty + x_m * scale_px_per_m], axis=1)
    pts_r = np.stack([local_cx + r_m[::-1] * scale_px_per_m, local_ty + x_m[::-1] * scale_px_per_m], axis=1)
    cav_poly = np.round(np.vstack([pts_l, pts_r])).astype(np.int32)

    cav_mask = np.zeros((eff_h, eff_w), dtype=np.uint8)
    cv2.fillPoly(cav_mask, [cav_poly], 255)

    y_norm = np.clip((np.arange(eff_h, dtype=np.float32) - local_ty) / (params.x_length_m * scale_px_per_m), 0.0, 1.0)
    col_b = np.where(y_norm < 0.30, 195.0 - 220.0 * y_norm, 125.0 - 45.0 * y_norm)
    col_g = np.where(y_norm < 0.30, 238.0 - 110.0 * y_norm, 195.0 - 140.0 * y_norm)
    col_r = np.full_like(y_norm, 255.0)
    plasma_grad = np.stack([col_b, col_g, col_r], axis=1)[:, None, :]

    x_grid = np.abs(np.arange(eff_w, dtype=np.float32) - local_cx)[None, :]
    r_interp = np.interp(y_norm * params.x_length_m, x_m, r_m) * scale_px_per_m
    r_norm = np.clip(x_grid / np.maximum(8.0, r_interp[:, None]), 0.0, 1.0)
    core_boost = (1.0 - 0.52 * (r_norm ** 1.6))[:, :, None]

    c_m = (cav_mask.astype(np.float32) / 255.0)[:, :, None]
    plasma_rgb = np.clip(plasma_grad * core_boost, 0.0, 255.0)
    roi = roi * (1.0 - 0.88 * c_m) + plasma_rgb * (0.88 * c_m)
    static_glow += plasma_rgb * (0.58 * c_m)

    exit_y = int(round(local_ty + params.x_length_m * scale_px_per_m))
    r_exit_px = int(round(params.exit_radius_m * scale_px_per_m))
    plume_len = max(60, eff_h - exit_y - 6)
    if plume_len > 30:
        jet_poly = np.array([
            [local_cx - r_exit_px + 4, exit_y],
            [local_cx + r_exit_px - 4, exit_y],
            [local_cx + int(r_exit_px * 0.52), exit_y + plume_len],
            [local_cx - int(r_exit_px * 0.52), exit_y + plume_len],
        ], dtype=np.int32)
        jet_m = np.zeros((eff_h, eff_w), dtype=np.uint8)
        cv2.fillPoly(jet_m, [jet_poly], 255)
        y_pl = np.clip((np.arange(eff_h, dtype=np.float32) - exit_y) / max(1.0, float(plume_len)), 0.0, 1.0)
        axial_fade = np.where(np.arange(eff_h) >= exit_y, (1.0 - y_pl) ** 1.35, 0.0)[:, None, None]
        rad_fade = np.exp(-2.1 * (np.abs(np.arange(eff_w, dtype=np.float32) - local_cx)[None, :, None] / max(12.0, r_exit_px * 0.80)) ** 2)
        plume_col = np.array([[[175.0, 125.0, 255.0]]], dtype=np.float32)
        jm_f = (jet_m.astype(np.float32) / 255.0)[:, :, None] * axial_fade * rad_fade
        roi += plume_col * jm_f * 0.65
        static_glow += plume_col * jm_f * 0.85

    blur_sm = cv2.GaussianBlur(static_glow, (0, 0), sigmaX=5.0, sigmaY=5.0)
    blur_lg = cv2.GaussianBlur(static_glow, (0, 0), sigmaX=17.0, sigmaY=17.0)
    base_hdr = np.clip(roi + static_glow * 0.36 + blur_sm * 0.52 + blur_lg * 0.40, 0.0, 255.0)

    rng = np.random.default_rng(46)
    n_p = 90
    cache_entry = {
        "bx0": bx0,
        "by0": by0,
        "bx1": bx1,
        "by1": by1,
        "eff_w": eff_w,
        "eff_h": eff_h,
        "local_cx": local_cx,
        "local_ty": local_ty,
        "exit_y": exit_y,
        "r_exit_px": r_exit_px,
        "plume_len": plume_len,
        "x_m": x_m,
        "r_m": r_m,
        "base_hdr": base_hdr,
        "sprite_bgr_f": sprite_bgr.astype(np.float32),
        "m_f": (sprite_mask.astype(np.float32) / 255.0)[:, :, None],
        "p_u0": rng.random(n_p),
        "p_xnorm": rng.uniform(-0.72, 0.72, n_p),
        "p_speed": rng.uniform(0.018, 0.032, n_p),
    }
    _ENGINE_BASE_CACHE[key] = cache_entry
    return cache_entry


def _draw_vertical_engine_firing(
    frame: np.ndarray,
    bg_frame: np.ndarray,
    cx: int,
    top_y: int,
    scale_px_per_m: float,
    plume_bottom_y: int,
    params: RocketEngineParams,
    frame_idx: int,
) -> None:
    """Fast per-frame dynamic Mach shock diamonds, plasma streaks, and upward coolant droplets."""
    cache = _get_vertical_engine_base(bg_frame, cx, top_y, scale_px_per_m, plume_bottom_y, params)
    bx0, by0, bx1, by1 = cache["bx0"], cache["by0"], cache["bx1"], cache["by1"]
    eff_w, eff_h = cache["eff_w"], cache["eff_h"]
    local_cx, local_ty = cache["local_cx"], cache["local_ty"]
    exit_y, r_exit_px, plume_len = cache["exit_y"], cache["r_exit_px"], cache["plume_len"]
    x_m, r_m = cache["x_m"], cache["r_m"]

    # Half-resolution dynamic emission buffer for 4x faster Gaussian bloom
    hw, hh = max(16, eff_w // 2), max(16, eff_h // 2)
    dyn_half = np.zeros((hh, hw, 3), dtype=np.float32)
    hcx = local_cx * 0.5
    hty = local_ty * 0.5
    hexit = exit_y * 0.5

    if plume_len > 30:
        phase_t = frame_idx * 0.22
        for d_i in range(3):
            u_d = (d_i + 0.48) / 3.15
            dy = int(round(hexit + u_d * plume_len * 0.5))
            half_h = max(7, int(plume_len * 0.08 * (1.0 - 0.15 * d_i)))
            half_w = max(9, int(r_exit_px * 0.5 * (0.58 - 0.10 * d_i)))
            osc = int(1.5 * math.sin(phase_t + d_i * 1.4))
            d_poly = np.array([
                [int(hcx), max(int(hexit), dy - half_h + osc)],
                [int(hcx) + half_w, dy],
                [int(hcx), min(hh - 2, dy + half_h + osc)],
                [int(hcx) - half_w, dy],
            ], dtype=np.int32)
            cv2.fillPoly(dyn_half, [d_poly], (210.0, 232.0, 255.0))
            cv2.circle(dyn_half, (int(hcx), dy + osc // 2), max(3, half_w // 4), (255.0, 250.0, 235.0), -1, lineType=cv2.LINE_AA)

    # Fast vectorized supersonic particle streaks
    progs = (cache["p_u0"] + frame_idx * cache["p_speed"]) % 1.0
    total_span = params.x_length_m * scale_px_per_m + plume_len * 0.85
    pys = local_ty + progs * total_span
    valid = (pys >= local_ty + 6) & (pys < eff_h - 6)
    xm_cur = np.clip((pys - local_ty) / scale_px_per_m, 0.0, params.x_length_m)
    r_locs = np.interp(xm_cur, x_m, r_m) * scale_px_per_m
    after_exit = pys > exit_y
    r_locs = np.where(after_exit, r_locs * np.maximum(0.45, 1.0 - 0.42 * ((pys - exit_y) / max(1.0, plume_len))), r_locs)
    pxs = local_cx + cache["p_xnorm"] * r_locs * 0.82
    throat_y = local_ty + params.x_throat_m * scale_px_per_m
    for idx_k in np.where(valid)[0]:
        py_h = int(pys[idx_k] * 0.5)
        px_h = int(pxs[idx_k] * 0.5)
        st_h = 4 if pys[idx_k] < throat_y else 11
        p_col = (240.0, 245.0, 255.0) if progs[idx_k] < 0.45 else (160.0, 210.0, 255.0)
        cv2.line(dyn_half, (px_h, max(0, py_h - st_h)), (px_h, py_h), p_col, 1, lineType=cv2.LINE_AA)

    blur_half = cv2.GaussianBlur(dyn_half, (0, 0), sigmaX=4.5, sigmaY=4.5)
    dyn_bloom = cv2.resize(dyn_half * 0.55 + blur_half * 0.85, (eff_w, eff_h), interpolation=cv2.INTER_LINEAR)

    roi_hdr = np.clip(cache["base_hdr"] + dyn_bloom, 0.0, 255.0)
    m_f = cache["m_f"]
    comp = roi_hdr * (1.0 - m_f) + cache["sprite_bgr_f"] * m_f

    # Cryogenic coolant droplets climbing up the outer jacket wall
    for side in (-1.0, 1.0):
        for j_c in range(18):
            u_c = ((j_c / 18.0) + frame_idx * 0.012) % 1.0
            xc_m = params.x_length_m * (1.0 - u_c)
            rc_val = float(np.interp(xc_m, x_m, r_m))
            cx_d = int(round(local_cx + side * (rc_val + 0.024) * scale_px_per_m))
            cy_d = int(round(local_ty + xc_m * scale_px_per_m))
            if 4 <= cx_d < eff_w - 4 and 4 <= cy_d < eff_h - 4:
                d_col = _lerp_bgr((250, 215, 70), (75, 195, 255), u_c)
                cv2.circle(comp, (cx_d, cy_d), 4, d_col, -1, lineType=cv2.LINE_AA)

    frame[by0:by1, bx0:bx1] = np.clip(comp, 0.0, 255.0).astype(np.uint8)


def _draw_scene1_callouts(
    frame: np.ndarray,
    cx: int,
    top_y: int,
    scale_px_per_m: float,
    params: RocketEngineParams,
    x_jac_pt: int,
) -> None:
    """Draws crisp Scene 1 aerospace callout lines & labels over the firing cutaway."""
    y_inj = top_y - 16
    y_thr = int(round(top_y + params.x_throat_m * scale_px_per_m))
    y_exi = int(round(top_y + params.x_length_m * scale_px_per_m))

    x_inj_pt = cx - int(round((params.r_chamber_m + 0.045) * scale_px_per_m))
    cv2.line(frame, (x_inj_pt, y_inj), (265, y_inj), (248, 189, 56), 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x_inj_pt, y_inj), 4, (248, 189, 56), -1)
    cv2.putText(frame, "INJECTOR DOME", (92, y_inj - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (248, 189, 56), 2, lineType=cv2.LINE_AA)

    x_thr_pt = cx - int(round((params.r_throat_m + 0.025) * scale_px_per_m))
    cv2.line(frame, (x_thr_pt, y_thr), (265, y_thr), (28, 159, 255), 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x_thr_pt, y_thr), 4, (28, 159, 255), -1)
    cv2.putText(frame, "SONIC THROAT", (92, y_thr - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (28, 159, 255), 2, lineType=cv2.LINE_AA)

    y_jac = int(round(top_y + 0.92 * scale_px_per_m))
    cv2.line(frame, (x_jac_pt, y_jac), (780, y_jac), (191, 212, 45), 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x_jac_pt, y_jac), 4, (191, 212, 45), -1)
    cv2.putText(frame, "REGEN CHANNELS", (788, y_jac - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (191, 212, 45), 2, lineType=cv2.LINE_AA)

    y_mach = y_exi + 125
    cv2.line(frame, (cx + 95, y_mach), (780, y_mach), (102, 51, 255), 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, (cx + 95, y_mach), 4, (102, 51, 255), -1)
    cv2.putText(frame, "MACH DIAMONDS", (788, y_mach - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (145, 115, 255), 2, lineType=cv2.LINE_AA)


def _bake_scene1_bar(
    frame: np.ndarray,
    params: RocketEngineParams,
    profile: Dict[str, Any],
) -> None:
    """Pre-bakes Scene 1 thermal survival comparison bar card with LaTeX labels."""

    draw_frosted_card(frame, 60, 1305, 960, 170, corner_radius=16, border_color_hex="#FF9F1C", border_width=2, opacity=0.92)
    t_wall = float(profile["peak_wall_temp_k"])
    t_melt = params.t_melt_copper_k
    t_flame = params.t0_k

    bar_x0, bar_x1 = 365, 975
    bar_w = bar_x1 - bar_x0
    draw_latex(frame, r"$\mathrm{Core\ Flame}:\ 3{,}580\ \mathrm{K}$", 88, 1344, fontsize=13, color="#FF3366", anchor="mid_left", max_width=265)
    cv2.rectangle(frame, (bar_x0, 1332), (bar_x1, 1356), (90, 55, 255), -1)

    draw_latex(frame, rf"$\mathrm{{Cooled\ Copper}}:\ {t_wall:,.0f}\ \mathrm{{K}}$", 88, 1396, fontsize=13, color="#2DD4BF", anchor="mid_left", max_width=265)
    cv2.rectangle(frame, (bar_x0, 1384), (bar_x1, 1408), (28, 26, 38), -1)
    w_wall = int(bar_w * (t_wall / t_flame))
    cv2.rectangle(frame, (bar_x0, 1384), (bar_x0 + w_wall, 1408), (191, 212, 45), -1)

    x_melt = bar_x0 + int(bar_w * (t_melt / t_flame))
    cv2.line(frame, (x_melt, 1324), (x_melt, 1422), (80, 90, 255), 3, lineType=cv2.LINE_AA)
    draw_latex(frame, r"$\mathrm{Cu\ Melt\ Limit}:\ 1{,}358\ \mathrm{K}\ \ (\mathrm{WALL\ SAFE})$", 540, 1446, fontsize=13, color="#FF9F1C", anchor="center", max_width=880)


def _bake_scene2_static(frame: np.ndarray) -> None:
    """Pre-bakes Scene 2 frosted viewport, volute casings, badges, and static stats."""
    draw_frosted_card(frame, 60, 370, 960, 785, corner_radius=18, border_color_hex="#38BDF8", border_width=2, opacity=0.90)
    cy_sh = 735
    cv2.rectangle(frame, (150, cy_sh - 20), (885, cy_sh + 20), (74, 82, 98), -1)
    cv2.rectangle(frame, (150, cy_sh - 20), (885, cy_sh + 20), (195, 206, 224), 2)

    impellers = [
        (245, 128, (248, 189, 56), (48, 42, 26), "LOX PUMP"),
        (520, 118, (191, 212, 45), (34, 48, 46), "FUEL PUMP"),
        (815, 115, (90, 55, 255), (48, 28, 44), "TURBINE"),
    ]
    for cx_i, rad_i, col_bgr, fill_bgr, lbl in impellers:
        cv2.circle(frame, (cx_i, cy_sh), rad_i + 32, fill_bgr, -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (cx_i, cy_sh), rad_i + 32, col_bgr, 3, lineType=cv2.LINE_AA)
        cv2.rectangle(frame, (cx_i + rad_i - 22, cy_sh - 18), (cx_i + rad_i + 32, cy_sh + 205), fill_bgr, -1)
        cv2.rectangle(frame, (cx_i + rad_i - 22, cy_sh - 18), (cx_i + rad_i + 32, cy_sh + 205), col_bgr, 2)
        cv2.rectangle(frame, (cx_i - 92, 415), (cx_i + 92, 462), (18, 17, 28), -1)
        cv2.rectangle(frame, (cx_i - 92, 415), (cx_i + 92, 462), col_bgr, 2)
        cv2.putText(frame, lbl, (cx_i - 72, 447), cv2.FONT_HERSHEY_SIMPLEX, 0.66, (255, 255, 255), 2, lineType=cv2.LINE_AA)

    cv2.putText(frame, "SHAFT SPEED: 36,000 RPM (600 REV/SEC)", (140, 1040), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (248, 189, 56), 2, lineType=cv2.LINE_AA)
    cv2.putText(frame, "FLOW RATE: 520 kg/s LOX + 147 kg/s CH4 @ 510 BAR", (140, 1096), cv2.FONT_HERSHEY_SIMPLEX, 0.66, (191, 212, 45), 2, lineType=cv2.LINE_AA)


def _draw_scene2_dynamic(frame: np.ndarray, theta: float, frame_idx: int) -> None:
    """Draws only animated shaft stripes, spinning impeller blades, hubs, and fluid droplets."""
    cy_sh = 735
    for k in range(14):
        xs = 175 + ((k * 48 + frame_idx * 9) % 690)
        cv2.line(frame, (xs, cy_sh - 18), (min(880, xs + 18), cy_sh + 18), (240, 200, 90), 3, lineType=cv2.LINE_AA)

    impellers = [
        (245, 128, (248, 189, 56), 6),
        (520, 118, (191, 212, 45), 6),
        (815, 115, (90, 55, 255), 10),
    ]
    for idx_imp, (cx_i, rad_i, col_bgr, n_blades) in enumerate(impellers):
        dir_sign = 1.0 if idx_imp < 2 else -1.0
        for b in range(n_blades):
            ang0 = dir_sign * theta * 1.8 + b * (2.0 * math.pi / n_blades)
            pts_b = []
            for s in np.linspace(0.24, 0.96, 7):
                a_s = ang0 + dir_sign * 0.55 * s
                pts_b.append([int(cx_i + s * rad_i * math.cos(a_s)), int(cy_sh + s * rad_i * math.sin(a_s))])
            cv2.polylines(frame, [np.array(pts_b, dtype=np.int32)], False, col_bgr, 6, lineType=cv2.LINE_AA)

        for p_j in range(18):
            u_p = ((p_j / 18.0) + frame_idx * 0.04) % 1.0
            a_p = dir_sign * (theta * 1.4 + u_p * 2.0 * math.pi + p_j * 0.35)
            r_p = rad_i * (0.35 + 0.65 * u_p)
            px = int(cx_i + r_p * math.cos(a_p))
            py = int(cy_sh + r_p * math.sin(a_p))
            cv2.circle(frame, (px, py), 4, (255, 245, 215), -1, lineType=cv2.LINE_AA)

        cv2.circle(frame, (cx_i, cy_sh), 28, (32, 34, 46), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (cx_i, cy_sh), 28, col_bgr, 3, lineType=cv2.LINE_AA)


def _prepare_scene3_static_assets(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Pre-bakes static Scene 3 macro cross-section ROI and floating telemetry pill patches."""
    vw, vh = 904, 758
    roi = np.zeros((vh, vw, 3), dtype=np.uint8)
    roi[:, :] = (20, 17, 28)

    x_plasma_end, x_wall_end, x_chan_end = 340, 490, 735

    xg = np.arange(x_plasma_end, dtype=np.float32)
    u_bl = np.clip((x_plasma_end - xg) / 95.0, 0.0, 1.0)
    plasma_col = np.zeros((1, x_plasma_end, 3), dtype=np.uint8)
    plasma_col[0, :, 0] = np.round(45 + 145 * u_bl).astype(np.uint8)
    plasma_col[0, :, 1] = np.round(110 + 125 * u_bl).astype(np.uint8)
    plasma_col[0, :, 2] = 255
    roi[:, :x_plasma_end] = np.broadcast_to(plasma_col, (vh, x_plasma_end, 3))

    xw = np.linspace(0.0, 1.0, x_wall_end - x_plasma_end, dtype=np.float32)
    wall_strip = np.zeros((1, len(xw), 3), dtype=np.uint8)
    wall_strip[0, :, 0] = np.round(32 + 45 * xw).astype(np.uint8)
    wall_strip[0, :, 1] = np.round(160 - 55 * xw).astype(np.uint8)
    wall_strip[0, :, 2] = np.round(255 - 85 * xw).astype(np.uint8)
    roi[:, x_plasma_end:x_wall_end] = np.broadcast_to(wall_strip, (vh, len(xw), 3))
    cv2.line(roi, (x_plasma_end, 0), (x_plasma_end, vh), (225, 235, 248), 3)
    cv2.line(roi, (x_wall_end, 0), (x_wall_end, vh), (225, 235, 248), 3)

    yv = np.linspace(1.0, 0.0, vh, dtype=np.float32)[:, None]
    chan_col = np.zeros((vh, 1, 3), dtype=np.uint8)
    chan_col[:, 0, 0] = np.round(245 - 60 * yv[:, 0]).astype(np.uint8)
    chan_col[:, 0, 1] = np.round(145 + 75 * yv[:, 0]).astype(np.uint8)
    chan_col[:, 0, 2] = np.round(35 + 110 * yv[:, 0]).astype(np.uint8)
    roi[:, x_wall_end:x_chan_end] = np.broadcast_to(chan_col, (vh, x_chan_end - x_wall_end, 3))

    roi[:, x_chan_end:] = (58, 62, 76)
    cv2.line(roi, (x_chan_end, 0), (x_chan_end, vh), (180, 190, 208), 3)
    for hy in range(60, vh - 40, 120):
        cv2.line(roi, (x_chan_end + 14, hy), (vw - 14, hy), (86, 94, 114), 12)

    # Floating dark-glass pills drawn on top after dynamic streaks
    pill_overlay = np.zeros_like(roi)
    pill_mask = np.zeros((vh, vw), dtype=bool)
    pills = [
        (18, 18, 322, 118, (90, 55, 255), "PLASMA: 3,580 K", "SUPERSONIC THROAT", (105, 180, 255)),
        (345, 18, 640, 118, (28, 159, 255), f"COPPER: {float(profile['peak_wall_temp_k']):,.0f} K", "1.4 mm CuCrZr SKIN", (28, 159, 255)),
        (506, vh - 116, 886, vh - 18, (191, 212, 45), "CRYO CH4: 112 K -> 241 K", "FLOW SPEED: 45 m/s UPWARD", (191, 212, 45)),
    ]
    for x0, y0, x1, y1, b_col, t1, t2, t2_col in pills:
        cv2.rectangle(pill_overlay, (x0, y0), (x1, y1), (16, 15, 24), -1)
        cv2.rectangle(pill_overlay, (x0, y0), (x1, y1), b_col, 2)
        cv2.putText(pill_overlay, t1, (x0 + 15, y0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 255, 255), 2, lineType=cv2.LINE_AA)
        cv2.putText(pill_overlay, t2, (x0 + 15, y0 + 77), cv2.FONT_HERSHEY_SIMPLEX, 0.54, t2_col, 2, lineType=cv2.LINE_AA)
        pill_mask[y0 : y1 + 1, x0 : x1 + 1] = True

    rng = np.random.default_rng(463)
    return {
        "roi_static": roi,
        "vw": vw,
        "vh": vh,
        "x_plasma_end": x_plasma_end,
        "x_wall_end": x_wall_end,
        "x_chan_end": x_chan_end,
        "pill_overlay": pill_overlay,
        "pill_mask": pill_mask,
        "plasma_x": rng.uniform(22, x_plasma_end - 22, 75).astype(np.int32),
        "plasma_y0": rng.uniform(0, vh, 75),
        "fuel_x": rng.uniform(x_wall_end + 18, x_chan_end - 18, 90).astype(np.int32),
        "fuel_y0": rng.uniform(0, vh, 90),
    }


def _draw_scene3_dynamic(frame: np.ndarray, assets: Dict[str, Any], frame_idx: int) -> None:
    roi = assets["roi_static"].copy()
    vw, vh = assets["vw"], assets["vh"]
    x_plasma_end, x_wall_end = assets["x_plasma_end"], assets["x_wall_end"]

    pys = ((assets["plasma_y0"] + frame_idx * 14.0) % vh).astype(np.int32)
    for px, py0 in zip(assets["plasma_x"], pys):
        cv2.line(roi, (int(px), int(py0)), (int(px), min(vh - 8, int(py0) + 36)), (225, 245, 255), 2, lineType=cv2.LINE_AA)

    pulse = int(12.0 * ((frame_idx * 0.08) % 1.0))
    for ay in range(135, vh - 105, 115):
        cv2.arrowedLine(roi, (x_plasma_end - 45 + pulse, ay), (x_wall_end + 30 + pulse, ay), (95, 210, 255), 4, line_type=cv2.LINE_AA, tipLength=0.22)

    fys = ((assets["fuel_y0"] - frame_idx * 11.5) % vh).astype(np.int32)
    for fx, fy in zip(assets["fuel_x"], fys):
        u_h = 1.0 - float(fy) / float(vh)
        f_col = _lerp_bgr((255, 225, 145), (140, 245, 255), u_h)
        cv2.line(roi, (int(fx), min(vh - 4, int(fy) + 24)), (int(fx), int(fy)), f_col, 3, lineType=cv2.LINE_AA)

    pm = assets["pill_mask"]
    roi[pm] = assets["pill_overlay"][pm]
    frame[396 : 396 + vh, 88 : 88 + vw] = roi


def _prepare_scene4_static_assets() -> Dict[str, Any]:
    """Pre-bakes Scene 4 Coaxial Swirl Injector dome, glow field, and manifold labels."""
    vw, vh = 896, 730
    roi = np.zeros((vh, vw, 3), dtype=np.float32)
    roi[:, :] = (18.0, 15.0, 26.0)
    glow = np.zeros_like(roi)

    cv2.rectangle(roi, (20, 10), (vw - 20, 72), (55, 42, 24), -1)
    cv2.rectangle(roi, (20, 10), (vw - 20, 72), (248, 189, 56), 2)
    cv2.rectangle(roi, (20, 78), (vw - 20, 145), (28, 42, 58), -1)
    cv2.rectangle(roi, (20, 78), (vw - 20, 145), (28, 159, 255), 2)

    n_inj = 7
    inj_xs = np.linspace(110, vw - 110, n_inj)
    for idx_i, ix in enumerate(inj_xs):
        ix_i = int(ix)
        cv2.rectangle(roi, (ix_i - 18, 72), (ix_i + 18, 165), (36, 128, 220), -1)
        cv2.rectangle(roi, (ix_i - 9, 10), (ix_i + 9, 165), (245, 192, 65), -1)
        cone = np.array([[ix_i - 12, 165], [ix_i + 12, 165], [ix_i + 68, 410], [ix_i - 68, 410]], dtype=np.int32)
        cv2.fillPoly(glow, [cone], (85.0, 160.0, 255.0))
        cv2.circle(glow, (ix_i, 360 + (idx_i % 2) * 35), 95, (75.0, 130.0, 255.0), -1)
        cv2.circle(glow, (ix_i, 420), 65, (185.0, 225.0, 255.0), -1)

    cv2.rectangle(glow, (45, 390), (vw - 45, vh - 30), (65.0, 120.0, 255.0), -1)
    cv2.rectangle(glow, (95, 450), (vw - 95, vh - 70), (150.0, 210.0, 255.0), -1)

    blur_m = cv2.GaussianBlur(glow, (0, 0), sigmaX=14.0, sigmaY=14.0)
    base_comp = np.clip(roi + glow * 0.42 + blur_m * 0.62, 0.0, 255.0).astype(np.uint8)

    rng = np.random.default_rng(464)
    n_p = 130
    return {
        "base_comp": base_comp,
        "vw": vw,
        "vh": vh,
        "inj_xs": inj_xs,
        "n_inj": n_inj,
        "p_idx": np.arange(n_p) % n_inj,
        "p_u0": np.arange(n_p) / float(n_p),
        "p_rand": rng.uniform(-1.0, 1.0, n_p),
    }


def _draw_scene4_dynamic(frame: np.ndarray, assets: Dict[str, Any], frame_idx: int) -> None:
    comp = assets["base_comp"].copy()
    vw, vh = assets["vw"], assets["vh"]
    inj_xs = assets["inj_xs"]

    for k_p in range(len(assets["p_u0"])):
        ix_sel = int(inj_xs[assets["p_idx"][k_p]])
        prog = (assets["p_u0"][k_p] + frame_idx * 0.025) % 1.0
        py = int(168 + prog * (vh - 195))
        spread = 10.0 + 78.0 * (prog ** 0.7)
        px = int(ix_sel + assets["p_rand"][k_p] * spread + 14.0 * math.sin(frame_idx * 0.18 + k_p))
        if 10 <= px < vw - 10 and 165 <= py < vh - 10:
            col = (248, 200, 80) if prog < 0.25 else ((80, 195, 255) if prog < 0.55 else (235, 245, 255))
            cv2.circle(comp, (px, py), 4 if prog < 0.4 else 6, col, -1, lineType=cv2.LINE_AA)

    cv2.putText(comp, "LIQUID OXYGEN DOME (90 K)", (36, 51), cv2.FONT_HERSHEY_SIMPLEX, 0.64, (255, 255, 255), 2, lineType=cv2.LINE_AA)
    cv2.putText(comp, "REGEN FUEL PLENUM (241 K)", (36, 121), cv2.FONT_HERSHEY_SIMPLEX, 0.64, (255, 255, 255), 2, lineType=cv2.LINE_AA)
    cv2.putText(comp, "200 BAR PLASMA FIREBALL (3,580 K)", (205, vh - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.74, (255, 255, 255), 2, lineType=cv2.LINE_AA)

    frame[398 : 398 + vh, 92 : 92 + vw] = comp


def _prepare_scene5_static_frame(
    base_frame: np.ndarray,
    profile: Dict[str, Any],
    params: RocketEngineParams,
) -> Dict[str, Any]:
    """Pre-bakes Scene 5 horizontal de Laval shell, plume backdrop, and bottom axial curve chart."""
    draw_frosted_card(base_frame, 60, 370, 960, 695, corner_radius=18, border_color_hex="#FF9F1C", border_width=2, opacity=0.90)

    x_start_px, scale_x, scale_r, cy = 125, 395.0, 250.0, 720
    x_m, r_m, mach_arr = profile["x_m"], profile["r_m"], profile["mach"]

    pts_top = np.stack([x_start_px + x_m * scale_x, cy - r_m * scale_r], axis=1)
    pts_bot = np.stack([x_start_px + x_m[::-1] * scale_x, cy + r_m[::-1] * scale_r], axis=1)
    cav_poly = np.round(np.vstack([pts_top, pts_bot])).astype(np.int32)

    pts_top_out = np.stack([x_start_px + x_m * scale_x, cy - (r_m + 0.048) * scale_r], axis=1)
    pts_bot_out = np.stack([x_start_px + x_m[::-1] * scale_x, cy + (r_m[::-1] + 0.048) * scale_r], axis=1)
    shell_poly = np.round(np.vstack([pts_top_out, pts_bot_out])).astype(np.int32)

    cv2.fillPoly(base_frame, [shell_poly], (68, 74, 88))
    cv2.polylines(base_frame, [shell_poly], True, (185, 195, 212), 2, lineType=cv2.LINE_AA)

    ov = base_frame.copy()
    cv2.fillPoly(ov, [cav_poly], (42, 34, 64))
    cv2.addWeighted(ov, 0.85, base_frame, 0.15, 0.0, base_frame)

    x_exit = int(round(x_start_px + params.x_length_m * scale_x))
    r_ex = int(round(params.exit_radius_m * scale_r))
    plume_poly = np.array([
        [x_exit, cy - r_ex + 8],
        [975, cy - int(r_ex * 0.56)],
        [975, cy + int(r_ex * 0.56)],
        [x_exit, cy + r_ex - 8],
    ], dtype=np.int32)
    ov_p = base_frame.copy()
    cv2.fillPoly(ov_p, [plume_poly], (80, 60, 165))
    cv2.addWeighted(ov_p, 0.45, base_frame, 0.55, 0.0, base_frame)
    for d_i in range(2):
        dx = x_exit + 48 + d_i * 86
        cv2.circle(base_frame, (dx, cy), 18 - d_i * 4, (220, 240, 255), -1, lineType=cv2.LINE_AA)

    x_thr = int(round(x_start_px + params.x_throat_m * scale_x))
    r_thr = int(round(params.r_throat_m * scale_r))
    cv2.putText(base_frame, "THROAT M = 1.00", (x_thr - 78, cy - r_thr - 62), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (248, 189, 56), 2, lineType=cv2.LINE_AA)
    cv2.putText(base_frame, "SUBSONIC", (130, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (115, 195, 255), 2, lineType=cv2.LINE_AA)
    cv2.putText(base_frame, "SUPERSONIC M = 4.21", (610, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (248, 210, 85), 2, lineType=cv2.LINE_AA)

    draw_frosted_card(base_frame, 60, 1090, 960, 385, corner_radius=16, border_color_hex="#38BDF8", border_width=2, opacity=0.92)
    gx0, gx1 = x_start_px, x_exit
    gy0, gy1 = 1150, 1410
    cv2.rectangle(base_frame, (gx0, gy0), (gx1, gy1), (20, 22, 34), -1)
    cv2.rectangle(base_frame, (gx0, gy0), (gx1, gy1), (75, 85, 110), 1)
    cv2.line(base_frame, (x_thr, gy0), (x_thr, gy1), (105, 105, 130), 2, lineType=cv2.LINE_AA)

    xs_px = np.round(x_start_px + x_m * scale_x).astype(np.int32)
    ys_m = np.round(gy1 - np.clip(mach_arr / 4.5, 0.0, 1.0) * (gy1 - gy0 - 16) - 8).astype(np.int32)
    ys_p = np.round(gy1 - np.clip(profile["press_mpa"] / params.p0_mpa, 0.0, 1.0) * (gy1 - gy0 - 16) - 8).astype(np.int32)
    ys_tw = np.round(gy1 - np.clip(profile["t_wall_gas_k"] / 1200.0, 0.0, 1.0) * (gy1 - gy0 - 16) - 8).astype(np.int32)

    cv2.polylines(base_frame, [np.stack([xs_px, ys_m], axis=1)], False, (55, 200, 255), 3, lineType=cv2.LINE_AA)
    cv2.polylines(base_frame, [np.stack([xs_px, ys_p], axis=1)], False, (248, 189, 56), 3, lineType=cv2.LINE_AA)
    cv2.polylines(base_frame, [np.stack([xs_px, ys_tw], axis=1)], False, (102, 51, 255), 3, lineType=cv2.LINE_AA)

    cv2.putText(base_frame, "MACH M(x)", (795, 1190), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (55, 200, 255), 2, lineType=cv2.LINE_AA)
    cv2.putText(base_frame, "PRESS p/p0", (795, 1255), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (248, 189, 56), 2, lineType=cv2.LINE_AA)
    cv2.putText(base_frame, "WALL TEMP Tw", (795, 1320), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (135, 95, 255), 2, lineType=cv2.LINE_AA)
    cv2.putText(base_frame, "ve = 12,015 km/h", (795, 1395), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (235, 240, 250), 2, lineType=cv2.LINE_AA)
    cv2.putText(base_frame, "AXIAL STATION x (0 -> 1.62 m)", (255, 1450), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (195, 205, 222), 2, lineType=cv2.LINE_AA)

    rng = np.random.default_rng(465)
    n_p = 140
    return {
        "x_start_px": x_start_px,
        "scale_x": scale_x,
        "scale_r": scale_r,
        "cy": cy,
        "cav_poly": cav_poly,
        "x_thr": x_thr,
        "r_thr": r_thr,
        "gx0": gx0,
        "gx1": gx1,
        "gy0": gy0,
        "gy1": gy1,
        "x_m": x_m,
        "r_m": r_m,
        "mach_arr": mach_arr,
        "p_phase0": rng.random(n_p),
        "p_yfrac": rng.uniform(-0.80, 0.80, n_p),
        "p_speed": 0.010 + 0.008 * (np.arange(n_p) % 3),
    }


def _draw_scene5_dynamic(frame: np.ndarray, assets: Dict[str, Any], params: RocketEngineParams, u_sc: float, frame_idx: int) -> None:
    x_start_px, scale_x, scale_r, cy = assets["x_start_px"], assets["scale_x"], assets["scale_r"], assets["cy"]
    progs = (assets["p_phase0"] + frame_idx * assets["p_speed"]) % 1.0
    xm_ps = params.x_length_m * (progs ** 0.78)
    r_ps = np.interp(xm_ps, assets["x_m"], assets["r_m"]) * scale_r
    m_ps = np.interp(xm_ps, assets["x_m"], assets["mach_arr"])
    pxs = np.round(x_start_px + xm_ps * scale_x).astype(np.int32)
    pys = np.round(cy + assets["p_yfrac"] * r_ps).astype(np.int32)

    for px, py, m_p in zip(pxs, pys, m_ps):
        t_col = _lerp_bgr((60, 185, 255), (248, 210, 85), min(1.0, (float(m_p) - 0.2) / 3.8))
        streak = max(6, int(6 + 18 * float(m_p)))
        cv2.line(frame, (max(x_start_px, int(px) - streak), int(py)), (int(px), int(py)), t_col, 2, lineType=cv2.LINE_AA)

    cv2.polylines(frame, [assets["cav_poly"]], True, (220, 232, 245), 3, lineType=cv2.LINE_AA)
    cv2.line(frame, (assets["x_thr"], cy - assets["r_thr"] - 48), (assets["x_thr"], cy + assets["r_thr"] + 48), (248, 189, 56), 3, lineType=cv2.LINE_AA)

    x_scan = int(_lerp(assets["gx0"] + 12, assets["gx1"] - 12, u_sc))
    cv2.line(frame, (x_scan, assets["gy0"]), (x_scan, assets["gy1"]), (240, 245, 255), 2, lineType=cv2.LINE_AA)


def _draw_thrust_halo(frame: np.ndarray, center_px: Tuple[int, int], thrust_mn: float, radius: int = 365) -> None:
    """Draws a glowing radial Thrust & Isp halo framing the firing engine in Scene 6."""
    cx, cy = center_px
    pts_bg = []
    for i in range(61):
        ang = math.radians(135.0 + (i / 60.0) * 270.0)
        pts_bg.append((int(cx + radius * math.cos(ang)), int(cy + radius * math.sin(ang))))
    cv2.polylines(frame, [np.array(pts_bg, dtype=np.int32)], False, (48, 52, 68), 10, lineType=cv2.LINE_AA)

    u_t = max(0.05, min(1.0, thrust_mn / 2.50))
    n_act = max(2, int(round(u_t * 60)))
    for i in range(n_act):
        f_i = i / 60.0
        col = _lerp_bgr((240, 185, 55), (90, 55, 255), max(0.0, (f_i - 0.50) / 0.50))
        cv2.line(frame, pts_bg[i], pts_bg[i + 1], col, 10, lineType=cv2.LINE_AA)


def render_rocket_explainer(
    output_mp4: Path | str,
    work_dir: Path | str,
    capturas_dir: Path | str,
    params: Optional[RocketEngineParams] = None,
) -> Dict[str, Any]:
    """Renders the 6-scene Voiceover-First 9:16 @ 60 FPS Liquid Rocket Engine explainer."""
    p = params or RocketEngineParams()
    out_mp4 = Path(output_mp4)
    wdir = Path(work_dir)
    cdir = Path(capturas_dir)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    wdir.mkdir(parents=True, exist_ok=True)
    cdir.mkdir(parents=True, exist_ok=True)

    beats = build_rocket_storyboard()
    narrator = ContinuumNarrator(work_dir=wdir, speech_rate="+5%", exaggeration=0.80)
    timeline = narrator.build_timeline(beats)

    captions = []
    for sc in timeline["scenes"]:
        captions.extend(
            build_caption_chunks(
                sc["words"],
                scene_offset_s=0.0,
                max_words_per_chunk=5,
                max_chars_per_chunk=34,
            )
        )

    total_s = float(timeline["total_duration_s"])
    total_frames = int(math.ceil(total_s * FPS))

    sfx_stereo, music_stereo = synthesize_rocket_audio_layers(timeline, sr=44100)
    mixed_wav = mix_narrated_audio(
        voice_wav_path=timeline["master_voice_wav"],
        out_wav_path=wdir / "rocket_master_mix.wav",
        sfx_stereo=sfx_stereo,
        music_stereo=music_stereo,
        sfx_gain=0.58,
        music_gain=0.24,
        sr=44100,
    )

    profile = compute_nozzle_axial_profile(p, n_pts=201)
    q_max = float(profile["peak_heat_flux_mw_m2"])
    t_w_max = float(profile["peak_wall_temp_k"])
    t_safe = float(profile["wall_margin_k"])
    p_pump = float(profile["pump_power_mw"])
    m_dot = float(profile["m_dot_total_kgs"])
    c_star = float(profile["c_star_ms"])
    m_exit = float(profile["mach_exit"])
    v_exit_kmh = float(profile["vel_exit_ms"]) * 3.6
    f_vac_mn = float(profile["thrust_vac_kn"]) / 1e3
    isp_vac = float(profile["isp_vac_s"])
    p_jet_gw = float(profile["jet_power_gw"])

    hud = CinematicHUDManager(width=WIDTH, height=HEIGHT, theme=THEME_SOLAR)
    scene_windows = [
        (float(sc["start_s"]), float(sc["end_s"]), sc["scene_id"], sc.get("cues", {}))
        for sc in timeline["scenes"]
    ]

    capture_targets: Dict[str, int] = {}
    for sc in timeline["scenes"]:
        sid = sc["scene_id"]
        st = float(sc["start_s"])
        sp_dur = float(sc.get("speech_duration_s", float(sc["end_s"]) - st))
        capture_targets[sid] = int((st + 0.52 * sp_dur) * FPS)

    base_bg = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    draw_cinematic_background(base_bg, THEME_SOLAR, center_y_ratio=0.44)

    scene_spec_map = {
        "01_hook_paradox": (
            "FLAME: 3,580 KELVIN", "COPPER MELTS AT 1,358 K", "#FF9F1C",
            "THERMAL PARADOX", [(r"T_0", r"3{,}580\ \mathrm{K}"), (r"T_{\mathrm{melt}}", r"1{,}358\ \mathrm{K}")],
            "COOLED LINER", [(r"T_{w,\max}", rf"{t_w_max:,.0f}\ \mathrm{{K}}"), (r"\Delta T_{\mathrm{safe}}", rf"{t_safe:,.0f}\ \mathrm{{K}}")], "#2DD4BF",
        ),
        "02_turbopump_heart": (
            "36,000 RPM TURBOPUMP", "54 MW IN A BACKPACK", "#38BDF8",
            "SHAFT & PRESSURE", [(r"N", r"36{,}000\ \mathrm{RPM}"), (r"\Delta p", r"510\ \mathrm{bar}")],
            "MASS FLOW", [(r"\dot{m}_{\mathrm{tot}}", rf"{m_dot:,.0f}\ \mathrm{{kg/s}}"), (r"P_{\mathrm{pump}}", rf"{p_pump:.1f}\ \mathrm{{MW}}")], "#FF9F1C",
        ),
        "03_regen_cooling_wall": (
            "REGENERATIVE COOLING", f"{q_max:.1f} MW/m2 HEAT FLUX", "#2DD4BF",
            "THROAT HEAT LOAD", [(r"q''_{\max}", rf"{q_max:.1f}\ \mathrm{{MW/m}}^2"), (r"T_{\mathrm{aw}}", r"3{,}543\ \mathrm{K}")],
            "CRYO CHANNEL", [(r"T_{c,\mathrm{in}}", r"112\ \mathrm{K}"), (r"v_c", r"45\ \mathrm{m/s}")], "#38BDF8",
        ),
        "04_injector_combustion": (
            "200 BAR INJECTOR DOME", "LIQUID TO 3,580 K PLASMA", "#FF3366",
            "PROPELLANT SPLIT", [(r"\mathrm{O/F}", r"3.55 : 1"), (r"T_{\mathrm{fuel}}", r"241\ \mathrm{K}")],
            "CHAMBER CORE", [(r"p_0", r"200\ \mathrm{bar}"), (r"c^*", rf"{c_star:,.0f}\ \mathrm{{m/s}}")], "#FF9F1C",
        ),
        "05_delaval_throat_mach": (
            "CHOKED AT MACH 1.0", "ACCELERATED TO MACH 4.2", "#FF9F1C",
            "SONIC CHOKE", [(r"M_t", r"1.000"), (r"T_t", r"3{,}240\ \mathrm{K}")],
            "BELL NOZZLE EXIT", [(r"M_e", rf"{m_exit:.2f}"), (r"v_e", rf"{v_exit_kmh:,.0f}\ \mathrm{{km/h}}")], "#38BDF8",
        ),
        "06_isp_cta": (
            f"{f_vac_mn:.2f} MN OF THRUST.", "METHANE OR HYDROGEN NEXT?", "#FF9F1C",
            "PROPULSION OUTPUT", [(r"F_{\mathrm{vac}}", rf"{f_vac_mn:.2f}\ \mathrm{{MN}}"), (r"I_{\mathrm{sp,vac}}", rf"{isp_vac:.0f}\ \mathrm{{s}}")],
            "JET POWER", [(r"P_{\mathrm{jet}}", rf"{p_jet_gw:.2f}\ \mathrm{{GW}}"), (r"\varepsilon", r"35.5 : 1")], "#FF3366",
        ),
    }

    # Pre-bake complete static base frames per scene (header + frosted cards + static LaTeX)
    scene_base_frames: Dict[str, np.ndarray] = {}
    for sid_k, (hl1, hl2, acc_c, c1t, c1m, c2t, c2m, c2_acc) in scene_spec_map.items():
        bf = base_bg.copy()
        hud.draw_hero_hook(bf, hl1, hl2, accent_color_hex=acc_c, top_y=72)
        hud.draw_telemetry_card(bf, 60, 186, 465, 148, c1t, c1m, accent_color_hex=acc_c)
        hud.draw_telemetry_card(bf, 555, 186, 465, 148, c2t, c2m, accent_color_hex=c2_acc)
        scene_base_frames[sid_k] = bf

    _bake_scene1_bar(scene_base_frames["01_hook_paradox"], params=p, profile=profile)
    r_jac_s1 = float(nozzle_radius_profile(np.array([0.92]), p)[0][0]) + 0.024
    x_jac_s1 = 540 + int(round(r_jac_s1 * 320.0))

    _bake_scene2_static(scene_base_frames["02_turbopump_heart"])
    draw_frosted_card(scene_base_frames["02_turbopump_heart"], 60, 1180, 960, 295, corner_radius=16, border_color_hex="#38BDF8", border_width=2, opacity=0.90)
    draw_latex(scene_base_frames["02_turbopump_heart"], rf"$P_{{\mathrm{{pump}}}} = \frac{{\Delta p}}{{\eta_p}}\!\left(\frac{{\dot{{m}}_{{\mathrm{{LOX}}}}}}{{\rho_{{\mathrm{{LOX}}}}}} + \frac{{\dot{{m}}_f}}{{\rho_f}}\right) = {p_pump:.1f}\ \mathrm{{MW}}$", 540, 1272, fontsize=15, color="#FFFFFF", anchor="center", max_width=880)
    draw_latex(scene_base_frames["02_turbopump_heart"], r"$\omega = 3{,}770\ \mathrm{rad/s}\ \cdot\ \mathrm{Feeds}\ 667\ \mathrm{kg/s}\ \mathrm{at}\ 510\ \mathrm{bar}$", 540, 1388, fontsize=14, color="#38BDF8", anchor="center", max_width=880)

    draw_frosted_card(scene_base_frames["03_regen_cooling_wall"], 60, 368, 960, 815, corner_radius=18, border_color_hex="#2DD4BF", border_width=2, opacity=0.92)
    draw_frosted_card(scene_base_frames["03_regen_cooling_wall"], 60, 1210, 960, 265, corner_radius=16, border_color_hex="#2DD4BF", border_width=2, opacity=0.90)
    draw_latex(scene_base_frames["03_regen_cooling_wall"], rf"$q'' = U\,(T_{{\mathrm{{aw}}}} - T_c) = {q_max:.1f}\ \mathrm{{MW/m}}^2\ \mathrm{{at\ Sonic\ Throat}}$", 540, 1295, fontsize=16, color="#FFFFFF", anchor="center", max_width=880)
    draw_latex(scene_base_frames["03_regen_cooling_wall"], rf"$T_{{w,g}} = {t_w_max:,.0f}\ \mathrm{{K}}\ <\ T_{{\mathrm{{melt}}}} = 1{{,}}358\ \mathrm{{K}}\ \ ({t_safe:,.0f}\ \mathrm{{K\ Safe\ Margin}})$", 540, 1395, fontsize=14, color="#2DD4BF", anchor="center", max_width=880)
    s3_assets = _prepare_scene3_static_assets(profile)

    draw_frosted_card(scene_base_frames["04_injector_combustion"], 60, 370, 960, 785, corner_radius=18, border_color_hex="#FF3366", border_width=2, opacity=0.90)
    draw_frosted_card(scene_base_frames["04_injector_combustion"], 60, 1185, 960, 290, corner_radius=16, border_color_hex="#FF3366", border_width=2, opacity=0.90)
    draw_latex(scene_base_frames["04_injector_combustion"], rf"$c^* = \frac{{p_0 A_t}}{{\dot{{m}}}} = {c_star:,.0f}\ \mathrm{{m/s}}\ \ \cdot\ \ \dot{{m}} = {m_dot:,.0f}\ \mathrm{{kg/s}}$", 540, 1275, fontsize=16, color="#FFFFFF", anchor="center", max_width=880)
    draw_latex(scene_base_frames["04_injector_combustion"], r"$\mathrm{Preheated\ fuel\ gasifies\ instantly\ at}\ 200\ \mathrm{bar\ chamber\ pressure}$", 540, 1390, fontsize=14, color="#FF9F1C", anchor="center", max_width=880)
    s4_assets = _prepare_scene4_static_assets()

    s5_assets = _prepare_scene5_static_frame(scene_base_frames["05_delaval_throat_mach"], profile=profile, params=p)

    draw_frosted_card(scene_base_frames["06_isp_cta"], 60, 1240, 960, 240, corner_radius=18, border_color_hex="#FF9F1C", border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["06_isp_cta"], r"$\mathrm{METHANE\ (CH_4)\ VS\ LIQUID\ HYDROGEN\ (LH_2)?}$", 540, 1315, fontsize=16, color="#FF9F1C", anchor="center", max_width=880)
    draw_latex(scene_base_frames["06_isp_cta"], r"$\mathrm{Comment\ your\ pick}\ \cdot\ \mathrm{GitHub:\ RoPP17/Continuum{-}Lab}$", 540, 1405, fontsize=14, color="#FFFFFF", anchor="center", max_width=880)

    caption_strip_cache: Dict[Tuple[int, int, str], Tuple[Optional[np.ndarray], Optional[Tuple[int, int, int, int]]]] = {}

    def _blit_cached_caption(target_frame: np.ndarray, cur_t: float, acc_hex: str) -> Optional[Tuple[int, int, int, int]]:
        c_idx = -1
        w_idx = -1
        for ci, ch in enumerate(captions):
            if float(ch["start_s"]) - 0.04 <= cur_t <= float(ch["end_s"]) + 0.08:
                c_idx = ci
                for wi, w_inf in enumerate(ch.get("words") or []):
                    if float(w_inf["start_s"]) - 0.03 <= cur_t <= float(w_inf["end_s"]) + 0.05:
                        w_idx = wi
                        break
                break
        if c_idx == -1:
            return None
        ckey = (c_idx, w_idx, acc_hex)
        if ckey not in caption_strip_cache:
            tmp_f = base_bg.copy()
            c_box = hud.draw_kinetic_captions(
                tmp_f,
                captions=captions,
                current_time_s=cur_t,
                accent_color_hex=acc_hex,
                box_y1=1528,
                box_y2=1666,
                font_size=34,
            )
            caption_strip_cache[ckey] = (tmp_f[1510:1695, :].copy() if c_box else None, c_box)
        strip, c_box = caption_strip_cache[ckey]
        if strip is not None:
            target_frame[1510:1695, :] = strip
        return c_box

    silent_mp4 = wdir / "rocket_video_silent.mp4"
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "bgr24",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        str(silent_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    saved_captures: List[Path] = []
    theta_pump = 0.0

    try:
        for frame_idx in range(total_frames):
            t_s = frame_idx / float(FPS)

            scene_id = scene_windows[-1][2]
            sc_start, sc_end = scene_windows[-1][0], scene_windows[-1][1]
            for st, en, sid, _ in scene_windows:
                if st <= t_s <= en:
                    scene_id = sid
                    sc_start, sc_end = st, en
                    break
            u_sc = float(np.clip((t_s - sc_start) / max(0.1, sc_end - sc_start), 0.0, 1.0))
            theta_pump += 0.24

            frame = scene_base_frames[scene_id].copy()
            cards_for_qa: List[Tuple[int, int, int, int]] = [(60, 186, 465, 148), (555, 186, 465, 148)]
            strings_for_qa: List[str] = []
            accent = scene_spec_map[scene_id][2]

            if scene_id == "01_hook_paradox":
                _draw_vertical_engine_firing(frame, base_bg, cx=540, top_y=470, scale_px_per_m=320.0, plume_bottom_y=1285, params=p, frame_idx=frame_idx)
                _draw_scene1_callouts(frame, cx=540, top_y=470, scale_px_per_m=320.0, params=p, x_jac_pt=x_jac_s1)
                cards_for_qa.append((60, 1305, 960, 170))

            elif scene_id == "02_turbopump_heart":
                _draw_scene2_dynamic(frame, theta=theta_pump, frame_idx=frame_idx)
                cards_for_qa.extend([(60, 370, 960, 785), (60, 1180, 960, 295)])

            elif scene_id == "03_regen_cooling_wall":
                _draw_scene3_dynamic(frame, s3_assets, frame_idx=frame_idx)
                cards_for_qa.extend([(60, 368, 960, 815), (60, 1210, 960, 265)])

            elif scene_id == "04_injector_combustion":
                _draw_scene4_dynamic(frame, s4_assets, frame_idx=frame_idx)
                cards_for_qa.extend([(60, 370, 960, 785), (60, 1185, 960, 290)])

            elif scene_id == "05_delaval_throat_mach":
                _draw_scene5_dynamic(frame, s5_assets, params=p, u_sc=u_sc, frame_idx=frame_idx)
                cards_for_qa.extend([(60, 370, 960, 695), (60, 1090, 960, 385)])

            else:  # 06_isp_cta
                _draw_vertical_engine_firing(frame, base_bg, cx=540, top_y=495, scale_px_per_m=285.0, plume_bottom_y=1215, params=p, frame_idx=frame_idx)
                _draw_thrust_halo(frame, center_px=(540, 795), thrust_mn=f_vac_mn * (0.72 + 0.28 * min(1.0, u_sc * 1.4)), radius=365)
                cards_for_qa.append((60, 1240, 960, 240))

            cap_box = _blit_cached_caption(frame, t_s, accent)
            if cap_box is not None:
                cards_for_qa.append(cap_box)

            if frame_idx == capture_targets.get(scene_id, -1):
                cap_path = cdir / f"scene_{scene_id}.png"
                cv2.imwrite(str(cap_path), frame)
                assert_frame_layout(frame, name=scene_id, cards=cards_for_qa, strings=strings_for_qa)
                saved_captures.append(cap_path)
                if scene_id == "06_isp_cta":
                    hero_path = cdir / "liquid_rocket_hero_en.png"
                    cv2.imwrite(str(hero_path), frame)
                    saved_captures.append(hero_path)

            if proc.stdin is not None:
                proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin is not None:
            proc.stdin.close()
        proc.wait()

    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg video encoding failed with exit code {proc.returncode}")

    mux_cmd = [
        "ffmpeg",
        "-y",
        "-i", str(silent_mp4),
        "-i", str(mixed_wav),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(out_mp4),
    ]
    subprocess.run(mux_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return {
        "output_mp4": str(out_mp4),
        "total_duration_s": total_s,
        "total_frames": total_frames,
        "captures": [str(path) for path in saved_captures],
        "thrust_vac_kn": float(profile["thrust_vac_kn"]),
        "isp_vac_s": isp_vac,
        "peak_heat_flux_mw_m2": q_max,
        "peak_wall_temp_k": t_w_max,
    }
