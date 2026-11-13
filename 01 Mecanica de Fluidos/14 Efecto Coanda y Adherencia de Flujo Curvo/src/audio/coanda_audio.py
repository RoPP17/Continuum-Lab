"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Coandă y Adherencia de Flujo Curvo
Procedural High-Fidelity Reactive Audio Generator (44.1 kHz Stereo PCM)
File: src/audio/coanda_audio.py

Follows Continuum Lab Audio Standards:
  - Punchy, dynamic, high-impact transients (zero flat drone)
  - Sub-bass visceral resonance (45-65 Hz suction depression pocket via np.tanh saturation)
  - High-speed aerodynamic turbulent jet hiss (bandpass filtered pink/white noise)
  - Dynamic stereo whooshes tracking the jet deflection angle around the cylinder
  - Crystalline pentatonic bell chimes at peak lift and flow reattachment thresholds
  - Headroom & clean mid-range mastering suitable for mobile video playback
"""

import os
import wave
import numpy as np


def generate_coanda_audio(output_wav: str, duration: float = 16.0, sample_rate: int = 44100) -> str:
    """
    Generates a 16.0s procedural stereo audio track synchronised with the Coandă effect simulation.
    """
    os.makedirs(os.path.dirname(output_wav), exist_ok=True)
    n_samples = int(sample_rate * duration)
    t = np.linspace(0.0, duration, n_samples, endpoint=False, dtype=np.float32)

    # 1. High-Speed Aerodynamic Jet Noise (Turbulent Shear Layer)
    rng = np.random.default_rng(2026)
    raw_noise = rng.normal(0.0, 1.0, n_samples).astype(np.float32)

    # Moving average filter for pink-like aerodynamic hiss
    filt_window = 7
    kernel = np.ones(filt_window, dtype=np.float32) / filt_window
    jet_noise = np.convolve(raw_noise, kernel, mode="same")

    # Modulate jet noise intensity with dynamic flow development
    # Ramps up in first 1.5s, peaks during active deflection (4s-12s), smoothly loops
    jet_envelope = np.clip(t / 1.5, 0.0, 1.0) * (1.0 - 0.25 * np.exp(-((t - 15.0) / 0.8) ** 2))
    jet_hiss = jet_noise * jet_envelope * 0.24

    # 2. Sub-Bass Suction Depression Rumble (Subambient Pocket Resonance 48-62 Hz)
    # Pitch rises slightly as suction pocket deepens with curvature
    freq_sub = 50.0 + 12.0 * np.clip((t - 2.0) / 6.0, 0.0, 1.0)
    phase_sub = 2.0 * np.pi * np.cumsum(freq_sub) / sample_rate
    sub_raw = np.sin(phase_sub) + 0.45 * np.sin(2.0 * phase_sub)
    # Warm analog saturation using np.tanh
    sub_saturated = np.tanh(1.8 * sub_raw)
    sub_envelope = np.clip((t - 0.5) / 2.0, 0.0, 1.0) * (0.85 + 0.15 * np.sin(2.0 * np.pi * 0.7 * t))
    sub_bass = sub_saturated * sub_envelope * 0.32

    # 3. Dynamic Stereo Whoosh Sweep (Tracking Jet Wrapping Around Cylinder)
    # Whoosh swells occur around t = 3.5s (initial wrap) and t = 7.5s (full lock-in)
    whoosh_1 = np.exp(-((t - 3.8) / 0.85) ** 2)
    whoosh_2 = np.exp(-((t - 7.6) / 0.95) ** 2)
    whoosh_3 = np.exp(-((t - 11.5) / 1.10) ** 2)
    total_whoosh_env = whoosh_1 * 0.45 + whoosh_2 * 0.55 + whoosh_3 * 0.35

    whoosh_noise = np.sin(2.0 * np.pi * 180.0 * t) * total_whoosh_env * 0.28

    # 4. Crystalline Celesta / Pentatonic Chimes at Peak Aerodynamic Milestones
    chimes = np.zeros(n_samples, dtype=np.float32)
    # Chime triggers: t=1.0s (Inflow), t=4.2s (Curvature Attachment), t=8.0s (Peak Lift 48 N/m), t=12.2s (Max Stability)
    chime_times = [1.0, 4.2, 8.0, 12.2]
    chime_freqs = [880.0, 1174.66, 1567.98, 1760.0]  # A5, D6, G6, A6

    for c_t, c_f in zip(chime_times, chime_freqs):
        tau = t - c_t
        mask = tau >= 0.0
        decay = np.zeros_like(t)
        decay[mask] = np.exp(-tau[mask] * 3.8)
        chimes += np.sin(2.0 * np.pi * c_f * tau) * decay * 0.22

    # 5. Stereo Panning Architecture:
    # Jet enters from left (-0.6), wraps around cylinder to right and downwards (+0.7)
    pan_track = -0.55 + 1.25 * np.clip(t / 8.0, 0.0, 1.0)  # [-0.55, +0.70]
    left_gain = np.sqrt(0.5 * (1.0 - pan_track)).astype(np.float32)
    right_gain = np.sqrt(0.5 * (1.0 + pan_track)).astype(np.float32)

    left_channel = (jet_hiss * 0.9 + sub_bass * 0.7 + whoosh_noise * left_gain + chimes * 0.7)
    right_channel = (jet_hiss * 0.9 + sub_bass * 0.7 + whoosh_noise * right_gain + chimes * 0.7)

    # Master Limiter & Normalization (-1.0 dBFS Peak)
    max_val = max(float(np.max(np.abs(left_channel))), float(np.max(np.abs(right_channel))), 1e-6)
    target_peak = 0.89  # -1.0 dBFS headroom
    norm_factor = target_peak / max_val

    left_final = np.clip(left_channel * norm_factor, -1.0, 1.0)
    right_final = np.clip(right_channel * norm_factor, -1.0, 1.0)

    # Interleave to 16-bit PCM Stereo
    left_int16 = (left_final * 32767).astype(np.int16)
    right_int16 = (right_final * 32767).astype(np.int16)

    stereo_interleaved = np.empty((n_samples * 2,), dtype=np.int16)
    stereo_interleaved[0::2] = left_int16
    stereo_interleaved[1::2] = right_int16

    with wave.open(output_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo_interleaved.tobytes())

    print(f"[OK] Coanda procedural audio generated: {output_wav} ({duration:.1f}s, 44.1 kHz Stereo)")
    return output_wav


if __name__ == "__main__":
    test_wav = r"C:\Users\andre\OneDrive\Desktop\Continuum Lab\RENDERS\32 Efecto Coanda y Adherencia de Flujo Curvo\extra\audio\coanda_cinematic_audio.wav"
    generate_coanda_audio(test_wav)
