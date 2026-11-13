"""
Continuum Lab - 01 Mecánica de Fluidos // 12 Inestabilidad de Rosensweig y Ferrofluidos
Audio Synthesis Engine: Procedural Magnetohydrodynamic Soundscape (44.1 kHz Stereo)

Components:
  1. Heavy Sub-Bass Core: 48 Hz foundation with odd/even harmonics and np.tanh analog saturation.
  2. Electromagnetic Solenoid Hum: 60 Hz fundamental + 120 Hz & 180 Hz coil modulation.
  3. Magnetic Induction Whoosh: Dynamic frequency-swept bandpass noise tracking B(t).
  4. Crystalline Ferrofluid Crystallization Chimes: Harmonic pings at bifurcation threshold.
  5. Mid-Range Headroom & Seamless 16.0s Loop Window.
"""

import math
import wave
import numpy as np


def generate_rosensweig_audio(
    filepath: str,
    duration: float = 16.0,
    sample_rate: int = 44100,
    b_c: float = 0.00807,
) -> str:
    """
    Generates a high-impact, procedural 44.1 kHz stereo soundtrack
    synchronized with the Rosensweig magnetic field modulation and spike emergence.
    """
    t = np.linspace(0.0, duration, int(sample_rate * duration), endpoint=False)
    n_samples = len(t)

    # 1. Magnetic Field Modulation Profile B(t)
    phase = 2.0 * np.pi * t / duration - 0.5 * np.pi
    b_norm = 0.5 * (1.0 + np.sin(phase)) ** 1.35  # Normalized 0 to 1
    # B(t) in mT
    b_field = (0.52 + (1.95 - 0.52) * b_norm) * b_c

    # 2. Layer 1: Sub-Bass Core (48 Hz + analog tanh punch)
    sub_freq = 46.0 + 8.0 * b_norm
    sub_phase = np.cumsum(2.0 * np.pi * sub_freq / sample_rate)
    sub_raw = np.sin(sub_phase) + 0.35 * np.sin(2.0 * sub_phase) + 0.15 * np.sin(3.0 * sub_phase)
    sub_saturated = np.tanh(1.8 * sub_raw) * (0.28 + 0.42 * b_norm)

    # 3. Layer 2: 60 Hz Electromagnetic Solenoid Coil Buzz
    coil_phase = np.cumsum(2.0 * np.pi * 60.0 / sample_rate)
    coil_buzz = (
        0.5 * np.sin(coil_phase)
        + 0.35 * np.sin(2.0 * coil_phase)
        + 0.18 * np.sin(3.0 * coil_phase)
        + 0.08 * np.sin(5.0 * coil_phase)
    )
    coil_amp = 0.22 * (b_norm ** 1.2)
    coil_layer = coil_buzz * coil_amp

    # 4. Layer 3: High-Voltage Magnetic Induction Whoosh (Resonant Filtered Noise)
    np.random.seed(42)
    white_noise = np.random.uniform(-1.0, 1.0, n_samples)
    # Modulation envelope around field peak (t ~ 4s to 12s)
    whoosh_env = (b_norm ** 2.0) * 0.18
    # Pseudo-resonant bandpass via modulated sine carrier
    whoosh_carrier = np.sin(2.0 * np.pi * (450.0 + 600.0 * b_norm) * t)
    whoosh_layer = white_noise * whoosh_env * (0.6 + 0.4 * whoosh_carrier)

    # 5. Layer 4: Crystalline Bifurcation Chimes & Liquid Tension Clicks
    # Triggers sharply when B(t) crosses B_c (around t ~ 2.8s rising and t ~ 13.2s falling)
    chimes = np.zeros(n_samples)
    trigger_times = [2.6, 3.4, 4.2, 5.0, 6.2, 8.0, 10.5, 12.2, 13.4]
    chime_freqs = [1850.0, 2460.0, 3120.0, 3680.0, 4200.0, 4800.0, 3200.0, 2400.0, 1900.0]

    for trig_t, freq in zip(trigger_times, chime_freqs):
        idx = int(trig_t * sample_rate)
        if 0 <= idx < n_samples:
            dt_ping = t[idx:] - trig_t
            env_ping = np.exp(-dt_ping * 14.0) * (dt_ping >= 0)
            ping_wave = np.sin(2.0 * np.pi * freq * dt_ping) * env_ping
            chimes[idx : idx + len(ping_wave)] += 0.22 * ping_wave

    # 6. Stereo Spatial Panning
    # Left / Right balance with gentle stereo panning
    pan_mod = np.sin(2.0 * np.pi * t / duration) * 0.25  # Subtle drift -0.25 to +0.25
    left_gain = np.clip(0.5 - pan_mod, 0.2, 0.8)
    right_gain = np.clip(0.5 + pan_mod, 0.2, 0.8)

    left_channel = (sub_saturated + coil_layer + whoosh_layer + chimes) * left_gain * 1.4
    right_channel = (sub_saturated + coil_layer + whoosh_layer + chimes) * right_gain * 1.4

    # 7. Seamless Loop Cosine Windowing (First & Last 0.08 s)
    fade_len = int(sample_rate * 0.08)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0, np.pi, fade_len)))

    left_channel[:fade_len] *= fade_in
    left_channel[-fade_len:] *= fade_out
    right_channel[:fade_len] *= fade_in
    right_channel[-fade_len:] *= fade_out

    # 8. Master Soft Limiting & 16-bit PCM Quantization
    left_channel = np.tanh(left_channel * 0.85) * 0.92
    right_channel = np.tanh(right_channel * 0.85) * 0.92

    left_int16 = (left_channel * 32767.0).astype(np.int16)
    right_int16 = (right_channel * 32767.0).astype(np.int16)

    stereo_interleaved = np.empty((n_samples * 2,), dtype=np.int16)
    stereo_interleaved[0::2] = left_int16
    stereo_interleaved[1::2] = right_int16

    with wave.open(filepath, "wb") as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(stereo_interleaved.tobytes())

    print(f"[OK] Procedural Audio generated: {filepath} ({duration:.1f}s @ {sample_rate} Hz Stereo)")
    return filepath
