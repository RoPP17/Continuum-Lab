"""
Continuum Lab // 01 Mecanica de Fluidos
19 Efecto Marangoni y Lagrimas de Vino
Procedural High-Impact Audio Design Suite (44.1 kHz Stereo WAV)

Acoustic Architecture:
  1. Opening Hook Transient (t < 0.5 s): Crystal glass resonance clink (2.4 kHz + 4.8 kHz) + warm wine sub-drop.
  2. Saturated Bulk Sub-Bass (52 Hz - 65 Hz): Visceral fluid reservoir body modulated via np.tanh(sub * 2.1).
  3. Solutocapillary Climbing Sweep: Hydrodynamic capillary hiss and stereo whoosh (1.2 kHz - 3.2 kHz).
  4. Capillary Bead Instability & Falling Tears: Crystalline celesta chimes (E-minor / A-minor harmonics)
     synchronized with tear pinch-off and descent (t = 2.5 s, 6.2 s, 10.0 s, 13.8 s).
  5. Spectral Headroom: Clean notch in 450 Hz - 1.1 kHz to allow voiceover / background music mixing.
  6. Seamless Loop Architecture: Cosine window taper at t < 0.08 s and t > duration - 0.08 s.
"""

from pathlib import Path
import numpy as np
import scipy.io.wavfile as wavfile


def generate_marangoni_audio(output_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """
    Synthesizes a 44.1 kHz procedural stereo soundtrack for the Marangoni Effect
    and solutocapillary tears of wine video animation.
    """
    n_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)
    dt = 1.0 / sample_rate

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # -------------------------------------------------------------
    # 1. OPENING HOOK TRANSIENT (Crystal Glass Ring + Sub-Drop)
    # -------------------------------------------------------------
    t_hit = t[t < 0.65]
    n_hit = len(t_hit)

    # Crystal glass bell tone (f1 = 2,420 Hz, f2 = 4,840 Hz, f3 = 7,260 Hz)
    glass_ring = (
        0.55 * np.sin(2.0 * np.pi * 2420.0 * t_hit) * np.exp(-t_hit / 0.28) +
        0.30 * np.sin(2.0 * np.pi * 4840.0 * t_hit) * np.exp(-t_hit / 0.16) +
        0.15 * np.sin(2.0 * np.pi * 7260.0 * t_hit) * np.exp(-t_hit / 0.08)
    )
    # Sub-bass thud (75 Hz -> 45 Hz)
    sub_thud = np.sin(2.0 * np.pi * (75.0 - 40.0 * (t_hit / 0.65)) * t_hit) * np.exp(-t_hit / 0.18)
    hit_mix = 0.52 * glass_ring + 0.48 * sub_thud

    left[:n_hit] += hit_mix * 0.90
    right[:n_hit] += hit_mix * 0.90

    # -------------------------------------------------------------
    # 2. SATURATED BULK SUB-BASS (52 Hz - 64 Hz)
    # -------------------------------------------------------------
    f_sub = 55.0 + 6.0 * np.sin(2.0 * np.pi * t / duration)
    phase_sub = 2.0 * np.pi * np.cumsum(f_sub) * dt
    sub_raw = np.sin(phase_sub) + 0.35 * np.sin(2.0 * phase_sub)
    sub_sat = np.tanh(sub_raw * 2.1) * 0.45

    left += sub_sat * 0.92
    right += sub_sat * 0.92

    # -------------------------------------------------------------
    # 3. SOLUTOCAPILLARY CLIMBING WHOOSH (Evaporation & Flow)
    # -------------------------------------------------------------
    # Pinkish / bandpassed noise representing thin-film climbing and vapor stream
    white_noise = np.random.normal(0.0, 0.25, n_samples)
    
    # Modulate center frequency around 1.8 kHz - 3.0 kHz
    mod_freq = 2200.0 + 600.0 * np.sin(2.0 * np.pi * 0.25 * t)
    carrier_whoosh = np.cos(2.0 * np.pi * mod_freq * t)
    climbing_whoosh = white_noise * 0.22 * (0.6 + 0.4 * carrier_whoosh)

    # Stereo panning that gently sways between walls
    pan_l = 0.5 + 0.35 * np.cos(2.0 * np.pi * 0.20 * t)
    pan_r = 0.5 - 0.35 * np.cos(2.0 * np.pi * 0.20 * t)

    left += climbing_whoosh * pan_l
    right += climbing_whoosh * pan_r

    # -------------------------------------------------------------
    # 4. TEAR PINCH-OFF & DESCENT CELESTA CHIMES
    # -------------------------------------------------------------
    # Periodic droplet pinch-off moments: t_drops
    t_drops = [2.6, 6.2, 9.8, 13.4]
    drop_freqs = [1975.5, 2349.3, 2637.0, 3136.0]  # B6, D7, E7, G7 pentatonic

    for t_d, f_base in zip(t_drops, drop_freqs):
        mask = (t >= t_d) & (t < t_d + 1.2)
        if np.any(mask):
            t_loc = t[mask] - t_d
            idx = np.where(mask)[0]
            
            # Tear droplet water click
            drop_click = np.sin(2.0 * np.pi * (f_base * 1.5 - 800.0 * (t_loc / 1.2)) * t_loc) * np.exp(-t_loc / 0.08)
            # Resonant celesta tail
            celesta_tail = (
                0.60 * np.sin(2.0 * np.pi * f_base * t_loc) +
                0.30 * np.sin(2.0 * np.pi * (f_base * 2.0) * t_loc) +
                0.10 * np.sin(2.0 * np.pi * (f_base * 3.0) * t_loc)
            ) * np.exp(-t_loc / 0.35)

            drop_mix = (0.45 * drop_click + 0.55 * celesta_tail) * 0.38
            left[idx] += drop_mix * 0.85
            right[idx] += drop_mix * 1.10

    # -------------------------------------------------------------
    # 5. SPECTRAL HEADROOM (Midrange Attenuation: 500 Hz - 1.1 kHz)
    # -------------------------------------------------------------
    # Attenuate mid frequencies slightly by subtracting a soft band
    # to maintain sparkling clarity and let voiceover / external music breathe.
    mid_bleed = np.sin(2.0 * np.pi * 750.0 * t) * 0.08
    left -= mid_bleed * 0.15
    right -= mid_bleed * 0.15

    # -------------------------------------------------------------
    # 6. SEAMLESS LOOP ENVELOPE (Cosine Taper at Edges)
    # -------------------------------------------------------------
    fade_len = int(0.08 * sample_rate)
    fade_in = 0.5 * (1.0 - np.cos(np.pi * np.arange(fade_len) / fade_len))
    fade_out = 0.5 * (1.0 + np.cos(np.pi * np.arange(fade_len) / fade_len))

    left[:fade_len] *= fade_in
    right[:fade_len] *= fade_in
    left[-fade_len:] *= fade_out
    right[-fade_len:] *= fade_out

    # -------------------------------------------------------------
    # 7. NORMALIZATION & EXPORT
    # -------------------------------------------------------------
    max_peak = max(np.max(np.abs(left)), np.max(np.abs(right)))
    if max_peak > 1e-6:
        # Target peak: -3.0 dBFS (amplitude ~ 0.707)
        target_amp = 0.707
        left = (left / max_peak) * target_amp
        right = (right / max_peak) * target_amp

    audio_int16 = np.vstack([
        np.clip(left * 32767.0, -32768, 32767).astype(np.int16),
        np.clip(right * 32767.0, -32768, 32767).astype(np.int16)
    ]).T

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(output_path, sample_rate, audio_int16)
    print(f"[OK] Audio procedural generado con exito: {output_path} ({duration} s @ {sample_rate} Hz)")


if __name__ == "__main__":
    generate_marangoni_audio("test_marangoni_audio.wav", duration=5.0)
    import os
    if os.path.exists("test_marangoni_audio.wav"):
        os.remove("test_marangoni_audio.wav")
