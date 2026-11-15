"""
Continuum Lab - 4-Stroke Engine Multi-Scene Narrated Video Renderer
File: src/visualization/render_engine_video.py

Voiceover-First 9:16 @ 60 FPS Production (English-Only):
  - Synthesizes expressive English narration via Chatterbox TTS (.venv_tts)
  - Aligns 6 distinct camera/zoom scenes to word-level timestamps
  - Renders Solar Incandescent palette, anti-aliased cutaway geometry,
    live p-V indicator & slider-crank vector decomposition, plus kinetic captions
  - Validates every scene via visual_qa.assert_frame_layout and saves PNG captures
"""

import math
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List, Tuple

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
from src.audio.engine_audio import synthesize_engine_audio_layers
from src.physics.engine_cycle_sim import (
    EngineParameters,
    evaluate_four_stroke_state,
    generate_pv_curve,
)


WIDTH, HEIGHT = 1080, 1920
FPS = 60


def build_engine_storyboard() -> List[SceneBeat]:
    """6-scene English storyboard (curious, entertaining, 3-7s per cut)."""
    return [
        SceneBeat(
            scene_id="hook_blueprint",
            narration_text=(
                "Every time you hit the gas, tiny controlled explosions hammer metal pistons "
                "thousands of times a minute."
            ),
            pause_after_s=0.35,
            exaggeration=0.68,
            cues={"zoom_cue": "pistons"},
        ),
        SceneBeat(
            scene_id="intake_compression",
            narration_text=(
                "First, the intake valve opens and pulls in air and fuel. Then the piston "
                "rockets upward, squeezing that mist ten times tighter."
            ),
            pause_after_s=0.35,
            exaggeration=0.65,
            cues={"open_valve": "opens", "start_compress": "upward"},
        ),
        SceneBeat(
            scene_id="spark_ignition",
            narration_text=(
                "Right at the top, a forty-thousand-volt spark detonates the mix. Pressure "
                "spikes instantly, slamming the piston down with nearly three tons of force."
            ),
            pause_after_s=0.40,
            exaggeration=0.75,
            cues={"fire_spark": "spark", "peak_pressure": "instantly"},
        ),
        SceneBeat(
            scene_id="crank_torque",
            narration_text=(
                "A straight-line punch is useless on its own, until the connecting rod meets an "
                "offset crankpin, turning raw force into pure rotational torque."
            ),
            pause_after_s=0.35,
            exaggeration=0.65,
            cues={"highlight_rod": "connecting", "show_torque": "rotational"},
        ),
        SceneBeat(
            scene_id="exhaust_cycle",
            narration_text=(
                "Finally, the exhaust valve pops open to sweep out burned gas, while the other "
                "three cylinders fire in sequence so power never stops."
            ),
            pause_after_s=0.35,
            exaggeration=0.65,
            cues={"open_exhaust": "pops", "pull_back": "other"},
        ),
        SceneBeat(
            scene_id="cta_payoff",
            narration_text=(
                "Yet shockingly, over sixty percent of that explosion escapes as wasted heat. "
                "Should we simulate how a turbocharger steals that energy back?"
            ),
            pause_after_s=0.45,
            exaggeration=0.70,
            cues={"show_split": "sixty"},
        ),
    ]


def _lerp(a: float, b: float, u: float) -> float:
    u_c = max(0.0, min(1.0, u))
    return a + (b - a) * u_c


def _gas_color_bgr(st: Dict[str, float]) -> Tuple[int, int, int]:
    """Maps thermodynamic chamber state to cool cyan -> amber -> incandescent plasma."""
    idx = int(st["stroke_idx"])
    p_mpa = st["pressure_mpa"]
    flame = st["flame_progress"]
    if idx == 0:  # Intake: cool cyan mist
        return (248, 189, 56)
    if idx == 1:  # Compression: cyan -> warm amber
        u = min(1.0, (p_mpa - 0.1) / 2.2)
        b = int(_lerp(248, 28, u))
        g = int(_lerp(189, 159, u))
        r = int(_lerp(56, 255, u))
        return (b, g, r)
    if idx == 2:  # Power: bright solar white-gold -> plasma rose-amber
        flash = max(0.0, 1.0 - (st["theta_rad"] - 2.0 * math.pi) / 1.1)
        b = int(_lerp(40, 214, flash * (0.4 + 0.6 * flame)))
        g = int(_lerp(130, 232, flash))
        r = 255
        return (b, g, r)
    # Exhaust: smoky warm orange-grey
    return (85, 115, 175)


def _draw_glow_circle(frame: np.ndarray, cx: int, cy: int, radius: int, color_bgr: Tuple[int, int, int], alpha: float) -> None:
    if radius <= 1 or alpha <= 0.01:
        return
    overlay = frame.copy()
    cv2.circle(overlay, (cx, cy), radius, color_bgr, -1, lineType=cv2.LINE_AA)
    cv2.addWeighted(overlay, min(0.85, alpha), frame, 1.0 - min(0.85, alpha), 0, frame)


def _draw_spark_bolt(frame: np.ndarray, x: int, y0: int, y1: int, seed: int, intensity: float) -> None:
    if intensity <= 0.05:
        return
    rng = np.random.default_rng(seed)
    pts = [(x, y0)]
    steps = 5
    for k in range(1, steps):
        yy = int(_lerp(y0, y1, k / steps))
        xx = x + int(rng.integers(-12, 13))
        pts.append((xx, yy))
    pts.append((x, y1))
    _draw_glow_circle(frame, x, (y0 + y1) // 2, int(26 * intensity), (255, 180, 240), 0.55 * intensity)
    arr = np.array(pts, dtype=np.int32)
    cv2.polylines(frame, [arr], False, (255, 220, 255), 5, lineType=cv2.LINE_AA)
    cv2.polylines(frame, [arr], False, (255, 255, 255), 2, lineType=cv2.LINE_AA)


def _draw_single_cylinder_cutaway(
    frame: np.ndarray,
    cx: int,
    top_y: int,
    cyl_w: int,
    cyl_h: int,
    crank_cy: int,
    crank_r_px: int,
    rod_l_px: int,
    st: Dict[str, float],
    show_valves: bool = True,
    show_vectors: bool = False,
    particle_phase: float = 0.0,
) -> Dict[str, Tuple[int, int]]:
    """Draws a crisp mechanical cutaway cylinder, valves, spark plug, piston, rod, and crankpin."""
    th = st["theta_rad"]
    piston_h = int(cyl_w * 0.42)
    tdc_top = top_y + int(cyl_h * 0.14)
    piston_crown_y = tdc_top + int(st["piston_norm"] * (cyl_h * 0.50))

    # Crankpin & rod geometry matched visually to crank center
    pin_x = int(cx + crank_r_px * math.sin(th))
    pin_y = int(crank_cy - crank_r_px * math.cos(th))
    gudgeon_y = piston_crown_y + int(piston_h * 0.58)

    # 1. Combustion Chamber Gas Fill
    half_w = cyl_w // 2
    chamber_top = top_y + 12
    chamber_bot = max(chamber_top + 10, piston_crown_y)
    gas_col = _gas_color_bgr(st)

    chamber_overlay = frame.copy()
    cv2.rectangle(chamber_overlay, (cx - half_w + 6, chamber_top), (cx + half_w - 6, chamber_bot), gas_col, -1)
    gas_alpha = 0.34 if st["stroke_idx"] != 2 else min(0.88, 0.45 + 0.45 * st["flame_progress"])
    cv2.addWeighted(chamber_overlay, gas_alpha, frame, 1.0 - gas_alpha, 0, frame)

    # Plasma core bloom cleanly clipped inside combustion chamber
    if st["stroke_idx"] == 2 and (th - 2.0 * math.pi) < 1.3:
        bloom_alpha = max(0.0, 1.0 - (th - 2.0 * math.pi) / 1.3)
        glow_roi = frame[chamber_top:chamber_bot, cx - half_w + 6 : cx + half_w - 6]
        if glow_roi.size > 0:
            _draw_glow_circle(
                glow_roi,
                glow_roi.shape[1] // 2,
                glow_roi.shape[0] // 2,
                int(cyl_w * 0.50),
                (180, 235, 255),
                0.55 * bloom_alpha,
            )

    # Intake / exhaust mist particles inside chamber
    if st["stroke_idx"] in (0, 1, 3):
        rng = np.random.default_rng(101)
        n_pts = 18
        for k in range(n_pts):
            rx = float(rng.uniform(-0.78, 0.78))
            ry = float((rng.uniform(0.0, 1.0) + particle_phase * (0.6 if st["stroke_idx"] == 0 else -0.8)) % 1.0)
            px = int(cx + rx * (half_w - 14))
            py = int(_lerp(chamber_top + 8, chamber_bot - 6, ry))
            cv2.circle(frame, (px, py), 4, gas_col, -1, lineType=cv2.LINE_AA)

    # 2. Cylinder Liner & Cooling Jacket Walls
    wall_t = 14
    wall_col = (145, 155, 175)
    cv2.rectangle(frame, (cx - half_w - wall_t, top_y), (cx - half_w, top_y + cyl_h), (48, 52, 68), -1)
    cv2.rectangle(frame, (cx + half_w, top_y), (cx + half_w + wall_t, top_y + cyl_h), (48, 52, 68), -1)
    cv2.rectangle(frame, (cx - half_w - wall_t, top_y - 16), (cx + half_w + wall_t, top_y + 12), (58, 63, 82), -1)
    cv2.rectangle(frame, (cx - half_w - wall_t, top_y - 16), (cx + half_w + wall_t, top_y + cyl_h), wall_col, 2, lineType=cv2.LINE_AA)
    cv2.line(frame, (cx - half_w, top_y + 12), (cx - half_w, top_y + cyl_h), (210, 220, 235), 2, lineType=cv2.LINE_AA)
    cv2.line(frame, (cx + half_w, top_y + 12), (cx + half_w, top_y + cyl_h), (210, 220, 235), 2, lineType=cv2.LINE_AA)

    # 3. Valves & Spark Plug
    if show_valves:
        v_drop_in = int(st["intake_valve"] * 28)
        v_drop_ex = int(st["exhaust_valve"] * 28)
        in_x = cx - int(cyl_w * 0.27)
        ex_x = cx + int(cyl_w * 0.27)
        # Intake valve (Left - cool blue highlight when open)
        in_col = (248, 189, 56) if st["intake_valve"] > 0.1 else (180, 190, 205)
        cv2.line(frame, (in_x, top_y - 48 + v_drop_in), (in_x, top_y + 12 + v_drop_in), in_col, 5, lineType=cv2.LINE_AA)
        cv2.line(frame, (in_x - 22, top_y + 12 + v_drop_in), (in_x + 22, top_y + 12 + v_drop_in), in_col, 7, lineType=cv2.LINE_AA)
        # Exhaust valve (Right - amber/coral when open)
        ex_col = (102, 51, 255) if st["exhaust_valve"] > 0.1 else (180, 190, 205)
        cv2.line(frame, (ex_x, top_y - 48 + v_drop_ex), (ex_x, top_y + 12 + v_drop_ex), ex_col, 5, lineType=cv2.LINE_AA)
        cv2.line(frame, (ex_x - 22, top_y + 12 + v_drop_ex), (ex_x + 22, top_y + 12 + v_drop_ex), ex_col, 7, lineType=cv2.LINE_AA)

    # Spark Plug Center
    cv2.rectangle(frame, (cx - 10, top_y - 54), (cx + 10, top_y + 8), (225, 230, 240), -1)
    cv2.rectangle(frame, (cx - 10, top_y - 54), (cx + 10, top_y + 8), (120, 130, 150), 2)
    cv2.line(frame, (cx, top_y + 8), (cx, top_y + 18), (255, 200, 120), 4, lineType=cv2.LINE_AA)
    _draw_spark_bolt(frame, cx, top_y + 16, top_y + 42, seed=int(particle_phase * 30), intensity=st["spark_intensity"])

    # 4. Crankshaft Counterweight & Main Bearing
    cv2.circle(frame, (cx, crank_cy), crank_r_px + 22, (42, 46, 62), 2, lineType=cv2.LINE_AA)
    opp_x = int(cx - (crank_r_px * 0.72) * math.sin(th))
    opp_y = int(crank_cy + (crank_r_px * 0.72) * math.cos(th))
    cv2.line(frame, (cx, crank_cy), (opp_x, opp_y), (72, 78, 102), 34, lineType=cv2.LINE_AA)
    cv2.line(frame, (cx, crank_cy), (pin_x, pin_y), (120, 130, 155), 18, lineType=cv2.LINE_AA)
    cv2.circle(frame, (cx, crank_cy), 16, (210, 220, 235), -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, (cx, crank_cy), 7, (28, 159, 255), -1, lineType=cv2.LINE_AA)

    # 5. Connecting Rod
    cv2.line(frame, (cx, gudgeon_y), (pin_x, pin_y), (95, 105, 125), 18, lineType=cv2.LINE_AA)
    cv2.line(frame, (cx, gudgeon_y), (pin_x, pin_y), (185, 195, 215), 6, lineType=cv2.LINE_AA)
    cv2.circle(frame, (pin_x, pin_y), 13, (28, 159, 255), -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, (pin_x, pin_y), 13, (255, 255, 255), 2, lineType=cv2.LINE_AA)

    # 6. Piston Body & Rings
    pw = half_w - 5
    cv2.rectangle(frame, (cx - pw, piston_crown_y), (cx + pw, piston_crown_y + piston_h), (165, 175, 195), -1)
    cv2.rectangle(frame, (cx - pw, piston_crown_y), (cx + pw, piston_crown_y + 10), (225, 232, 242), -1)
    cv2.rectangle(frame, (cx - pw, piston_crown_y), (cx + pw, piston_crown_y + piston_h), (235, 240, 250), 2, lineType=cv2.LINE_AA)
    # Compression rings
    for ry in (14, 24):
        cv2.line(frame, (cx - pw, piston_crown_y + ry), (cx + pw, piston_crown_y + ry), (55, 62, 78), 3)
    # Wrist pin
    cv2.circle(frame, (cx, gudgeon_y), 11, (45, 50, 65), -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, (cx, gudgeon_y), 11, (240, 245, 255), 2, lineType=cv2.LINE_AA)

    # 7. Optional Force & Torque Vectors (Scene 4)
    if show_vectors:
        # Downward piston force arrow
        f_len = int(55 + 75 * max(0.2, abs(math.sin(th))))
        cv2.arrowedLine(
            frame,
            (cx, piston_crown_y - 12),
            (cx, piston_crown_y - 12 + f_len),
            (28, 159, 255),
            6,
            tipLength=0.28,
            line_type=cv2.LINE_AA,
        )
        # Tangential force at crankpin (perpendicular to crank radius)
        tx = math.cos(th)
        ty = math.sin(th)
        tang_len = int(95 * (0.45 + 0.55 * abs(math.sin(th))))
        cv2.arrowedLine(
            frame,
            (pin_x, pin_y),
            (int(pin_x + tx * tang_len), int(pin_y + ty * tang_len)),
            (102, 51, 255),
            6,
            tipLength=0.28,
            line_type=cv2.LINE_AA,
        )
        # Torque rotation arc around crank center
        deg_start = int(math.degrees(th) - 90)
        cv2.ellipse(
            frame,
            (cx, crank_cy),
            (crank_r_px + 48, crank_r_px + 48),
            0,
            deg_start - 55,
            deg_start + 35,
            (28, 159, 255),
            5,
            lineType=cv2.LINE_AA,
        )

    return {
        "piston": (cx, piston_crown_y),
        "pin": (pin_x, pin_y),
        "crank": (cx, crank_cy),
    }


def _draw_pv_mini_plot(
    frame: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    pv_vols: np.ndarray,
    pv_press: np.ndarray,
    curr_v: float,
    curr_p: float,
) -> None:
    """Draws a crisp mini p-V indicator diagram tucked inside the active canvas."""
    draw_frosted_card(frame, x, y, w, h, corner_radius=14, border_color_hex="#FF9F1C", border_width=2, opacity=0.86)
    pad_l, pad_r, pad_t, pad_b = 42, 18, 42, 26
    px0, px1 = x + pad_l, x + w - pad_r
    py0, py1 = y + pad_t, y + h - pad_b

    v_min, v_max = float(np.min(pv_vols)), float(np.max(pv_vols))
    p_max = max(5.5, float(np.max(pv_press)) * 1.08)

    pts = []
    for v_val, p_val in zip(pv_vols, pv_press):
        nx = int(_lerp(px0, px1, (v_val - v_min) / max(1e-6, v_max - v_min)))
        ny = int(_lerp(py1, py0, p_val / p_max))
        pts.append((nx, ny))
    cv2.polylines(frame, [np.array(pts, dtype=np.int32)], True, (110, 130, 165), 2, lineType=cv2.LINE_AA)

    dot_x = int(_lerp(px0, px1, (curr_v - v_min) / max(1e-6, v_max - v_min)))
    dot_y = int(_lerp(py1, py0, curr_p / p_max))
    _draw_glow_circle(frame, dot_x, dot_y, 14, (28, 159, 255), 0.7)
    cv2.circle(frame, (dot_x, dot_y), 6, (255, 255, 255), -1, lineType=cv2.LINE_AA)

    draw_latex(frame, r"$p\text{–}V\ \mathrm{Cycle}$", x + w // 2, y + 22, fontsize=13, color="#FF9F1C", anchor="center", max_width=w - 20)


def render_engine_explainer(output_mp4: Path, work_dir: Path, capturas_dir: Path) -> Dict[str, Any]:
    params = EngineParameters()
    pv_vols, pv_press = generate_pv_curve(params, n_points=320)

    # 1. Voiceover-First English Narration & Timeline
    beats = build_engine_storyboard()
    narrator = ContinuumNarrator(
        work_dir=work_dir / "audio",
        model_variant="standard",
        exaggeration=0.68,
        cfg_weight=0.50,
    )
    timeline = narrator.build_timeline(beats)
    total_s = float(timeline["total_duration_s"])
    total_frames = int(round(total_s * FPS))
    captions = timeline["captions"]
    scenes = timeline["scenes"]
    scene_map = {sc["scene_id"]: sc for sc in scenes}

    # 2. Mix 3-Layer Audio (Voice + Physical Engine SFX + Ambient Pulse with Ducking)
    sr = int(timeline["sample_rate"])
    sfx_stereo, music_stereo = synthesize_engine_audio_layers(timeline, sr=sr)
    final_audio_wav = work_dir / "audio" / "engine_master_mix_44k.wav"
    mix_narrated_audio(
        voice_wav_path=timeline["master_voice_wav"],
        out_wav_path=final_audio_wav,
        sfx_stereo=sfx_stereo,
        music_stereo=music_stereo,
        sfx_gain=0.60,
        music_gain=0.26,
        sr=sr,
    )

    # 3. Render Video Frames directly piped to FFmpeg
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    capturas_dir.mkdir(parents=True, exist_ok=True)

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
        "-i", str(final_audio_wav),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(output_mp4),
    ]
    pipe = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    hud = CinematicHUDManager(width=WIDTH, height=HEIGHT, theme=THEME_SOLAR)

    def _get_active_scene(t_val: float) -> Dict[str, Any]:
        for sc in scenes:
            if sc["start_s"] <= t_val <= sc["end_s"]:
                return sc
        return scenes[-1]

    # Pre-plan capture timestamps (midpoint or climax of each scene)
    capture_targets = {}
    for idx, sc in enumerate(scenes):
        if sc["scene_id"] == "spark_ignition":
            t_cap = float(sc.get("cues", {}).get("fire_spark", sc["start_s"] + 1.2)) + 0.14
        elif sc["scene_id"] == "intake_compression":
            t_cap = float(sc.get("cues", {}).get("open_valve", sc["start_s"] + 1.0)) + 0.8
        else:
            t_cap = 0.5 * (float(sc["start_s"]) + float(sc["end_s"]))
        capture_targets[sc["scene_id"]] = (int(round(t_cap * FPS)), f"scene_{idx+1:02d}_{sc['scene_id']}.png")
    capture_frame_lookup = {f_idx: (sid, fname) for sid, (f_idx, fname) in capture_targets.items()}

    saved_captures: List[str] = []

    for f_idx in range(total_frames):
        t = f_idx / float(FPS)
        sc = _get_active_scene(t)
        sid = sc["scene_id"]
        local_t = max(0.0, t - float(sc["start_s"]))
        sc_dur = max(0.5, float(sc["duration_s"]))
        u = local_t / sc_dur

        frame = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
        draw_cinematic_background(frame, theme=THEME_SOLAR, center_y_ratio=0.47)

        active_cards: List[Tuple[int, int, int, int]] = []

        # --- SCENE 1: 4-CYLINDER BLUEPRINT OVERVIEW ---
        if sid == "hook_blueprint":
            hud.draw_hero_hook(frame, "HOW ONE TINY SPARK", "DRIVES TWO TONS OF METAL", "#FF9F1C", top_y=78)
            hud.draw_telemetry_card(
                frame, x=80, y=195, width=440, height=138,
                title="Inline-4 Architecture",
                metrics=[(r"\text{Firing Order}", r"1\text{–}3\text{–}4\text{–}2"), (r"r_c", r"10.5 : 1")],
                accent_color_hex="#FF9F1C",
            )
            hud.draw_telemetry_card(
                frame, x=560, y=195, width=440, height=138,
                title="Engine Speed",
                metrics=[(r"\omega", r"3{,}000\ \mathrm{RPM}"), (r"f_{\mathrm{spark}}", r"100\ \mathrm{Hz}")],
                accent_color_hex="#FF3366",
            )
            active_cards.extend([(80, 195, 440, 138), (560, 195, 440, 138)])

            # Draw 4 inline cylinders cleanly inside Y in [430, 1340]
            base_theta = t * 7.5
            phases = (0.0, 3.0 * math.pi, math.pi, 2.0 * math.pi)
            xs = (225, 435, 645, 855)
            # Crankshaft axis bar
            cv2.line(frame, (140, 1180), (940, 1180), (75, 84, 108), 14, lineType=cv2.LINE_AA)
            for c_idx, (cx_i, ph_i) in enumerate(zip(xs, phases)):
                st_i = evaluate_four_stroke_state(base_theta + ph_i, params)
                _draw_single_cylinder_cutaway(
                    frame, cx=cx_i, top_y=470, cyl_w=138, cyl_h=470,
                    crank_cy=1180, crank_r_px=68, rod_l_px=230, st=st_i,
                    show_valves=True, show_vectors=False, particle_phase=t * 1.4 + c_idx,
                )
            # Highlight Cylinder 1 as zoom cue approaches
            zoom_cue = float(sc.get("cues", {}).get("zoom_cue", sc_dur * 0.65))
            if t >= zoom_cue:
                pulse = 0.5 + 0.5 * math.sin((t - zoom_cue) * 10.0)
                cv2.rectangle(frame, (125, 400), (325, 1295), (28, 159, 255), 3 + int(2 * pulse), lineType=cv2.LINE_AA)

        # --- SCENE 2: INTAKE & COMPRESSION ZOOM ---
        elif sid == "intake_compression":
            t_comp = float(sc.get("cues", {}).get("start_compress", sc["start_s"] + sc_dur * 0.45))
            if t < t_comp:
                u_s = (t - float(sc["start_s"])) / max(0.4, t_comp - float(sc["start_s"]))
                theta_cyc = _lerp(0.15, math.pi * 0.96, u_s)
                stage_lbl = r"\text{1. Intake}"
            else:
                u_s = (t - t_comp) / max(0.4, float(sc["end_s"]) - t_comp)
                theta_cyc = _lerp(math.pi * 1.02, 1.94 * math.pi, u_s)
                stage_lbl = r"\text{2. Compression}"

            st = evaluate_four_stroke_state(theta_cyc, params)
            hud.draw_hero_hook(frame, "STEP 1 & 2: BREATHE IN,", "THEN SQUEEZE TENFOLD", "#38BDF8" if st["stroke_idx"] == 0 else "#FF9F1C", top_y=78)
            hud.draw_telemetry_card(
                frame, x=80, y=195, width=440, height=138,
                title="Chamber State",
                metrics=[(r"\text{Stroke}", stage_lbl), (r"p", f"{st['pressure_mpa']:.2f}\\ \\mathrm{{MPa}}")],
                accent_color_hex="#FF9F1C",
            )
            hud.draw_telemetry_card(
                frame, x=560, y=195, width=440, height=138,
                title="Thermal Compression",
                metrics=[(r"T", f"{st['temperature_k']:.0f}\\ \\mathrm{{K}}"), (r"V", f"{st['volume_l']:.2f}\\ \\mathrm{{L}}")],
                accent_color_hex="#38BDF8" if st["stroke_idx"] == 0 else "#FF3366",
            )
            active_cards.extend([(80, 195, 440, 138), (560, 195, 440, 138)])

            _draw_single_cylinder_cutaway(
                frame, cx=420, top_y=455, cyl_w=270, cyl_h=650,
                crank_cy=1295, crank_r_px=102, rod_l_px=310, st=st,
                show_valves=True, show_vectors=False, particle_phase=t * 1.8,
            )
            _draw_pv_mini_plot(frame, 680, 460, 315, 260, pv_vols, pv_press, st["volume_l"], st["pressure_mpa"])
            active_cards.append((680, 460, 315, 260))

        # --- SCENE 3: SPARK IGNITION & EXPLOSION ---
        elif sid == "spark_ignition":
            t_spark = float(sc.get("cues", {}).get("fire_spark", sc["start_s"] + 1.1))
            if t < t_spark:
                u_s = (t - float(sc["start_s"])) / max(0.3, t_spark - float(sc["start_s"]))
                theta_cyc = _lerp(1.88 * math.pi, 1.98 * math.pi, u_s)
            else:
                u_s = (t - t_spark) / max(0.4, float(sc["end_s"]) - t_spark)
                theta_cyc = _lerp(1.98 * math.pi, 2.88 * math.pi, u_s ** 0.85)

            st = evaluate_four_stroke_state(theta_cyc, params)
            hud.draw_hero_hook(frame, "40,000-VOLT SPARK:", "CONTROLLED DETONATION", "#FF3366", top_y=78)
            hud.draw_telemetry_card(
                frame, x=80, y=195, width=440, height=138,
                title="Peak Combustion",
                metrics=[(r"p_{\max}", f"{st['pressure_mpa']:.2f}\\ \\mathrm{{MPa}}"), (r"T_{\mathrm{peak}}", f"{st['temperature_k']:.0f}\\ \\mathrm{{K}}")],
                accent_color_hex="#FF3366",
            )
            hud.draw_telemetry_card(
                frame, x=560, y=195, width=440, height=138,
                title="Piston Hammer Force",
                metrics=[(r"F_{\mathrm{gas}}", f"{st['force_kn']:.1f}\\ \\mathrm{{kN}}"), (r"m_{\mathrm{eq}}", f"\\approx {st['force_kn']/9.81:.2f}\\ \\mathrm{{tons}}")],
                accent_color_hex="#FF9F1C",
            )
            active_cards.extend([(80, 195, 440, 138), (560, 195, 440, 138)])

            _draw_single_cylinder_cutaway(
                frame, cx=420, top_y=455, cyl_w=270, cyl_h=650,
                crank_cy=1295, crank_r_px=102, rod_l_px=310, st=st,
                show_valves=True, show_vectors=False, particle_phase=t * 3.0,
            )
            _draw_pv_mini_plot(frame, 680, 460, 315, 260, pv_vols, pv_press, st["volume_l"], st["pressure_mpa"])
            active_cards.append((680, 460, 315, 260))

        # --- SCENE 4: SLIDER-CRANK LINEAR -> ROTATIONAL TORQUE ---
        elif sid == "crank_torque":
            # Smooth slow-motion sweep across the active power stroke (2*pi + 0.25 -> 2*pi + 2.45 rad)
            u_pow = 0.5 - 0.5 * math.cos(min(1.0, local_t / max(0.5, sc_dur)) * math.pi)
            theta_cyc = 2.0 * math.pi + _lerp(0.32, 2.35, u_pow)
            st = evaluate_four_stroke_state(theta_cyc, params)
            hud.draw_hero_hook(frame, "LINEAR THRUST BECOMES", "ROTATIONAL TORQUE", "#FF9F1C", top_y=78)
            hud.draw_telemetry_card(
                frame, x=80, y=195, width=920, height=138,
                title="Slider-Crank Torque Conversion",
                metrics=[
                    (r"\tau(\theta) = F_{\mathrm{rod}}\, r \sin(\theta + \phi)", ""),
                    (r"\tau_{\mathrm{inst}}", f"{max(0.0, st['torque_nm']):.0f}\\ \\mathrm{{N\\cdot m}}"),
                ],
                accent_color_hex="#FF9F1C",
            )
            active_cards.append((80, 195, 920, 138))

            pts = _draw_single_cylinder_cutaway(
                frame, cx=540, top_y=430, cyl_w=280, cyl_h=560,
                crank_cy=1230, crank_r_px=142, rod_l_px=340, st=st,
                show_valves=False, show_vectors=True, particle_phase=t * 2.0,
            )
            draw_latex(frame, r"$\mathbf{F}_{\mathrm{gas}}$", 270, pts["piston"][1] + 20, fontsize=20, color="#FF9F1C", anchor="center")
            tip_x = int(pts["pin"][0] + math.cos(st["theta_rad"]) * 95 + 55)
            tip_y = int(pts["pin"][1] + math.sin(st["theta_rad"]) * 95 + 15)
            draw_latex(frame, r"$\mathbf{F}_t$", min(930, max(760, tip_x)), min(1390, max(1060, tip_y)), fontsize=20, color="#FF3366", anchor="center")

        # --- SCENE 5: EXHAUST PURGE & 4-CYLINDER FLYWHEEL ---
        elif sid == "exhaust_cycle":
            t_pull = float(sc.get("cues", {}).get("pull_back", sc["start_s"] + sc_dur * 0.48))
            if t < t_pull:
                u_s = (t - float(sc["start_s"])) / max(0.4, t_pull - float(sc["start_s"]))
                theta_cyc = _lerp(3.05 * math.pi, 3.92 * math.pi, u_s)
                st = evaluate_four_stroke_state(theta_cyc, params)
                hud.draw_hero_hook(frame, "STEP 4: EXHAUST PURGE", "& CONTINUOUS FIRING", "#FF9F1C", top_y=78)
                hud.draw_telemetry_card(
                    frame, x=80, y=195, width=920, height=138,
                    title="Exhaust Stroke",
                    metrics=[(r"\text{Exhaust Valve}", r"\text{OPEN}"), (r"T_{\mathrm{exhaust}}", f"{st['temperature_k']:.0f}\\ \\mathrm{{K}}")],
                    accent_color_hex="#FF3366",
                )
                active_cards.append((80, 195, 920, 138))
                _draw_single_cylinder_cutaway(
                    frame, cx=540, top_y=455, cyl_w=270, cyl_h=650,
                    crank_cy=1295, crank_r_px=102, rod_l_px=310, st=st,
                    show_valves=True, show_vectors=False, particle_phase=t * 2.4,
                )
            else:
                hud.draw_hero_hook(frame, "FOUR CYLINDERS", "NEVER STOP PUSHING", "#FF9F1C", top_y=78)
                hud.draw_telemetry_card(
                    frame, x=80, y=195, width=920, height=138,
                    title="Continuous Power Cadence",
                    metrics=[(r"\text{Firing Offset}", r"180^\circ\ \mathrm{Crank}"), (r"\text{Torque}", r"\text{Continuous}")],
                    accent_color_hex="#FF9F1C",
                )
                active_cards.append((80, 195, 920, 138))
                base_theta = t * 9.0
                phases = (0.0, 3.0 * math.pi, math.pi, 2.0 * math.pi)
                xs = (175, 355, 535, 715)
                cv2.line(frame, (105, 1180), (895, 1180), (75, 84, 108), 14, lineType=cv2.LINE_AA)
                for c_idx, (cx_i, ph_i) in enumerate(zip(xs, phases)):
                    st_i = evaluate_four_stroke_state(base_theta + ph_i, params)
                    _draw_single_cylinder_cutaway(
                        frame, cx=cx_i, top_y=480, cyl_w=120, cyl_h=450,
                        crank_cy=1180, crank_r_px=64, rod_l_px=220, st=st_i,
                        show_valves=True, show_vectors=False, particle_phase=t * 1.8 + c_idx,
                    )
                # Spinning flywheel cleanly separated on right
                fw_cx, fw_cy, fw_r = 895, 1180, 68
                cv2.circle(frame, (fw_cx, fw_cy), fw_r, (28, 159, 255), 5, lineType=cv2.LINE_AA)
                for spk in range(6):
                    ang = base_theta + spk * (math.pi / 3.0)
                    cv2.line(frame, (fw_cx, fw_cy), (int(fw_cx + fw_r * 0.85 * math.cos(ang)), int(fw_cy + fw_r * 0.85 * math.sin(ang))), (220, 230, 245), 3, lineType=cv2.LINE_AA)

        # --- SCENE 6: THERMAL EFFICIENCY SPLIT & CTA ---
        else:
            hud.draw_hero_hook(frame, "35% MECHANICAL MOTION", "65% ESCAPES AS HEAT", "#FF3366", top_y=78)
            hud.draw_telemetry_card(
                frame, x=80, y=195, width=920, height=138,
                title="Thermodynamic Limit",
                metrics=[(r"\eta_{\mathrm{Otto}}", r"56.1\%\ \text{(Ideal)}"), (r"\eta_{\mathrm{real}}", r"\approx 35\%\ \text{(Brake)}")],
                accent_color_hex="#FF9F1C",
            )
            active_cards.append((80, 195, 920, 138))

            # Running cutaway on left + clean Energy Split Bars on right
            st = evaluate_four_stroke_state(t * 7.0, params)
            _draw_single_cylinder_cutaway(
                frame, cx=310, top_y=485, cyl_w=210, cyl_h=540,
                crank_cy=1210, crank_r_px=86, rod_l_px=265, st=st,
                show_valves=True, show_vectors=False, particle_phase=t * 2.0,
            )

            draw_frosted_card(frame, 520, 500, 470, 560, corner_radius=18, border_color_hex="#FF9F1C", border_width=2, opacity=0.90)
            active_cards.append((520, 500, 470, 560))
            draw_latex(frame, r"\text{Where Fuel Energy Goes}", 755, 550, fontsize=17, color="#FFFFFF", anchor="center", max_width=420)

            # Bar 1: Useful Shaft Work (35%)
            draw_latex(frame, r"\text{Wheel Torque: } 35\%", 555, 650, fontsize=15, color="#FF9F1C", anchor="mid_left", max_width=400)
            cv2.rectangle(frame, (555, 685), (945, 735), (35, 38, 50), -1)
            cv2.rectangle(frame, (555, 685), (555 + int(390 * 0.35), 735), (28, 159, 255), -1)

            # Bar 2: Exhaust + Cooling Heat (65%)
            draw_latex(frame, r"\text{Wasted Heat: } 65\%", 555, 815, fontsize=15, color="#FF3366", anchor="mid_left", max_width=400)
            cv2.rectangle(frame, (555, 850), (945, 900), (35, 38, 50), -1)
            cv2.rectangle(frame, (555, 850), (555 + int(390 * 0.65), 900), (102, 51, 255), -1)

            draw_latex(frame, r"\text{Next: Turbocharger?}", 755, 995, fontsize=16, color="#FFE8D6", anchor="center", max_width=420)

        # --- KINETIC ENGLISH CAPTIONS (SAFE ZONE BOTTOM) ---
        cap_box = hud.draw_kinetic_captions(frame, captions=captions, current_time_s=t, accent_color_hex="#FF9F1C")
        if cap_box is not None:
            active_cards.append(cap_box)

        # --- SAVE CAPTURE & RUN VISUAL QA PER SCENE ---
        if f_idx in capture_frame_lookup:
            cap_sid, cap_fname = capture_frame_lookup[f_idx]
            cap_path = capturas_dir / cap_fname
            cv2.imwrite(str(cap_path), frame)
            assert_frame_layout(frame, name=cap_sid, cards=active_cards)
            saved_captures.append(str(cap_path))

        pipe.stdin.write(frame.tobytes())

    pipe.stdin.close()
    ret = pipe.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed with return code {ret}")

    return {
        "output_mp4": str(output_mp4),
        "total_duration_s": total_s,
        "total_frames": total_frames,
        "captures": saved_captures,
        "timeline": timeline,
    }
