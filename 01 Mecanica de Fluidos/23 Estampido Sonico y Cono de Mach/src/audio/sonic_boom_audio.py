"""
Continuum Lab — Sonic Boom & Compressible Mach Cone
File: src/audio/sonic_boom_audio.py

Procedural 3-Layer Aerodynamic Soundscape (44.1 kHz Stereo):
  - Layer 2 (Music Bed): Warm Obsidian-Solar synth pad progression
    (Dm9 -> Bbmaj7 -> Gm9 -> Asus4) with smooth stereo LFO for sidechain ducking.
  - Layer 1 (Physical SFX):
      * Continuous supersonic jet turbine / airflow sub-bass (44-78 Hz, np.tanh warmth)
      * Stereo transition whooshes at scene cuts
      * Scene 2: Rising Doppler pitch sweep peaking at the Mach 1.00 barrier crack
      * Scene 3: Silent overhead glide followed by double-bang N-wave sonic boom (140 ms apart)
      * Scene 4: Transonic vapor-cloud expansion mist hiss cut at the recompression shock
      * Scene 5: 2.5x macro shock-front harmonic resonance & laminar-to-compressed shift
      * Scene 6: Hypersonic Mach 5 plasma needle shimmer + crystalline Dm9 closing bloom
"""

from __future__ import annotations

import math
from typing import Any, Dict, Tuple

import numpy as np
from scipy.signal import butter, sosfiltfilt


def _stereo_pan(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """Constant-power stereo panning with pan in [-1, 1]."""
    p = float(np.clip(pan, -1.0, 1.0))
    theta = (p + 1.0) * 0.25 * math.pi
    return np.stack([mono * math.cos(theta), mono * math.sin(theta)], axis=1).astype(np.float32)


def _add_whoosh(
    buf: np.ndarray,
    t_center_s: float,
    dur_s: float,
    sr: int,
    amp: float,
    pan_dir: float = 1.0,
    low_hz: float = 220.0,
    high_hz: float = 2100.0,
) -> None:
    """Adds a smooth band-passed stereo aerodynamic whoosh centered at `t_center_s`."""
    n_tot = len(buf)
    n_seg = max(128, int(dur_s * sr))
    i0 = max(0, int((t_center_s - 0.5 * dur_s) * sr))
    i1 = min(n_tot, i0 + n_seg)
    if i1 <= i0 + 32:
        return
    seg_len = i1 - i0
    rng = np.random.default_rng(int(round(t_center_s * 1000)) + 1947)
    noise = rng.normal(0.0, 1.0, size=seg_len).astype(np.float32)

    nyq = 0.5 * sr
    sos = butter(2, [low_hz / nyq, min(high_hz, nyq * 0.9) / nyq], btype="band", output="sos")
    filtered = sosfiltfilt(sos, noise).astype(np.float32)

    t_norm = np.linspace(0.0, 1.0, seg_len, dtype=np.float32)
    env = np.maximum(0.0, np.sin(math.pi * t_norm)) ** 1.75
    pan_curve = np.linspace(-0.65 * pan_dir, 0.65 * pan_dir, seg_len, dtype=np.float32)
    theta = (pan_curve + 1.0) * 0.25 * math.pi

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
    """Adds a warm crystalline harmonic resonance bell."""
    n_tot = len(buf)
    i0 = max(0, int(t_start_s * sr))
    n_seg = min(n_tot - i0, int(dur_s * sr))
    if n_seg <= 32:
        return
    t = np.arange(n_seg, dtype=np.float32) / float(sr)
    env = (1.0 - np.exp(-t / 0.006)) * np.exp(-t / max(0.08, dur_s * 0.28))
    tone = (
        0.70 * np.sin(2.0 * math.pi * freq_hz * t)
        + 0.22 * np.sin(2.0 * math.pi * (2.0 * freq_hz) * t) * np.exp(-t * 6.0)
        + 0.08 * np.sin(2.0 * math.pi * (3.0 * freq_hz) * t) * np.exp(-t * 10.0)
    )
    buf[i0 : i0 + n_seg] += _stereo_pan(tone * env * amp, pan=pan)


def _add_sonic_boom_bang(
    buf: np.ndarray,
    t_hit_s: float,
    sr: int,
    amp: float = 0.52,
    pan: float = 0.0,
) -> None:
    """
    Synthesizes an authentic shockwave bang: <4 ms sharp N-wave air snap +
    deep np.tanh sub-bass pressure thump (115 -> 36 Hz) + short air crackle tail.
    """
    n_tot = len(buf)
    i0 = max(0, int(t_hit_s * sr))
    dur_s = 0.42
    n_seg = min(n_tot - i0, int(dur_s * sr))
    if n_seg <= 64:
        return

    t = np.arange(n_seg, dtype=np.float32) / float(sr)
    u = t / dur_s

    # Sub-bass shockwave thump sweeping down rapidly from 125 Hz -> 34 Hz
    f_sub = 34.0 + 91.0 * np.exp(-t / 0.032)
    ph_sub = 2.0 * math.pi * np.cumsum(f_sub) / float(sr)
    env_sub = (1.0 - np.exp(-t / 0.0025)) * np.exp(-t / 0.11)
    thump = np.tanh(1.85 * np.sin(ph_sub)) * env_sub

    # Crisp air-rupture transient crack
    rng = np.random.default_rng(int(round(t_hit_s * 1000)) + 77)
    crack_noise = rng.normal(0.0, 1.0, size=n_seg).astype(np.float32)
    nyq = 0.5 * sr
    sos_crack = butter(2, [900.0 / nyq, 6500.0 / nyq], btype="band", output="sos")
    crack_hp = sosfiltfilt(sos_crack, crack_noise).astype(np.float32)
    env_crack = (1.0 - np.exp(-t / 0.0012)) * np.exp(-t / 0.038)

    bang = (0.76 * thump + 0.42 * crack_hp * env_crack) * (1.0 - 0.15 * u) * amp
    buf[i0 : i0 + n_seg] += _stereo_pan(bang, pan=pan)


def _add_doppler_sweep(
    buf: np.ndarray,
    t_start_s: float,
    dur_s: float,
    f0_hz: float,
    f1_hz: float,
    sr: int,
    amp: float,
) -> None:
    """Adds a rising aerodynamic Doppler turbine pitch compression sweep."""
    n_tot = len(buf)
    i0 = max(0, int(t_start_s * sr))
    n_seg = min(n_tot - i0, int(dur_s * sr))
    if n_seg <= 64:
        return
    u = np.linspace(0.0, 1.0, n_seg, dtype=np.float32)
    freq = f0_hz + (f1_hz - f0_hz) * (u ** 1.65)
    ph = 2.0 * math.pi * np.cumsum(freq) / float(sr)
    env = np.maximum(0.0, np.sin(math.pi * u)) ** 1.15
    tone = np.tanh(1.25 * (0.65 * np.sin(ph) + 0.25 * np.sin(2.0 * ph))) * env * amp
    pan_sweep = np.linspace(-0.40, 0.40, n_seg, dtype=np.float32)
    theta = (pan_sweep + 1.0) * 0.25 * math.pi
    buf[i0 : i0 + n_seg, 0] += tone * np.cos(theta)
    buf[i0 : i0 + n_seg, 1] += tone * np.sin(theta)


def _add_vapor_mist_hiss(
    buf: np.ndarray,
    t_start_s: float,
    dur_s: float,
    sr: int,
    amp: float,
) -> None:
    """Pressurized transonic vapor mist expansion swell cut sharply at shock recompression."""
    n_tot = len(buf)
    i0 = max(0, int(t_start_s * sr))
    n_seg = min(n_tot - i0, int(dur_s * sr))
    if n_seg <= 64:
        return
    rng = np.random.default_rng(int(round(t_start_s * 1000)) + 980)
    noise = rng.normal(0.0, 1.0, size=n_seg).astype(np.float32)
    nyq = 0.5 * sr
    sos = butter(2, [1400.0 / nyq, 7200.0 / nyq], btype="band", output="sos")
    mist = sosfiltfilt(sos, noise).astype(np.float32)
    u = np.linspace(0.0, 1.0, n_seg, dtype=np.float32)
    # Swells up to u=0.72 then cuts sharply at shock boundary
    env = np.where(u < 0.72, np.sin(0.5 * math.pi * (u / 0.72)), np.exp(-(u - 0.72) * 18.0))
    buf[i0 : i0 + n_seg] += _stereo_pan(mist * env * amp, pan=0.0)


def synthesize_sonic_boom_soundscape(
    timeline: Dict[str, Any],
    intensity_curve: np.ndarray,
    sr: int = 44100,
) -> Tuple[np.ndarray, np.ndarray]:
    """Generates (sfx_stereo, music_stereo) matching `timeline['total_duration_s']`."""
    total_s = float(timeline["total_duration_s"])
    n_samples = max(1, int(round(total_s * sr)))
    t = np.arange(n_samples, dtype=np.float32) / float(sr)

    scenes = {sc["scene_id"]: sc for sc in timeline.get("scenes", [])}

    # --- Layer 2: Warm Obsidian-Solar Synth Pad (Dm9 -> Bbmaj7 -> Gm9 -> Asus4) ---
    music = np.zeros((n_samples, 2), dtype=np.float32)
    chords = [
        [146.83, 220.00, 261.63, 329.63, 440.00, 659.25],  # Dm9
        [116.54, 174.61, 220.00, 293.66, 349.23, 440.00],  # Bbmaj7
        [98.00, 196.00, 233.08, 293.66, 392.00, 440.00],   # Gm9
        [110.00, 164.81, 220.00, 293.66, 329.63, 440.00],  # Asus4
    ]
    n_chords = len(chords)
    chord_dur = total_s / float(n_chords)
    lfo = 0.78 + 0.22 * np.sin(2.0 * math.pi * 0.16 * t)

    for idx, freqs in enumerate(chords):
        c_start = idx * chord_dur
        c_end = (idx + 1) * chord_dur
        fade = min(1.5, 0.35 * chord_dur)
        w_in = np.clip((t - c_start) / fade, 0.0, 1.0)
        w_out = np.clip((c_end - t) / fade, 0.0, 1.0)
        env = (w_in * w_out) ** 1.35

        pad_l = np.zeros(n_samples, dtype=np.float32)
        pad_r = np.zeros(n_samples, dtype=np.float32)
        for j, f0 in enumerate(freqs):
            det = 1.0 + 0.0020 * ((j % 2) * 2 - 1)
            ph = 0.41 * j
            vl = (
                np.sin(2.0 * math.pi * f0 * t + ph)
                + 0.22 * np.sin(4.0 * math.pi * f0 * t + ph)
                + 0.08 * np.sin(6.0 * math.pi * f0 * t + ph)
            )
            vr = (
                np.sin(2.0 * math.pi * (f0 * det) * t + ph + 0.30)
                + 0.22 * np.sin(4.0 * math.pi * (f0 * det) * t)
                + 0.08 * np.sin(6.0 * math.pi * (f0 * det) * t)
            )
            pan_w = 0.28 + 0.72 * (j / max(1, len(freqs) - 1))
            pad_l += vl * (1.1 - 0.4 * pan_w)
            pad_r += vr * (0.7 + 0.4 * pan_w)

        music[:, 0] += pad_l * env * lfo * 0.070
        music[:, 1] += pad_r * env * lfo * 0.070

    master_env = np.clip(t / 0.6, 0.0, 1.0) * np.clip((total_s - t) / 1.0, 0.0, 1.0)
    music *= master_env[:, None]

    # --- Layer 1: Aerodynamic Jet Sub-Bass, Barrier Crack, Double-Bang N-Wave & Whooshes ---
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

    sub_freq = 44.0 + 34.0 * e_audio
    sub_phase = 2.0 * math.pi * np.cumsum(sub_freq) / float(sr)
    sub_wave = np.tanh(1.45 * np.sin(sub_phase)) * (0.07 + 0.14 * e_audio) * master_env
    sfx[:, 0] += sub_wave
    sfx[:, 1] += sub_wave

    scene_list = timeline.get("scenes", [])
    for idx, sc in enumerate(scene_list):
        if idx > 0:
            _add_whoosh(
                sfx,
                float(sc["start_s"]),
                dur_s=0.68,
                sr=sr,
                amp=0.22,
                pan_dir=1.0 if idx % 2 else -1.0,
            )

    # Scene 1: Silent overhead pass -> sudden delayed sonic boom crack at t ~ 2.2s
    if "scene_01_hook_mach_cone" in scenes:
        s1 = scenes["scene_01_hook_mach_cone"]
        s1_start = float(s1["start_s"])
        s1_dur = float(s1["duration_s"])
        _add_whoosh(sfx, s1_start + 0.35, dur_s=0.90, sr=sr, amp=0.16, pan_dir=-1.0)
        _add_sonic_boom_bang(sfx, s1_start + 0.42 * s1_dur, sr=sr, amp=0.46, pan=0.0)

    # Scene 2: Subsonic -> Sonic Wall Doppler buildup -> Mach 1.00 barrier punch
    if "scene_02_mach_barrier_sweep" in scenes:
        s2 = scenes["scene_02_mach_barrier_sweep"]
        s2_start = float(s2["start_s"])
        s2_dur = float(s2["duration_s"])
        _add_doppler_sweep(sfx, s2_start + 0.08 * s2_dur, 0.38 * s2_dur, 110.0, 420.0, sr, 0.18)
        _add_sonic_boom_bang(sfx, s2_start + 0.46 * s2_dur, sr=sr, amp=0.50, pan=0.0)

    # Scene 3: Quiet overhead pass followed by double-bang N-wave (140 ms apart)
    if "scene_03_ground_nwave_myth" in scenes:
        s3 = scenes["scene_03_ground_nwave_myth"]
        s3_start = float(s3["start_s"])
        s3_dur = float(s3["duration_s"])
        t_bow = s3_start + 0.56 * s3_dur
        _add_sonic_boom_bang(sfx, t_bow, sr=sr, amp=0.54, pan=-0.10)
        _add_sonic_boom_bang(sfx, t_bow + 0.14, sr=sr, amp=0.48, pan=0.10)

    # Scene 4: Prandtl-Glauert transonic mist hiss cut cleanly at shock boundary
    if "scene_04_vapor_cone_condensation" in scenes:
        s4 = scenes["scene_04_vapor_cone_condensation"]
        s4_start = float(s4["start_s"])
        s4_dur = float(s4["duration_s"])
        _add_vapor_mist_hiss(sfx, s4_start + 0.18 * s4_dur, 0.58 * s4_dur, sr=sr, amp=0.18)
        _add_bell(sfx, s4_start + 0.72 * s4_dur, 659.25, 1.2, sr, 0.14, pan=0.25)

    # Scene 5: 2.5x macro shock jump resonance & harmonic shift
    if "scene_05_macro_shock_jump" in scenes:
        s5 = scenes["scene_05_macro_shock_jump"]
        s5_start = float(s5["start_s"])
        s5_dur = float(s5["duration_s"])
        _add_whoosh(sfx, s5_start + 0.18 * s5_dur, dur_s=1.05, sr=sr, amp=0.22, pan_dir=0.8)
        _add_bell(sfx, s5_start + 0.42 * s5_dur, 587.33, 1.3, sr, 0.15, pan=-0.25)
        _add_bell(sfx, s5_start + 0.58 * s5_dur, 880.00, 1.3, sr, 0.15, pan=0.25)

    # Scene 6: Hypersonic Mach 5 needle plasma shimmer & closing Dm9 bloom
    if "scene_06_hypersonic_cta" in scenes:
        s6 = scenes["scene_06_hypersonic_cta"]
        s6_start = float(s6["start_s"])
        s6_dur = float(s6["duration_s"])
        _add_doppler_sweep(sfx, s6_start + 0.08 * s6_dur, 0.48 * s6_dur, 180.0, 620.0, sr, 0.15)
        _add_bell(sfx, s6_start + 0.54 * s6_dur, 587.33, 2.0, sr, 0.15, pan=-0.22)
        _add_bell(sfx, s6_start + 0.64 * s6_dur, 880.00, 2.1, sr, 0.14, pan=0.22)
        _add_bell(sfx, s6_start + 0.74 * s6_dur, 1174.66, 2.2, sr, 0.12, pan=0.0)

    return sfx.astype(np.float32), music.astype(np.float32)
