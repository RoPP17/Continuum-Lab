"""
Continuum Lab — Manual Transmission & Synchromesh 3-Layer Reactive Audio Synthesizer
Module: src/audio/synchromesh_audio.py

Generates Layer 1 (Helical Constant-Mesh Gear Whine, Brass-on-Steel Cone Friction
Oil-Wipe Sweep, Crisp Bolt-Action Dog-Tooth Lock Clunk, Worn-Cone Gear Grind Crunch,
Heel-Toe Throttle Rev-Match Blip, Stereo Whooshes) and Layer 2 (Kinetic Editorial
D-Minor9 Industrial Synth Pad + Cue Chimes) synced to `timeline.json`.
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
    dur: float = 0.34,
    amp: float = 0.22,
    pan: float = 0.0,
) -> None:
    n = len(buf)
    i0 = max(0, int((t_center - dur * 0.5) * sr))
    i1 = min(n, int((t_center + dur * 0.5) * sr))
    if i1 <= i0 + 16:
        return
    seg_t = np.linspace(-1.0, 1.0, num=i1 - i0, dtype=np.float32)
    env = np.exp(-3.5 * (seg_t ** 2))
    rng = np.random.default_rng(int(t_center * 1000) + 52)
    noise = rng.standard_normal(i1 - i0).astype(np.float32)
    swept = _bandpass(noise, sr, 280.0, 3200.0) * env
    tone = np.sin(2.0 * np.pi * (115.0 + 95.0 * seg_t) * np.linspace(0.0, dur, i1 - i0)) * env * 0.16
    mono = (swept * 0.78 + tone) * amp
    buf[i0:i1, 0] += mono * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += mono * math.sqrt(0.5 * (1.0 + pan))


def _add_chime(
    buf: np.ndarray,
    sr: int,
    t_hit: float,
    freq_hz: float = 587.33,
    amp: float = 0.19,
    pan: float = 0.0,
) -> None:
    dur = 0.62
    i0 = max(0, int(t_hit * sr))
    i1 = min(len(buf), int((t_hit + dur) * sr))
    if i1 <= i0 + 16:
        return
    t = np.linspace(0.0, dur, num=i1 - i0, dtype=np.float32)
    env = (1.0 - np.exp(-90.0 * t)) * np.exp(-5.2 * t)
    tone = (0.72 * np.sin(2.0 * np.pi * freq_hz * t) + 0.28 * np.sin(4.0 * np.pi * freq_hz * t)) * env * amp
    buf[i0:i1, 0] += tone * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += tone * math.sqrt(0.5 * (1.0 + pan))


def _add_dog_lock_clunk(
    buf: np.ndarray,
    sr: int,
    t_hit: float,
    amp: float = 0.44,
    pan: float = 0.0,
) -> None:
    """Bolt-action gated shifter dog-tooth engagement clunk + low mechanical thud."""
    dur = 0.18
    i0 = max(0, int(t_hit * sr))
    i1 = min(len(buf), int((t_hit + dur) * sr))
    if i1 <= i0 + 16:
        return
    t = np.linspace(0.0, dur, num=i1 - i0, dtype=np.float32)
    thud_env = (1.0 - np.exp(-220.0 * t)) * np.exp(-22.0 * t)
    f_sweep = 165.0 * np.exp(-24.0 * t) + 52.0
    ph = 2.0 * np.pi * np.cumsum(f_sweep) / float(sr)
    thud = np.tanh(1.6 * np.sin(ph)) * thud_env

    click_env = np.exp(-68.0 * t)
    metal = (
        0.55 * np.sin(2.0 * np.pi * 620.0 * t)
        + 0.30 * np.sin(2.0 * np.pi * 1490.0 * t)
        + 0.15 * np.sin(2.0 * np.pi * 2380.0 * t)
    ) * click_env

    mono = (thud * 0.72 + metal * 0.42) * amp
    buf[i0:i1, 0] += mono * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += mono * math.sqrt(0.5 * (1.0 + pan))


def _add_cone_friction_sweep(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    dur: float = 0.65,
    amp: float = 0.22,
    pan: float = 0.0,
) -> None:
    """Brass-on-steel synchronizing cone oil-shearing sweep converging to lockup."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int((t_start + dur) * sr))
    if i1 <= i0 + 32:
        return
    n_seg = i1 - i0
    t = np.linspace(0.0, dur, num=n_seg, dtype=np.float32)
    u = t / max(1e-6, dur)
    env = np.maximum(0.0, np.sin(math.pi * np.clip(u, 0.0, 1.0))) ** 0.75
    f_cone = 680.0 * (1.0 - 0.65 * u) + 180.0
    ph = 2.0 * np.pi * np.cumsum(f_cone) / float(sr)
    whir = (0.65 * np.sin(ph) + 0.35 * np.sin(2.0 * ph)) * 0.45

    rng = np.random.default_rng(int(t_start * 1000) + 152)
    shear = _bandpass(rng.standard_normal(n_seg).astype(np.float32), sr, 1100.0, 3800.0) * 0.55
    mono = (whir + shear) * env * amp
    buf[i0:i1, 0] += mono * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += mono * math.sqrt(0.5 * (1.0 + pan))


def _add_gear_grind_crunch(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    dur: float = 0.90,
    amp: float = 0.36,
    pan: float = -0.35,
) -> None:
    """Harsh modulated metallic dog-tooth clash rattle during worn-cone baulk failure."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int((t_start + dur) * sr))
    if i1 <= i0 + 32:
        return
    n_seg = i1 - i0
    t = np.linspace(0.0, dur, num=n_seg, dtype=np.float32)
    env = (1.0 - np.exp(-45.0 * t)) * np.exp(-2.2 * t)
    # 42 Hz tooth-by-tooth impact chatter
    chatter = np.maximum(0.0, np.sin(2.0 * np.pi * 42.0 * t)) ** 2.2
    rng = np.random.default_rng(int(t_start * 1000) + 999)
    crunch_noise = _bandpass(rng.standard_normal(n_seg).astype(np.float32), sr, 950.0, 4400.0)
    clang = (
        0.45 * np.sin(2.0 * np.pi * 510.0 * t)
        + 0.35 * np.sin(2.0 * np.pi * 1240.0 * t)
        + 0.20 * np.sin(2.0 * np.pi * 2180.0 * t)
    )
    mono = np.tanh((crunch_noise * 1.4 + clang * 0.75) * (0.35 + 0.65 * chatter)) * env * amp
    buf[i0:i1, 0] += mono * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += mono * math.sqrt(0.5 * (1.0 + pan))


def _add_revmatch_blip(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    dur: float = 0.55,
    amp: float = 0.28,
    pan: float = 0.35,
) -> None:
    """Crisp heel-toe throttle blip sweeping upward followed by effortless gear lock."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int((t_start + dur) * sr))
    if i1 <= i0 + 32:
        return
    n_seg = i1 - i0
    t = np.linspace(0.0, dur, num=n_seg, dtype=np.float32)
    u = t / max(1e-6, dur)
    env = np.sin(math.pi * np.clip(u, 0.0, 1.0))
    f_rev = 95.0 + 135.0 * np.sin(math.pi * np.clip(u * 1.1, 0.0, 1.0))
    ph = 2.0 * np.pi * np.cumsum(f_rev) / float(sr)
    growl = np.tanh(1.4 * (0.65 * np.sin(ph) + 0.35 * np.sin(2.0 * ph))) * env * amp
    buf[i0:i1, 0] += growl * math.sqrt(0.5 * (1.0 - pan))
    buf[i0:i1, 1] += growl * math.sqrt(0.5 * (1.0 + pan))


def _add_helical_gear_bed(
    buf: np.ndarray,
    sr: int,
    t_start: float,
    t_end: float,
    rpm_start: float = 4000.0,
    rpm_end: float = 4000.0,
    whine_amp: float = 0.08,
    sub_amp: float = 0.16,
) -> None:
    """Continuous constant-mesh helical gear whine + mechanical drivetrain sub-bass."""
    i0 = max(0, int(t_start * sr))
    i1 = min(len(buf), int(t_end * sr))
    if i1 <= i0 + 64:
        return
    n_seg = i1 - i0
    u = np.linspace(0.0, 1.0, num=n_seg, dtype=np.float32)
    rpm_inst = rpm_start + (rpm_end - rpm_start) * u
    # Fundamental helical mesh whine proportional to RPM
    f_mesh = (rpm_inst / 4000.0) * 520.0
    ph_mesh = 2.0 * np.pi * np.cumsum(f_mesh) / float(sr)
    whine = (0.72 * np.sin(ph_mesh) + 0.28 * np.sin(2.0 * ph_mesh)) * whine_amp

    f_sub = (rpm_inst / 4000.0) * 68.0
    ph_sub = 2.0 * np.pi * np.cumsum(f_sub) / float(sr)
    sub = np.tanh(1.4 * np.sin(ph_sub)).astype(np.float32) * sub_amp

    rng = np.random.default_rng(int(t_start * 1000) + 77)
    oil_bath = _bandpass(rng.standard_normal(n_seg).astype(np.float32), sr, 350.0, 1900.0) * (whine_amp * 0.45)

    env = np.ones(n_seg, dtype=np.float32)
    fade = min(int(0.16 * sr), n_seg // 4)
    if fade > 0:
        env[:fade] = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        env[-fade:] = np.linspace(1.0, 0.0, fade, dtype=np.float32)

    mono = (whine + sub + oil_bath) * env
    buf[i0:i1, 0] += mono * 0.72
    buf[i0:i1, 1] += mono * 0.72


def synthesize_synchromesh_audio_layers(
    timeline: Dict[str, Any],
    sr: int = 44100,
) -> Tuple[np.ndarray, np.ndarray]:
    """Builds Layer 1 (Gearbox SFX) and Layer 2 (Kinetic Editorial D-Minor9 Pad)."""
    total_s = float(timeline["total_duration_s"])
    n_samples = int(math.ceil(total_s * sr)) + sr
    sfx = np.zeros((n_samples, 2), dtype=np.float32)
    music = np.zeros((n_samples, 2), dtype=np.float32)

    # Layer 2: Kinetic Editorial D-Minor9 Pad (D2, A2, F3, C4, E4)
    t_all = np.linspace(0.0, n_samples / float(sr), num=n_samples, dtype=np.float32)
    pad_freqs = [73.42, 110.00, 174.61, 261.63, 329.63]
    pad_l = np.zeros(n_samples, dtype=np.float32)
    pad_r = np.zeros(n_samples, dtype=np.float32)
    lfo = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.16 * t_all)
    for k, f in enumerate(pad_freqs):
        det = 1.0 + (0.0019 if k % 2 == 0 else -0.0019)
        w = 0.22 / len(pad_freqs)
        pad_l += w * np.sin(2.0 * np.pi * f * t_all + 0.28 * k)
        pad_r += w * np.sin(2.0 * np.pi * (f * det) * t_all + 0.28 * k + 0.40)
    pad_env = np.minimum(1.0, t_all / 0.65) * np.minimum(1.0, np.maximum(0.0, (total_s - t_all) / 0.85))
    music[:, 0] = pad_l * (0.76 + 0.24 * lfo) * pad_env
    music[:, 1] = pad_r * (0.76 + 0.24 * (1.0 - lfo)) * pad_env

    # Layer 1: Scene-Synced Mechanical & Hydraulic SFX
    scenes = timeline.get("scenes", [])
    for idx, sc in enumerate(scenes):
        sid = sc["scene_id"]
        st = float(sc["start_s"])
        en = float(sc["end_s"])
        dur = en - st
        if idx > 0:
            _add_whoosh(sfx, sr, st, dur=0.34, amp=0.22, pan=0.16 if idx % 2 == 0 else -0.16)

        if sid == "01_hook_constant_mesh":
            _add_helical_gear_bed(sfx, sr, st, en, rpm_start=4000.0, rpm_end=4000.0, whine_amp=0.075, sub_amp=0.18)
            _add_chime(sfx, sr, st + 0.55 * dur, freq_hz=587.33, amp=0.18, pan=0.14)

        elif sid == "02_synchro_anatomy":
            _add_helical_gear_bed(sfx, sr, st, en, rpm_start=3600.0, rpm_end=3200.0, whine_amp=0.065, sub_amp=0.16)
            _add_cone_friction_sweep(sfx, sr, st + 0.42 * dur, dur=0.70, amp=0.20, pan=0.0)
            _add_chime(sfx, sr, st + 0.72 * dur, freq_hz=659.25, amp=0.17, pan=-0.14)

        elif sid == "03_macro_baulk_ring":
            mid = st + 0.54 * dur
            _add_helical_gear_bed(sfx, sr, st, mid, rpm_start=3400.0, rpm_end=2700.0, whine_amp=0.07, sub_amp=0.16)
            _add_cone_friction_sweep(sfx, sr, st + 0.15 * dur, dur=0.36 * dur, amp=0.22, pan=0.0)
            _add_dog_lock_clunk(sfx, sr, mid + 0.04, amp=0.48, pan=0.0)
            _add_helical_gear_bed(sfx, sr, mid + 0.08, en, rpm_start=2693.0, rpm_end=2693.0, whine_amp=0.06, sub_amp=0.18)
            _add_chime(sfx, sr, mid + 0.30, freq_hz=880.00, amp=0.18, pan=0.15)

        elif sid == "04_rpm_sync_dynamics":
            t_sync = st + 0.56 * dur
            _add_helical_gear_bed(sfx, sr, st, t_sync, rpm_start=4000.0, rpm_end=2693.0, whine_amp=0.085, sub_amp=0.20)
            _add_cone_friction_sweep(sfx, sr, st + 0.14 * dur, dur=0.38 * dur, amp=0.21, pan=-0.1)
            _add_dog_lock_clunk(sfx, sr, t_sync, amp=0.45, pan=0.10)
            _add_helical_gear_bed(sfx, sr, t_sync + 0.05, en, rpm_start=2693.0, rpm_end=2693.0, whine_amp=0.06, sub_amp=0.17)
            _add_chime(sfx, sr, t_sync + 0.25, freq_hz=783.99, amp=0.17, pan=-0.12)

        elif sid == "05_grind_vs_revmatch":
            mid = st + 0.48 * dur
            _add_gear_grind_crunch(sfx, sr, st + 0.28, dur=0.95, amp=0.38, pan=-0.35)
            _add_gear_grind_crunch(sfx, sr, st + 1.45, dur=0.75, amp=0.28, pan=-0.35)
            _add_revmatch_blip(sfx, sr, mid + 0.15, dur=0.58, amp=0.30, pan=0.35)
            _add_dog_lock_clunk(sfx, sr, mid + 0.78, amp=0.44, pan=0.35)
            _add_chime(sfx, sr, mid + 0.85, freq_hz=659.25, amp=0.19, pan=0.20)

        elif sid == "06_payoff_cta":
            _add_helical_gear_bed(sfx, sr, st, en, rpm_start=3000.0, rpm_end=3200.0, whine_amp=0.06, sub_amp=0.16)
            _add_dog_lock_clunk(sfx, sr, st + 0.30, amp=0.36, pan=0.0)
            _add_chime(sfx, sr, st + 0.38, freq_hz=587.33, amp=0.20, pan=0.0)

    return sfx[:n_samples], music[:n_samples]
