"""
Continuum Lab — Manual Transmission & Brass Cone Synchromesh Renderer
Module: src/visualization/render_synchromesh_video.py

Voiceover-First 9:16 @ 60 FPS Production (English-Only, Kinetic Editorial):
  - Driven by exact constant-mesh gear ratios, tapered cone wedge amplification,
    blocker-ring baulking torque inequality, and RK4 synchronization dynamics
    (synchromesh_sim.py)
  - Scene 1: 2x SSAA 3-Shaft Constant-Mesh 5-Speed Gearbox Cutaway (2nd -> 3rd mismatch)
  - Scene 2: 2x SSAA Longitudinal Synchronizer Hub, Sleeve, Brass Ring & 7 deg Cone
  - Scene 3: 2.5x Macro Unfolded Blocker-Ring Chamfer & Baulk-to-Lock Indexing
  - Scene 4: Live RK4 Speed Convergence (2,899 -> 1,951 RPM) & Friction Power Plot (548 W)
  - Scene 5: Worn Brass Cone Grind (4.0 m/s Clash) vs Heel-Toe Rev-Match (-99.7% Heat)
  - Scene 6: Hero Radial Brass Synchromesh & Helical Gear Cutaway + 6-Speed vs DCT CTA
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
from src.audio.synchromesh_audio import synthesize_synchromesh_audio_layers
from src.physics.synchromesh_sim import SynchroParams, compute_synchromesh_summary

WIDTH, HEIGHT = 1080, 1920
FPS = 60

# Kinetic Editorial + Precision Brass Synchromesh Palette
HEX_GOLD = "#FDE047"     # Electrum / Brass Blocker Ring & Cone Friction
HEX_CRIMSON = "#F43F5E"  # Crimson — Gear Grind / Index Torque / Power Spike
HEX_CYAN = "#38BDF8"     # Electric Cyan — Output Shaft / Clean Sync Flow
HEX_EMERALD = "#34D399"  # Emerald — Dog-Tooth Lock / Rev-Match Success
HEX_SLATE = "#94A3B8"

BGR_GOLD = (71, 224, 253)
BGR_BRASS = (54, 178, 222)
BGR_BRASS_DARK = (28, 108, 145)
BGR_CRIMSON = (94, 63, 244)
BGR_CYAN = (248, 189, 56)
BGR_EMERALD = (153, 211, 52)
BGR_WHITE = (255, 255, 255)
BGR_SLATE = (184, 163, 148)
BGR_STEEL = (176, 182, 192)
BGR_STEEL_DARK = (74, 80, 92)

_PIL_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def build_synchromesh_storyboard(summary: Dict[str, Any]) -> List[SceneBeat]:
    """6-scene English storyboard grounded in exact analytical & RK4 synchromesh numbers."""
    n_in = summary["n_in_rpm"]
    n_g3 = summary["n_g3_rpm"]
    n_out = summary["n_out_rpm"]
    n_in_after = summary["n_in_after_rpm"]
    t_sync_ms = summary["t_sync_ms"]
    wedge = summary["wedge_gain"]
    p_peak = summary["p_peak_w"]
    v_tip = summary["v_tip_grind_m_s"]
    red_pct = summary["revmatch_heat_reduction_pct"]

    return [
        SceneBeat(
            scene_id="01_hook_constant_mesh",
            narration_text=(
                f"At {n_in:,.0f} RPM, every gear inside a manual transmission is already permanently meshed! "
                f"Third gear spins at {n_g3:,.0f} RPM while the output shaft turns at {n_out:,.0f}, "
                "so how do you lock them together without shattering the teeth?"
            ),
            pause_after_s=0.22,
            exaggeration=0.82,
        ),
        SceneBeat(
            scene_id="02_synchro_anatomy",
            narration_text=(
                "Meet the brass synchromesh! A sliding steel sleeve, a notched brass blocker ring, "
                "and a seven-degree tapered steel cone turn your gear lever into a miniature clutch "
                "hidden right next to every gear."
            ),
            pause_after_s=0.22,
            exaggeration=0.80,
        ),
        SceneBeat(
            scene_id="03_macro_baulk_ring",
            narration_text=(
                "Watch the angled chamfers! While the speeds don't match, cone friction twists "
                "the brass ring half a tooth to physically block the sleeve. "
                f"The instant both shafts match, friction drops to zero and the dog teeth snap home in {t_sync_ms:.0f} milliseconds!"
            ),
            pause_after_s=0.22,
            exaggeration=0.82,
        ),
        SceneBeat(
            scene_id="04_rpm_sync_dynamics",
            narration_text=(
                f"That seven-degree taper multiplies your hand force by {wedge:.1f} times! "
                f"It brakes the spinning input shaft from {n_in:,.0f} down to {n_in_after:,.0f} RPM, "
                f"shedding {p_peak:.0f} watts of heat through grooved oil wipers."
            ),
            pause_after_s=0.22,
            exaggeration=0.80,
        ),
        SceneBeat(
            scene_id="05_grind_vs_revmatch",
            narration_text=(
                f"When the brass cone wears smooth, the sleeve overpowers the blocker and grinds dog teeth at {v_tip:.1f} meters per second! "
                f"A quick heel-toe rev-match zeroes that speed gap first, cutting synchro heat by {red_pct:.0f} percent."
            ),
            pause_after_s=0.24,
            exaggeration=0.82,
        ),
        SceneBeat(
            scene_id="06_payoff_cta",
            narration_text=(
                "Every crisp shift is pure wedge geometry, oil shear, and mechanical timing. "
                "For your dream sports car, are you rowing a six-speed manual or snapping dual-clutch paddles?"
            ),
            pause_after_s=0.40,
            exaggeration=0.78,
        ),
    ]


def _get_pil_font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    key = (name, size)
    if key in _PIL_FONT_CACHE:
        return _PIL_FONT_CACHE[key]
    for path in (f"C:/Windows/Fonts/{name}", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(path).exists():
            try:
                f = ImageFont.truetype(path, size)
                _PIL_FONT_CACHE[key] = f
                return f
            except Exception:
                pass
    f = ImageFont.load_default()
    _PIL_FONT_CACHE[key] = f
    return f


def _draw_crisp_text(
    frame_bgr: np.ndarray,
    text: str,
    xy: Tuple[int, int],
    size: int = 22,
    color_bgr: Tuple[int, int, int] = (255, 255, 255),
    bold: bool = True,
    anchor: str = "mm",
) -> None:
    rgb_col = (int(color_bgr[2]), int(color_bgr[1]), int(color_bgr[0]))
    font = _get_pil_font(size, bold=bold)
    pad = 12
    dummy = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(dummy)
    bbox = d0.textbbox((0, 0), text, font=font)
    tw = max(4, bbox[2] - bbox[0] + pad * 2)
    th = max(4, bbox[3] - bbox[1] + pad * 2)

    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=rgb_col + (255,))
    arr = np.array(img)
    alpha = arr[:, :, 3:4].astype(np.float32) / 255.0
    rgb = arr[:, :, :3][:, :, ::-1].astype(np.float32)

    cx, cy = xy
    if anchor == "mm":
        x0, y0 = int(cx - tw // 2), int(cy - th // 2)
    elif anchor == "lm":
        x0, y0 = int(cx - pad), int(cy - th // 2)
    elif anchor == "rm":
        x0, y0 = int(cx - tw + pad), int(cy - th // 2)
    else:
        x0, y0 = int(cx - pad), int(cy - pad)

    fh, fw = frame_bgr.shape[:2]
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(fw, x0 + tw), min(fh, y0 + th)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    ax0, ay0 = sx0 - x0, sy0 - y0
    ax1, ay1 = ax0 + (sx1 - sx0), ay0 + (sy1 - sy0)
    dst = frame_bgr[sy0:sy1, sx0:sx1].astype(np.float32)
    blended = dst * (1.0 - alpha[ay0:ay1, ax0:ax1]) + rgb[ay0:ay1, ax0:ax1] * alpha[ay0:ay1, ax0:ax1]
    frame_bgr[sy0:sy1, sx0:sx1] = np.clip(blended, 0, 255).astype(np.uint8)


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


def _draw_helical_gear_side(
    canvas: np.ndarray,
    cx: int,
    cy: int,
    w: int,
    h: int,
    phase: float,
    body_col: Tuple[int, int, int],
    edge_col: Tuple[int, int, int],
    tooth_dir: int = 1,
    n_teeth: int = 7,
) -> None:
    """Draws a side-view cylindrical helical gear with animated diagonal tooth stripes."""
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    cv2.rectangle(canvas, (x0, y0), (x1, y1), body_col, -1)

    # Subtle cylindrical shading band across vertical span
    cv2.rectangle(canvas, (x0 + 2, y0 + int(0.18 * h)), (x1 - 2, y0 + int(0.36 * h)), _lerp_bgr(body_col, BGR_WHITE, 0.25), -1)
    cv2.rectangle(canvas, (x0 + 2, y0 + int(0.68 * h)), (x1 - 2, y1 - 2), _lerp_bgr(body_col, (14, 16, 20), 0.35), -1)

    # Moving helical tooth lines inside clipped ROI
    step = h / float(n_teeth)
    frac = (phase / (2.0 * math.pi)) % 1.0
    for k in range(-2, n_teeth + 3):
        ty = y0 + (k + frac) * step
        ty_a = int(round(ty))
        ty_b = int(round(ty + tooth_dir * step * 0.55))
        # Clip segment against [y0, y1]
        if max(ty_a, ty_b) < y0 or min(ty_a, ty_b) > y1:
            continue
        p0y = max(y0 + 3, min(y1 - 3, ty_a))
        p1y = max(y0 + 3, min(y1 - 3, ty_b))
        cv2.line(canvas, (x0 + 3, p0y), (x1 - 3, p1y), edge_col, 3, lineType=cv2.LINE_AA)

    cv2.rectangle(canvas, (x0, y0), (x1, y1), edge_col, 3)


def _draw_scene1_constant_mesh(
    frame: np.ndarray,
    u_sc: float,
    t_s: float,
    summary: Dict[str, Any],
) -> None:
    """Scene 1: 2x SSAA 3-Shaft Constant-Mesh 5-Speed Gearbox Cutaway (2nd locked, 3rd free)."""
    draw_frosted_card(frame, 60, 368, 960, 825, corner_radius=20, border_color_hex=HEX_GOLD, border_width=2, opacity=0.88)
    _draw_crisp_text(frame, "CONSTANT-MESH GEARBOX · 4,000 RPM INPUT", (540, 405), size=20, color_bgr=BGR_GOLD, bold=True, anchor="mm")

    # 2x SSAA stage for crisp mechanical shafts and helical teeth
    ss = 2
    sw_1x, sh_1x = 880, 560
    ox_1x, oy_1x = 100, 442
    hi = np.full((sh_1x * ss, sw_1x * ss, 3), (18, 21, 27), dtype=np.uint8)

    y_top = 158 * ss   # Input + Output coaxial mainshaft axis
    y_lay = 415 * ss   # Countershaft (layshaft) axis
    x_in_start = 60 * ss
    x_split = 265 * ss
    x_out_end = 820 * ss

    # Gearbox housing walls (subtle dark slate outline)
    cv2.rectangle(hi, (24 * ss, 24 * ss), (sw_1x * ss - 24 * ss, sh_1x * ss - 24 * ss), (36, 42, 52), 4)

    # Angular rates (scaled smoothly for clean 60 FPS visual motion)
    w_in = 5.2 * t_s
    w_lay = -3.4 * t_s
    w_g2 = 2.54 * t_s   # Output shaft locked to 2nd gear
    w_g3 = 3.77 * t_s   # Free-spinning 3rd gear (49% faster!)
    w_g4 = 5.20 * t_s

    # Input shaft (left -> input drive gear)
    cv2.rectangle(hi, (x_in_start, y_top - 16 * ss), (x_split, y_top + 16 * ss), (150, 160, 175), -1)
    cv2.rectangle(hi, (x_in_start, y_top - 16 * ss), (x_split, y_top + 16 * ss), BGR_WHITE, 3)

    # Output mainshaft (right of pilot bearing)
    cv2.rectangle(hi, (x_split + 14 * ss, y_top - 16 * ss), (x_out_end, y_top + 16 * ss), (110, 138, 162), -1)
    cv2.rectangle(hi, (x_split + 14 * ss, y_top - 16 * ss), (x_out_end, y_top + 16 * ss), BGR_CYAN, 3)

    # Countershaft (bottom full span)
    cv2.rectangle(hi, (x_in_start + 35 * ss, y_lay - 16 * ss), (x_out_end - 45 * ss, y_lay + 16 * ss), (115, 120, 132), -1)
    cv2.rectangle(hi, (x_in_start + 35 * ss, y_lay - 16 * ss), (x_out_end - 45 * ss, y_lay + 16 * ss), (185, 192, 205), 3)

    # Gear pair X positions & vertical radii (Input, 4th/Direct, 3rd, 2nd, 1st)
    gear_specs = [
        ("IN", 195 * ss, 74 * ss, 118 * ss, w_in, w_lay, True, BGR_CYAN),
        ("4th", 330 * ss, 76 * ss, 116 * ss, w_g4, w_lay, False, BGR_SLATE),
        ("3rd", 485 * ss, 92 * ss, 100 * ss, w_g3, w_lay, False, BGR_GOLD),
        ("2nd", 640 * ss, 112 * ss, 80 * ss, w_g2, w_lay, True, BGR_CYAN),
        ("1st", 765 * ss, 132 * ss, 60 * ss, w_g2 * 0.65, w_lay, False, BGR_SLATE),
    ]

    for label, gx, h_top, h_bot, wt, wb, is_active, accent in gear_specs:
        # Upper gear (on input or output mainshaft)
        body_top = (44, 62, 76) if label == "2nd" or label == "IN" else (58, 52, 34) if label == "3rd" else (54, 58, 66)
        _draw_helical_gear_side(hi, gx, y_top, 46 * ss, h_top, wt, body_top, accent if is_active or label == "3rd" else (160, 168, 180), tooth_dir=1, n_teeth=7)
        # Needle bearing dots between free gears and output mainshaft
        if label in ("4th", "3rd", "1st"):
            for sign_y in (-1, 1):
                for bx in (-14 * ss, 0, 14 * ss):
                    cv2.circle(hi, (gx + bx, y_top + sign_y * 22 * ss), 4 * ss, BGR_GOLD if label == "3rd" else BGR_SLATE, -1, lineType=cv2.LINE_AA)

        # Lower countershaft gear (meshed constantly!)
        _draw_helical_gear_side(hi, gx, y_lay, 46 * ss, h_bot, wb, (62, 68, 78), BGR_CYAN if is_active else (155, 162, 175), tooth_dir=-1, n_teeth=6)

    # 2nd-3rd Synchro Sleeve & Hub between 3rd (485) and 2nd (640), currently locked LEFT/RIGHT onto 2nd
    sx_hub = 562 * ss
    # Splined hub fixed to output shaft
    cv2.rectangle(hi, (sx_hub - 26 * ss, y_top - 32 * ss), (sx_hub + 26 * ss, y_top + 32 * ss), (85, 115, 138), -1)
    cv2.rectangle(hi, (sx_hub - 26 * ss, y_top - 32 * ss), (sx_hub + 26 * ss, y_top + 32 * ss), BGR_CYAN, 3)
    # Sliding collar sleeve engaged RIGHT onto 2nd gear dog teeth
    shift_x = int(round((18.0 - 12.0 * min(1.0, max(0.0, (u_sc - 0.55) * 2.2))) * ss))
    cv2.rectangle(hi, (sx_hub - 22 * ss + shift_x, y_top - 44 * ss), (sx_hub + 38 * ss + shift_x, y_top + 44 * ss), (165, 175, 188), -1)
    cv2.rectangle(hi, (sx_hub - 22 * ss + shift_x, y_top - 44 * ss), (sx_hub + 38 * ss + shift_x, y_top + 44 * ss), BGR_WHITE, 3)
    # Gold brass blocker ring on 3rd side
    cv2.rectangle(hi, (520 * ss, y_top - 36 * ss), (532 * ss, y_top + 36 * ss), BGR_GOLD, -1)

    # Glowing active torque path (Input -> Layshaft -> 2nd Gear -> Output Shaft)
    pulse = 0.55 + 0.45 * math.sin(t_s * 5.0)
    path_col = _lerp_bgr(BGR_CYAN, BGR_WHITE, 0.25 * pulse)
    path_pts = np.array([
        [x_in_start + 12 * ss, y_top],
        [195 * ss, y_top],
        [195 * ss, y_lay],
        [640 * ss, y_lay],
        [640 * ss, y_top],
        [x_out_end - 12 * ss, y_top],
    ], dtype=np.int32)
    cv2.polylines(hi, [path_pts], False, path_col, 7 * ss, lineType=cv2.LINE_AA)

    down = cv2.resize(hi, (sw_1x, sh_1x), interpolation=cv2.INTER_AREA)
    frame[oy_1x:oy_1x + sh_1x, ox_1x:ox_1x + sw_1x] = down

    # Crisp 1x overlays inside stage
    _draw_crisp_text(frame, "INPUT: 4,000 RPM", (215, 488), size=16, color_bgr=BGR_WHITE, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"3RD GEAR: {summary['n_g3_rpm']:,.0f} RPM", (585, 488), size=16, color_bgr=BGR_GOLD, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"OUTPUT: {summary['n_out_rpm']:,.0f} RPM", (835, 488), size=16, color_bgr=BGR_CYAN, bold=True, anchor="mm")
    _draw_crisp_text(frame, "COUNTERSHAFT (CONSTANT MESH)", (540, 956), size=16, color_bgr=BGR_SLATE, bold=True, anchor="mm")

    # Bottom speed mismatch strip inside Scene 1 card (Y in [1024, 1166])
    draw_frosted_card(frame, 100, 1024, 880, 142, corner_radius=14, border_color_hex=HEX_CRIMSON, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, f"3RD GEAR vs OUTPUT SHAFT MISMATCH:  +{summary['delta_n_rpm']:,.0f} RPM", (540, 1066), size=19, color_bgr=BGR_GOLD, bold=True, anchor="mm")
    _draw_crisp_text(frame, "NEEDLE BEARINGS SPIN FREELY — ENGAGING DOG TEETH NOW WOULD SHATTER THEM!", (540, 1118), size=16, color_bgr=BGR_CRIMSON, bold=True, anchor="mm")


def _draw_scene2_synchro_anatomy(
    frame: np.ndarray,
    u_sc: float,
    t_s: float,
    summary: Dict[str, Any],
) -> None:
    """Scene 2: 2x SSAA Longitudinal Cutaway of Hub, Sleeve, Brass Blocker Ring & 7 deg Cone."""
    draw_frosted_card(frame, 60, 368, 960, 825, corner_radius=20, border_color_hex=HEX_GOLD, border_width=2, opacity=0.88)
    _draw_crisp_text(frame, "BORG-WARNER BRASS CONE SYNCHROMESH", (540, 405), size=20, color_bgr=BGR_GOLD, bold=True, anchor="mm")

    ss = 2
    sw_1x, sh_1x = 880, 620
    ox_1x, oy_1x = 100, 442
    hi = np.full((sh_1x * ss, sw_1x * ss, 3), (18, 21, 27), dtype=np.uint8)

    cy = 345 * ss
    # Smooth push animation across the scene
    push_u = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, (u_sc - 0.12) / 0.72)))
    sleeve_dx = int(round(push_u * 48.0 * ss))

    # 1. Splined Output Mainshaft (bottom half)
    cv2.rectangle(hi, (45 * ss, cy + 88 * ss), (835 * ss, cy + 165 * ss), (72, 86, 102), -1)
    cv2.rectangle(hi, (45 * ss, cy + 88 * ss), (835 * ss, cy + 165 * ss), BGR_CYAN, 3)

    # 2. Splined Hub (Left center, fixed to output shaft)
    hub_x0, hub_x1 = 150 * ss, 340 * ss
    cv2.rectangle(hi, (hub_x0, cy - 30 * ss), (hub_x1, cy + 88 * ss), (108, 118, 132), -1)
    cv2.rectangle(hi, (hub_x0, cy - 30 * ss), (hub_x1, cy + 88 * ss), BGR_STEEL, 3)

    # 3. 3rd Speed Helical Gear + Tapered 7-deg Steel Cone + Dog Teeth (Right)
    gear_x0, gear_x1 = 585 * ss, 795 * ss
    cv2.rectangle(hi, (gear_x0, cy - 135 * ss), (gear_x1, cy + 78 * ss), (78, 86, 98), -1)
    cv2.rectangle(hi, (gear_x0, cy - 135 * ss), (gear_x1, cy + 78 * ss), (175, 185, 200), 3)
    # Helical teeth lines on 3rd gear outer face
    for k in range(6):
        yy = cy - 120 * ss + k * 34 * ss
        cv2.line(hi, (gear_x0 + 25 * ss, yy), (gear_x1 - 20 * ss, yy + 16 * ss), (145, 156, 172), 3, lineType=cv2.LINE_AA)

    # Dog Teeth shoulder on left of 3rd gear
    cv2.rectangle(hi, (535 * ss, cy - 44 * ss), (gear_x0, cy + 32 * ss), (150, 160, 175), -1)
    cv2.rectangle(hi, (535 * ss, cy - 44 * ss), (gear_x0, cy + 32 * ss), BGR_WHITE, 3)

    # 7-degree Tapered Steel Friction Cone extending left from 3rd gear
    cone_pts = np.array([
        [435 * ss, cy + 28 * ss],
        [535 * ss, cy + 16 * ss],
        [535 * ss, cy + 68 * ss],
        [435 * ss, cy + 68 * ss],
    ], dtype=np.int32)
    cv2.fillPoly(hi, [cone_pts], (128, 138, 152), lineType=cv2.LINE_AA)
    cv2.polylines(hi, [cone_pts], True, BGR_CYAN, 3, lineType=cv2.LINE_AA)

    # 4. Golden Brass Blocker Ring (Baulk Ring) riding over the tapered cone
    ring_dx = int(round(push_u * 14.0 * ss))
    brass_pts = np.array([
        [418 * ss + ring_dx, cy - 42 * ss],
        [508 * ss + ring_dx, cy - 42 * ss],
        [520 * ss + ring_dx, cy + 12 * ss],
        [418 * ss + ring_dx, cy + 24 * ss],
    ], dtype=np.int32)
    cv2.fillPoly(hi, [brass_pts], BGR_BRASS, lineType=cv2.LINE_AA)
    cv2.polylines(hi, [brass_pts], True, BGR_GOLD, 4, lineType=cv2.LINE_AA)
    # Oil wiper grooves inside brass cone face
    for gx_o in (436, 456, 476, 496):
        cv2.line(hi, ((gx_o) * ss + ring_dx, cy + 12 * ss), ((gx_o + 6) * ss + ring_dx, cy + 20 * ss), (30, 50, 70), 3, lineType=cv2.LINE_AA)

    # 5. Sliding Steel Collar Sleeve + Shift Fork Yoke (slides rightward!)
    sl_x0 = 175 * ss + sleeve_dx
    sl_x1 = 355 * ss + sleeve_dx
    cv2.rectangle(hi, (sl_x0, cy - 102 * ss), (sl_x1, cy - 34 * ss), (170, 178, 190), -1)
    cv2.rectangle(hi, (sl_x0, cy - 102 * ss), (sl_x1, cy - 34 * ss), BGR_WHITE, 3)
    # Groove for shift fork
    cv2.rectangle(hi, (sl_x0 + 55 * ss, cy - 104 * ss), (sl_x0 + 110 * ss, cy - 72 * ss), (34, 40, 48), -1)
    # Shift fork arm pushing from above
    cv2.rectangle(hi, (sl_x0 + 64 * ss, cy - 195 * ss), (sl_x0 + 101 * ss, cy - 76 * ss), BGR_CRIMSON, -1)
    cv2.rectangle(hi, (sl_x0 + 64 * ss, cy - 195 * ss), (sl_x0 + 101 * ss, cy - 76 * ss), BGR_WHITE, 3)

    # Axial push force arrow F_a on shift fork
    ax_y = cy - 148 * ss
    cv2.arrowedLine(hi, (sl_x0 - 45 * ss, ax_y), (sl_x0 + 55 * ss, ax_y), BGR_CRIMSON, 6 * ss, tipLength=0.35, line_type=cv2.LINE_AA)

    # Friction contact glow when sleeve presses brass ring onto cone
    if push_u > 0.35:
        glow_col = _lerp_bgr(BGR_GOLD, BGR_WHITE, 0.35 * push_u)
        cv2.line(hi, (435 * ss + ring_dx, cy + 25 * ss), (522 * ss + ring_dx, cy + 14 * ss), glow_col, 6 * ss, lineType=cv2.LINE_AA)

    down = cv2.resize(hi, (sw_1x, sh_1x), interpolation=cv2.INTER_AREA)
    frame[oy_1x:oy_1x + sh_1x, ox_1x:ox_1x + sw_1x] = down

    # Leader callouts strictly inside [110, 970] with zero collisions
    fork_cx = 195 + int(push_u * 48)
    _draw_crisp_text(frame, "SHIFT FORK", (fork_cx - 10, 528), size=17, color_bgr=BGR_CRIMSON, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"Fa = {summary['f_axial_n']:.0f} N", (fork_cx - 10, 554), size=15, color_bgr=BGR_WHITE, bold=True, anchor="mm")

    _draw_crisp_text(frame, "SLIDING SLEEVE", (195, 622), size=16, color_bgr=BGR_WHITE, bold=True, anchor="mm")
    cv2.line(frame, (245, 636), (292 + int(push_u * 48), 695), BGR_WHITE, 2, lineType=cv2.LINE_AA)
    _draw_crisp_text(frame, "SPLINED HUB", (345, 792), size=16, color_bgr=BGR_STEEL, bold=True, anchor="mm")
    _draw_crisp_text(frame, "OUTPUT SHAFT", (540, 916), size=17, color_bgr=BGR_CYAN, bold=True, anchor="mm")

    _draw_crisp_text(frame, "BRASS BLOCKER RING", (565, 588), size=17, color_bgr=BGR_GOLD, bold=True, anchor="mm")
    cv2.line(frame, (565, 606), (565, 745), BGR_GOLD, 2, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, "3RD GEAR + DOG TEETH", (795, 578), size=16, color_bgr=BGR_WHITE, bold=True, anchor="mm")
    _draw_crisp_text(frame, "7° TAPERED CONE", (595, 1005), size=16, color_bgr=BGR_CYAN, bold=True, anchor="mm")
    cv2.line(frame, (595, 986), (585, 818), BGR_CYAN, 2, lineType=cv2.LINE_AA)

    # Bottom status banner
    draw_frosted_card(frame, 100, 1082, 880, 84, corner_radius=14, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    status = "CONE ENGAGING: TAPER AMPLIFIES HAND FORCE 8.2×" if push_u > 0.35 else "NEUTRAL POSITION: SLEEVE CLEARS BRASS BLOCKER"
    _draw_crisp_text(frame, status, (540, 1124), size=18, color_bgr=BGR_GOLD if push_u > 0.35 else BGR_SLATE, bold=True, anchor="mm")


def _draw_scene3_macro_baulk(
    frame: np.ndarray,
    u_sc: float,
    t_s: float,
    summary: Dict[str, Any],
) -> None:
    """Scene 3: 2.5x Macro Unfolded Chamfer Diagram — Baulking (u < 0.54) -> Indexing & Lock (u >= 0.54)."""
    draw_frosted_card(frame, 60, 368, 960, 825, corner_radius=20, border_color_hex=HEX_GOLD, border_width=2, opacity=0.88)
    _draw_crisp_text(frame, "2.5× MACRO · BLOCKER RING BAULK MECHANISM", (540, 405), size=20, color_bgr=BGR_GOLD, bold=True, anchor="mm")

    # Timeline phases inside Scene 3
    # 0.00..0.54: Baulking phase (delta_N ramps down from 947 to 0 RPM; ring twisted +pitch/2 blocking sleeve)
    # 0.54..0.70: Speeds equalized! Friction vanishes -> ring indexes back to 0 -> sleeve plunges down
    # 0.70..1.00: Dog teeth fully locked!
    if u_sc < 0.54:
        phase_u = u_sc / 0.54
        delta_n = summary["delta_n_rpm"] * (1.0 - phase_u)
        ring_shift_px = 58.0  # Half tooth pitch offset blocking sleeve
        sleeve_y_off = 28.0 * min(1.0, u_sc / 0.18)
        state_lbl = "PHASE 1: BAULKING  (ΔN > 0 → CONE TORQUE BLOCKS SLEEVE)"
        state_col = BGR_GOLD
        border_col = HEX_GOLD
    elif u_sc < 0.72:
        idx_u = (u_sc - 0.54) / 0.18
        smooth_u = 0.5 - 0.5 * math.cos(math.pi * idx_u)
        delta_n = 0.0
        ring_shift_px = 58.0 * (1.0 - smooth_u)
        sleeve_y_off = 28.0 + 188.0 * smooth_u
        state_lbl = "PHASE 2: INDEXING  (ΔN = 0 → FRICTION DROPS, RING ALIGNS!)"
        state_col = BGR_CYAN
        border_col = HEX_CYAN
    else:
        delta_n = 0.0
        ring_shift_px = 0.0
        sleeve_y_off = 216.0
        state_lbl = f"PHASE 3: LOCKED!  (SYNC COMPLETE IN {summary['t_sync_ms']:.0f} ms)"
        state_col = BGR_EMERALD
        border_col = HEX_EMERALD

    # Macro viewport box: X in [96, 984], Y in [442, 995]
    mx0, my0, mx1, my1 = 96, 442, 984, 995
    cv2.rectangle(frame, (mx0, my0), (mx1, my1), (14, 18, 24), -1)
    cv2.rectangle(frame, (mx0, my0), (mx1, my1), (52, 62, 76), 2)

    pitch = 160
    centers_x = [300, 460, 620, 780]

    # 1. Bottom: 3rd Gear Dog Teeth (stationary target teeth)
    y_dog_base = 962
    cv2.rectangle(frame, (mx0 + 14, y_dog_base - 24), (mx1 - 14, y_dog_base + 14), (72, 82, 94), -1)
    for cx in centers_x:
        pts_dog = np.array([
            [cx - 46, y_dog_base - 24],
            [cx - 46, y_dog_base - 74],
            [cx, y_dog_base - 112],
            [cx + 46, y_dog_base - 74],
            [cx + 46, y_dog_base - 24],
        ], dtype=np.int32)
        cv2.fillPoly(frame, [pts_dog], (115, 128, 145), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [pts_dog], True, BGR_CYAN, 3, lineType=cv2.LINE_AA)

    # 2. Middle: Golden Brass Blocker Ring Teeth (shifted horizontally by ring_shift_px!)
    y_ring_base = 755
    shift_i = int(round(ring_shift_px))
    for cx in centers_x:
        rx = cx + shift_i
        if rx - 46 < mx0 + 10 or rx + 46 > mx1 - 10:
            continue
        pts_ring = np.array([
            [rx - 44, y_ring_base + 24],
            [rx - 44, y_ring_base - 24],
            [rx, y_ring_base - 62],
            [rx + 44, y_ring_base - 24],
            [rx + 44, y_ring_base + 24],
        ], dtype=np.int32)
        cv2.fillPoly(frame, [pts_ring], BGR_BRASS, lineType=cv2.LINE_AA)
        cv2.polylines(frame, [pts_ring], True, BGR_GOLD, 3, lineType=cv2.LINE_AA)

    # 3. Top: Sliding Steel Sleeve Teeth (advances downward between the gaps!)
    y_sl_top = int(round(490 + sleeve_y_off))
    # Sleeve top backing bar
    cv2.rectangle(frame, (mx0 + 28, y_sl_top - 36), (mx1 - 28, y_sl_top), (150, 160, 174), -1)
    cv2.rectangle(frame, (mx0 + 28, y_sl_top - 36), (mx1 - 28, y_sl_top), BGR_WHITE, 2)
    # Sleeve teeth positioned at gaps (cx + pitch/2) so when ring_shift_px == 0 they slide cleanly past!
    gap_centers = [cx + pitch // 2 for cx in centers_x[:-1]]
    for gx in gap_centers:
        pts_sl = np.array([
            [gx - 38, y_sl_top],
            [gx - 38, y_sl_top + 96],
            [gx, y_sl_top + 132],
            [gx + 38, y_sl_top + 96],
            [gx + 38, y_sl_top],
        ], dtype=np.int32)
        cv2.fillPoly(frame, [pts_sl], (178, 186, 198), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [pts_sl], True, BGR_EMERALD if u_sc >= 0.72 else BGR_WHITE, 3, lineType=cv2.LINE_AA)

    # Torque arrows during Baulking phase
    if u_sc < 0.54:
        # Cone torque Tc holding brass ring against sleeve chamfer (pointing right)
        cv2.arrowedLine(frame, (265, 795), (430, 795), BGR_GOLD, 5, tipLength=0.22, line_type=cv2.LINE_AA)
        _draw_crisp_text(frame, f"Tc = {summary['t_cone_nm']:.2f} N·m", (345, 822), size=16, color_bgr=BGR_GOLD, bold=True, anchor="mm")
        # Indexing torque TI pushing back (smaller, pointing left)
        cv2.arrowedLine(frame, (795, 652), (665, 652), BGR_CRIMSON, 4, tipLength=0.26, line_type=cv2.LINE_AA)
        _draw_crisp_text(frame, f"TI = {summary['t_index_nm']:.2f} N·m", (730, 624), size=16, color_bgr=BGR_CRIMSON, bold=True, anchor="mm")
        # Contact highlight spark at chamfer interface
        cv2.circle(frame, (526, 676), 11, BGR_GOLD, -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (526, 676), 18, BGR_WHITE, 2, lineType=cv2.LINE_AA)

    # Labels inside macro box
    _draw_crisp_text(frame, "SLIDING SLEEVE", (120, 468), size=16, color_bgr=BGR_WHITE, bold=True, anchor="lm")
    _draw_crisp_text(frame, "BRASS BLOCKER", (120, 755), size=16, color_bgr=BGR_GOLD, bold=True, anchor="lm")
    _draw_crisp_text(frame, "3RD GEAR DOGS", (120, 886), size=16, color_bgr=BGR_CYAN, bold=True, anchor="lm")

    # Live ΔN Countdown + State Card (Y in [1016, 1170])
    draw_frosted_card(frame, 96, 1016, 888, 154, corner_radius=14, border_color_hex=border_col, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, state_lbl, (540, 1054), size=18, color_bgr=state_col, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"SPEED MISMATCH ΔN: {delta_n:,.0f} RPM", (126, 1098), size=18, color_bgr=BGR_WHITE, bold=True, anchor="lm")
    _draw_crisp_text(frame, f"BAULK RATIO: {summary['baulk_sf']:.2f}×", (954, 1098), size=18, color_bgr=BGR_GOLD, bold=True, anchor="rm")

    bar_u = min(1.0, delta_n / max(1.0, summary["delta_n_rpm"]))
    cv2.rectangle(frame, (126, 1124), (954, 1150), (18, 22, 28), -1)
    if bar_u > 0.01:
        cv2.rectangle(frame, (126, 1124), (126 + int(round(828 * bar_u)), 1150), BGR_GOLD, -1)
    else:
        cv2.rectangle(frame, (126, 1124), (954, 1150), BGR_EMERALD, -1)
    cv2.rectangle(frame, (126, 1124), (954, 1150), BGR_WHITE, 2)


def _draw_scene4_rk4_plots(
    frame: np.ndarray,
    u_sc: float,
    t_s: float,
    summary: Dict[str, Any],
) -> None:
    """Scene 4: Live RK4 Rotational Speed Convergence & Cone Friction Power Dissipation."""
    draw_frosted_card(frame, 60, 368, 960, 815, corner_radius=20, border_color_hex=HEX_CYAN, border_width=2, opacity=0.88)
    _draw_crisp_text(frame, "RK4 SYNCHRONIZATION DYNAMICS · 2ND → 3RD UPSHIFT", (540, 405), size=19, color_bgr=BGR_CYAN, bold=True, anchor="mm")

    traj = summary["trajectory"]
    t_arr = traj["t"]
    w_g3 = traj["omega_gear_rpm"]
    w_out = traj["omega_out_rpm"]
    w_in = traj["omega_in_rpm"]
    pwr = traj["power_w"]
    eng = traj["energy_j"]

    # Animate simulation up to t_sim in [0, 0.21] s (sync completes at 0.144 s ~ u=0.68)
    t_max_plot = 0.21
    t_sim = min(t_max_plot, u_sc * t_max_plot)
    idx = int(np.searchsorted(t_arr, t_sim, side="right")) - 1
    idx = max(0, min(len(t_arr) - 1, idx))

    # --- Top Plot: Shaft & Gear RPM Convergence (Y in [436, 774]) ---
    draw_frosted_card(frame, 92, 436, 896, 338, corner_radius=14, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, "SHAFT & GEAR SPEED CONVERGENCE (RPM)", (120, 466), size=17, color_bgr=BGR_GOLD, bold=True, anchor="lm")
    _draw_crisp_text(frame, f"INPUT: {w_in[idx]:,.0f} RPM", (956, 466), size=17, color_bgr=BGR_WHITE, bold=True, anchor="rm")

    gx0, gy0, gx1, gy1 = 148, 496, 944, 728
    cv2.rectangle(frame, (gx0, gy0), (gx1, gy1), (12, 16, 22), -1)
    cv2.rectangle(frame, (gx0, gy0), (gx1, gy1), (52, 64, 78), 1)

    def _to_rpm_xy(t_v: float, rpm_v: float) -> Tuple[int, int]:
        px = int(round(gx0 + (t_v / t_max_plot) * (gx1 - gx0)))
        py = int(round(gy1 - ((rpm_v - 1700.0) / 1400.0) * (gy1 - gy0)))
        return px, max(gy0 + 6, min(gy1 - 6, py))

    # Sync vertical marker at t_sync
    t_sync_s = traj["t_sync_s"]
    sx_sync, _ = _to_rpm_xy(t_sync_s, 2000.0)
    cv2.line(frame, (sx_sync, gy0), (sx_sync, gy1), BGR_EMERALD if t_sim >= t_sync_s else (65, 78, 92), 2, lineType=cv2.LINE_AA)

    pts_out = [_to_rpm_xy(float(t_arr[k]), float(w_out[k])) for k in range(0, idx + 1, 2)]
    pts_g3 = [_to_rpm_xy(float(t_arr[k]), float(w_g3[k])) for k in range(0, idx + 1, 2)]
    if len(pts_out) >= 2:
        cv2.polylines(frame, [np.array(pts_out, dtype=np.int32)], False, BGR_CYAN, 4, lineType=cv2.LINE_AA)
    if len(pts_g3) >= 2:
        cv2.polylines(frame, [np.array(pts_g3, dtype=np.int32)], False, BGR_GOLD, 5, lineType=cv2.LINE_AA)
        cv2.circle(frame, pts_g3[-1], 8, BGR_WHITE, -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, pts_g3[-1], 12, BGR_GOLD, 2, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, "3RD GEAR: 2,899 → 1,951 RPM", (gx0 + 16, gy0 + 22), size=15, color_bgr=BGR_GOLD, bold=True, anchor="lm")
    _draw_crisp_text(frame, "OUTPUT SHAFT: 1,951 RPM", (gx0 + 16, gy1 - 22), size=15, color_bgr=BGR_CYAN, bold=True, anchor="lm")
    _draw_crisp_text(frame, f"SYNC LOCK ({summary['t_sync_ms']:.0f} ms)", (sx_sync + 12, gy0 + 48), size=15, color_bgr=BGR_EMERALD, bold=True, anchor="lm")
    _draw_crisp_text(frame, "TIME t: 0 → 210 ms", (540, 750), size=14, color_bgr=BGR_SLATE, bold=True, anchor="mm")

    # --- Bottom Plot: Instantaneous Cone Friction Power P(t) (Y in [794, 1154]) ---
    draw_frosted_card(frame, 92, 794, 896, 360, corner_radius=14, border_color_hex=HEX_CRIMSON, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, "CONE FRICTION HEAT POWER P(t)", (120, 826), size=17, color_bgr=BGR_CRIMSON, bold=True, anchor="lm")
    _draw_crisp_text(frame, f"E = {eng[idx]:.1f} J  ·  P NOW = {pwr[idx]:.0f} W", (956, 826), size=17, color_bgr=BGR_GOLD, bold=True, anchor="rm")

    px0, py0, px1, py1 = 148, 858, 944, 1102
    cv2.rectangle(frame, (px0, py0), (px1, py1), (12, 16, 22), -1)
    cv2.rectangle(frame, (px0, py0), (px1, py1), (52, 64, 78), 1)

    def _to_pwr_xy(t_v: float, p_v: float) -> Tuple[int, int]:
        px = int(round(px0 + (t_v / t_max_plot) * (px1 - px0)))
        py = int(round(py1 - (p_v / 620.0) * (py1 - py0)))
        return px, max(py0 + 6, min(py1 - 4, py))

    pts_pwr = [_to_pwr_xy(float(t_arr[k]), float(pwr[k])) for k in range(0, idx + 1, 2)]
    if len(pts_pwr) >= 2:
        poly = np.array([(pts_pwr[0][0], py1)] + pts_pwr + [(pts_pwr[-1][0], py1)], dtype=np.int32)
        overlay = frame.copy()
        cv2.fillPoly(overlay, [poly], (44, 34, 118), lineType=cv2.LINE_AA)
        frame[py0:py1, px0:px1] = cv2.addWeighted(frame[py0:py1, px0:px1], 0.45, overlay[py0:py1, px0:px1], 0.55, 0)
        cv2.polylines(frame, [np.array(pts_pwr, dtype=np.int32)], False, BGR_CRIMSON, 5, lineType=cv2.LINE_AA)
        cv2.circle(frame, pts_pwr[-1], 8, BGR_WHITE, -1, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, f"PEAK: {summary['p_peak_w']:.0f} W", (px0 + 14, py0 + 24), size=16, color_bgr=BGR_CRIMSON, bold=True, anchor="lm")
    _draw_crisp_text(frame, f"TOTAL HEAT: {summary['e_sync_j']:.1f} J PER SHIFT", (px1 - 14, py0 + 24), size=16, color_bgr=BGR_GOLD, bold=True, anchor="rm")
    _draw_crisp_text(frame, "7° WEDGE GAIN = 8.21× NORMAL CLAMPING FORCE", (540, 1126), size=15, color_bgr=BGR_SLATE, bold=True, anchor="mm")


def _draw_scene5_grind_vs_revmatch(
    frame: np.ndarray,
    u_sc: float,
    t_s: float,
    summary: Dict[str, Any],
) -> None:
    """Scene 5: Worn Cone Baulk Failure (Dog Grind) vs Heel-Toe Rev-Match Heat Slash."""
    draw_frosted_card(frame, 60, 368, 960, 825, corner_radius=20, border_color_hex=HEX_CRIMSON, border_width=2, opacity=0.88)

    # --- Left Panel: Worn Brass Cone (mu = 0.055 -> Baulk Failure & Grind!) ---
    draw_frosted_card(frame, 88, 394, 438, 624, corner_radius=14, border_color_hex=HEX_CRIMSON, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, "WORN CONE (μ = 0.055)", (307, 430), size=18, color_bgr=BGR_CRIMSON, bold=True, anchor="mm")
    _draw_crisp_text(frame, f"Tc = {summary['t_cone_worn_nm']:.2f} < TI = {summary['t_index_nm']:.2f} N·m", (307, 460), size=15, color_bgr=BGR_GOLD, bold=True, anchor="mm")

    lx0, ly0, lx1, ly1 = 116, 488, 498, 916
    cv2.rectangle(frame, (lx0, ly0), (lx1, ly1), (16, 14, 20), -1)
    cv2.rectangle(frame, (lx0, ly0), (lx1, ly1), (75, 42, 54), 2)

    # Animated bouncing/clashing dog teeth + metallic sparks
    vib_y = int(round(14.0 * abs(math.sin(t_s * 36.0))))
    for tx in (200, 307, 414):
        # Upper sleeve tooth bouncing off lower spinning gear dog tooth
        pts_u = np.array([[tx - 32, 550 - vib_y], [tx - 32, 650 - vib_y], [tx, 686 - vib_y], [tx + 32, 650 - vib_y], [tx + 32, 550 - vib_y]], dtype=np.int32)
        cv2.fillPoly(frame, [pts_u], (165, 172, 185), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [pts_u], True, BGR_CRIMSON, 3, lineType=cv2.LINE_AA)

        # Lower dog teeth racing sideways
        dx_g = int(round(((t_s * 240.0) % 107.0) - 53.0))
        gx = tx + dx_g
        if lx0 + 36 < gx < lx1 - 36:
            pts_d = np.array([[gx - 30, 825], [gx - 30, 745], [gx, 708], [gx + 30, 745], [gx + 30, 825]], dtype=np.int32)
            cv2.fillPoly(frame, [pts_d], (115, 122, 134), lineType=cv2.LINE_AA)
            cv2.polylines(frame, [pts_d], True, BGR_WHITE, 2, lineType=cv2.LINE_AA)

    # Clash sparks
    rng = np.random.default_rng(int(t_s * 60) + 52)
    for k in range(18):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(8, 65)
        sx = int(round(307 + rng.uniform(-75, 75) + rad * math.cos(ang)))
        sy = int(round(692 + rad * 0.65 * math.sin(ang)))
        if lx0 + 10 < sx < lx1 - 10 and ly0 + 10 < sy < ly1 - 10:
            col_sp = BGR_GOLD if k % 2 == 0 else BGR_CRIMSON
            cv2.circle(frame, (sx, sy), rng.integers(3, 7), col_sp, -1, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, f"CLASH AT {summary['v_tip_grind_m_s']:.1f} m/s!", (307, 946), size=17, color_bgr=BGR_CRIMSON, bold=True, anchor="mm")
    _draw_crisp_text(frame, "BAULK FAILS → TEETH GRIND!", (307, 978), size=15, color_bgr=BGR_WHITE, bold=True, anchor="mm")

    # --- Right Panel: Heel-Toe Rev-Matched Shift ---
    draw_frosted_card(frame, 554, 394, 438, 624, corner_radius=14, border_color_hex=HEX_EMERALD, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, "HEEL-TOE REV-MATCH", (773, 430), size=18, color_bgr=BGR_EMERALD, bold=True, anchor="mm")
    _draw_crisp_text(frame, "ΔN ≈ 80 RPM BEFORE SHIFT", (773, 460), size=15, color_bgr=BGR_CYAN, bold=True, anchor="mm")

    rx0, ry0, rx1, ry1 = 582, 488, 964, 916
    cv2.rectangle(frame, (rx0, ry0), (rx1, ry1), (12, 20, 24), -1)
    cv2.rectangle(frame, (rx0, ry0), (rx1, ry1), (42, 82, 74), 2)

    engage_u = min(1.0, max(0.0, (u_sc - 0.35) / 0.45))
    slide_y = int(round(engage_u * 136.0))
    for tx in (666, 773, 880):
        # Stationary/matched gear dog teeth
        pts_d = np.array([[tx - 30, 845], [tx - 30, 765], [tx, 728], [tx + 30, 765], [tx + 30, 845]], dtype=np.int32)
        cv2.fillPoly(frame, [pts_d], (95, 130, 140), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [pts_d], True, BGR_CYAN, 2, lineType=cv2.LINE_AA)

    for gx in (719, 826):
        pts_u = np.array([[gx - 28, 528 + slide_y], [gx - 28, 628 + slide_y], [gx, 664 + slide_y], [gx + 28, 628 + slide_y], [gx + 28, 528 + slide_y]], dtype=np.int32)
        cv2.fillPoly(frame, [pts_u], (165, 195, 185), lineType=cv2.LINE_AA)
        cv2.polylines(frame, [pts_u], True, BGR_EMERALD, 3, lineType=cv2.LINE_AA)

    _draw_crisp_text(frame, f"SYNC TIME: {summary['t_revmatch_ms']:.0f} ms", (773, 946), size=17, color_bgr=BGR_EMERALD, bold=True, anchor="mm")
    _draw_crisp_text(frame, "ZERO GRIND · EFFORTLESS LOCK", (773, 978), size=15, color_bgr=BGR_WHITE, bold=True, anchor="mm")

    # --- Bottom Heat Energy Comparison Bar (Y in [1034, 1170]) ---
    draw_frosted_card(frame, 88, 1034, 904, 136, corner_radius=14, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    _draw_crisp_text(frame, f"4TH→2ND HEAT: {summary['e_downshift_j']:.0f} J UNMATCHED", (118, 1072), size=18, color_bgr=BGR_CRIMSON, bold=True, anchor="lm")
    _draw_crisp_text(frame, f"REV-MATCH: {summary['e_revmatch_j']:.1f} J (-{summary['revmatch_heat_reduction_pct']:.1f}%)", (962, 1072), size=18, color_bgr=BGR_EMERALD, bold=True, anchor="rm")

    cv2.rectangle(frame, (118, 1104), (962, 1142), (18, 22, 28), -1)
    cv2.rectangle(frame, (118, 1104), (962, 1142), BGR_CRIMSON, -1)
    rm_w = max(14, int(round(844.0 * (summary["e_revmatch_j"] / max(1.0, summary["e_downshift_j"])))))
    cv2.rectangle(frame, (118, 1104), (118 + rm_w, 1142), BGR_EMERALD, -1)
    cv2.rectangle(frame, (118, 1104), (962, 1142), BGR_WHITE, 2)


def _draw_scene6_hero_cta(
    frame: np.ndarray,
    t_s: float,
    params: SynchroParams,
) -> None:
    """Scene 6: Hero 2x SSAA Radial Golden Brass Synchromesh & Helical Gear Cutaway."""
    cx, cy = 540, 785
    r_arc = 355
    cv2.ellipse(frame, (cx, cy), (r_arc, r_arc), 0, 135, 405, (32, 36, 44), 10, lineType=cv2.LINE_AA)
    n_seg = 48
    for i in range(n_seg):
        u0 = i / float(n_seg)
        u1 = (i + 1) / float(n_seg)
        a0 = 135.0 + 245.0 * u0
        a1 = 135.0 + 245.0 * u1
        col = _lerp_bgr(BGR_GOLD, BGR_CYAN, u0)
        cv2.ellipse(frame, (cx, cy), (r_arc, r_arc), 0, a0, a1, col, 10, lineType=cv2.LINE_AA)

    # 2x SSAA axial gear + brass blocker ring showcase centered at (cx, cy)
    ss = 2
    box_1x = 560
    hi = np.zeros((box_1x * ss, box_1x * ss, 3), dtype=np.uint8)
    mc = (box_1x * ss) // 2

    ang_gear = t_s * 0.95
    ang_ring = t_s * 0.95 + 0.08 * math.sin(t_s * 2.5)

    # Outer steel helical gear ring (36 teeth)
    r_outer = 232 * ss
    r_root = 204 * ss
    pts_g = []
    for k in range(72):
        th = ang_gear + k * (2.0 * math.pi / 72.0)
        rad = r_outer if (k % 2 == 0) else r_root
        pts_g.append([int(round(mc + rad * math.cos(th))), int(round(mc + rad * math.sin(th)))])
    cv2.fillPoly(hi, [np.array(pts_g, dtype=np.int32)], (72, 78, 90), lineType=cv2.LINE_AA)
    cv2.polylines(hi, [np.array(pts_g, dtype=np.int32)], True, BGR_STEEL, 4, lineType=cv2.LINE_AA)

    # Dark recessed dog-tooth ring track
    cv2.circle(hi, (mc, mc), 182 * ss, (22, 25, 32), -1, lineType=cv2.LINE_AA)
    cv2.circle(hi, (mc, mc), 182 * ss, BGR_CYAN, 4, lineType=cv2.LINE_AA)

    # Golden Brass Blocker Ring with 24 external chamfered teeth + 3 indexing lug notches
    r_br_out = 166 * ss
    r_br_root = 142 * ss
    pts_br = []
    for k in range(48):
        th = ang_ring + k * (2.0 * math.pi / 48.0)
        rad = r_br_out if (k % 2 == 0) else r_br_root
        pts_br.append([int(round(mc + rad * math.cos(th))), int(round(mc + rad * math.sin(th)))])
    cv2.fillPoly(hi, [np.array(pts_br, dtype=np.int32)], BGR_BRASS, lineType=cv2.LINE_AA)
    cv2.polylines(hi, [np.array(pts_br, dtype=np.int32)], True, BGR_GOLD, 5, lineType=cv2.LINE_AA)

    # Inner brass friction cone surface + concentric oil-wiper threads
    cv2.circle(hi, (mc, mc), 124 * ss, BGR_BRASS_DARK, -1, lineType=cv2.LINE_AA)
    for rg in (114, 102, 90):
        cv2.circle(hi, (mc, mc), rg * ss, BGR_GOLD, 2, lineType=cv2.LINE_AA)

    # Central splined output hub (20 internal splines)
    cv2.circle(hi, (mc, mc), 74 * ss, (52, 60, 72), -1, lineType=cv2.LINE_AA)
    cv2.circle(hi, (mc, mc), 74 * ss, BGR_WHITE, 4, lineType=cv2.LINE_AA)
    pts_sp = []
    for k in range(36):
        th = ang_gear + k * (2.0 * math.pi / 36.0)
        rad = 48 * ss if (k % 2 == 0) else 38 * ss
        pts_sp.append([int(round(mc + rad * math.cos(th))), int(round(mc + rad * math.sin(th)))])
    cv2.fillPoly(hi, [np.array(pts_sp, dtype=np.int32)], (14, 18, 24), lineType=cv2.LINE_AA)
    cv2.polylines(hi, [np.array(pts_sp, dtype=np.int32)], True, BGR_CYAN, 3, lineType=cv2.LINE_AA)

    down = cv2.resize(hi, (box_1x, box_1x), interpolation=cv2.INTER_AREA)
    x0, y0 = cx - box_1x // 2, cy - box_1x // 2
    roi = frame[y0:y0 + box_1x, x0:x0 + box_1x]
    mask = np.any(down > 6, axis=2)
    roi[mask] = down[mask]


def _prebake_word_captions(captions: List[Dict[str, Any]], hud: CinematicHUDManager) -> List[Dict[str, Any]]:
    """Pre-bakes every word-highlight state of kinetic captions into fast ROIs."""
    base = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    baked: List[Dict[str, Any]] = []
    for chunk in captions:
        words = chunk.get("words") or []
        if not words:
            continue
        for w_idx, w in enumerate(words):
            t_mid = 0.5 * (float(w["start_s"]) + float(w["end_s"]))
            w_start = float(chunk["start_s"]) - 0.03 if w_idx == 0 else float(w["start_s"])
            w_end = float(chunk["end_s"]) + 0.06 if w_idx == len(words) - 1 else float(words[w_idx + 1]["start_s"])
            canvas = base.copy()
            box = hud.draw_kinetic_captions(
                canvas_bgr=canvas,
                captions=[chunk],
                current_time_s=t_mid,
                accent_color_hex=HEX_GOLD,
                box_y1=1515,
                box_y2=1690,
                font_size=34,
            )
            if box is not None:
                baked.append({
                    "start_s": w_start,
                    "end_s": max(w_start + 0.02, w_end),
                    "roi": canvas[1505:1700, 50:1030].copy(),
                    "box": box,
                })
    return baked


def render_synchromesh_explainer(
    output_mp4: Path | str,
    work_dir: Path | str,
    capturas_dir: Path | str,
    params: Optional[SynchroParams] = None,
) -> Dict[str, Any]:
    """Renders the 6-scene Voiceover-First 9:16 @ 60 FPS Synchromesh explainer."""
    p = params or SynchroParams()
    out_mp4 = Path(output_mp4)
    wdir = Path(work_dir)
    cdir = Path(capturas_dir)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    wdir.mkdir(parents=True, exist_ok=True)
    cdir.mkdir(parents=True, exist_ok=True)

    summary = compute_synchromesh_summary(p)
    beats = build_synchromesh_storyboard(summary)
    narrator = ContinuumNarrator(work_dir=wdir, speech_rate="+5%", exaggeration=0.80)
    timeline = narrator.build_timeline(beats)

    captions: List[Dict[str, Any]] = []
    for sc in timeline["scenes"]:
        captions.extend(
            build_caption_chunks(
                sc["words"],
                scene_offset_s=0.0,
                max_words_per_chunk=4,
                max_chars_per_chunk=26,
            )
        )

    total_s = float(timeline["total_duration_s"])
    total_frames = int(math.ceil(total_s * FPS))

    sfx_stereo, music_stereo = synthesize_synchromesh_audio_layers(timeline, sr=44100)
    mixed_wav = mix_narrated_audio(
        voice_wav_path=timeline["master_voice_wav"],
        out_wav_path=wdir / "synchromesh_master_mix.wav",
        sfx_stereo=sfx_stereo,
        music_stereo=music_stereo,
        sfx_gain=0.56,
        music_gain=0.22,
        sr=44100,
    )

    hud = CinematicHUDManager(width=WIDTH, height=HEIGHT, theme=THEME_KINETIC)
    baked_caps = _prebake_word_captions(captions, hud)

    scene_windows = [
        (float(sc["start_s"]), float(sc["end_s"]), sc["scene_id"])
        for sc in timeline["scenes"]
    ]
    capture_targets: Dict[str, int] = {}
    for sc in timeline["scenes"]:
        sid = sc["scene_id"]
        st = float(sc["start_s"])
        sp_dur = float(sc.get("speech_duration_s", float(sc["end_s"]) - st))
        capture_targets[sid] = int((st + 0.62 * sp_dur) * FPS)

    base_bg = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    draw_cinematic_background(base_bg, THEME_KINETIC, center_y_ratio=0.45)

    scene_spec_map = {
        "01_hook_constant_mesh": (
            "GEARS NEVER DISENGAGE", "HOW DO YOU SHIFT AT 4,000 RPM?", HEX_GOLD,
            "3RD FREE GEAR", [(r"\omega_{g3}", rf"{summary['n_g3_rpm']:,.0f}\ \mathrm{{RPM}}"), (r"i_3", rf"{p.i3:.2f}")],
            "OUTPUT SHAFT", [(r"\omega_{\mathrm{out}}", rf"{summary['n_out_rpm']:,.0f}\ \mathrm{{RPM}}"), (r"\Delta N", rf"+{summary['delta_n_rpm']:,.0f}\ \mathrm{{RPM}}")], HEX_CYAN,
        ),
        "02_synchro_anatomy": (
            "BRASS CONE SYNCHROMESH", "A MINIATURE CLUTCH ON EVERY GEAR", HEX_GOLD,
            "TAPERED CONE", [(r"\alpha", rf"{p.cone_angle_deg:.1f}^\circ"), (r"\mathrm{Gain}", rf"{summary['wedge_gain']:.2f}\times")],
            "BLADE LEVER", [(r"F_a", rf"{summary['f_axial_n']:.0f}\ \mathrm{{N}}"), (r"\mu_c", rf"{p.mu_cone:.2f}")], HEX_CYAN,
        ),
        "03_macro_baulk_ring": (
            "2.5× BLOCKER RING BAULK", "IT PHYSICALLY BLOCKS GRINDING", HEX_GOLD,
            "CONE TORQUE", [(r"T_c", rf"{summary['t_cone_nm']:.2f}\ \mathrm{{N{{\cdot}}m}}"), (r"T_I", rf"{summary['t_index_nm']:.2f}\ \mathrm{{N{{\cdot}}m}}")],
            "BAULK SAFETY", [(r"S_B", rf"{summary['baulk_sf']:.2f}\times"), (r"t_{\mathrm{sync}}", rf"{summary['t_sync_ms']:.0f}\ \mathrm{{ms}}")], HEX_EMERALD,
        ),
        "04_rpm_sync_dynamics": (
            "8.2× WEDGE FORCE GAIN", "BRAKING THE INPUT SHAFT IN 144 MS", HEX_CYAN,
            "INPUT DROP", [(r"N_{\mathrm{in},0}", rf"{summary['n_in_rpm']:,.0f}\ \mathrm{{RPM}}"), (r"N_{\mathrm{in},1}", rf"{summary['n_in_after_rpm']:,.0f}\ \mathrm{{RPM}}")],
            "HEAT SHED", [(r"P_{\mathrm{peak}}", rf"{summary['p_peak_w']:.0f}\ \mathrm{{W}}"), (r"E_{\mathrm{sync}}", rf"{summary['e_sync_j']:.1f}\ \mathrm{{J}}")], HEX_CRIMSON,
        ),
        "05_grind_vs_revmatch": (
            "WORN BRASS VS REV-MATCH", "WHY GEARBOXES GRIND & HOW TO SAVE THEM", HEX_CRIMSON,
            "WORN CONE", [(r"S_B", rf"{summary['baulk_sf_worn']:.2f}\ \mathrm{{(FAIL)}}"), (r"v_{\mathrm{tip}}", rf"{summary['v_tip_grind_m_s']:.1f}\ \mathrm{{m/s}}")],
            "REV-MATCH", [(r"E_{\mathrm{rm}}", rf"{summary['e_revmatch_j']:.1f}\ \mathrm{{J}}"), (r"\Delta Q", rf"-{summary['revmatch_heat_reduction_pct']:.1f}\%")], HEX_EMERALD,
        ),
        "06_payoff_cta": (
            "WEDGE + TIMING PERFECTION", "MANUAL STICK OR DUAL-CLUTCH PADDLES?", HEX_GOLD,
            "SYNCHRO SHIFT", [(r"t_{\mathrm{sync}}", rf"{summary['t_sync_ms']:.0f}\ \mathrm{{ms}}"), (r"T_c", rf"{summary['t_cone_nm']:.2f}\ \mathrm{{N{{\cdot}}m}}")],
            "REV-MATCHED", [(r"E_{\mathrm{save}}", rf"{summary['revmatch_heat_reduction_pct']:.1f}\%"), (r"\mathrm{Gain}", rf"{summary['wedge_gain']:.2f}\times")], HEX_CYAN,
        ),
    }

    scene_base_frames: Dict[str, np.ndarray] = {}
    for sid_k, (hl1, hl2, acc_c, c1t, c1m, c2t, c2m, c2_acc) in scene_spec_map.items():
        bf = base_bg.copy()
        hud.draw_hero_hook(bf, hl1, hl2, accent_color_hex=acc_c, top_y=72)
        hud.draw_telemetry_card(bf, 60, 186, 465, 148, c1t, c1m, accent_color_hex=acc_c)
        hud.draw_telemetry_card(bf, 555, 186, 465, 148, c2t, c2m, accent_color_hex=c2_acc)
        scene_base_frames[sid_k] = bf

    # Bottom LaTeX Formula Cards
    draw_frosted_card(scene_base_frames["01_hook_constant_mesh"], 60, 1230, 960, 240, corner_radius=16, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["01_hook_constant_mesh"], r"$\Delta\omega_0 = \frac{\omega_{\mathrm{in}}}{i_3} - \frac{\omega_{\mathrm{in}}}{i_2} = 99.2\ \mathrm{rad/s}\ \ (+947\ \mathrm{RPM})$", 540, 1350, fontsize=16, color="#FFFFFF", anchor="center", max_width=860)

    draw_frosted_card(scene_base_frames["02_synchro_anatomy"], 60, 1230, 960, 240, corner_radius=16, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["02_synchro_anatomy"], r"$T_c = \frac{\mu_c F_a r_c}{\sin\alpha} = 5.52\ \mathrm{N{\cdot}m}\ \ \left(\frac{1}{\sin 7^\circ} = 8.21\times,\ \mu_c < \tan\alpha\right)$", 540, 1350, fontsize=16, color="#FFFFFF", anchor="center", max_width=860)

    draw_frosted_card(scene_base_frames["03_macro_baulk_ring"], 60, 1230, 960, 240, corner_radius=16, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["03_macro_baulk_ring"], r"$T_c > T_I = F_a r_b \frac{1 - \mu_b\tan\phi}{\tan\phi + \mu_b}\ \ \Rightarrow\ \ \mathrm{Baulk\ Ratio}\ S_B = 1.31 > 1$", 540, 1350, fontsize=16, color="#FFFFFF", anchor="center", max_width=860)

    draw_frosted_card(scene_base_frames["04_rpm_sync_dynamics"], 60, 1210, 960, 265, corner_radius=16, border_color_hex=HEX_CYAN, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["04_rpm_sync_dynamics"], rf"$t_{{\mathrm{{sync}}}} \approx \frac{{J_{{\mathrm{{eff}}}}\,\Delta\omega_0}}{{T_c}} = {summary['t_sync_ms']:.0f}\ \mathrm{{ms}}\ \ (J_{{\mathrm{{eff}}}} = J_{{\mathrm{{in}}}} i_3^2)$", 540, 1295, fontsize=16, color="#FFFFFF", anchor="center", max_width=860)
    draw_latex(scene_base_frames["04_rpm_sync_dynamics"], rf"$E_{{\mathrm{{sync}}}} = \frac{{1}}{{2}}J_{{\mathrm{{eff}}}}\Delta\omega_0^2 = {summary['e_sync_j']:.1f}\ \mathrm{{J}}\ \ \cdot\ \ P_{{\mathrm{{peak}}}} = {summary['p_peak_w']:.0f}\ \mathrm{{W}}$", 540, 1395, fontsize=15, color=HEX_GOLD, anchor="center", max_width=860)

    draw_frosted_card(scene_base_frames["05_grind_vs_revmatch"], 60, 1230, 960, 240, corner_radius=16, border_color_hex=HEX_CRIMSON, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["05_grind_vs_revmatch"], r"$\mu_{\mathrm{worn}} = 0.055 \Rightarrow T_c < T_I\ \ (\mathrm{Grind})\ \ \mid\ \ \mathrm{Rev{\text{-}}Match}:\ \Delta Q = -99.7\%$", 540, 1350, fontsize=16, color="#FFFFFF", anchor="center", max_width=860)

    draw_frosted_card(scene_base_frames["06_payoff_cta"], 60, 1230, 960, 240, corner_radius=18, border_color_hex=HEX_GOLD, border_width=2, opacity=0.92)
    draw_latex(scene_base_frames["06_payoff_cta"], r"$\mathrm{6{\text{-}}SPEED\ MANUAL\ \ VS\ \ DUAL{\text{-}}CLUTCH\ PADDLES?}$", 540, 1308, fontsize=15, color=HEX_GOLD, anchor="center", max_width=860)
    draw_latex(scene_base_frames["06_payoff_cta"], r"$\mathrm{Comment\ your\ pick}\ \cdot\ \mathrm{GitHub:\ RoPP17/Continuum-Lab}$", 540, 1398, fontsize=15, color="#FFFFFF", anchor="center", max_width=860)

    silent_mp4 = wdir / "synchromesh_video_silent.mp4"
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "bgr24", "-r", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        str(silent_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    dt = 1.0 / float(FPS)
    saved_captures: List[Path] = []

    try:
        for frame_idx in range(total_frames):
            t_s = frame_idx * dt
            scene_id = scene_windows[-1][2]
            sc_start, sc_end = scene_windows[-1][0], scene_windows[-1][1]
            for s0, s1, sid in scene_windows:
                if s0 <= t_s < s1:
                    scene_id = sid
                    sc_start, sc_end = s0, s1
                    break

            u_sc = float(np.clip((t_s - sc_start) / max(1e-6, sc_end - sc_start), 0.0, 1.0))
            frame = scene_base_frames[scene_id].copy()
            cards_for_qa: List[Tuple[int, int, int, int]] = [(60, 186, 465, 148), (555, 186, 465, 148)]

            if scene_id == "01_hook_constant_mesh":
                _draw_scene1_constant_mesh(frame, u_sc=u_sc, t_s=t_s, summary=summary)
                cards_for_qa.extend([(60, 368, 960, 825), (60, 1230, 960, 240)])
            elif scene_id == "02_synchro_anatomy":
                _draw_scene2_synchro_anatomy(frame, u_sc=u_sc, t_s=t_s, summary=summary)
                cards_for_qa.extend([(60, 368, 960, 825), (60, 1230, 960, 240)])
            elif scene_id == "03_macro_baulk_ring":
                _draw_scene3_macro_baulk(frame, u_sc=u_sc, t_s=t_s, summary=summary)
                cards_for_qa.extend([(60, 368, 960, 825), (60, 1230, 960, 240)])
            elif scene_id == "04_rpm_sync_dynamics":
                _draw_scene4_rk4_plots(frame, u_sc=u_sc, t_s=t_s, summary=summary)
                cards_for_qa.extend([(60, 368, 960, 815), (60, 1210, 960, 265)])
            elif scene_id == "05_grind_vs_revmatch":
                _draw_scene5_grind_vs_revmatch(frame, u_sc=u_sc, t_s=t_s, summary=summary)
                cards_for_qa.extend([(60, 368, 960, 825), (60, 1230, 960, 240)])
            else:
                _draw_scene6_hero_cta(frame, t_s=t_s, params=p)
                cards_for_qa.append((60, 1230, 960, 240))

            for bc in baked_caps:
                if bc["start_s"] <= t_s <= bc["end_s"]:
                    roi = frame[1505:1700, 50:1030]
                    src = bc["roi"]
                    m = np.any(src > 4, axis=2)
                    roi[m] = src[m]
                    cards_for_qa.append(bc["box"])
                    break

            if frame_idx == capture_targets.get(scene_id, -1):
                cap_path = cdir / f"scene_{scene_id}.png"
                cv2.imwrite(str(cap_path), frame)
                assert_frame_layout(frame, name=scene_id, cards=cards_for_qa)
                saved_captures.append(cap_path)
                if scene_id == "06_payoff_cta":
                    hero_path = cdir / "synchromesh_hero_en.png"
                    cv2.imwrite(str(hero_path), frame)
                    saved_captures.append(hero_path)

            if proc.stdin is not None:
                proc.stdin.write(frame.tobytes())

        if proc.stdin is not None:
            proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg video encode failed ({ret}): {stderr_out}")
    except Exception:
        proc.kill()
        raise

    mux_cmd = [
        "ffmpeg", "-y",
        "-i", str(silent_mp4),
        "-i", str(mixed_wav),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-shortest",
        str(out_mp4),
    ]
    res = subprocess.run(mux_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg mux failed: {res.stderr}")

    return {
        "output_mp4": str(out_mp4),
        "total_duration_s": total_s,
        "total_frames": total_frames,
        "captures": [str(c) for c in saved_captures],
        "summary": summary,
    }
