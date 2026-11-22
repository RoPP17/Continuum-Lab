"""
Continuum Lab — Planetary Gearset Multi-Scene Narrated Video Renderer
File: src/visualization/render_planetary_video.py

Voiceover-First 9:16 @ 60 FPS Production (English-Only, Kinetic Editorial):
  - Driven by exact analytical Willis epicyclic kinematics, Merritt mesh
    efficiency, Lewis/AGMA stress load sharing, 120-deg radial force
    cancellation, and hybrid e-CVT nomogram physics (planetary_gearset_sim.py)
  - 2x supersampled machined involute Sun, 3 Planets, internal Ring, and
    Carrier spider sprites rotated via exact phase-locked subpixel affine warp
  - 2.5x Macro Involute Mesh cutaway with animated contact point gliding along
    the 20-deg Line of Action and live 3-vector radial equilibrium triad
  - Pre-baked static scene canvases + cached caption strips for rapid 60 FPS
    encoding via FFmpeg rawvideo pipe
  - Validates all 6 scenes via visual_qa.assert_frame_layout and exports PNGs
"""

import math
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MODULE_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = MODULE_ROOT.parents[1]
SKILL_ROOT = PROJECT_ROOT / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

for p in (str(MODULE_ROOT), str(SKILL_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from core import (
    THEME_KINETIC,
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
from src.audio.planetary_audio import synthesize_planetary_audio_layers
from src.physics.planetary_gearset_sim import (
    PlanetaryGearParams,
    compute_contact_ratios,
    compute_operating_modes,
    compute_stress_and_balance,
    generate_carrier_spider_polygon,
    generate_external_gear_polygon,
    generate_internal_ring_polygon,
    solve_willis_kinematics,
    solve_willis_speeds,
)

WIDTH, HEIGHT = 1080, 1920
FPS = 60

# Consistent component color palette (Kinetic Editorial accents)
HEX_SUN = "#FDE047"
HEX_PLANET = "#2DD4BF"
HEX_CARRIER = "#38BDF8"
HEX_RING = "#F43F5E"

BGR_SUN = (71, 224, 253)
BGR_PLANET = (191, 212, 45)
BGR_CARRIER = (248, 189, 56)
BGR_RING = (94, 63, 244)

_SPRITE_CACHE: Dict[Tuple[float, int], Dict[str, Any]] = {}
_PIL_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def build_planetary_storyboard() -> List[SceneBeat]:
    """6-scene English storyboard (curious hook, visual rhythm, EV gearbox debate CTA)."""
    return [
        SceneBeat(
            scene_id="01_hook_paradox",
            narration_text=(
                "How does one flat ring of gears multiply torque four times, "
                "shift into overdrive, and spin completely backward, without a single gear ever disconnecting?"
            ),
            pause_after_s=0.22,
            exaggeration=0.80,
            cues={"backward_cue": "backward"},
        ),
        SceneBeat(
            scene_id="02_underdrive_torque",
            narration_text=(
                "Lock the outer ring gear and spin the central sun. "
                "The three planets walk around the inside teeth, turning the carrier four times slower, "
                "multiplying torque from two hundred to nearly eight hundred Newton-meters!"
            ),
            pause_after_s=0.22,
            exaggeration=0.78,
            cues={"lock_cue": "lock", "torque_cue": "eight"},
        ),
        SceneBeat(
            scene_id="03_overdrive_reverse",
            narration_text=(
                "Now swap which piece is locked! Hold the sun still, drive the carrier, "
                "and the outer ring shoots into overdrive at four thousand RPM. "
                "Lock the carrier instead, and the planets act like idlers, flipping the ring straight into reverse!"
            ),
            pause_after_s=0.24,
            exaggeration=0.82,
            cues={"swap_cue": "swap", "reverse_cue": "reverse"},
        ),
        SceneBeat(
            scene_id="04_macro_involute_load",
            narration_text=(
                "Zoom into the involute teeth! Because three planets share the load at one hundred twenty degrees, "
                "each tooth takes one-third the stress, and their radial forces cancel to exactly zero on the central shaft!"
            ),
            pause_after_s=0.24,
            exaggeration=0.80,
            cues={"cancel_cue": "zero"},
        ),
        SceneBeat(
            scene_id="05_hybrid_power_split",
            narration_text=(
                "Even wilder: unlock every brake at once! Modern hybrids spin the engine on the carrier "
                "and an electric motor on the sun, tilting this straight velocity line to create infinite gear ratios with zero clutch shifts!"
            ),
            pause_after_s=0.24,
            exaggeration=0.80,
            cues={"unlock_cue": "unlock", "infinite_cue": "infinite"},
        ),
        SceneBeat(
            scene_id="06_payoff_cta",
            narration_text=(
                "From automatic gearboxes to jet engines and Mars rovers, one flat ring replaces an entire transmission. "
                "If you built an electric supercar, would you run single-speed direct drive or add a two-speed planetary gearbox?"
            ),
            pause_after_s=0.35,
            exaggeration=0.78,
            cues={"ev_cue": "supercar"},
        ),
    ]


def _get_pil_font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    key = ("bold" if bold else "reg", size)
    if key in _PIL_FONT_CACHE:
        return _PIL_FONT_CACHE[key]
    names = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for nm in names:
        path = Path("C:/Windows/Fonts") / nm
        if path.exists():
            try:
                f = ImageFont.truetype(str(path), size)
                _PIL_FONT_CACHE[key] = f
                return f
            except Exception:
                continue
    f = ImageFont.load_default()
    _PIL_FONT_CACHE[key] = f
    return f


def _draw_crisp_text(
    canvas_bgr: np.ndarray,
    text: str,
    pos: Tuple[int, int],
    size: int = 20,
    color_bgr: Tuple[int, int, int] = (255, 255, 255),
    bold: bool = True,
    anchor: str = "lt",
) -> None:
    """Renders crisp Unicode text via PIL without underscores or OpenCV bitmap jaggies."""
    img_rgb = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    draw = ImageDraw.Draw(pil_img, "RGBA")
    font = _get_pil_font(size, bold=bold)
    col_rgb = (int(color_bgr[2]), int(color_bgr[1]), int(color_bgr[0]))
    draw.text(pos, text, fill=col_rgb, font=font, anchor=anchor)
    canvas_bgr[:] = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)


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


def _math_pts_to_px(pts_mm: np.ndarray, cx_px: float, cy_px: float, scale_px_per_mm: float) -> np.ndarray:
    """Maps mathematical (x, y) coordinates [mm] into screen pixels (y downward)."""
    xs = cx_px + pts_mm[:, 0] * scale_px_per_mm
    ys = cy_px - pts_mm[:, 1] * scale_px_per_mm
    return np.round(np.stack([xs, ys], axis=1)).astype(np.int32)


def _build_gearset_sprites(scale_px_per_mm: float, params: PlanetaryGearParams) -> Dict[str, Any]:
    """
    Pre-renders 2x supersampled machined metallic sprites for:
      - Outer Ring Gear (internal involute teeth + outer crimson housing)
      - Sun Gear (electrum gold teeth + weight-reduction holes + splined hub)
      - Planet Gear (aquamarine teeth + bearing sleeve + cutouts)
      - Carrier Tri-Arm Spider (azure skeletonized spider + 3 pin caps)
    All sprites are built cleanly in math coords and downsampled with INTER_AREA.
    """
    key = (round(scale_px_per_mm, 3), params.z_sun)
    if key in _SPRITE_CACHE:
        return _SPRITE_CACHE[key]

    ss = 2
    s_hi = scale_px_per_mm * ss

    # 1. Outer Ring Gear sprite (square odd size)
    r_ring_outer_mm = params.r_ring_mm + 16.0
    ring_half_1x = int(math.ceil(r_ring_outer_mm * scale_px_per_mm)) + 14
    ring_size_1x = 2 * ring_half_1x + 1
    ring_size_hi = ring_size_1x * ss
    rc_hi = ring_size_hi * 0.5

    ring_bgr_hi = np.zeros((ring_size_hi, ring_size_hi, 3), dtype=np.uint8)
    ring_mask_hi = np.zeros((ring_size_hi, ring_size_hi), dtype=np.uint8)

    r_out_px_hi = int(round(r_ring_outer_mm * s_hi))
    cv2.circle(ring_mask_hi, (int(rc_hi), int(rc_hi)), r_out_px_hi, 255, -1, lineType=cv2.LINE_AA)
    cv2.circle(ring_bgr_hi, (int(rc_hi), int(rc_hi)), r_out_px_hi, (46, 36, 56), -1, lineType=cv2.LINE_AA)

    # Subtle radial brushed steel band on Ring housing
    cv2.circle(ring_bgr_hi, (int(rc_hi), int(rc_hi)), int(round((params.r_ring_mm + 9.0) * s_hi)), (58, 44, 72), -1, lineType=cv2.LINE_AA)
    cv2.circle(ring_bgr_hi, (int(rc_hi), int(rc_hi)), int(round((params.r_ring_mm + 4.5) * s_hi)), (40, 32, 50), -1, lineType=cv2.LINE_AA)

    # 12 machined flange bolt holes + timing tick mark at angle 0
    for b_i in range(12):
        ang_b = b_i * (2.0 * math.pi / 12.0)
        bx_hi = int(round(rc_hi + (params.r_ring_mm + 11.2) * s_hi * math.cos(ang_b)))
        by_hi = int(round(rc_hi - (params.r_ring_mm + 11.2) * s_hi * math.sin(ang_b)))
        col_b = (120, 95, 255) if b_i == 0 else (24, 20, 30)
        cv2.circle(ring_bgr_hi, (bx_hi, by_hi), max(4, int(2.4 * s_hi)), col_b, -1, lineType=cv2.LINE_AA)
        cv2.circle(ring_bgr_hi, (bx_hi, by_hi), max(4, int(2.4 * s_hi)), (135, 110, 175), 2, lineType=cv2.LINE_AA)

    ring_inner_mm = generate_internal_ring_polygon(params.z_ring, params.module_mm, params.pressure_angle_deg)
    ring_inner_px = _math_pts_to_px(ring_inner_mm, rc_hi, rc_hi, s_hi)
    cv2.fillPoly(ring_mask_hi, [ring_inner_px], 0)
    cv2.fillPoly(ring_bgr_hi, [ring_inner_px], (0, 0, 0))
    cv2.polylines(ring_bgr_hi, [ring_inner_px], True, (125, 102, 255), 3, lineType=cv2.LINE_AA)
    cv2.circle(ring_bgr_hi, (int(rc_hi), int(rc_hi)), r_out_px_hi, (118, 92, 248), 5, lineType=cv2.LINE_AA)

    ring_bgr = cv2.resize(ring_bgr_hi, (ring_size_1x, ring_size_1x), interpolation=cv2.INTER_AREA)
    ring_mask = cv2.resize(ring_mask_hi, (ring_size_1x, ring_size_1x), interpolation=cv2.INTER_AREA)

    # 2. Sun Gear sprite
    r_sun_tip_mm = params.r_sun_mm + params.module_mm
    sun_half_1x = int(math.ceil(r_sun_tip_mm * scale_px_per_mm)) + 10
    sun_size_1x = 2 * sun_half_1x + 1
    sun_size_hi = sun_size_1x * ss
    sc_hi = sun_size_hi * 0.5

    sun_bgr_hi = np.zeros((sun_size_hi, sun_size_hi, 3), dtype=np.uint8)
    sun_mask_hi = np.zeros((sun_size_hi, sun_size_hi), dtype=np.uint8)
    sun_poly_mm = generate_external_gear_polygon(params.z_sun, params.module_mm, params.pressure_angle_deg)
    sun_poly_px = _math_pts_to_px(sun_poly_mm, sc_hi, sc_hi, s_hi)
    cv2.fillPoly(sun_mask_hi, [sun_poly_px], 255)
    cv2.fillPoly(sun_bgr_hi, [sun_poly_px], (46, 152, 198))
    cv2.circle(sun_bgr_hi, (int(sc_hi), int(sc_hi)), int(round((params.r_sun_mm - 3.6) * s_hi)), (34, 96, 128), -1, lineType=cv2.LINE_AA)

    # 6 lightening holes + reference notch at angle 0 to make Sun spin unmistakable
    for h_i in range(6):
        ang_h = h_i * (2.0 * math.pi / 6.0)
        hx = int(round(sc_hi + 17.5 * s_hi * math.cos(ang_h)))
        hy = int(round(sc_hi - 17.5 * s_hi * math.sin(ang_h)))
        hole_r = max(4, int(round(4.4 * s_hi)))
        cv2.circle(sun_mask_hi, (hx, hy), hole_r, 0, -1, lineType=cv2.LINE_AA)
        cv2.circle(sun_bgr_hi, (hx, hy), hole_r, (0, 0, 0), -1, lineType=cv2.LINE_AA)
        cv2.circle(sun_bgr_hi, (hx, hy), hole_r, (125, 226, 255), 2, lineType=cv2.LINE_AA)

    # Marker radial stripe at angle 0
    cv2.line(
        sun_bgr_hi,
        (int(round(sc_hi + 10.5 * s_hi)), int(sc_hi)),
        (int(round(sc_hi + 25.0 * s_hi)), int(sc_hi)),
        (180, 246, 255),
        max(3, int(2.2 * s_hi)),
        lineType=cv2.LINE_AA,
    )
    cv2.circle(sun_bgr_hi, (int(sc_hi), int(sc_hi)), int(round(10.0 * s_hi)), (58, 62, 74), -1, lineType=cv2.LINE_AA)
    cv2.circle(sun_bgr_hi, (int(sc_hi), int(sc_hi)), int(round(10.0 * s_hi)), (95, 224, 253), 3, lineType=cv2.LINE_AA)
    cv2.polylines(sun_bgr_hi, [sun_poly_px], True, (115, 232, 255), 3, lineType=cv2.LINE_AA)

    sun_bgr = cv2.resize(sun_bgr_hi, (sun_size_1x, sun_size_1x), interpolation=cv2.INTER_AREA)
    sun_mask = cv2.resize(sun_mask_hi, (sun_size_1x, sun_size_1x), interpolation=cv2.INTER_AREA)

    # 3. Planet Gear sprite
    r_pl_tip_mm = params.r_planet_mm + params.module_mm
    pl_half_1x = int(math.ceil(r_pl_tip_mm * scale_px_per_mm)) + 10
    pl_size_1x = 2 * pl_half_1x + 1
    pl_size_hi = pl_size_1x * ss
    pc_hi = pl_size_hi * 0.5

    pl_bgr_hi = np.zeros((pl_size_hi, pl_size_hi, 3), dtype=np.uint8)
    pl_mask_hi = np.zeros((pl_size_hi, pl_size_hi), dtype=np.uint8)
    pl_poly_mm = generate_external_gear_polygon(params.z_planet, params.module_mm, params.pressure_angle_deg)
    pl_poly_px = _math_pts_to_px(pl_poly_mm, pc_hi, pc_hi, s_hi)
    cv2.fillPoly(pl_mask_hi, [pl_poly_px], 255)
    cv2.fillPoly(pl_bgr_hi, [pl_poly_px], (138, 152, 34))
    cv2.circle(pl_bgr_hi, (int(pc_hi), int(pc_hi)), int(round((params.r_planet_mm - 3.6) * s_hi)), (88, 98, 28), -1, lineType=cv2.LINE_AA)

    for h_i in range(4):
        ang_h = h_i * (0.5 * math.pi)
        hx = int(round(pc_hi + 17.5 * s_hi * math.cos(ang_h)))
        hy = int(round(pc_hi - 17.5 * s_hi * math.sin(ang_h)))
        hole_r = max(4, int(round(4.6 * s_hi)))
        cv2.circle(pl_mask_hi, (hx, hy), hole_r, 0, -1, lineType=cv2.LINE_AA)
        cv2.circle(pl_bgr_hi, (hx, hy), hole_r, (0, 0, 0), -1, lineType=cv2.LINE_AA)
        cv2.circle(pl_bgr_hi, (hx, hy), hole_r, (205, 224, 95), 2, lineType=cv2.LINE_AA)

    # Clear spoke orientation indicator at angle 0
    cv2.line(
        pl_bgr_hi,
        (int(round(pc_hi + 9.5 * s_hi)), int(pc_hi)),
        (int(round(pc_hi + 25.0 * s_hi)), int(pc_hi)),
        (235, 250, 175),
        max(3, int(2.2 * s_hi)),
        lineType=cv2.LINE_AA,
    )
    cv2.circle(pl_bgr_hi, (int(pc_hi), int(pc_hi)), int(round(9.0 * s_hi)), (45, 50, 62), -1, lineType=cv2.LINE_AA)
    cv2.circle(pl_bgr_hi, (int(pc_hi), int(pc_hi)), int(round(9.0 * s_hi)), (208, 224, 85), 3, lineType=cv2.LINE_AA)
    cv2.polylines(pl_bgr_hi, [pl_poly_px], True, (205, 224, 75), 3, lineType=cv2.LINE_AA)

    pl_bgr = cv2.resize(pl_bgr_hi, (pl_size_1x, pl_size_1x), interpolation=cv2.INTER_AREA)
    pl_mask = cv2.resize(pl_mask_hi, (pl_size_1x, pl_size_1x), interpolation=cv2.INTER_AREA)

    # 4. Carrier Back-Spider sprite (renders behind teeth so meshes remain 100% unobstructed)
    r_car_max_mm = params.center_distance_mm + 9.0
    car_half_1x = int(math.ceil(r_car_max_mm * scale_px_per_mm)) + 10
    car_size_1x = 2 * car_half_1x + 1
    car_size_hi = car_size_1x * ss
    cc_hi = car_size_hi * 0.5

    car_bgr_hi = np.zeros((car_size_hi, car_size_hi, 3), dtype=np.uint8)
    car_mask_hi = np.zeros((car_size_hi, car_size_hi), dtype=np.uint8)
    car_poly_mm = generate_carrier_spider_polygon(params.center_distance_mm, arm_width_mm=13.5, hub_radius_mm=18.0, n_planets=params.n_planets)
    car_poly_px = _math_pts_to_px(car_poly_mm, cc_hi, cc_hi, s_hi)
    cv2.fillPoly(car_mask_hi, [car_poly_px], 255)
    cv2.fillPoly(car_bgr_hi, [car_poly_px], (145, 98, 28))
    cv2.polylines(car_bgr_hi, [car_poly_px], True, (248, 195, 78), 4, lineType=cv2.LINE_AA)

    car_bgr = cv2.resize(car_bgr_hi, (car_size_1x, car_size_1x), interpolation=cv2.INTER_AREA)
    car_mask = cv2.resize(car_mask_hi, (car_size_1x, car_size_1x), interpolation=cv2.INTER_AREA)

    entry = {
        "ring_bgr": ring_bgr,
        "ring_mask": ring_mask,
        "ring_half": ring_half_1x,
        "sun_bgr": sun_bgr,
        "sun_mask": sun_mask,
        "sun_half": sun_half_1x,
        "pl_bgr": pl_bgr,
        "pl_mask": pl_mask,
        "pl_half": pl_half_1x,
        "car_bgr": car_bgr,
        "car_mask": car_mask,
        "car_half": car_half_1x,
    }
    _SPRITE_CACHE[key] = entry
    return entry


def _composite_rotated_sprite(
    roi_f: np.ndarray,
    sprite_bgr: np.ndarray,
    sprite_mask: np.ndarray,
    angle_rad: float,
    dst_cx: float,
    dst_cy: float,
    alpha_scale: float = 1.0,
) -> None:
    """Warps a pre-rendered sprite with exact subpixel math angle + translation into roi_f."""
    sh, sw = sprite_bgr.shape[:2]
    src_cx = (sw - 1) * 0.5
    src_cy = (sh - 1) * 0.5
    rh, rw = roi_f.shape[:2]

    mat = cv2.getRotationMatrix2D((src_cx, src_cy), math.degrees(angle_rad), 1.0)
    mat[0, 2] += dst_cx - src_cx
    mat[1, 2] += dst_cy - src_cy

    warped_bgr = cv2.warpAffine(sprite_bgr, mat, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    warped_m = cv2.warpAffine(sprite_mask, mat, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

    a = ((warped_m.astype(np.float32) / 255.0) * alpha_scale)[:, :, None]
    roi_f[:] = roi_f * (1.0 - a) + warped_bgr.astype(np.float32) * a


def _draw_gearset_assembly(
    frame: np.ndarray,
    cx: int,
    cy: int,
    scale_px_per_mm: float,
    params: PlanetaryGearParams,
    theta_sun_rad: float,
    theta_carrier_rad: float,
    locked_member: Optional[str] = None,
    glow_carrier_ring: bool = True,
) -> Dict[str, Any]:
    """
    Renders the complete phase-locked planetary gearset centered at (cx, cy) inside frame.
    Returns exact pixel positions of Sun, Planet 0, Carrier pins, and Ring rim for callouts/arrows.
    """
    sprites = _build_gearset_sprites(scale_px_per_mm, params)
    kin = solve_willis_kinematics(params, theta_sun_rad=theta_sun_rad, theta_carrier_rad=theta_carrier_rad)
    theta_ring = float(kin["theta_ring_rad"])
    planet_angles = kin["planet_angles_rad"]
    arm_angles = kin["carrier_arm_angles_rad"]

    pad_r = sprites["ring_half"] + 16
    bx0 = max(60, cx - pad_r)
    by0 = max(350, cy - pad_r)
    bx1 = min(1020, cx + pad_r)
    by1 = min(1495, cy + pad_r)
    local_cx = float(cx - bx0)
    local_cy = float(cy - by0)

    roi_f = frame[by0:by1, bx0:bx1].astype(np.float32)

    # 1. Carrier Back-Spider (behind teeth so meshes stay 100% clear)
    _composite_rotated_sprite(
        roi_f, sprites["car_bgr"], sprites["car_mask"],
        theta_carrier_rad, local_cx, local_cy, alpha_scale=0.82,
    )

    # 2. Central Sun Gear
    _composite_rotated_sprite(
        roi_f, sprites["sun_bgr"], sprites["sun_mask"],
        theta_sun_rad, local_cx, local_cy, alpha_scale=1.0,
    )

    # 3. Three Planets at exact carrier orbit positions
    planet_px_centers: List[Tuple[int, int]] = []
    rc_px = params.center_distance_mm * scale_px_per_mm
    for beta_k, theta_pk in zip(arm_angles, planet_angles):
        px_l = local_cx + rc_px * math.cos(beta_k)
        py_l = local_cy - rc_px * math.sin(beta_k)
        _composite_rotated_sprite(
            roi_f, sprites["pl_bgr"], sprites["pl_mask"],
            theta_pk, px_l, py_l, alpha_scale=1.0,
        )
        planet_px_centers.append((int(round(bx0 + px_l)), int(round(by0 + py_l))))

    # 4. Outer Ring Gear
    _composite_rotated_sprite(
        roi_f, sprites["ring_bgr"], sprites["ring_mask"],
        theta_ring, local_cx, local_cy, alpha_scale=1.0,
    )

    frame[by0:by1, bx0:bx1] = np.clip(roi_f, 0.0, 255.0).astype(np.uint8)

    # 5. Subtle translucent Carrier orbital ring + glowing pin caps on top
    if glow_carrier_ring:
        cv2.circle(frame, (cx, cy), int(round(rc_px)), (185, 138, 42), 1, lineType=cv2.LINE_AA)

    for px_g, py_g in planet_px_centers:
        cv2.circle(frame, (px_g, py_g), max(6, int(round(5.0 * scale_px_per_mm))), (248, 189, 56), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (px_g, py_g), max(6, int(round(5.0 * scale_px_per_mm))), (255, 255, 255), 2, lineType=cv2.LINE_AA)

    # 6. Brake clamp visual highlight when a member is locked
    r_ring_out_px = int(round((params.r_ring_mm + 16.0) * scale_px_per_mm))
    if locked_member == "ring":
        for side in (-1, 1):
            x_shoe0 = cx + side * (r_ring_out_px - 4)
            x_shoe1 = cx + side * (r_ring_out_px + 22)
            xa, xb = min(x_shoe0, x_shoe1), max(x_shoe0, x_shoe1)
            cv2.rectangle(frame, (xa, cy - 38), (xb, cy + 38), (38, 22, 72), -1)
            cv2.rectangle(frame, (xa, cy - 38), (xb, cy + 38), BGR_RING, 3, lineType=cv2.LINE_AA)
            cv2.circle(frame, (cx + side * (r_ring_out_px + 9), cy), 5, (255, 255, 255), -1, lineType=cv2.LINE_AA)
    elif locked_member == "sun":
        r_lock = max(12, int(round(12.0 * scale_px_per_mm)))
        cv2.circle(frame, (cx, cy), r_lock, (42, 36, 18), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (cx, cy), r_lock, BGR_SUN, 3, lineType=cv2.LINE_AA)
        cv2.line(frame, (cx - 10, cy - 10), (cx + 10, cy + 10), BGR_SUN, 3, lineType=cv2.LINE_AA)
        cv2.line(frame, (cx - 10, cy + 10), (cx + 10, cy - 10), BGR_SUN, 3, lineType=cv2.LINE_AA)
    elif locked_member == "carrier":
        for px_g, py_g in planet_px_centers:
            r_pin = max(10, int(round(7.5 * scale_px_per_mm)))
            cv2.circle(frame, (px_g, py_g), r_pin, BGR_RING, 3, lineType=cv2.LINE_AA)
        cv2.circle(frame, (cx, cy), int(round(rc_px)), BGR_RING, 2, lineType=cv2.LINE_AA)

    return {
        "planet_centers": planet_px_centers,
        "r_ring_out_px": r_ring_out_px,
        "r_carrier_px": int(round(rc_px)),
        "r_sun_px": int(round(params.r_sun_mm * scale_px_per_mm)),
    }


def _draw_arc_arrow(
    frame: np.ndarray,
    cx: int,
    cy: int,
    radius: int,
    start_deg: float,
    span_deg: float,
    ccw: bool,
    color_bgr: Tuple[int, int, int],
    thickness: int = 4,
) -> None:
    """Draws a crisp curved rotation arrow around (cx, cy) in math coordinates (ccw=True => upward on right)."""
    n_pts = 28
    sgn = 1.0 if ccw else -1.0
    angles = [math.radians(start_deg + sgn * (i / float(n_pts - 1)) * span_deg) for i in range(n_pts)]
    pts = np.array([[int(round(cx + radius * math.cos(a))), int(round(cy - radius * math.sin(a)))] for a in angles], dtype=np.int32)
    cv2.polylines(frame, [pts], False, color_bgr, thickness, lineType=cv2.LINE_AA)
    p_end = pts[-1]
    p_prev = pts[-2]
    cv2.arrowedLine(frame, tuple(p_prev), tuple(p_end), color_bgr, thickness, line_type=cv2.LINE_AA, tipLength=2.2)


def _draw_scene1_callouts(
    frame: np.ndarray,
    cx: int,
    cy: int,
    scale: float,
    params: PlanetaryGearParams,
    planet_centers: Optional[List[Tuple[int, int]]] = None,
) -> None:
    """Draws crisp Scene 1 mechanical callouts strictly inside safe margins with zero overlaps."""
    r_sun_px = int(round(params.r_sun_mm * scale))
    r_c_px = int(round(params.center_distance_mm * scale))
    r_ring_px = int(round((params.r_ring_mm + 12.0) * scale))

    # Top-left: SUN GEAR
    p_sun = (cx - int(r_sun_px * 0.55), cy - int(r_sun_px * 0.55))
    cv2.line(frame, p_sun, (275, 428), BGR_SUN, 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, p_sun, 5, BGR_SUN, -1)
    _draw_crisp_text(frame, "SUN GEAR (24T)", (78, 405), size=22, color_bgr=BGR_SUN, bold=True)

    # Top-right: RING GEAR
    p_ring = (cx + int(r_ring_px * 0.72), cy - int(r_ring_px * 0.65))
    cv2.line(frame, p_ring, (745, 428), BGR_RING, 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, p_ring, 5, BGR_RING, -1)
    _draw_crisp_text(frame, "RING GEAR (72T)", (755, 405), size=22, color_bgr=BGR_RING, bold=True)

    # Bottom-left: 3 PLANETS (tracks the planet currently in the lower-left quadrant)
    if planet_centers:
        pc_bl = max(planet_centers, key=lambda pt: pt[1] - pt[0])
        p_pl = (pc_bl[0], pc_bl[1] + 18)
    else:
        ang_p2 = math.radians(235.0)
        p_pl = (int(cx + r_c_px * math.cos(ang_p2)), int(cy - r_c_px * math.sin(ang_p2)))
    cv2.line(frame, p_pl, (285, 1170), BGR_PLANET, 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, p_pl, 5, BGR_PLANET, -1)
    _draw_crisp_text(frame, "3 PLANETS (24T)", (78, 1152), size=22, color_bgr=BGR_PLANET, bold=True)

    # Bottom-right: CARRIER ARM (points cleanly to carrier orbital circle at -45 deg)
    ang_c = math.radians(-45.0)
    p_car = (int(cx + r_c_px * math.cos(ang_c)), int(cy - r_c_px * math.sin(ang_c)))
    cv2.line(frame, p_car, (755, 1170), BGR_CARRIER, 2, lineType=cv2.LINE_AA)
    cv2.circle(frame, p_car, 5, BGR_CARRIER, -1)
    _draw_crisp_text(frame, "CARRIER ARM", (765, 1152), size=22, color_bgr=BGR_CARRIER, bold=True)


def _draw_scene1_mode_strip(frame: np.ndarray, active_idx: int) -> None:
    """Highlights the 3 operating modes in Scene 1 bottom frosted card."""
    items = [
        (82, 1335, 290, 82, "UNDERDRIVE", "4.00× TORQUE", BGR_SUN, active_idx == 0),
        (395, 1335, 290, 82, "OVERDRIVE", "0.75× SPEED", BGR_CARRIER, active_idx == 1),
        (708, 1335, 290, 82, "REVERSE", "−3.00× BACK", BGR_RING, active_idx == 2),
    ]
    for x, y, w, h, t1, t2, col_bgr, is_act in items:
        bg_c = (32, 36, 46) if is_act else (18, 20, 26)
        cv2.rectangle(frame, (x, y), (x + w, y + h), bg_c, -1)
        cv2.rectangle(frame, (x, y), (x + w, y + h), col_bgr if is_act else (72, 78, 92), 3 if is_act else 1, lineType=cv2.LINE_AA)
        _draw_crisp_text(frame, t1, (x + w // 2, y + 26), size=19, color_bgr=(255, 255, 255) if is_act else (165, 175, 190), bold=True, anchor="mm")
        _draw_crisp_text(frame, t2, (x + w // 2, y + 58), size=18, color_bgr=col_bgr, bold=True, anchor="mm")


def _bake_scene2_card(frame: np.ndarray) -> None:
    """Pre-bakes Scene 2 bottom card with planet rolling-lever diagram + Willis formula."""
    draw_frosted_card(frame, 60, 1215, 960, 260, corner_radius=16, border_color_hex=HEX_RING, border_width=2, opacity=0.92)

    # Left mini-diagram: linear velocity gradient across one Planet (Ring=0 -> Carrier -> Sun)
    x_wall = 240
    y_top, y_mid, y_bot = 1260, 1345, 1430
    cv2.line(frame, (x_wall - 60, y_top), (x_wall + 135, y_top), (110, 116, 135), 2, lineType=cv2.LINE_AA)
    cv2.line(frame, (x_wall, y_top), (x_wall, y_bot), (110, 116, 135), 2, lineType=cv2.LINE_AA)
    # Velocity triangle (Ring=0 at top, Carrier v_C at mid, Sun 2*v_C at bottom)
    cv2.arrowedLine(frame, (x_wall, y_mid), (x_wall + 65, y_mid), BGR_CARRIER, 3, line_type=cv2.LINE_AA, tipLength=0.22)
    cv2.arrowedLine(frame, (x_wall, y_bot), (x_wall + 130, y_bot), BGR_SUN, 3, line_type=cv2.LINE_AA, tipLength=0.16)
    cv2.line(frame, (x_wall, y_top), (x_wall + 130, y_bot), BGR_PLANET, 3, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x_wall, y_top), 6, BGR_RING, -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x_wall + 65, y_mid), 6, BGR_CARRIER, -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, (x_wall + 130, y_bot), 6, BGR_SUN, -1, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, "RING v = 0", (92, y_top), size=17, color_bgr=BGR_RING, bold=True, anchor="lm")
    _draw_crisp_text(frame, "CARRIER v", (92, y_mid), size=17, color_bgr=BGR_CARRIER, bold=True, anchor="lm")
    _draw_crisp_text(frame, "SUN 2v", (92, y_bot), size=17, color_bgr=BGR_SUN, bold=True, anchor="lm")

    draw_latex(
        frame,
        r"$\omega_C = \frac{Z_S}{Z_S + Z_R}\,\omega_S = \frac{1}{4}\omega_S$",
        710,
        1295,
        fontsize=17,
        color="#FFFFFF",
        anchor="center",
        max_width=520,
    )
    draw_latex(
        frame,
        r"$\tau_{\mathrm{out}} = 4.00\,\tau_{\mathrm{in}}\,\eta = 791.3\ \mathrm{N{\cdot}m}$",
        710,
        1398,
        fontsize=16,
        color=HEX_CARRIER,
        anchor="center",
        max_width=520,
    )


def _bake_scene3_card(frame: np.ndarray) -> None:
    """Pre-bakes Scene 3 bottom frosted card with Willis Law."""
    draw_frosted_card(frame, 60, 1215, 960, 260, corner_radius=16, border_color_hex=HEX_CARRIER, border_width=2, opacity=0.92)
    draw_latex(
        frame,
        r"$\omega_S Z_S + \omega_R Z_R = \omega_C\,(Z_S + Z_R)$",
        540,
        1395,
        fontsize=18,
        color="#FFFFFF",
        anchor="center",
        max_width=880,
    )


def _draw_scene3_mode_pills(frame: np.ndarray, is_reverse: bool) -> None:
    """Updates Scene 3 active mode pills and live lock indicator badge."""
    pills = [
        (100, 1245, 410, 74, "SUN LOCKED  ·  OVERDRIVE", "ω_R = +4,000 RPM  (0.75×)", BGR_CARRIER, not is_reverse),
        (570, 1245, 410, 74, "CARRIER LOCKED  ·  REVERSE", "ω_R = −1,000 RPM  (−3.00×)", BGR_RING, is_reverse),
    ]
    for x, y, w, h, t1, t2, col, act in pills:
        bg = (30, 36, 48) if act else (18, 20, 26)
        cv2.rectangle(frame, (x, y), (x + w, y + h), bg, -1)
        cv2.rectangle(frame, (x, y), (x + w, y + h), col if act else (68, 72, 86), 3 if act else 1, lineType=cv2.LINE_AA)
        _draw_crisp_text(frame, t1.replace("ω_R", "ωR"), (x + w // 2, y + 23), size=18, color_bgr=(255, 255, 255) if act else (150, 158, 175), bold=True, anchor="mm")
        _draw_crisp_text(frame, t2.replace("ω_R", "ωR"), (x + w // 2, y + 51), size=17, color_bgr=col, bold=True, anchor="mm")


def _prepare_scene4_static_assets(params: PlanetaryGearParams) -> Dict[str, Any]:
    """
    Pre-bakes Scene 4 2.5x Macro Involute Mesh static backdrop, pitch circles,
    20-deg Line of Action, force decomposition labels, and 120-deg radial cancellation triad.
    """
    vw, vh = 920, 775
    roi = np.zeros((vh, vw, 3), dtype=np.uint8)
    roi[:, :] = (16, 18, 24)

    scale_m = 8.5  # 8.5 px/mm -> tooth height ~48 px!
    rs_px = params.r_sun_mm * scale_m      # 255.0 px
    rp_px = params.r_planet_mm * scale_m   # 255.0 px
    pitch_x = 400.0
    pitch_y = 390.0
    sun_cx = pitch_x - rs_px               # 145.0
    planet_cx = pitch_x + rp_px            # 655.0

    # Pre-render high-res gear sprites at macro scale
    sprites = _build_gearset_sprites(scale_m, params)

    # Static dashed pitch circles + base circles + Line of Action
    alpha = params.alpha_rad
    # For Sun turning CCW (positive omega_S), upper-left to lower-right line of action has slope -tan(alpha)?
    # Wait: Sun center on LEFT, Planet center on RIGHT.
    # If Sun turns CCW (+theta_S), pitch point P moves UP (+y_math -> -y_px).
    # Driving tooth pushes Planet UP; normal line of action tilts at angle alpha from vertical tangent!
    # Specifically, unit vector along Line of Action from lower-left to upper-right in screen coords
    # Wait: in math coords, Sun tangent at P is +y (upward), and normal on driven flank points at +y*cos(alpha) - x*sin(alpha)
    # Wait: inward radial push on Sun is -x (left), so normal force on Planet points (+cos(alpha) along +y_math, +sin(alpha) along +x_math)!
    # Let's draw the Line of Action tilted at +20 deg from the vertical tangent through (pitch_x, pitch_y)!
    loa_len = 135.0
    dx_loa = math.sin(alpha) * loa_len
    dy_loa = math.cos(alpha) * loa_len  # math +y is screen -y

    return {
        "roi_bg": roi,
        "vw": vw,
        "vh": vh,
        "scale_m": scale_m,
        "sun_cx": sun_cx,
        "planet_cx": planet_cx,
        "pitch_x": pitch_x,
        "pitch_y": pitch_y,
        "rs_px": rs_px,
        "rp_px": rp_px,
        "dx_loa": dx_loa,
        "dy_loa": dy_loa,
        "sprites": sprites,
    }


def _draw_scene4_dynamic(
    frame: np.ndarray,
    assets: Dict[str, Any],
    params: PlanetaryGearParams,
    theta_sun_rad: float,
    stress_info: Any,
) -> None:
    """Renders 2.5x macro meshing involute teeth, sliding contact dot, force vectors, and 120-deg triad."""
    vw, vh = assets["vw"], assets["vh"]
    roi_f = assets["roi_bg"].astype(np.float32)
    sprites = assets["sprites"]
    sun_cx, planet_cx = assets["sun_cx"], assets["planet_cx"]
    pitch_x, pitch_y = assets["pitch_x"], assets["pitch_y"]
    rs_px, rp_px = assets["rs_px"], assets["rp_px"]

    # Planet phase locked at carrier=0, k=0: theta_P = pi - pi/Z_P - (Z_S/Z_P)*theta_S
    theta_p = math.pi - (math.pi / float(params.z_planet)) - (float(params.z_sun) / float(params.z_planet)) * theta_sun_rad

    _composite_rotated_sprite(roi_f, sprites["sun_bgr"], sprites["sun_mask"], theta_sun_rad, sun_cx, pitch_y, 0.92)
    _composite_rotated_sprite(roi_f, sprites["pl_bgr"], sprites["pl_mask"], theta_p, planet_cx, pitch_y, 0.92)
    roi = np.clip(roi_f, 0.0, 255.0).astype(np.uint8)

    # Dashed pitch circles
    for ang_deg in range(-32, 34, 4):
        a1 = math.radians(ang_deg)
        a2 = math.radians(ang_deg + 2)
        cv2.line(roi, (int(sun_cx + rs_px * math.cos(a1)), int(pitch_y - rs_px * math.sin(a1))),
                 (int(sun_cx + rs_px * math.cos(a2)), int(pitch_y - rs_px * math.sin(a2))), (130, 224, 255), 2, lineType=cv2.LINE_AA)
        cv2.line(roi, (int(planet_cx - rp_px * math.cos(a1)), int(pitch_y - rp_px * math.sin(a1))),
                 (int(planet_cx - rp_px * math.cos(a2)), int(pitch_y - rp_px * math.sin(a2))), (205, 224, 105), 2, lineType=cv2.LINE_AA)

    # Line of Action passing through Pitch Point P (tilted 20 deg from vertical tangent)
    dx_loa, dy_loa = assets["dx_loa"], assets["dy_loa"]
    p_a = (int(round(pitch_x - dx_loa)), int(round(pitch_y + dy_loa)))
    p_b = (int(round(pitch_x + dx_loa)), int(round(pitch_y - dy_loa)))
    cv2.line(roi, p_a, p_b, (255, 255, 255), 3, lineType=cv2.LINE_AA)

    # Animated contact point gliding cyclically along Line of Action every tooth pitch
    tooth_phase = ((theta_sun_rad * params.z_sun) / (2.0 * math.pi)) % 1.0
    u_c = 2.0 * (tooth_phase - 0.5) * 0.72
    cx_dot = int(round(pitch_x + u_c * dx_loa))
    cy_dot = int(round(pitch_y - u_c * dy_loa))
    cv2.circle(roi, (cx_dot, cy_dot), 14, (71, 224, 253), -1, lineType=cv2.LINE_AA)
    cv2.circle(roi, (cx_dot, cy_dot), 7, (255, 255, 255), -1, lineType=cv2.LINE_AA)

    # Force decomposition vectors originating at Pitch Point P acting on Planet tooth
    px_i, py_i = int(pitch_x), int(pitch_y)
    ft_len, fr_len = 135, 49  # exact tan(20 deg) = 0.364 ratio!
    cv2.arrowedLine(roi, (px_i, py_i), (px_i, py_i - ft_len), BGR_PLANET, 4, line_type=cv2.LINE_AA, tipLength=0.16)
    cv2.arrowedLine(roi, (px_i, py_i), (px_i + fr_len, py_i), BGR_RING, 4, line_type=cv2.LINE_AA, tipLength=0.25)
    cv2.arrowedLine(roi, (px_i, py_i), (px_i + fr_len, py_i - ft_len), (255, 255, 255), 3, line_type=cv2.LINE_AA, tipLength=0.15)
    cv2.circle(roi, (px_i, py_i), 6, (255, 255, 255), -1)

    # Top-left HUD Pill: Sun & Line of Action labels
    cv2.rectangle(roi, (18, 18), (345, 118), (18, 20, 26), -1)
    cv2.rectangle(roi, (18, 18), (345, 118), BGR_SUN, 2, lineType=cv2.LINE_AA)
    _draw_crisp_text(roi, "SUN GEAR (24T)", (36, 36), size=22, color_bgr=BGR_SUN, bold=True)
    _draw_crisp_text(roi, "20° LINE OF ACTION", (36, 72), size=19, color_bgr=(240, 244, 250), bold=True)

    # Top-right HUD Pill: Planet & Load Split
    cv2.rectangle(roi, (vw - 355, 18), (vw - 18, 118), (18, 20, 26), -1)
    cv2.rectangle(roi, (vw - 355, 18), (vw - 18, 118), BGR_PLANET, 2, lineType=cv2.LINE_AA)
    _draw_crisp_text(roi, "PLANET GEAR (1 OF 3)", (vw - 337, 36), size=22, color_bgr=BGR_PLANET, bold=True)
    _draw_crisp_text(roi, f"Ft = {stress_info.ft_per_planet_n/1e3:.2f} kN  (1/3 LOAD)", (vw - 337, 72), size=19, color_bgr=(240, 244, 250), bold=True)

    # Force vector badges cleanly placed away from arrow tips and teeth mesh
    cv2.rectangle(roi, (175, 138), (400, 210), (18, 20, 26), -1)
    cv2.rectangle(roi, (175, 138), (400, 210), BGR_CARRIER, 1, lineType=cv2.LINE_AA)
    _draw_crisp_text(roi, f"Ft = {stress_info.ft_per_planet_n:,.0f} N", (191, 148), size=18, color_bgr=BGR_PLANET, bold=True)
    _draw_crisp_text(roi, f"Fr = {stress_info.fr_per_planet_n:,.0f} N", (191, 176), size=18, color_bgr=BGR_RING, bold=True)

    # Bottom-left pill: Bending Stress Comparison
    cv2.rectangle(roi, (18, vh - 116), (435, vh - 18), (18, 20, 26), -1)
    cv2.rectangle(roi, (18, vh - 116), (435, vh - 18), BGR_SUN, 2, lineType=cv2.LINE_AA)
    _draw_crisp_text(roi, f"TOOTH BENDING: {stress_info.sigma_b_planet_mpa:.0f} MPa", (36, vh - 100), size=20, color_bgr=(255, 255, 255), bold=True)
    _draw_crisp_text(roi, f"3× LOWER THAN 1-MESH ({stress_info.sigma_b_single_mpa:.0f} MPa)", (36, vh - 62), size=17, color_bgr=BGR_SUN, bold=True)

    # Bottom-right Inset Card: 120-deg Radial Cancellation Triad
    ix0, iy0, ix1, iy1 = vw - 295, vh - 265, vw - 18, vh - 18
    cv2.rectangle(roi, (ix0, iy0), (ix1, iy1), (16, 18, 24), -1)
    cv2.rectangle(roi, (ix0, iy0), (ix1, iy1), BGR_RING, 2, lineType=cv2.LINE_AA)
    _draw_crisp_text(roi, "RADIAL FORCE SUM", ((ix0 + ix1) // 2, iy0 + 22), size=17, color_bgr=(255, 255, 255), bold=True, anchor="mm")

    tcx, tcy = (ix0 + ix1) // 2, iy0 + 122
    cv2.circle(roi, (tcx, tcy), 54, (45, 50, 62), 1, lineType=cv2.LINE_AA)
    for k in range(3):
        ang = theta_sun_rad * 0.25 + k * (2.0 * math.pi / 3.0)
        ex = int(round(tcx + 52 * math.cos(ang)))
        ey = int(round(tcy - 52 * math.sin(ang)))
        cv2.arrowedLine(roi, (tcx, tcy), (ex, ey), BGR_RING, 3, line_type=cv2.LINE_AA, tipLength=0.25)
    cv2.circle(roi, (tcx, tcy), 6, (255, 255, 255), -1)
    _draw_crisp_text(roi, "Σ Fr = 0.00 N (120°)", ((ix0 + ix1) // 2, iy1 - 24), size=18, color_bgr=BGR_PLANET, bold=True, anchor="mm")

    frame[388 : 388 + vh, 80 : 80 + vw] = roi


def _bake_scene5_static(frame: np.ndarray) -> None:
    """Pre-bakes Scene 5 split viewport + Willis Velocity Nomogram axes + bottom mode summary."""
    draw_frosted_card(frame, 60, 370, 960, 710, corner_radius=18, border_color_hex=HEX_SUN, border_width=2, opacity=0.92)
    draw_frosted_card(frame, 60, 1105, 960, 370, corner_radius=16, border_color_hex=HEX_CARRIER, border_width=2, opacity=0.92)

    # Left panel header
    _draw_crisp_text(frame, "ALL 3 SHAFTS UNLOCKED", (275, 405), size=20, color_bgr=BGR_PLANET, bold=True, anchor="mm")
    # Vertical separator
    cv2.line(frame, (492, 395), (492, 1055), (65, 72, 88), 2, lineType=cv2.LINE_AA)
    # Right panel header: Willis Lever Nomogram
    _draw_crisp_text(frame, "WILLIS VELOCITY LEVER", (745, 405), size=20, color_bgr=BGR_SUN, bold=True, anchor="mm")

    # Nomogram 3 vertical RPM axes spaced in exact Z_R : Z_S = 3 : 1 proportion
    # x_S = 575, x_C = 815 (3 parts), x_R = 895 (1 part)
    y_zero = 825
    y_top, y_bot = 496, 976
    cv2.line(frame, (535, y_zero), (965, y_zero), (95, 102, 118), 2, lineType=cv2.LINE_AA)
    _draw_crisp_text(frame, "0 RPM", (532, y_zero - 14), size=14, color_bgr=(175, 185, 200), bold=True, anchor="rm")

    axes_spec = [
        (575, "SUN", "MG1", BGR_SUN),
        (815, "CARRIER", "ICE", BGR_CARRIER),
        (895, "RING", "WHEELS", BGR_RING),
    ]
    for ax_x, lbl1, lbl2, col in axes_spec:
        cv2.line(frame, (ax_x, y_top), (ax_x, y_bot), col, 3, lineType=cv2.LINE_AA)
        _draw_crisp_text(frame, lbl1, (ax_x, y_bot + 22), size=16, color_bgr=col, bold=True, anchor="mm")
        _draw_crisp_text(frame, lbl2, (ax_x, y_bot + 44), size=14, color_bgr=(195, 204, 218), bold=True, anchor="mm")

    # Proportion markers cleanly seated above y_top=496 and well below live RPM row at y=440
    _draw_crisp_text(frame, "ZR = 72", (695, 474), size=15, color_bgr=(185, 196, 212), bold=True, anchor="mm")
    _draw_crisp_text(frame, "ZS = 24", (855, 474), size=15, color_bgr=(185, 196, 212), bold=True, anchor="mm")

    # Bottom Card: 4-mode efficiency & ratio comparison bars
    _draw_crisp_text(frame, "ALL OPERATING MODES  ·  MERRITT EFFICIENCY & RATIO", (540, 1142), size=20, color_bgr=(255, 255, 255), bold=True, anchor="mm")
    bars = [
        ("UNDERDRIVE  (Ring = 0)", "i = +4.00×", 0.9891, "98.9%", BGR_SUN, 1192),
        ("OVERDRIVE   (Sun = 0)", "i =  0.75×", 0.9963, "99.6%", BGR_CARRIER, 1256),
        ("REVERSE     (Carrier = 0)", "i = −3.00×", 0.9855, "98.5%", BGR_RING, 1320),
        ("HYBRID e-CVT (All Free)", "i = ∞  Stepless", 0.9920, "0 Clutches", BGR_PLANET, 1384),
    ]
    for lbl, r_txt, val_eta, eta_txt, col, y_row in bars:
        _draw_crisp_text(frame, lbl, (95, y_row), size=18, color_bgr=(238, 242, 248), bold=True, anchor="lm")
        _draw_crisp_text(frame, r_txt, (415, y_row), size=18, color_bgr=col, bold=True, anchor="lm")
        bx0, bx1 = 605, 860
        cv2.rectangle(frame, (bx0, y_row - 12), (bx1, y_row + 12), (28, 32, 42), -1)
        fill_w = int(round((bx1 - bx0) * max(0.2, min(1.0, (val_eta - 0.90) * 10.0))))
        cv2.rectangle(frame, (bx0, y_row - 12), (bx0 + fill_w, y_row + 12), col, -1)
        _draw_crisp_text(frame, eta_txt, (880, y_row), size=18, color_bgr=col, bold=True, anchor="lm")


def _draw_scene5_dynamic(
    frame: np.ndarray,
    params: PlanetaryGearParams,
    theta_s: float,
    theta_c: float,
    ws_rpm: float,
    wc_rpm: float,
    wr_rpm: float,
) -> None:
    """Draws compact spinning free gearset on left + tilting straight Willis lever on right."""
    _draw_gearset_assembly(frame, cx=275, cy=735, scale_px_per_mm=1.78, params=params, theta_sun_rad=theta_s, theta_carrier_rad=theta_c, locked_member=None, glow_carrier_ring=True)

    # Willis Lever Nomogram right half (aligned with static y_zero = 825)
    y_zero = 825
    px_per_rpm = 320.0 / 6000.0
    y_s = int(round(y_zero - ws_rpm * px_per_rpm))
    y_c = int(round(y_zero - wc_rpm * px_per_rpm))
    y_r = int(round(y_zero - wr_rpm * px_per_rpm))

    # Straight Willis lever bar connecting Sun -> Carrier -> Ring
    cv2.line(frame, (575, y_s), (895, y_r), (255, 255, 255), 5, lineType=cv2.LINE_AA)
    for px, py, col, _ in [
        (575, y_s, BGR_SUN, f"{ws_rpm:+,.0f}"),
        (815, y_c, BGR_CARRIER, f"{wc_rpm:,.0f}"),
        (895, y_r, BGR_RING, f"{wr_rpm:+,.0f}"),
    ]:
        cv2.circle(frame, (px, py), 11, col, -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (px, py), 11, (255, 255, 255), 2, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, f"MG1: {ws_rpm:+,.0f}", (582, 440), size=16, color_bgr=BGR_SUN, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"ICE: {wc_rpm:,.0f}", (755, 440), size=16, color_bgr=BGR_CARRIER, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"OUT: {wr_rpm:+,.0f}", (922, 440), size=16, color_bgr=BGR_RING, bold=True, anchor="mm")

    regime = "ZERO-CLUTCH LAUNCH (0 RPM)" if wr_rpm < 220 else ("CITY ELECTRIC BLEND" if wr_rpm < 1900 else "HIGHWAY OVERDRIVE")
    _draw_crisp_text(frame, regime, (745, 1054), size=17, color_bgr=BGR_PLANET, bold=True, anchor="mm")


def _draw_torque_halo(frame: np.ndarray, center_px: Tuple[int, int], u_phase: float, radius: int = 345) -> None:
    """Draws a glowing radial torque-density gauge halo around Scene 6 hero gearset."""
    cx, cy = center_px
    pts_bg = []
    for i in range(61):
        ang = math.radians(135.0 + (i / 60.0) * 270.0)
        pts_bg.append((int(cx + radius * math.cos(ang)), int(cy + radius * math.sin(ang))))
    cv2.polylines(frame, [np.array(pts_bg, dtype=np.int32)], False, (46, 50, 62), 10, lineType=cv2.LINE_AA)

    u_fill = 0.35 + 0.65 * min(1.0, u_phase * 1.4)
    n_act = max(2, int(round(u_fill * 60)))
    for i in range(n_act):
        f_i = i / 60.0
        col = _lerp_bgr(BGR_SUN, BGR_RING, f_i)
        cv2.line(frame, pts_bg[i], pts_bg[i + 1], col, 10, lineType=cv2.LINE_AA)


def render_planetary_explainer(
    output_mp4: Path | str,
    work_dir: Path | str,
    capturas_dir: Path | str,
    params: Optional[PlanetaryGearParams] = None,
) -> Dict[str, Any]:
    """Renders the 6-scene Voiceover-First 9:16 @ 60 FPS Planetary Gearset explainer."""
    p = params or PlanetaryGearParams()
    out_mp4 = Path(output_mp4)
    wdir = Path(work_dir)
    cdir = Path(capturas_dir)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    wdir.mkdir(parents=True, exist_ok=True)
    cdir.mkdir(parents=True, exist_ok=True)

    beats = build_planetary_storyboard()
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

    sfx_stereo, music_stereo = synthesize_planetary_audio_layers(timeline, sr=44100)
    mixed_wav = mix_narrated_audio(
        voice_wav_path=timeline["master_voice_wav"],
        out_wav_path=wdir / "planetary_master_mix.wav",
        sfx_stereo=sfx_stereo,
        music_stereo=music_stereo,
        sfx_gain=0.58,
        music_gain=0.24,
        sr=44100,
    )

    modes = compute_operating_modes(p)
    stress_info = compute_stress_and_balance(p)
    eps_sp, _ = compute_contact_ratios(p)

    hud = CinematicHUDManager(width=WIDTH, height=HEIGHT, theme=THEME_KINETIC)
    scene_windows = [
        (float(sc["start_s"]), float(sc["end_s"]), sc["scene_id"], sc.get("cues", {}))
        for sc in timeline["scenes"]
    ]

    capture_targets: Dict[str, int] = {}
    for sc in timeline["scenes"]:
        sid = sc["scene_id"]
        st = float(sc["start_s"])
        sp_dur = float(sc.get("speech_duration_s", float(sc["end_s"]) - st))
        capture_targets[sid] = int((st + 0.54 * sp_dur) * FPS)

    base_bg = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    draw_cinematic_background(base_bg, THEME_KINETIC, center_y_ratio=0.44)

    ud = modes["underdrive"]
    od = modes["overdrive"]
    rv = modes["reverse"]

    scene_spec_map = {
        "01_hook_paradox": (
            "ONE FLAT GEARSET", "4× TORQUE, OVERDRIVE & REVERSE", HEX_SUN,
            "GEAR TEETH", [(r"Z_S,\ Z_P", r"24,\ 24"), (r"Z_R\ (N_P = 3)", r"72\ \mathrm{Teeth}")],
            "WILLIS RATIO", [(r"i_{\mathrm{low}}", r"4.00\times"), (r"\tau_{\mathrm{out}}", rf"{ud.torque_out_actual_nm:.0f}\ \mathrm{{N{{\cdot}}m}}")], HEX_PLANET,
        ),
        "02_underdrive_torque": (
            "LOCK THE OUTER RING", "4× TORQUE MULTIPLICATION", HEX_RING,
            "INPUT SUN", [(r"\omega_S", r"3{,}000\ \mathrm{RPM}"), (r"\tau_S", r"200\ \mathrm{N{\cdot}m}")],
            "OUTPUT CARRIER", [(r"\omega_C", r"750\ \mathrm{RPM}"), (r"\tau_C", rf"{ud.torque_out_actual_nm:.0f}\ \mathrm{{N{{\cdot}}m}}")], HEX_CARRIER,
        ),
        "03_overdrive_reverse": (
            "SWAP ONE BRAKE CLAMP", "OVERDRIVE TO INSTANT REVERSE", HEX_CARRIER,
            "OVERDRIVE (S = 0)", [(r"\omega_R", r"+4{,}000\ \mathrm{RPM}"), (r"\eta_{\mathrm{OD}}", rf"{od.efficiency*100:.1f}\%")],
            "REVERSE (C = 0)", [(r"\omega_R", r"-1{,}000\ \mathrm{RPM}"), (r"i_{\mathrm{rev}}", r"-3.00\times")], HEX_RING,
        ),
        "04_macro_involute_load": (
            "2.5× INVOLUTE MESH ZOOM", "3× LESS STRESS, ZERO SIDE LOAD", HEX_PLANET,
            "3-PLANET SPLIT", [(r"F_t", rf"{stress_info.ft_per_planet_n/1e3:.2f}\ \mathrm{{kN}}"), (r"\sigma_b", rf"{stress_info.sigma_b_planet_mpa:.0f}\ \mathrm{{MPa}}")],
            "RADIAL BALANCE", [(r"\|\sum \vec{F}_r\|", r"0.00\ \mathrm{N}"), (r"\alpha", r"20^\circ\ \mathrm{Involute}")], HEX_RING,
        ),
        "05_hybrid_power_split": (
            "UNLOCK EVERY BRAKE", "INFINITE HYBRID e-CVT RATIOS", HEX_SUN,
            "ENGINE + MG1", [(r"\omega_C", r"1{,}500\ \mathrm{RPM}"), (r"\omega_S", r"+6k \rightarrow -2.4k")],
            "WHEEL SHAFT", [(r"\omega_R", r"0 \rightarrow 2{,}800\ \mathrm{RPM}"), (r"\mathrm{Clutches}", r"0\ \mathrm{Shifts}")], HEX_PLANET,
        ),
        "06_payoff_cta": (
            "ONE RING. EVERY RATIO.", "1-SPEED EV OR 2-SPEED GEARBOX?", HEX_RING,
            "POWER DENSITY", [(r"\tau_{\max}", rf"{ud.torque_out_actual_nm:.0f}\ \mathrm{{N{{\cdot}}m}}"), (r"\eta_{\mathrm{peak}}", rf"{od.efficiency*100:.1f}\%")],
            "EQUILIBRIUM", [(r"\tau_S + \tau_C + \tau_R", r"0\ \mathrm{N{\cdot}m}"), (r"Z_S:Z_P:Z_R", r"1 : 1 : 3")], HEX_SUN,
        ),
    }

    scene_base_frames: Dict[str, np.ndarray] = {}
    for sid_k, (hl1, hl2, acc_c, c1t, c1m, c2t, c2m, c2_acc) in scene_spec_map.items():
        bf = base_bg.copy()
        hud.draw_hero_hook(bf, hl1, hl2, accent_color_hex=acc_c, top_y=72)
        hud.draw_telemetry_card(bf, 60, 186, 465, 148, c1t, c1m, accent_color_hex=acc_c)
        hud.draw_telemetry_card(bf, 555, 186, 465, 148, c2t, c2m, accent_color_hex=c2_acc)
        scene_base_frames[sid_k] = bf

    draw_frosted_card(scene_base_frames["01_hook_paradox"], 60, 1275, 960, 200, corner_radius=16, border_color_hex=HEX_SUN, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["01_hook_paradox"], r"$\omega_S Z_S + \omega_R Z_R = \omega_C (Z_S + Z_R)\ \ \cdot\ \ i \in \{+4.00\times,\ 0.75\times,\ -3.00\times\}$", 540, 1444, fontsize=14, color="#FFFFFF", anchor="center", max_width=880)

    _bake_scene2_card(scene_base_frames["02_underdrive_torque"])
    _bake_scene3_card(scene_base_frames["03_overdrive_reverse"])

    draw_frosted_card(scene_base_frames["04_macro_involute_load"], 60, 368, 960, 815, corner_radius=18, border_color_hex=HEX_PLANET, border_width=2, opacity=0.92)
    draw_frosted_card(scene_base_frames["04_macro_involute_load"], 60, 1210, 960, 265, corner_radius=16, border_color_hex=HEX_PLANET, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["04_macro_involute_load"], rf"$\sigma_b = \frac{{F_t}}{{b\,m\,Y}} = {stress_info.sigma_b_planet_mpa:.1f}\ \mathrm{{MPa}}\ \ (\mathrm{{vs}}\ {stress_info.sigma_b_single_mpa:.1f}\ \mathrm{{MPa\ Single}})$", 540, 1295, fontsize=16, color="#FFFFFF", anchor="center", max_width=880)
    draw_latex(scene_base_frames["04_macro_involute_load"], rf"$\varepsilon_\alpha = {eps_sp:.2f}\ \cdot\ \sum_{{k=1}}^{{3}}\vec{{F}}_{{r,k}} = \vec{{0}}\ \ (\mathrm{{Zero\ Shaft\ Side\ Load}})$", 540, 1395, fontsize=15, color=HEX_PLANET, anchor="center", max_width=880)
    s4_assets = _prepare_scene4_static_assets(p)

    _bake_scene5_static(scene_base_frames["05_hybrid_power_split"])

    draw_frosted_card(scene_base_frames["06_payoff_cta"], 60, 1240, 960, 240, corner_radius=18, border_color_hex=HEX_RING, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["06_payoff_cta"], r"$\mathrm{1{-}SPEED\ DIRECT\ DRIVE\ VS\ 2{-}SPEED\ PLANETARY\ EV?}$", 540, 1315, fontsize=16, color=HEX_SUN, anchor="center", max_width=880)
    draw_latex(scene_base_frames["06_payoff_cta"], r"$\mathrm{Comment\ your\ pick}\ \cdot\ \mathrm{GitHub:\ RoPP17/Continuum{-}Lab}$", 540, 1405, fontsize=14, color="#FFFFFF", anchor="center", max_width=880)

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

    silent_mp4 = wdir / "planetary_video_silent.mp4"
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
    # Continuous integrated shaft angles (in radians) for smooth physical kinematics across cuts
    th_s = 0.0
    th_c = 0.0
    dt = 1.0 / float(FPS)

    try:
        for frame_idx in range(total_frames):
            t_s = frame_idx / float(FPS)

            scene_id = scene_windows[-1][2]
            sc_start, sc_end = scene_windows[-1][0], scene_windows[-1][1]
            cues_cur: Dict[str, float] = {}
            for st, en, sid, cu in scene_windows:
                if st <= t_s <= en:
                    scene_id = sid
                    sc_start, sc_end = st, en
                    cues_cur = cu
                    break
            u_sc = float(np.clip((t_s - sc_start) / max(0.1, sc_end - sc_start), 0.0, 1.0))

            frame = scene_base_frames[scene_id].copy()
            cards_for_qa: List[Tuple[int, int, int, int]] = [(60, 186, 465, 148), (555, 186, 465, 148)]
            strings_for_qa: List[str] = []
            accent = scene_spec_map[scene_id][2]

            if scene_id == "01_hook_paradox":
                # Smoothly preview Underdrive -> Overdrive -> Reverse right inside Scene 1
                mode_idx = 0 if u_sc < 0.36 else (1 if u_sc < 0.70 else 2)
                if mode_idx == 0:
                    w_s_vis, w_c_vis = 3.2, 0.8
                elif mode_idx == 1:
                    w_s_vis, w_c_vis = 0.0, 2.2
                else:
                    w_s_vis, w_c_vis = 3.2, 0.0
                th_s += w_s_vis * dt
                th_c += w_c_vis * dt
                info1 = _draw_gearset_assembly(frame, cx=540, cy=805, scale_px_per_mm=2.50, params=p, theta_sun_rad=th_s, theta_carrier_rad=th_c, locked_member=None)
                _draw_scene1_callouts(frame, cx=540, cy=805, scale=2.50, params=p, planet_centers=info1["planet_centers"])
                _draw_scene1_mode_strip(frame, active_idx=mode_idx)
                cards_for_qa.append((60, 1275, 960, 200))

            elif scene_id == "02_underdrive_torque":
                # Ring fixed (theta_R = const -> enforce exact theta_C = theta_S/4 + const -> step dth_C = 0.25 * dth_S)
                d_s = 3.6 * dt
                th_s += d_s
                th_c += 0.25 * d_s
                info = _draw_gearset_assembly(frame, cx=540, cy=790, scale_px_per_mm=2.50, params=p, theta_sun_rad=th_s, theta_carrier_rad=th_c, locked_member="ring")
                _draw_arc_arrow(frame, 540, 790, radius=int(info["r_sun_px"] * 0.68), start_deg=25.0, span_deg=85.0, ccw=True, color_bgr=BGR_SUN, thickness=4)
                _draw_arc_arrow(frame, 540, 790, radius=info["r_ring_out_px"] + 18, start_deg=105.0, span_deg=55.0, ccw=True, color_bgr=BGR_CARRIER, thickness=5)
                _draw_arc_arrow(frame, 540, 790, radius=info["r_ring_out_px"] + 18, start_deg=285.0, span_deg=55.0, ccw=True, color_bgr=BGR_CARRIER, thickness=5)
                _draw_crisp_text(frame, "RING LOCKED: 0 RPM", (540, 442), size=21, color_bgr=BGR_RING, bold=True, anchor="mm")
                cards_for_qa.append((60, 1215, 960, 260))

            elif scene_id == "03_overdrive_reverse":
                t_rev = float(cues_cur.get("reverse_cue", sc_start + 0.55 * (sc_end - sc_start)))
                is_rev = t_s >= t_rev
                if not is_rev:
                    # Overdrive: Sun fixed (dth_S = 0), Carrier input -> Ring output faster (+4/3 * w_C)
                    th_c += 2.1 * dt
                    info = _draw_gearset_assembly(frame, cx=540, cy=790, scale_px_per_mm=2.50, params=p, theta_sun_rad=th_s, theta_carrier_rad=th_c, locked_member="sun")
                    _draw_arc_arrow(frame, 540, 790, radius=info["r_ring_out_px"] + 18, start_deg=20.0, span_deg=65.0, ccw=True, color_bgr=BGR_CARRIER, thickness=5)
                    _draw_arc_arrow(frame, 540, 790, radius=info["r_ring_out_px"] + 18, start_deg=200.0, span_deg=65.0, ccw=True, color_bgr=BGR_CARRIER, thickness=5)
                    _draw_crisp_text(frame, "SUN LOCKED  ·  RING +4,000 RPM", (540, 438), size=21, color_bgr=BGR_CARRIER, bold=True, anchor="mm")
                else:
                    # Reverse: Carrier fixed (dth_C = 0), Sun input -> Ring output backward (-1/3 * w_S)
                    th_s += 3.6 * dt
                    info = _draw_gearset_assembly(frame, cx=540, cy=790, scale_px_per_mm=2.50, params=p, theta_sun_rad=th_s, theta_carrier_rad=th_c, locked_member="carrier")
                    _draw_arc_arrow(frame, 540, 790, radius=info["r_ring_out_px"] + 18, start_deg=85.0, span_deg=65.0, ccw=False, color_bgr=BGR_RING, thickness=5)
                    _draw_arc_arrow(frame, 540, 790, radius=info["r_ring_out_px"] + 18, start_deg=265.0, span_deg=65.0, ccw=False, color_bgr=BGR_RING, thickness=5)
                    _draw_crisp_text(frame, "CARRIER LOCKED  ·  RING −1,000 RPM", (540, 438), size=21, color_bgr=BGR_RING, bold=True, anchor="mm")
                _draw_scene3_mode_pills(frame, is_reverse=is_rev)
                cards_for_qa.append((60, 1215, 960, 260))

            elif scene_id == "04_macro_involute_load":
                th_s += 0.65 * dt
                _draw_scene4_dynamic(frame, s4_assets, params=p, theta_sun_rad=th_s, stress_info=stress_info)
                cards_for_qa.extend([(60, 368, 960, 815), (60, 1210, 960, 265)])

            elif scene_id == "05_hybrid_power_split":
                ws_rpm = _lerp(6000.0, -2400.0, u_sc)
                wc_rpm = 1500.0
                sp_ecvt = solve_willis_speeds(p, omega_sun_rpm=ws_rpm, omega_carrier_rpm=wc_rpm)
                wr_rpm = sp_ecvt["omega_ring_rpm"]
                # Visual angular rate scaled nicely for crisp 60 FPS viewing
                vis_scale = 0.00145
                th_s += ws_rpm * vis_scale * dt
                th_c += wc_rpm * vis_scale * dt
                _draw_scene5_dynamic(frame, p, theta_s=th_s, theta_c=th_c, ws_rpm=ws_rpm, wc_rpm=wc_rpm, wr_rpm=wr_rpm)
                cards_for_qa.extend([(60, 370, 960, 710), (60, 1105, 960, 370)])

            else:  # 06_payoff_cta
                d_s = 3.4 * dt
                th_s += d_s
                th_c += 0.25 * d_s
                _draw_gearset_assembly(frame, cx=540, cy=795, scale_px_per_mm=2.40, params=p, theta_sun_rad=th_s, theta_carrier_rad=th_c, locked_member=None)
                _draw_torque_halo(frame, center_px=(540, 795), u_phase=u_sc, radius=338)
                cards_for_qa.append((60, 1240, 960, 240))

            cap_box = _blit_cached_caption(frame, t_s, accent)
            if cap_box is not None:
                cards_for_qa.append(cap_box)

            if frame_idx == capture_targets.get(scene_id, -1):
                cap_path = cdir / f"scene_{scene_id}.png"
                cv2.imwrite(str(cap_path), frame)
                assert_frame_layout(frame, name=scene_id, cards=cards_for_qa, strings=strings_for_qa)
                saved_captures.append(cap_path)
                if scene_id == "06_payoff_cta":
                    hero_path = cdir / "planetary_gearset_hero_en.png"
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
        "underdrive_torque_nm": float(ud.torque_out_actual_nm),
        "overdrive_efficiency": float(od.efficiency),
        "bending_stress_3p_mpa": float(stress_info.sigma_b_planet_mpa),
        "radial_force_residual_n": float(stress_info.radial_sum_mag_n),
    }
