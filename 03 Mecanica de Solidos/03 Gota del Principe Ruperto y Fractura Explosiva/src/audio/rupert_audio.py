"""
Continuum Lab - Procedural High-Fidelity Audio Synthesizer: Prince Rupert's Drop
Module: 03 Mecánica de Sólidos / 03 Gota del Príncipe Ruperto y Fractura Explosiva
File: src/audio/rupert_audio.py

Audio Architecture:
  - 44.1 kHz Stereo 16-bit PCM (WAV)
  - Phase 1: Indestructible Head Impact (Anvil/Bullet ricochet transient + sub-bass punch)
  - Phase 2: Tail Snip Transient (Sharp high-Q wire-cutter glass clink)
  - Phase 3: Supersonic Mach 5 Shockwave (Visceral np.tanh sub-bass boom at 42 Hz)
  - Phase 3b: Explosive Glass Pulverization (Micro-crack bifurcation crystalline chimes)
  - Phase 4: Infinite loop stereo tail resolution with generous headroom
"""

import math
import wave
import struct
from pathlib import Path
import numpy as np


def generate_rupert_drop_audio(output_wav: str, duration: float = 16.0, sample_rate: int = 44100):
    n_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1. Subtle Ambient Studio Drone (50 Hz deep foundation with gentle breathing)
    ambient_drone = 0.05 * np.sin(2.0 * np.pi * 50.0 * t) * (1.0 + 0.2 * np.sin(2.0 * np.pi * 0.25 * t))
    left += ambient_drone
    right += ambient_drone

    # 2. Bullet / Hydraulic Press Ricochet Impact on Indestructible Head at t = 2.0s
    t_hit = 2.0
    hit_mask = (t >= t_hit) & (t < t_hit + 2.0)
    dt_hit = t[hit_mask] - t_hit
    if len(dt_hit) > 0:
        # Sharp high-frequency mechanical transient (bullet ping / anvil clang)
        metal_clang = (
            0.55 * np.sin(2.0 * np.pi * 1850.0 * dt_hit) * np.exp(-12.0 * dt_hit)
            + 0.35 * np.sin(2.0 * np.pi * 3200.0 * dt_hit) * np.exp(-22.0 * dt_hit)
            + 0.25 * np.sin(2.0 * np.pi * 4800.0 * dt_hit) * np.exp(-35.0 * dt_hit)
        )
        # Deep contact thump
        thump = 0.65 * np.sin(2.0 * np.pi * 75.0 * dt_hit) * np.exp(-8.0 * dt_hit)
        punch = np.tanh(1.8 * (metal_clang + thump))
        left[hit_mask] += punch * 0.95
        right[hit_mask] += punch * 0.90

    # 3. Pliers Snip / Tail Breach at t = 7.5s (The Critical Trigger)
    t_snip = 7.5
    snip_mask = (t >= t_snip) & (t < t_snip + 0.25)
    dt_snip = t[snip_mask] - t_snip
    if len(dt_snip) > 0:
        # Sharp metallic wire-cutter bite & glass notch clink
        snip_transient = (
            0.70 * np.sin(2.0 * np.pi * 4200.0 * dt_snip) * np.exp(-85.0 * dt_snip)
            + 0.40 * np.sin(2.0 * np.pi * 6500.0 * dt_snip) * np.exp(-110.0 * dt_snip)
        )
        left[snip_mask] += snip_transient * 0.85
        right[snip_mask] += snip_transient * 0.95

    # 4. Supersonic Mach 5 Explosive Shockwave & Glass Pulverization (t = 7.52s to 13.5s)
    t_exp = 7.52
    exp_mask = (t >= t_exp) & (t < 13.5)
    dt_exp = t[exp_mask] - t_exp
    if len(dt_exp) > 0:
        # Massive visceral sub-bass pulse (42 Hz) with non-linear saturation
        sub_boom = 0.95 * np.sin(2.0 * np.pi * 42.0 * dt_exp) * np.exp(-1.4 * dt_exp)
        sub_dist = np.tanh(3.5 * sub_boom)

        # Supersonic acoustic shockwave whoosh (pink/white noise filtered expansion)
        rng = np.random.default_rng(2026)
        noise = rng.uniform(-1.0, 1.0, len(dt_exp))
        # Envelope that peaks within 0.15s and rolls off smoothly
        env_whoosh = (dt_exp / 0.18) * np.exp(-dt_exp / 0.8)
        whoosh = 0.45 * noise * env_whoosh

        # Crystalline fragmentation cascade (thousands of micro-crack bifurcations)
        # Spatial chimes panning across stereo field
        freqs_chimes = [2400.0, 3150.0, 3920.0, 4650.0, 5400.0, 6800.0]
        chimes_left = np.zeros_like(dt_exp)
        chimes_right = np.zeros_like(dt_exp)
        for idx, f in enumerate(freqs_chimes):
            delay = 0.05 * idx
            env_c = np.maximum(0.0, (dt_exp - delay)) * np.exp(-1.8 * np.maximum(0.0, (dt_exp - delay)))
            pan = (idx / (len(freqs_chimes) - 1))  # 0.0 (left) to 1.0 (right)
            chime_tone = 0.22 * np.sin(2.0 * np.pi * f * dt_exp) * env_c
            chimes_left += chime_tone * (1.0 - pan)
            chimes_right += chime_tone * pan

        left[exp_mask] += 0.85 * sub_dist + 0.65 * whoosh + chimes_left
        right[exp_mask] += 0.85 * sub_dist + 0.70 * whoosh + chimes_right

    # 5. Ethereal Glass Dust Re-nucleation Shimmer (t = 13.5s to 16.0s)
    reset_mask = (t >= 13.5)
    dt_reset = t[reset_mask] - 13.5
    if len(dt_reset) > 0:
        fade_out = np.exp(-1.5 * dt_reset)
        shimmer = 0.12 * np.sin(2.0 * np.pi * 1200.0 * dt_reset) * fade_out
        left[reset_mask] += shimmer
        right[reset_mask] += shimmer

    # 6. Master Limiting & Headroom Protection (Target peak at -1.5 dBFS)
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6)
    target_peak = 0.84  # -1.5 dBFS headroom for background music / voiceover
    scale = target_peak / peak if peak > target_peak else 1.0

    left = np.clip(left * scale, -0.98, 0.98)
    right = np.clip(right * scale, -0.98, 0.98)

    # 7. Write 16-bit PCM WAV
    Path(output_wav).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(output_wav, "w") as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)

        # Interleave stereo
        stereo_int16 = np.empty((n_samples * 2,), dtype=np.int16)
        stereo_int16[0::2] = (left * 32767.0).astype(np.int16)
        stereo_int16[1::2] = (right * 32767.0).astype(np.int16)
        wav_file.writeframes(stereo_int16.tobytes())

    print(f"[OK] Audio cinematográfico generado exitosamente ({duration}s @ {sample_rate} Hz): {output_wav}")


if __name__ == "__main__":
    generate_rupert_drop_audio("rupert_test_audio.wav")
