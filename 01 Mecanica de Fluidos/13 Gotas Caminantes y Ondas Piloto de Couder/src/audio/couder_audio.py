"""
Continuum Lab - 01 Mecánica de Fluidos // 13 Gotas Caminantes y Ondas Piloto de Couder
Audio Synthesis Engine: Procedural Hydrodynamic Quantum Soundscape (44.1 kHz Stereo)

Components:
  1. Heavy Sub-Bass Shaker Hum: 80 Hz shaker excitation + 40 Hz subharmonic with np.tanh saturation.
  2. Bouncing Droplet Micro-Punches: 40 Hz rhythmic impacts with realistic surface tension acoustic clicks.
  3. Capillary Pilot-Wave Whoosh: Swept bandpass resonant noise tracking droplet orbital speed.
  4. Quantum Quantization Chimes: Harmonic celestial pings at orbital energy shell resonances.
  5. Dynamic Stereo Panning: Left/Right panning synchronized with horizontal droplet position X(t).
  6. Mid-Range Headroom & Seamless 16.0s Loop Window.
"""

import math
import wave
import numpy as np


def generate_couder_audio(
    filepath: str,
    duration: float = 16.0,
    sample_rate: int = 44100
) -> str:
    """
    Generates a high-impact, procedural 44.1 kHz stereo soundtrack
    synchronized with the Faraday shaker vibration, droplet bouncing impacts, and pilot-wave surfing.
    """
    t = np.linspace(0.0, duration, int(sample_rate * duration), endpoint=False)
    n_samples = len(t)

    # 1. Acceleration & Memory Modulation Profile Gamma(t)
    tau = 2.0 * np.pi * t / duration
    norm_cycle = 0.5 * (1.0 - np.cos(tau))
    gamma_ratio = 0.75 + (0.985 - 0.75) * (norm_cycle ** 1.2)
    # Normalized 0 to 1
    mod_intensity = (gamma_ratio - 0.75) / (0.985 - 0.75)

    # 2. Layer 1: Sub-Bass Shaker Excitation (80 Hz bath shaker + 40 Hz Faraday)
    f_shaker = 80.0
    phase_shaker = 2.0 * np.pi * f_shaker * t
    phase_faraday = 2.0 * np.pi * (f_shaker / 2.0) * t

    sub_raw = (
        0.55 * np.sin(phase_shaker)
        + 0.40 * np.sin(phase_faraday)
        + 0.20 * np.sin(2.0 * phase_shaker)
        + 0.12 * np.sin(3.0 * phase_faraday)
    )
    # Analog tape saturation
    sub_saturated = np.tanh(1.9 * sub_raw) * (0.25 + 0.35 * mod_intensity)

    # 3. Layer 2: Subharmonic Bouncing Droplet Micro-Clicks (40 Hz rhythm)
    # Each bounce creates a localized acoustic capillary click with quick decay
    bounce_period = 1.0 / 40.0  # 25 ms
    bounces_t = np.arange(0.0, duration, bounce_period)
    bounces_audio = np.zeros(n_samples)

    for bt in bounces_t:
        idx = int(bt * sample_rate)
        if 0 <= idx < n_samples:
            click_len = int(sample_rate * 0.015)  # 15 ms click
            end_idx = min(idx + click_len, n_samples)
            dt_click = t[idx:end_idx] - bt
            # Sharp transient: 1200 Hz tone damped exponentially
            envelope = np.exp(-dt_click * 320.0)
            tone = np.sin(2.0 * np.pi * 1250.0 * dt_click) + 0.4 * np.sin(2.0 * np.pi * 2600.0 * dt_click)
            bounces_audio[idx:end_idx] += 0.18 * tone * envelope

    # 4. Layer 3: Capillary Pilot-Wave Whoosh (Fluid Surface Hydrodynamic Noise)
    np.random.seed(2026)
    noise = np.random.uniform(-1.0, 1.0, n_samples)
    carrier_freq = 550.0 + 400.0 * mod_intensity
    whoosh_carrier = np.sin(2.0 * np.pi * carrier_freq * t)
    whoosh_env = 0.14 * (mod_intensity ** 1.3)
    whoosh_layer = noise * whoosh_env * (0.65 + 0.35 * whoosh_carrier)

    # 5. Layer 4: Quantum Quantization Resonant Chimes
    # Resonances trigger at orbital cycle peaks and quantum transitions
    chimes = np.zeros(n_samples)
    chime_times = [1.8, 3.6, 5.4, 7.2, 8.8, 10.6, 12.4, 14.2]
    chime_pitches = [1860.0, 2480.0, 3100.0, 3720.0, 4340.0, 3720.0, 3100.0, 2480.0]

    for ct, cp in zip(chime_times, chime_pitches):
        c_idx = int(ct * sample_rate)
        if 0 <= c_idx < n_samples:
            dt_chime = t[c_idx:] - ct
            env_chime = np.exp(-dt_chime * 12.0) * (dt_chime >= 0)
            chime_wave = (
                np.sin(2.0 * np.pi * cp * dt_chime)
                + 0.35 * np.sin(2.0 * np.pi * (cp * 1.5) * dt_chime)
                + 0.15 * np.sin(2.0 * np.pi * (cp * 2.0) * dt_chime)
            ) * env_chime
            chimes[c_idx : c_idx + len(chime_wave)] += 0.24 * chime_wave

    # 6. Stereo Spatial Panning Following Droplet X(t)
    # Droplet makes 4 complete revolutions in 16s
    pan_freq = 4.0 / duration  # 0.25 Hz
    droplet_x_norm = np.cos(2.0 * np.pi * pan_freq * t)  # -1 (left) to +1 (right)
    left_gain = np.clip(0.5 - 0.35 * droplet_x_norm, 0.15, 0.85)
    right_gain = np.clip(0.5 + 0.35 * droplet_x_norm, 0.15, 0.85)

    base_mono = sub_saturated + bounces_audio + whoosh_layer + chimes
    left_channel = base_mono * left_gain * 1.35
    right_channel = base_mono * right_gain * 1.35

    # 7. Seamless Loop Cosine Windowing (0.08 s edges)
    fade_len = int(sample_rate * 0.08)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0, np.pi, fade_len)))

    left_channel[:fade_len] *= fade_in
    left_channel[-fade_len:] *= fade_out
    right_channel[:fade_len] *= fade_in
    right_channel[-fade_len:] *= fade_out

    # 8. Master Soft Limiting & 16-bit PCM Quantization
    left_channel = np.tanh(left_channel * 0.88) * 0.94
    right_channel = np.tanh(right_channel * 0.88) * 0.94

    left_int16 = (left_channel * 32767.0).astype(np.int16)
    right_int16 = (right_channel * 32767.0).astype(np.int16)

    stereo_interleaved = np.empty((n_samples * 2,), dtype=np.int16)
    stereo_interleaved[0::2] = left_int16
    stereo_interleaved[1::2] = right_int16

    with wave.open(filepath, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo_interleaved.tobytes())

    print(f"[OK] Procedural 44.1 kHz stereo audio generated: {filepath}")
    return filepath
