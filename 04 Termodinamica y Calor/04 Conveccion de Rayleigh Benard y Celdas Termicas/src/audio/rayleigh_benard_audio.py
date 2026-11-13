"""
Continuum Lab - 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
Procedural Audio Synthesizer (44.1 kHz 16-bit Stereo WAV)
Adheres to Continuum Lab Audio Standards:
- Low-frequency thermal rumble (tanh-saturated sub-bass @ 44-55 Hz)
- Visceral convective updraft whooshes reactive to roll velocity
- High-impact onset bifurcation transient at Ra = Ra_c
- Crystalline buoyant plume celesta chimes
- Clean headroom (-1.5 dB peak limiter) for social media background music
"""

import os
import math
import numpy as np
from scipy.io import wavfile


def generate_rayleigh_benard_audio(
    output_wav_path: str,
    duration: float = 16.0,
    sample_rate: int = 44100
):
    num_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, num_samples, endpoint=False)

    # 1. Thermal Rumble Sub-Bass (44 Hz -> 55 Hz as Rayleigh number increases)
    # Frequency ramps slightly as buoyancy convection intensifies
    freq_sub = 44.0 + 11.0 * np.clip((t - 3.0) / 5.0, 0.0, 1.0)
    phase_sub = 2.0 * np.pi * np.cumsum(freq_sub) / sample_rate
    raw_sub = np.sin(phase_sub) + 0.35 * np.sin(2.0 * phase_sub)

    # Warm analog saturation via hyperbolic tangent
    sub_bass = np.tanh(1.8 * raw_sub) * 0.45

    # Amplitude envelope: rises smoothly after onset of convection
    sub_env = np.where(t < 3.0, 0.15 + 0.10 * (t / 3.0), 0.25 + 0.45 * np.clip((t - 3.0) / 4.0, 0.0, 1.0))
    sub_bass = sub_bass * sub_env

    # 2. Convective Flow Hydrodynamic Whooshes (Filtered Noise modulated by roll velocity)
    np.random.seed(42)
    white_noise = np.random.normal(0, 1.0, num_samples)

    # Convective circulation intensity: peaks in steady convection
    circ_intensity = np.clip((t - 3.2) / 3.5, 0.0, 1.0)
    # Slow rhythmic breathing of convection rolls (period ~ 2.4s)
    roll_pulse = 0.5 + 0.5 * np.sin(2.0 * np.pi * t / 2.4) ** 2
    whoosh_env = circ_intensity * (0.4 + 0.6 * roll_pulse)

    # Simple lowpass filter on noise
    from scipy.signal import butter, sosfilt
    sos = butter(4, [120, 1200], btype='bandpass', fs=sample_rate, output='sos')
    filtered_whoosh = sosfilt(sos, white_noise)
    whoosh = filtered_whoosh * whoosh_env * 0.30

    # 3. High-Impact Bifurcation Transient (Ra = Ra_c at t = 3.2s)
    onset_t = 3.2
    transient = np.zeros(num_samples)
    idx_onset = int(onset_t * sample_rate)
    if idx_onset < num_samples:
        transient_dur = 0.8
        trans_len = min(int(transient_dur * sample_rate), num_samples - idx_onset)
        tt = np.linspace(0, transient_dur, trans_len, endpoint=False)
        # Deep kick + resonant ring
        kick = np.sin(2.0 * np.pi * (110.0 * np.exp(-tt * 15.0) + 48.0) * tt) * np.exp(-tt * 6.0)
        chime = np.sin(2.0 * np.pi * 880.0 * tt) * np.exp(-tt * 4.0) + 0.5 * np.sin(2.0 * np.pi * 1320.0 * tt) * np.exp(-tt * 5.0)
        transient[idx_onset : idx_onset + trans_len] = (0.7 * kick + 0.4 * chime) * 0.55

    # 4. Buoyant Plume Celesta Chimes (Plume crests hitting top plate at t = 5.8s, 8.2s, 10.6s, 13.0s)
    chimes = np.zeros(num_samples)
    ping_times = [5.8, 8.2, 10.6, 13.0]
    ping_freqs = [987.77, 1174.66, 1318.51, 1567.98]  # B5, D6, E6, G6 pentatonic

    for p_t, p_f in zip(ping_times, ping_freqs):
        p_idx = int(p_t * sample_rate)
        if p_idx < num_samples:
            p_dur = 1.2
            p_len = min(int(p_dur * sample_rate), num_samples - p_idx)
            ptt = np.linspace(0, p_dur, p_len, endpoint=False)
            ping_wave = (
                np.sin(2.0 * np.pi * p_f * ptt) * np.exp(-ptt * 3.5)
                + 0.4 * np.sin(2.0 * np.pi * (p_f * 2.0) * ptt) * np.exp(-ptt * 5.0)
            )
            chimes[p_idx : p_idx + p_len] += ping_wave * 0.22

    # Mix channels (Stereo panning)
    left_channel = sub_bass * 0.95 + whoosh * 0.85 + transient * 0.9 + chimes * 0.75
    right_channel = sub_bass * 0.95 + whoosh * 0.95 + transient * 0.9 + chimes * 0.95

    # Stereo widening on whoosh and chimes
    left_channel += 0.15 * np.sin(2.0 * np.pi * 0.4 * t) * whoosh
    right_channel -= 0.15 * np.sin(2.0 * np.pi * 0.4 * t) * whoosh

    # Peak Limiter (-1.5 dB = ~0.84 max amplitude)
    max_val = max(np.max(np.abs(left_channel)), np.max(np.abs(right_channel)), 1e-6)
    target_peak = 0.82
    if max_val > target_peak:
        left_channel = (left_channel / max_val) * target_peak
        right_channel = (right_channel / max_val) * target_peak

    # Fade-in (0.2s) & Fade-out (0.5s)
    fade_in_len = int(0.2 * sample_rate)
    fade_out_len = int(0.5 * sample_rate)
    fade_in = np.linspace(0, 1, fade_in_len)
    fade_out = np.linspace(1, 0, fade_out_len)

    left_channel[:fade_in_len] *= fade_in
    right_channel[:fade_in_len] *= fade_in
    left_channel[-fade_out_len:] *= fade_out
    right_channel[-fade_out_len:] *= fade_out

    # Convert to 16-bit PCM
    stereo_pcm = np.stack([
        (left_channel * 32767).astype(np.int16),
        (right_channel * 32767).astype(np.int16)
    ], axis=1)

    os.makedirs(os.path.dirname(os.path.abspath(output_wav_path)), exist_ok=True)
    wavfile.write(output_wav_path, sample_rate, stereo_pcm)
    print(f"[OK] Diseno sonoro Rayleigh-Benard guardado con exito en: {output_wav_path}")
