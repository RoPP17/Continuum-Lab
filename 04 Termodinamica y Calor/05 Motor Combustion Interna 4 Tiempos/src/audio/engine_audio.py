"""
Continuum Lab - 4-Stroke Engine Reactive Audio Synthesizer
File: src/audio/engine_audio.py

Generates Layer 1 (Physics-Synced Mechanical & Combustion SFX) and Layer 2
(Subtle Cinematic Pulse Bed) synchronized to `timeline.json` scene boundaries
and word-level cues from `ContinuumNarrator`.
"""

from typing import Any, Dict, Tuple
import numpy as np
from scipy.signal import butter, filtfilt


def _bandpass(sig: np.ndarray, sr: int, low: float, high: float) -> np.ndarray:
    nyq = 0.5 * sr
    lo = max(0.001, min(0.95, low / nyq))
    hi = max(lo + 0.01, min(0.98, high / nyq))
    b, a = butter(2, [lo, hi], btype="band")
    return filtfilt(b, a, sig).astype(np.float32)


def _add_whoosh(buf: np.ndarray, sr: int, t_center: float, dur: float = 0.36, amp: float = 0.25, pan: float = 0.0) -> None:
    n = len(buf)
    i0 = max(0, int((t_center - dur * 0.5) * sr))
    i1 = min(n, int((t_center + dur * 0.5) * sr))
    if i1 <= i0 + 8:
        return
    seg_t = np.linspace(-1.0, 1.0, num=i1 - i0, dtype=np.float32)
    env = np.exp(-3.5 * (seg_t ** 2))
    rng = np.random.default_rng(int(t_center * 1000) + 7)
    noise = rng.standard_normal(i1 - i0).astype(np.float32)
    swept = _bandpass(noise, sr, 260.0, 1800.0) * env
    tone = np.sin(2.0 * np.pi * (110.0 + 70.0 * seg_t) * np.linspace(0.0, dur, i1 - i0)) * env * 0.35
    mono = (swept * 0.7 + tone) * amp
    l_gain = np.sqrt(0.5 * (1.0 - pan))
    r_gain = np.sqrt(0.5 * (1.0 + pan))
    buf[i0:i1, 0] += mono * l_gain
    buf[i0:i1, 1] += mono * r_gain


def _add_spark_and_boom(buf: np.ndarray, sr: int, t_spark: float) -> None:
    n = len(buf)
    # 1. Sharp 40kV electric snap
    i0 = max(0, int(t_spark * sr))
    i1 = min(n, int((t_spark + 0.09) * sr))
    if i1 > i0 + 16:
        dt = np.linspace(0.0, (i1 - i0) / float(sr), num=i1 - i0, dtype=np.float32)
        rng = np.random.default_rng(42)
        crack = _bandpass(rng.standard_normal(i1 - i0).astype(np.float32), sr, 1800.0, 7500.0)
        snap = crack * np.exp(-dt / 0.015) * 0.65
        buf[i0:i1, 0] += snap
        buf[i0:i1, 1] += snap

    # 2. Sub-bass combustion punch (60ms after spark)
    b0 = max(0, int((t_spark + 0.05) * sr))
    b1 = min(n, int((t_spark + 0.85) * sr))
    if b1 > b0 + 32:
        dt = np.linspace(0.0, (b1 - b0) / float(sr), num=b1 - b0, dtype=np.float32)
        freq_sweep = 115.0 * np.exp(-dt / 0.09) + 38.0
        phase = 2.0 * np.pi * np.cumsum(freq_sweep) / float(sr)
        sub = np.tanh(np.sin(phase) * 2.1) * np.exp(-dt / 0.22) * 0.85
        rng = np.random.default_rng(99)
        rumble = _bandpass(rng.standard_normal(b1 - b0).astype(np.float32), sr, 80.0, 520.0) * np.exp(-dt / 0.18) * 0.45
        boom = sub + rumble
        buf[b0:b1, 0] += boom
        buf[b0:b1, 1] += boom


def synthesize_engine_audio_layers(timeline: Dict[str, Any], sr: int = 44100) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generates (sfx_stereo, music_stereo) matching the exact Voiceover-First timeline.
    """
    total_s = float(timeline["total_duration_s"])
    n_samples = max(1, int(round(total_s * sr)))
    t = np.linspace(0.0, total_s, num=n_samples, endpoint=False, dtype=np.float32)

    sfx = np.zeros((n_samples, 2), dtype=np.float32)
    scenes = {sc["scene_id"]: sc for sc in timeline["scenes"]}

    # Scene boundary transition whooshes
    for idx, sc in enumerate(timeline["scenes"]):
        if idx > 0:
            pan = -0.35 if (idx % 2 == 1) else 0.35
            _add_whoosh(sfx, sr, float(sc["start_s"]), dur=0.38, amp=0.28, pan=pan)

    # Continuous subtle mechanical engine cadence (~18-28 Hz firing pulse + crank hum)
    engine_pulse_hz = 16.0
    mech_hum = (
        0.10 * np.sin(2.0 * np.pi * 52.0 * t + 0.4 * np.sin(2.0 * np.pi * engine_pulse_hz * t))
        + 0.05 * np.sin(2.0 * np.pi * 104.0 * t)
    )
    # Gate mechanical hum higher in overview & crank scenes
    mech_env = np.full(n_samples, 0.45, dtype=np.float32)
    for sid, gain in (("hook_blueprint", 1.0), ("crank_torque", 0.9), ("exhaust_cycle", 0.85)):
        if sid in scenes:
            s0 = int(scenes[sid]["start_s"] * sr)
            s1 = min(n_samples, int(scenes[sid]["end_s"] * sr))
            mech_env[s0:s1] = gain
    sfx[:, 0] += mech_hum * mech_env
    sfx[:, 1] += mech_hum * mech_env

    # Intake air suction & compression whine in Scene 2
    if "intake_compression" in scenes:
        sc2 = scenes["intake_compression"]
        cues = sc2.get("cues", {})
        t_open = float(cues.get("open_valve", sc2["start_s"] + 0.6))
        t_comp = float(cues.get("start_compress", sc2["start_s"] + 3.2))
        s0 = max(0, int(t_open * sr))
        s1 = min(n_samples, int(min(sc2["end_s"], t_open + 2.2) * sr))
        if s1 > s0 + 32:
            rng = np.random.default_rng(12)
            air = _bandpass(rng.standard_normal(s1 - s0).astype(np.float32), sr, 420.0, 2200.0)
            dt = np.linspace(0.0, 1.0, s1 - s0, dtype=np.float32)
            env = np.sin(np.pi * dt) * 0.24
            sfx[s0:s1, 0] += air * env
            sfx[s0:s1, 1] += air * env
        c0 = max(0, int(t_comp * sr))
        c1 = min(n_samples, int(sc2["end_s"] * sr))
        if c1 > c0 + 32:
            dt = np.linspace(0.0, (c1 - c0) / float(sr), num=c1 - c0, dtype=np.float32)
            f_rise = 120.0 + 180.0 * (dt / max(0.1, dt[-1]))
            whine = np.sin(2.0 * np.pi * np.cumsum(f_rise) / float(sr)) * np.sin(np.pi * dt / max(0.1, dt[-1])) * 0.16
            sfx[c0:c1, 0] += whine
            sfx[c0:c1, 1] += whine

    # Spark snap & explosive power stroke in Scene 3
    if "spark_ignition" in scenes:
        sc3 = scenes["spark_ignition"]
        t_spark = float(sc3.get("cues", {}).get("fire_spark", sc3["start_s"] + 1.1))
        _add_spark_and_boom(sfx, sr, t_spark)

    # Exhaust purge hiss in Scene 5
    if "exhaust_cycle" in scenes:
        sc5 = scenes["exhaust_cycle"]
        t_ex = float(sc5.get("cues", {}).get("open_exhaust", sc5["start_s"] + 0.8))
        e0 = max(0, int(t_ex * sr))
        e1 = min(n_samples, int(min(sc5["end_s"], t_ex + 1.8) * sr))
        if e1 > e0 + 32:
            rng = np.random.default_rng(77)
            hiss = _bandpass(rng.standard_normal(e1 - e0).astype(np.float32), sr, 700.0, 3800.0)
            dt = np.linspace(0.0, (e1 - e0) / float(sr), num=e1 - e0, dtype=np.float32)
            env = np.exp(-dt / 0.45) * 0.30
            sfx[e0:e1, 0] += hiss * env
            sfx[e0:e1, 1] += hiss * env

    # Layer 2: Subtle cinematic ambient harmonic bed (E minor: E2, B2, G3, D4)
    # Pulses gently at 110 BPM (~1.833 Hz) so pauses between narration feel alive
    beat_lfo = 0.65 + 0.35 * np.sin(2.0 * np.pi * 1.833 * t) ** 2
    pad_l = (
        0.35 * np.sin(2.0 * np.pi * 82.41 * t)
        + 0.22 * np.sin(2.0 * np.pi * 123.47 * t)
        + 0.14 * np.sin(2.0 * np.pi * 196.00 * t + 0.25)
    ) * beat_lfo
    pad_r = (
        0.35 * np.sin(2.0 * np.pi * 82.41 * t + 0.10)
        + 0.22 * np.sin(2.0 * np.pi * 123.47 * t - 0.15)
        + 0.14 * np.sin(2.0 * np.pi * 293.66 * t)
    ) * beat_lfo
    # Smooth fade-in and fade-out
    fade_len = min(n_samples // 4, int(0.8 * sr))
    if fade_len > 0:
        ramp = np.linspace(0.0, 1.0, fade_len, dtype=np.float32)
        pad_l[:fade_len] *= ramp
        pad_r[:fade_len] *= ramp
        pad_l[-fade_len:] *= ramp[::-1]
        pad_r[-fade_len:] *= ramp[::-1]

    music = np.stack([pad_l, pad_r], axis=1).astype(np.float32)
    return sfx, music
