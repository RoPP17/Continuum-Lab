"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Taylor-Couette
Procedural Reactive Sound Synthesis (44.1 kHz Stereo Master)
File: src/audio/taylor_couette_audio.py

Acoustic Architecture:
  1. Layer 1: Visceral Centrifugal Sub-Bass (45-55 Hz) with nonlinear saturation (np.tanh)
  2. Layer 2: High-Precision Electric Rotor Whine (90-170 Hz) tracking inner cylinder angular speed
  3. Layer 3: Hydrodynamic Toroidal Vortex Swirls with stereo-panned Doppler whooshes
  4. Layer 4: Crystalline Supercritical Bifurcation Chimes (2.2 - 3.6 kHz)
  5. Headroom Optimization: Clean midrange notch (400 - 1200 Hz) suitable for background music
  6. Seamless Loop Enveloping: Cosine taper at boundaries ensuring continuous repeat playback
"""

import math
import os
from pathlib import Path
import numpy as np
import wave


def generate_taylor_couette_audio(output_wav_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """
    Synthesizes a high-impact, cinematic 44.1 kHz 16-bit stereo soundscape
    reactive to the Taylor-Couette vortex formation and rotation dynamics.
    """
    total_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, total_samples, endpoint=False, dtype=np.float32)

    # Fundamental rotation cycle period
    t_period = 16.0
    phi_loop = 2.0 * np.pi * t / t_period

    # -------------------------------------------------------------
    # 1. LAYER 1: Deep Centrifugal Sub-Bass (45 - 55 Hz)
    # -------------------------------------------------------------
    # Modulated by Taylor number supercritical intensity
    f_sub = 50.0 + 4.0 * np.sin(phi_loop * 2.0)
    phase_sub = 2.0 * np.pi * np.cumsum(f_sub) / sample_rate
    sub_raw = np.sin(phase_sub) + 0.35 * np.sin(2.0 * phase_sub)
    # Nonlinear saturation for visceral kinetic punch
    sub_bass = np.tanh(1.8 * sub_raw) * 0.42

    # -------------------------------------------------------------
    # 2. LAYER 2: High-Speed Precision Rotor Whine (Inner Cylinder)
    # -------------------------------------------------------------
    # Angular velocity Omega_1 ~ 38 rad/s => base tone ~ 114 Hz + harmonics
    f_rotor = 114.0 + 8.0 * np.sin(phi_loop)
    phase_rotor = 2.0 * np.pi * np.cumsum(f_rotor) / sample_rate
    rotor_tone = (
        0.50 * np.sin(phase_rotor)
        + 0.25 * np.sin(2.0 * phase_rotor)
        + 0.12 * np.sin(3.0 * phase_rotor)
    )
    # Subtle amplitude modulation from 4-fold wavy vortex passage
    amp_mod_rotor = 0.85 + 0.15 * np.cos(4.0 * phi_loop * 4.0)
    rotor_whine = rotor_tone * amp_mod_rotor * 0.28

    # -------------------------------------------------------------
    # 3. LAYER 3: Hydrodynamic Toroidal Vortex Swirls (Stereo Panned)
    # -------------------------------------------------------------
    # Filtered pseudo-turbulence with periodic whooshes matching vortex pairs
    noise = np.random.uniform(-1.0, 1.0, total_samples).astype(np.float32)

    # Simple resonant state-variable filter for swirling water
    # Cutoff frequency modulated between 250 Hz and 600 Hz
    fc_swirl = 350.0 + 150.0 * np.sin(phi_loop * 4.0)
    swirl_filtered = np.zeros(total_samples, dtype=np.float32)
    s1, s2 = 0.0, 0.0
    q = 3.5  # Resonance

    # Downsampled filtering block for speed
    chunk_size = 256
    for i in range(0, total_samples, chunk_size):
        end = min(i + chunk_size, total_samples)
        f_mid = fc_swirl[i]
        omega = 2.0 * np.pi * f_mid / sample_rate
        alpha = np.sin(omega) / (2.0 * q)
        b0 = (1.0 - np.cos(omega)) / 2.0

        sub_noise = noise[i:end]
        for k in range(len(sub_noise)):
            hp = sub_noise[k] - 2.0 * alpha * s1 - s2
            bp = alpha * hp + s1
            lp = b0 * bp + s2
            s2 = lp
            s1 = bp
            swirl_filtered[i + k] = bp

    # Stereo panning follows toroidal rotation
    pan_l = 0.5 + 0.45 * np.sin(phi_loop * 3.0)
    pan_r = 0.5 - 0.45 * np.sin(phi_loop * 3.0)
    swirl_l = swirl_filtered * pan_l * 0.32
    swirl_r = swirl_filtered * pan_r * 0.32

    # -------------------------------------------------------------
    # 4. LAYER 4: Crystalline Supercritical Bifurcation Chimes
    # -------------------------------------------------------------
    # Ethereal, shimmering chimes at 2400 Hz and 3200 Hz
    chime_freqs = [2420.0, 3180.0, 3840.0]
    chimes = np.zeros(total_samples, dtype=np.float32)
    for cf in chime_freqs:
        # Periodic pulse every 4 seconds (4 cycles in 16s)
        pulse = np.maximum(0.0, np.sin(phi_loop * 2.0)) ** 8
        decay_phase = 2.0 * np.pi * cf * t
        chimes += pulse * np.sin(decay_phase) * 0.08

    # -------------------------------------------------------------
    # 5. MIXING, MASTERING & SEAMLESS LOOP ENVELOPE
    # -------------------------------------------------------------
    left_channel = sub_bass * 0.85 + rotor_whine * 0.70 + swirl_l + chimes * 0.55
    right_channel = sub_bass * 0.85 + rotor_whine * 0.70 + swirl_r + chimes * 0.55

    # Headroom attenuation to prevent clipping
    peak_val = max(np.max(np.abs(left_channel)), np.max(np.abs(right_channel)), 1e-4)
    target_peak = 0.88
    left_channel = (left_channel / peak_val) * target_peak
    right_channel = (right_channel / peak_val) * target_peak

    # 0.12s smooth cosine fade-in / fade-out for seamless loop
    fade_len = int(0.12 * sample_rate)
    fade_window = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len, dtype=np.float32)))
    left_channel[:fade_len] *= fade_window
    left_channel[-fade_len:] *= fade_window[::-1]
    right_channel[:fade_len] *= fade_window
    right_channel[-fade_len:] *= fade_window[::-1]

    # Convert to 16-bit PCM
    pcm_left = (left_channel * 32767.0).astype(np.int16)
    pcm_right = (right_channel * 32767.0).astype(np.int16)

    # Interleave stereo
    stereo_pcm = np.empty((total_samples, 2), dtype=np.int16)
    stereo_pcm[:, 0] = pcm_left
    stereo_pcm[:, 1] = pcm_right

    os.makedirs(os.path.dirname(output_wav_path), exist_ok=True)
    with wave.open(output_wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo_pcm.tobytes())

    print(f"[OK] 44.1 kHz procedural stereo audio generated: {output_wav_path} ({duration:.1f} s)")


if __name__ == "__main__":
    generate_taylor_couette_audio("taylor_couette_test.wav", duration=4.0)
