"""
Continuum Lab — Liquid Rocket Engine 3-Layer Reactive Audio Synthesizer
File: src/audio/rocket_audio.py

Generates Layer 1 (Saturated Rocket Combustion Sub-Bass Roar, 36,000 RPM Turbopump
Spool Whine & Impeller Shimmer, Cryogenic Cooling Channel Rush, Ignition Shock
Transient, Supersonic Mach Resonance & Stereo Scene Whooshes) and Layer 2
(D-minor / A-minor Aerospace Synth Pad + Cue Celesta Chimes) synced to `timeline.json`.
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
    amp: float = 0.26,
    pan: float = 0.0,
) -> None:
    n = len(buf)
    i0 = max(0, int((t_center - dur * 0.5) * sr))
    i1 = min(n, int((t_center + dur * 0.5) * sr))
    if i1 <= i0 + 16:
        return
    seg_t = np.linspace(-1.0, 1.0, num=i1 - i0, dtype=np.float32)
    env = np.exp(-3.6 * (seg_t ** 2))
    rng = np.random.default_rng(int(t_center * 1000) + 46)
    noise = rng.standard_normal(i1 - i0).astype(np.float32)
    swept = _bandpass(noise, sr, 280.0, 3200.0) * env
    tone = np.sin(2.0 * np.pi * (140.0 + 135.0 * seg_t) * np.linspace(0.0, dur, i1 - i0)) * env * 0.22
    mono = (swept * 0.76 + tone) * amp
    buf[i0:i1, 0] += mono * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += mono * math.sqrt(0.5 * (1.0 + pan))


def _add_rocket_roar(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    t_end: float,
    amp: float = 0.34,
    rumble_hz: float = 48.0,
) -> None:
    """Deep saturated rocket combustion sub-bass roar (38-85 Hz) + supersonic crackle."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int(t_end * sr))
    if i1 <= i0 + 64:
        return
    n_seg = i1 - i0
    u = np.linspace(0.0, 1.0, num=n_seg, dtype=np.float32)
    t_seg = np.linspace(0.0, n_seg / float(sr), num=n_seg, dtype=np.float32)
    rng = np.random.default_rng(int(t_start * 100) + 461)

    # Sub-bass rumble (38-85 Hz) modulated by turbulent low-frequency flutter
    f_mod = rumble_hz + 14.0 * np.sin(2.0 * np.pi * 2.3 * t_seg) + 8.0 * np.sin(2.0 * np.pi * 6.7 * t_seg)
    phase = 2.0 * np.pi * np.cumsum(f_mod.astype(np.float64)) / float(sr)
    sub_bass = np.tanh(
        1.9 * (0.55 * np.sin(phase) + 0.30 * np.sin(1.5 * phase + 0.4) + 0.15 * np.sin(0.75 * phase))
    ).astype(np.float32)

    raw_noise = rng.standard_normal(n_seg).astype(np.float32)
    roar_mid = _bandpass(raw_noise, sr, 95.0, 720.0)
    crackle_hi = _bandpass(raw_noise, sr, 1800.0, 5800.0) * (0.45 + 0.55 * (np.abs(roar_mid) > 0.35))

    fade = np.minimum(1.0, u / 0.08) * np.minimum(1.0, (1.0 - u) / 0.08)
    left = (0.52 * sub_bass + 0.34 * roar_mid + 0.14 * crackle_hi) * fade * amp
    right = (0.52 * sub_bass + 0.34 * np.roll(roar_mid, 11) + 0.14 * np.roll(crackle_hi, -7)) * fade * amp
    buf[i0:i1, 0] += left
    buf[i0:i1, 1] += right


def _add_turbopump_spool_whine(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    t_end: float,
    amp: float = 0.25,
) -> None:
    """36,000 RPM turbopump harmonic spool whine (600 Hz shaft + 3.6 kHz impeller blades)."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int(t_end * sr))
    if i1 <= i0 + 64:
        return
    n_seg = i1 - i0
    u = np.linspace(0.0, 1.0, num=n_seg, dtype=np.float64)
    s_u = 0.5 * (1.0 - np.cos(np.pi * u))
    rpm_t = 18000.0 + 18000.0 * s_u
    f_shaft = rpm_t / 60.0        # Ramps 300 Hz -> 600 Hz (36,000 RPM)
    f_blade = f_shaft * 6.0       # 6-vane impeller blade-passing (1.8 kHz -> 3.6 kHz)

    ph_shaft = 2.0 * np.pi * np.cumsum(f_shaft) / float(sr)
    ph_blade = 2.0 * np.pi * np.cumsum(f_blade) / float(sr)
    tone = (
        0.52 * np.sin(ph_shaft)
        + 0.24 * np.sin(2.0 * ph_shaft + 0.3)
        + 0.22 * np.sin(ph_blade)
        + 0.10 * np.sin(1.5 * ph_blade)
    ).astype(np.float32)

    rng = np.random.default_rng(462)
    flow_noise = _bandpass(rng.standard_normal(n_seg).astype(np.float32), sr, 800.0, 4200.0) * 0.24
    fade = np.minimum(1.0, u.astype(np.float32) / 0.10) * np.minimum(1.0, (1.0 - u.astype(np.float32)) / 0.10)
    mono = (np.tanh(tone * 1.2) * 0.72 + flow_noise) * fade * amp
    buf[i0:i1, 0] += mono * 0.96
    buf[i0:i1, 1] += mono * 1.04


def _add_cryo_cooling_rush(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    t_end: float,
    amp: float = 0.26,
) -> None:
    """Supercritical cryogenic fluid rush & thermal boundary hiss in cooling channels."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int(t_end * sr))
    if i1 <= i0 + 64:
        return
    n_seg = i1 - i0
    u = np.linspace(0.0, 1.0, num=n_seg, dtype=np.float32)
    rng = np.random.default_rng(463)
    raw = rng.standard_normal(n_seg).astype(np.float32)
    cryo_hiss = _bandpass(raw, sr, 2200.0, 6800.0)
    fluid_body = _bandpass(raw, sr, 240.0, 950.0)
    mod = 0.72 + 0.28 * np.sin(2.0 * np.pi * 2.8 * u)
    fade = np.minimum(1.0, u / 0.10) * np.minimum(1.0, (1.0 - u) / 0.10)
    left = (cryo_hiss * 0.56 + fluid_body * 0.44) * mod * fade * amp
    right = (np.roll(cryo_hiss, 9) * 0.56 + fluid_body * 0.44) * mod * fade * amp
    buf[i0:i1, 0] += left
    buf[i0:i1, 1] += right


def _add_ignition_shock_transient(buf: np.ndarray, sr: int, t_hit: float, amp: float = 0.58) -> None:
    """Dual propellant injector collision + hard-start combustion shock transient."""
    i0 = max(0, int(t_hit * sr))
    i1 = min(len(buf), int((t_hit + 0.65) * sr))
    if i1 <= i0 + 64:
        return
    dt = np.linspace(0.0, (i1 - i0) / float(sr), num=i1 - i0, dtype=np.float32)
    rng = np.random.default_rng(int(t_hit * 1000) + 464)
    burst = _bandpass(rng.standard_normal(i1 - i0).astype(np.float32), sr, 1400.0, 6400.0)
    burst_env = np.exp(-dt / 0.025)

    freq_sweep = 145.0 * np.exp(-dt / 0.075) + 42.0
    phase = 2.0 * np.pi * np.cumsum(freq_sweep) / float(sr)
    boom = np.tanh(np.sin(phase) * 2.2) * np.exp(-dt / 0.22) * 0.85

    sig = (burst * burst_env * 0.48 + boom) * amp
    buf[i0:i1, 0] += sig * 0.97
    buf[i0:i1, 1] += sig * 1.03


def _add_celesta_chime(buf: np.ndarray, sr: int, t_hit: float, freq_hz: float = 880.0, amp: float = 0.14) -> None:
    """Crisp crystalline harmonic chime emphasizing physical transition cues."""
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


def synthesize_rocket_audio_layers(timeline: Dict[str, Any], sr: int = 44100) -> Tuple[np.ndarray, np.ndarray]:
    """Synthesizes (sfx_stereo, music_stereo) synchronized to the Liquid Rocket timeline."""
    total_s = float(timeline["total_duration_s"])
    n_samples = max(1, int(round(total_s * sr)))
    t = np.linspace(0.0, total_s, num=n_samples, endpoint=False, dtype=np.float32)

    sfx = np.zeros((n_samples, 2), dtype=np.float32)
    scenes = {sc["scene_id"]: sc for sc in timeline["scenes"]}

    # Scene cut stereo whooshes
    for idx, sc in enumerate(timeline["scenes"]):
        if idx > 0:
            pan = -0.35 if (idx % 2 == 1) else 0.35
            _add_whoosh(sfx, sr, float(sc["start_s"]), dur=0.36, amp=0.25, pan=pan)

    if "01_hook_paradox" in scenes:
        sc = scenes["01_hook_paradox"]
        _add_rocket_roar(sfx, sr, float(sc["start_s"]) + 0.05, float(sc["end_s"]), amp=0.34, rumble_hz=46.0)
        t_cue = float(sc.get("cues", {}).get("flame_cue", float(sc["start_s"]) + 1.4))
        _add_ignition_shock_transient(sfx, sr, t_cue, amp=0.45)

    if "02_turbopump_heart" in scenes:
        sc = scenes["02_turbopump_heart"]
        _add_turbopump_spool_whine(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), amp=0.26)
        t_cue = float(sc.get("cues", {}).get("pump_cue", float(sc["start_s"]) + 2.0))
        _add_celesta_chime(sfx, sr, t_cue, freq_hz=880.0, amp=0.14)

    if "03_regen_cooling_wall" in scenes:
        sc = scenes["03_regen_cooling_wall"]
        _add_cryo_cooling_rush(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), amp=0.28)
        t_cue = float(sc.get("cues", {}).get("coolant_cue", float(sc["start_s"]) + 2.2))
        _add_celesta_chime(sfx, sr, t_cue, freq_hz=1046.5, amp=0.13)

    if "04_injector_combustion" in scenes:
        sc = scenes["04_injector_combustion"]
        t_ign = float(sc.get("cues", {}).get("ignite_cue", float(sc["start_s"]) + 2.4))
        _add_cryo_cooling_rush(sfx, sr, float(sc["start_s"]), min(float(sc["end_s"]), t_ign), amp=0.18)
        _add_ignition_shock_transient(sfx, sr, t_ign, amp=0.58)
        _add_rocket_roar(sfx, sr, t_ign, float(sc["end_s"]), amp=0.32, rumble_hz=52.0)

    if "05_delaval_throat_mach" in scenes:
        sc = scenes["05_delaval_throat_mach"]
        _add_rocket_roar(sfx, sr, float(sc["start_s"]), float(sc["end_s"]), amp=0.36, rumble_hz=58.0)
        t_mach = float(sc.get("cues", {}).get("mach_cue", float(sc["start_s"]) + 2.4))
        _add_celesta_chime(sfx, sr, t_mach, freq_hz=1174.66, amp=0.14)

    if "06_isp_cta" in scenes:
        sc = scenes["06_isp_cta"]
        _add_rocket_roar(sfx, sr, float(sc["start_s"]), max(float(sc["start_s"]) + 0.5, float(sc["end_s"]) - 0.30), amp=0.32, rumble_hz=48.0)
        t_cta = float(sc.get("cues", {}).get("thrust_cue", float(sc["start_s"]) + 0.8))
        _add_celesta_chime(sfx, sr, t_cta, freq_hz=659.25, amp=0.14)

    # Layer 2: Deep D-minor / A-minor aerospace atmospheric synth pad + subtle cue chimes
    f_root = 73.42    # D2
    f_fifth = 110.00  # A2
    f_min3 = 174.61   # F3
    f_ninth = 329.63  # E4
    pad_l = (
        0.34 * np.sin(2.0 * np.pi * f_root * t)
        + 0.24 * np.sin(2.0 * np.pi * f_fifth * t + 0.32)
        + 0.14 * np.sin(2.0 * np.pi * f_min3 * t + 0.18 * np.sin(2.0 * np.pi * 0.22 * t))
        + 0.08 * np.sin(2.0 * np.pi * f_ninth * t + 0.14 * np.cos(2.0 * np.pi * 0.18 * t))
    )
    pad_r = (
        0.34 * np.sin(2.0 * np.pi * f_root * t + 0.24)
        + 0.24 * np.sin(2.0 * np.pi * f_fifth * t + 0.68)
        + 0.14 * np.sin(2.0 * np.pi * f_min3 * t + 0.18 * np.cos(2.0 * np.pi * 0.22 * t))
        + 0.08 * np.sin(2.0 * np.pi * f_ninth * t + 0.14 * np.sin(2.0 * np.pi * 0.18 * t))
    )
    pulse_lfo = 0.74 + 0.26 * np.sin(2.0 * np.pi * 1.45 * t)
    fade = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (total_s - t) / 0.45)
    music = np.stack([pad_l, pad_r], axis=1).astype(np.float32) * (pulse_lfo * fade)[:, None] * 0.25

    for idx, sc in enumerate(timeline["scenes"]):
        if idx > 0:
            _add_celesta_chime(music, sr, float(sc["start_s"]) + 0.04, freq_hz=587.33 if idx % 2 else 659.25, amp=0.07)

    # Guarantee strict finite bounds [-0.95, 0.95]
    sfx = np.clip(np.nan_to_num(sfx, nan=0.0, posinf=0.95, neginf=-0.95), -0.95, 0.95).astype(np.float32)
    music = np.clip(np.nan_to_num(music, nan=0.0, posinf=0.95, neginf=-0.95), -0.95, 0.95).astype(np.float32)
    return sfx, music
