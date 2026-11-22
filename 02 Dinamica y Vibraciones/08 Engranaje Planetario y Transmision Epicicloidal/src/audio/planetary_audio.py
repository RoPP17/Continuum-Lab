"""
Continuum Lab — Planetary Gearset 3-Layer Reactive Audio Synthesizer
File: src/audio/planetary_audio.py

Generates Layer 1 (Gear-Mesh Harmonic Whine tracking mode speeds, Hydraulic
Brake-Band Lock/Clank Transients, Involute Tooth-Mesh Clicks, e-CVT Glissando
& Stereo Scene Whooshes) and Layer 2 (Industrial E-Minor Synth Pad + Cue Celesta
Chimes) synced strictly to `timeline.json`.
"""

import math
from typing import Any, Dict, Tuple

import numpy as np
from scipy.signal import butter, filtfilt


def _bandpass(sig: np.ndarray, sr: int, low: float, high: float) -> np.ndarray:
    nyq = 0.5 * sr
    lo = max(0.001, min(0.95, low / nyq))
    hi = max(lo + 0.01, min(0.98, high / nyq))
    b, a = butter(2, [lo, hi], btype="band")
    return filtfilt(b, a, sig).astype(np.float32)


def _add_whoosh(
    buf: np.ndarray,
    sr: int,
    t_center: float,
    dur: float = 0.36,
    amp: float = 0.24,
    pan: float = 0.0,
) -> None:
    n = len(buf)
    i0 = max(0, int((t_center - dur * 0.5) * sr))
    i1 = min(n, int((t_center + dur * 0.5) * sr))
    if i1 <= i0 + 16:
        return
    seg_t = np.linspace(-1.0, 1.0, num=i1 - i0, dtype=np.float32)
    env = np.exp(-3.6 * (seg_t ** 2))
    rng = np.random.default_rng(int(t_center * 1000) + 47)
    noise = rng.standard_normal(i1 - i0).astype(np.float32)
    swept = _bandpass(noise, sr, 260.0, 2900.0) * env
    tone = np.sin(2.0 * np.pi * (130.0 + 115.0 * seg_t) * np.linspace(0.0, dur, i1 - i0)) * env * 0.22
    mono = (swept * 0.76 + tone) * amp
    buf[i0:i1, 0] += mono * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += mono * math.sqrt(0.5 * (1.0 + pan))


def _add_gear_mesh_whine(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    t_end: float,
    f_start_hz: float,
    f_end_hz: float,
    amp: float = 0.22,
    sub_bass_hz: float = 55.0,
) -> None:
    """Harmonic planetary gear-mesh whine (fundamental + 2x/3x planet-pass sidebands) + sub-bass."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int(t_end * sr))
    if i1 <= i0 + 64:
        return
    n_seg = i1 - i0
    u = np.linspace(0.0, 1.0, num=n_seg, dtype=np.float64)
    s_u = 0.5 * (1.0 - np.cos(np.pi * u))
    f_inst = f_start_hz + (f_end_hz - f_start_hz) * s_u
    ph = 2.0 * np.pi * np.cumsum(f_inst) / float(sr)

    t_seg = np.linspace(0.0, n_seg / float(sr), num=n_seg, dtype=np.float32)
    whine = (
        0.48 * np.sin(ph)
        + 0.24 * np.sin(2.0 * ph + 0.35)
        + 0.14 * np.sin(3.0 * ph + 0.7)
        + 0.14 * np.sin(0.5 * ph)
    ).astype(np.float32)

    sub = np.tanh(1.6 * np.sin(2.0 * np.pi * sub_bass_hz * t_seg)).astype(np.float32)

    rng = np.random.default_rng(int(t_start * 100) + 471)
    mech_bed = _bandpass(rng.standard_normal(n_seg).astype(np.float32), sr, 350.0, 2600.0) * 0.25

    u32 = u.astype(np.float32)
    fade = np.minimum(1.0, u32 / 0.08) * np.minimum(1.0, (1.0 - u32) / 0.08)
    left = (np.tanh(whine * 1.15) * 0.52 + sub * 0.34 + mech_bed) * fade * amp
    right = (np.tanh(whine * 1.15) * 0.52 + sub * 0.34 + np.roll(mech_bed, 9)) * fade * amp
    buf[i0:i1, 0] += left
    buf[i0:i1, 1] += right


def _add_brake_lock_clank(buf: np.ndarray, sr: int, t_hit: float, amp: float = 0.52) -> None:
    """Crisp hydraulic brake-band metallic clank + 62 Hz sub-bass lock impact (< 4 ms attack)."""
    i0 = max(0, int(t_hit * sr))
    i1 = min(len(buf), int((t_hit + 0.55) * sr))
    if i1 <= i0 + 64:
        return
    dt = np.linspace(0.0, (i1 - i0) / float(sr), num=i1 - i0, dtype=np.float32)
    rng = np.random.default_rng(int(t_hit * 1000) + 472)

    click = _bandpass(rng.standard_normal(i1 - i0).astype(np.float32), sr, 1200.0, 5600.0) * np.exp(-dt / 0.018)
    ring_modes = (
        0.50 * np.sin(2.0 * np.pi * 420.0 * dt) * np.exp(-dt / 0.075)
        + 0.35 * np.sin(2.0 * np.pi * 1180.0 * dt) * np.exp(-dt / 0.045)
        + 0.20 * np.sin(2.0 * np.pi * 2460.0 * dt) * np.exp(-dt / 0.025)
    )
    thud = np.tanh(np.sin(2.0 * np.pi * (120.0 * np.exp(-dt / 0.055) + 52.0) * dt) * 2.1) * np.exp(-dt / 0.14)

    sig = (click * 0.45 + ring_modes * 0.45 + thud * 0.72) * amp
    buf[i0:i1, 0] += sig * 0.96
    buf[i0:i1, 1] += sig * 1.04


def _add_involute_mesh_clicks(buf: np.ndarray, sr: int, t_start: float, t_end: float, amp: float = 0.18) -> None:
    """Crisp rhythmic micro-ticks symbolizing individual involute tooth engagement along Line of Action."""
    t_cur = t_start + 0.14
    step = 0.165
    idx = 0
    while t_cur < t_end - 0.15:
        i0 = max(0, int(t_cur * sr))
        i1 = min(len(buf), int((t_cur + 0.045) * sr))
        if i1 > i0 + 8:
            dt = np.linspace(0.0, (i1 - i0) / float(sr), num=i1 - i0, dtype=np.float32)
            freq = 1650.0 + (idx % 3) * 220.0
            tick = np.sin(2.0 * np.pi * freq * dt) * np.exp(-dt / 0.008) * amp
            pan = -0.25 if idx % 2 == 0 else 0.25
            buf[i0:i1, 0] += tick * math.sqrt(0.5 * (1.0 - pan))
            buf[i0:i1, 1] += tick * math.sqrt(0.5 * (1.0 + pan))
        t_cur += step
        idx += 1


def _add_celesta_chime(buf: np.ndarray, sr: int, t_hit: float, freq_hz: float = 880.0, amp: float = 0.13) -> None:
    i0 = max(0, int(t_hit * sr))
    i1 = min(len(buf), int((t_hit + 0.85) * sr))
    if i1 <= i0 + 32:
        return
    dt = np.linspace(0.0, (i1 - i0) / float(sr), num=i1 - i0, dtype=np.float32)
    env = np.exp(-dt / 0.24) * (1.0 - np.exp(-dt / 0.004))
    tone = (
        0.65 * np.sin(2.0 * np.pi * freq_hz * dt)
        + 0.25 * np.sin(2.0 * np.pi * (2.0 * freq_hz) * dt) * np.exp(-dt / 0.14)
        + 0.10 * np.sin(2.0 * np.pi * (3.0 * freq_hz) * dt) * np.exp(-dt / 0.08)
    ) * env * amp
    buf[i0:i1, 0] += tone * 0.95
    buf[i0:i1, 1] += tone * 1.05


def synthesize_planetary_audio_layers(timeline: Dict[str, Any], sr: int = 44100) -> Tuple[np.ndarray, np.ndarray]:
    """Synthesizes (sfx_stereo, music_stereo) synchronized to the Planetary Gearset timeline."""
    total_s = float(timeline["total_duration_s"])
    n_samples = max(1, int(round(total_s * sr)))
    t = np.linspace(0.0, total_s, num=n_samples, endpoint=False, dtype=np.float32)

    sfx = np.zeros((n_samples, 2), dtype=np.float32)
    scenes = {sc["scene_id"]: sc for sc in timeline["scenes"]}

    for idx, sc in enumerate(timeline["scenes"]):
        if idx > 0:
            pan = -0.35 if (idx % 2 == 1) else 0.35
            _add_whoosh(sfx, sr, float(sc["start_s"]), dur=0.35, amp=0.24, pan=pan)

    if "01_hook_paradox" in scenes:
        sc = scenes["01_hook_paradox"]
        _add_gear_mesh_whine(sfx, sr, float(sc["start_s"]) + 0.04, float(sc["end_s"]), 220.0, 340.0, amp=0.22, sub_bass_hz=55.0)
        t_bw = float(sc.get("cues", {}).get("backward_cue", float(sc["start_s"]) + 2.2))
        _add_brake_lock_clank(sfx, sr, t_bw, amp=0.38)

    if "02_underdrive_torque" in scenes:
        sc = scenes["02_underdrive_torque"]
        t_lock = float(sc.get("cues", {}).get("lock_cue", float(sc["start_s"]) + 0.15))
        _add_brake_lock_clank(sfx, sr, t_lock, amp=0.52)
        _add_gear_mesh_whine(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), 280.0, 260.0, amp=0.24, sub_bass_hz=48.0)
        t_tq = float(sc.get("cues", {}).get("torque_cue", float(sc["start_s"]) + 4.5))
        _add_celesta_chime(sfx, sr, t_tq, freq_hz=783.99, amp=0.14)

    if "03_overdrive_reverse" in scenes:
        sc = scenes["03_overdrive_reverse"]
        t_swap = float(sc.get("cues", {}).get("swap_cue", float(sc["start_s"]) + 0.25))
        t_rev = float(sc.get("cues", {}).get("reverse_cue", float(sc["start_s"]) + 3.8))
        _add_brake_lock_clank(sfx, sr, t_swap, amp=0.45)
        _add_gear_mesh_whine(sfx, sr, float(sc["start_s"]), max(float(sc["start_s"]) + 0.4, t_rev), 340.0, 560.0, amp=0.24, sub_bass_hz=62.0)
        _add_brake_lock_clank(sfx, sr, t_rev, amp=0.54)
        _add_gear_mesh_whine(sfx, sr, t_rev, float(sc["end_s"]), 480.0, 230.0, amp=0.24, sub_bass_hz=44.0)

    if "04_macro_involute_load" in scenes:
        sc = scenes["04_macro_involute_load"]
        _add_gear_mesh_whine(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), 210.0, 210.0, amp=0.16, sub_bass_hz=52.0)
        _add_involute_mesh_clicks(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), amp=0.18)
        t_zero = float(sc.get("cues", {}).get("cancel_cue", float(sc["start_s"]) + 4.2))
        _add_celesta_chime(sfx, sr, t_zero, freq_hz=1046.50, amp=0.15)

    if "05_hybrid_power_split" in scenes:
        sc = scenes["05_hybrid_power_split"]
        t_unl = float(sc.get("cues", {}).get("unlock_cue", float(sc["start_s"]) + 0.2))
        _add_brake_lock_clank(sfx, sr, t_unl, amp=0.34)
        _add_gear_mesh_whine(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), 240.0, 540.0, amp=0.24, sub_bass_hz=58.0)
        t_inf = float(sc.get("cues", {}).get("infinite_cue", float(sc["start_s"]) + 4.8))
        _add_celesta_chime(sfx, sr, t_inf, freq_hz=987.77, amp=0.14)

    if "06_payoff_cta" in scenes:
        sc = scenes["06_payoff_cta"]
        _add_gear_mesh_whine(sfx, sr, float(sc["start_s"]), max(float(sc["start_s"]) + 0.5, float(sc["end_s"]) - 0.3), 320.0, 380.0, amp=0.20, sub_bass_hz=55.0)
        t_ev = float(sc.get("cues", {}).get("ev_cue", float(sc["start_s"]) + 2.5))
        _add_celesta_chime(sfx, sr, t_ev, freq_hz=659.25, amp=0.15)

    # Layer 2: Precision industrial E-minor atmospheric pad (E2, B2, G3, F#4)
    f_root = 82.41    # E2
    f_fifth = 123.47  # B2
    f_min3 = 196.00   # G3
    f_ninth = 369.99  # F#4
    pad_l = (
        0.34 * np.sin(2.0 * np.pi * f_root * t)
        + 0.24 * np.sin(2.0 * np.pi * f_fifth * t + 0.28)
        + 0.14 * np.sin(2.0 * np.pi * f_min3 * t + 0.16 * np.sin(2.0 * np.pi * 0.24 * t))
        + 0.08 * np.sin(2.0 * np.pi * f_ninth * t + 0.12 * np.cos(2.0 * np.pi * 0.19 * t))
    )
    pad_r = (
        0.34 * np.sin(2.0 * np.pi * f_root * t + 0.22)
        + 0.24 * np.sin(2.0 * np.pi * f_fifth * t + 0.64)
        + 0.14 * np.sin(2.0 * np.pi * f_min3 * t + 0.16 * np.cos(2.0 * np.pi * 0.24 * t))
        + 0.08 * np.sin(2.0 * np.pi * f_ninth * t + 0.12 * np.sin(2.0 * np.pi * 0.19 * t))
    )
    pulse_lfo = 0.76 + 0.24 * np.sin(2.0 * np.pi * 1.60 * t)
    fade = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (total_s - t) / 0.45)
    music = np.stack([pad_l, pad_r], axis=1).astype(np.float32) * (pulse_lfo * fade)[:, None] * 0.24

    for idx, sc in enumerate(timeline["scenes"]):
        if idx > 0:
            _add_celesta_chime(music, sr, float(sc["start_s"]) + 0.04, freq_hz=659.25 if idx % 2 else 783.99, amp=0.07)

    sfx = np.clip(np.nan_to_num(sfx, nan=0.0, posinf=0.95, neginf=-0.95), -0.95, 0.95).astype(np.float32)
    music = np.clip(np.nan_to_num(music, nan=0.0, posinf=0.95, neginf=-0.95), -0.95, 0.95).astype(np.float32)
    return sfx, music
