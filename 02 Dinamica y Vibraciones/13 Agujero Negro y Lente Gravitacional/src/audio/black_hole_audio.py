"""
Continuum Lab — Black Hole Gravitational Lensing & Photon Rings
File: src/audio/black_hole_audio.py

Procedural 3-Layer Interstellar-Inspired Soundscape (44.1 kHz Stereo):
  - Layer 2 (Music Bed): Warm cosmic pipe-organ / synth pad progression
    (Am9 -> Fmaj7 -> Dm9 -> Esus4/E) with subtle stereo detune and breathing LFO,
    tailored for clean sidechain ducking under English narration.
  - Layer 1 (Physical SFX):
      * Deep gravitational sub-bass drone (42-60 Hz with np.tanh warmth) modulated
        by live spacetime intensity curve.
      * Smooth stereo band-passed transition whooshes at scene cuts and during
        Scene 5's 2.5x macro zoom.
      * Crystalline harmonic bells/chimes on key narrative beats (opening reveal,
        photon-sphere capture sweeps, Doppler ignition swell, Einstein ring lock-in,
        and closing cosmic chord bloom).
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

import numpy as np
from scipy.signal import butter, sosfiltfilt


def _stereo_pan(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """Constant-power stereo panning with pan in [-1, 1]."""
    p = float(np.clip(pan, -1.0, 1.0))
    theta = (p + 1.0) * 0.25 * np.pi
    return np.stack([mono * np.cos(theta), mono * np.sin(theta)], axis=1).astype(np.float32)


def _add_whoosh(
    buf: np.ndarray,
    t_center_s: float,
    dur_s: float,
    sr: int,
    amp: float,
    pan_dir: float = 1.0,
    low_hz: float = 180.0,
    high_hz: float = 1650.0,
) -> None:
    """Adds a smooth band-passed noise transition whoosh centered at `t_center_s`."""
    n_tot = len(buf)
    n_seg = max(128, int(dur_s * sr))
    i0 = max(0, int((t_center_s - 0.5 * dur_s) * sr))
    i1 = min(n_tot, i0 + n_seg)
    if i1 <= i0 + 32:
        return
    seg_len = i1 - i0
    rng = np.random.default_rng(int(round(t_center_s * 1000)) + 1915)
    noise = rng.normal(0.0, 1.0, size=seg_len).astype(np.float32)

    nyq = 0.5 * sr
    sos = butter(2, [low_hz / nyq, min(high_hz, nyq * 0.9) / nyq], btype="band", output="sos")
    filtered = sosfiltfilt(sos, noise).astype(np.float32)

    t_norm = np.linspace(0.0, 1.0, seg_len, dtype=np.float32)
    env = np.maximum(0.0, np.sin(np.pi * t_norm)) ** 1.75
    pan_curve = np.linspace(-0.60 * pan_dir, 0.60 * pan_dir, seg_len, dtype=np.float32)
    theta = (pan_curve + 1.0) * 0.25 * np.pi

    wave = filtered * env * amp
    buf[i0:i1, 0] += wave * np.cos(theta)
    buf[i0:i1, 1] += wave * np.sin(theta)


def _add_bell(
    buf: np.ndarray,
    t_start_s: float,
    freq_hz: float,
    dur_s: float,
    sr: int,
    amp: float,
    pan: float = 0.0,
) -> None:
    """Adds a warm crystalline harmonic bell / cosmic chime."""
    n_tot = len(buf)
    i0 = max(0, int(t_start_s * sr))
    n_seg = min(n_tot - i0, int(dur_s * sr))
    if n_seg <= 32:
        return
    t = np.arange(n_seg, dtype=np.float32) / float(sr)
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / max(0.09, dur_s * 0.30))
    tone = (
        0.68 * np.sin(2.0 * np.pi * freq_hz * t)
        + 0.22 * np.sin(2.0 * np.pi * (2.0 * freq_hz) * t) * np.exp(-t * 5.5)
        + 0.10 * np.sin(2.0 * np.pi * (3.0 * freq_hz) * t) * np.exp(-t * 9.5)
    )
    buf[i0 : i0 + n_seg] += _stereo_pan(tone * env * amp, pan=pan)


def _add_swell(
    buf: np.ndarray,
    t_start_s: float,
    dur_s: float,
    f0_hz: float,
    f1_hz: float,
    sr: int,
    amp: float,
) -> None:
    """Adds a rising relativistic plasma/Doppler harmonic swell."""
    n_tot = len(buf)
    i0 = max(0, int(t_start_s * sr))
    n_seg = min(n_tot - i0, int(dur_s * sr))
    if n_seg <= 64:
        return
    u = np.linspace(0.0, 1.0, n_seg, dtype=np.float32)
    freq = f0_hz + (f1_hz - f0_hz) * (u ** 1.4)
    phase = 2.0 * np.pi * np.cumsum(freq) / float(sr)
    env = np.sin(np.pi * u) ** 1.3
    wave = np.tanh(1.2 * (np.sin(phase) + 0.35 * np.sin(2.0 * phase))) * env * amp
    buf[i0 : i0 + n_seg, 0] += wave
    buf[i0 : i0 + n_seg, 1] += wave


def synthesize_black_hole_soundscape(
    timeline: Dict[str, Any],
    intensity_curve: np.ndarray,
    sr: int = 44100,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generates (sfx_stereo, music_stereo) matching `timeline["total_duration_s"]`.
    """
    total_s = float(timeline["total_duration_s"])
    n_samples = max(1, int(round(total_s * sr)))
    t = np.arange(n_samples, dtype=np.float32) / float(sr)

    scenes = {sc["scene_id"]: sc for sc in timeline.get("scenes", [])}

    # --- Layer 2: Interstellar-Inspired Cosmic Organ / Synth Pad (Am9 -> Fmaj7 -> Dm9 -> Esus4/E) ---
    music = np.zeros((n_samples, 2), dtype=np.float32)
    chords = [
        [110.00, 164.81, 220.00, 261.63, 329.63, 493.88],  # Am9
        [87.31, 130.81, 174.61, 220.00, 261.63, 329.63],   # Fmaj7
        [73.42, 146.83, 220.00, 261.63, 329.63, 349.23],   # Dm9
        [82.41, 123.47, 164.81, 220.00, 246.94, 329.63],   # Esus4/E
    ]
    n_chords = len(chords)
    chord_dur = total_s / float(n_chords)
    lfo = 0.74 + 0.26 * np.sin(2.0 * np.pi * 0.12 * t)

    for idx, freqs in enumerate(chords):
        c_start = idx * chord_dur
        c_end = (idx + 1) * chord_dur
        fade = min(1.8, 0.35 * chord_dur)
        w_in = np.clip((t - c_start) / fade, 0.0, 1.0)
        w_out = np.clip((c_end - t) / fade, 0.0, 1.0)
        env = (w_in * w_out) ** 1.35

        pad_l = np.zeros(n_samples, dtype=np.float32)
        pad_r = np.zeros(n_samples, dtype=np.float32)
        for j, f0 in enumerate(freqs):
            det = 1.0 + 0.0024 * ((j % 2) * 2 - 1)
            ph = 0.41 * j
            # Pipe-organ warmth: fundamental + subtle 2nd & 3rd harmonics
            vl = (
                np.sin(2.0 * np.pi * f0 * t + ph)
                + 0.22 * np.sin(4.0 * np.pi * f0 * t + ph)
                + 0.08 * np.sin(6.0 * np.pi * f0 * t + ph)
            )
            vr = (
                np.sin(2.0 * np.pi * (f0 * det) * t + ph + 0.35)
                + 0.22 * np.sin(4.0 * np.pi * (f0 * det) * t)
                + 0.08 * np.sin(6.0 * np.pi * (f0 * det) * t)
            )
            pan_w = 0.32 + 0.68 * (j / max(1, len(freqs) - 1))
            pad_l += vl * (1.1 - 0.4 * pan_w)
            pad_r += vr * (0.7 + 0.4 * pan_w)

        music[:, 0] += pad_l * env * lfo * 0.075
        music[:, 1] += pad_r * env * lfo * 0.075

    master_env = np.clip(t / 0.8, 0.0, 1.0) * np.clip((total_s - t) / 1.2, 0.0, 1.0)
    music *= master_env[:, None]

    # --- Layer 1: Gravitational Sub-Bass Drone, Whooshes & Photon-Sphere Chimes ---
    sfx = np.zeros((n_samples, 2), dtype=np.float32)

    if len(intensity_curve) > 1:
        e_norm = np.asarray(intensity_curve, dtype=np.float32)
        e_max = float(np.max(e_norm))
        if e_max > 1e-6:
            e_norm = e_norm / e_max
        e_audio = np.interp(
            np.linspace(0.0, len(e_norm) - 1, n_samples, dtype=np.float32),
            np.arange(len(e_norm), dtype=np.float32),
            e_norm,
        )
    else:
        e_audio = np.ones(n_samples, dtype=np.float32) * 0.5

    sub_freq = 42.0 + 18.0 * e_audio
    sub_phase = 2.0 * np.pi * np.cumsum(sub_freq) / float(sr)
    sub_wave = np.tanh(1.45 * np.sin(sub_phase)) * (0.09 + 0.16 * e_audio) * master_env
    sfx[:, 0] += sub_wave
    sfx[:, 1] += sub_wave

    # Scene cut whooshes
    scene_list = timeline.get("scenes", [])
    for idx, sc in enumerate(scene_list):
        if idx > 0:
            _add_whoosh(
                sfx,
                float(sc["start_s"]),
                dur_s=0.70,
                sr=sr,
                amp=0.22,
                pan_dir=1.0 if idx % 2 else -1.0,
            )

    # Scene 1: Opening reveal chimes (A4, E5)
    if "scene_01_hook_see_the_back" in scenes:
        s1 = float(scenes["scene_01_hook_see_the_back"]["start_s"])
        _add_bell(sfx, s1 + 0.08, 440.00, 1.8, sr, 0.18, pan=-0.25)
        _add_bell(sfx, s1 + 0.34, 659.25, 1.8, sr, 0.16, pan=0.25)

    # Scene 2: Flat vs Curved transition accent
    if "scene_02_flat_vs_curved" in scenes:
        s2 = scenes["scene_02_flat_vs_curved"]
        s2_t = float(s2["start_s"]) + 0.48 * float(s2["duration_s"])
        _add_whoosh(sfx, s2_t, dur_s=0.85, sr=sr, amp=0.18, pan_dir=-0.7)
        _add_bell(sfx, s2_t, 523.25, 1.4, sr, 0.15, pan=0.0)

    # Scene 3: Photon-sphere capture sweeps
    if "scene_03_shadow_paradox" in scenes:
        s3 = scenes["scene_03_shadow_paradox"]
        s3_start = float(s3["start_s"])
        s3_dur = float(s3["duration_s"])
        _add_bell(sfx, s3_start + 0.25 * s3_dur, 587.33, 1.5, sr, 0.18, pan=-0.35)
        _add_bell(sfx, s3_start + 0.55 * s3_dur, 659.25, 1.6, sr, 0.19, pan=0.30)

    # Scene 4: Relativistic Doppler beaming ignition swell
    if "scene_04_doppler_beaming" in scenes:
        s4 = scenes["scene_04_doppler_beaming"]
        s4_start = float(s4["start_s"])
        s4_dur = float(s4["duration_s"])
        _add_swell(sfx, s4_start + 0.15 * s4_dur, 0.65 * s4_dur, 72.0, 144.0, sr, 0.16)
        _add_bell(sfx, s4_start + 0.65 * s4_dur, 880.00, 1.5, sr, 0.18, pan=-0.45)

    # Scene 5: 2.5x Macro zoom whoosh + Einstein ring lock-in chimes
    if "scene_05_macro_photon_ring" in scenes:
        s5 = scenes["scene_05_macro_photon_ring"]
        s5_start = float(s5["start_s"])
        s5_dur = float(s5["duration_s"])
        _add_whoosh(sfx, s5_start + 0.42 * s5_dur, dur_s=1.30, sr=sr, amp=0.25, pan_dir=0.8)
        _add_bell(sfx, s5_start + 0.36 * s5_dur, 783.99, 1.3, sr, 0.17, pan=-0.3)
        _add_bell(sfx, s5_start + 0.68 * s5_dur, 1046.50, 1.5, sr, 0.19, pan=0.3)

    # Scene 6: Closing cosmic chord bloom (Am9 arpeggio)
    if "scene_06_payoff_cta" in scenes:
        s6 = scenes["scene_06_payoff_cta"]
        s6_start = float(s6["start_s"])
        for j, fq in enumerate([220.00, 329.63, 440.00, 659.25]):
            _add_bell(sfx, s6_start + 0.10 + j * 0.10, fq, 2.4, sr, 0.16, pan=-0.3 + 0.2 * j)

    sfx_clean = np.nan_to_num(sfx, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)
    music_clean = np.nan_to_num(music, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)
    return sfx_clean, music_clean
