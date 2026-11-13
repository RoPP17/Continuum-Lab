"""
Continuum Lab // 01 Mecánica de Fluidos: Salto Hidráulico Circular y Agujero Blanco
Síntesis Procedural de Audio Cinematográfico Estéreo (44.1 kHz / 16-bit PCM WAV)
File: src/audio/hydraulic_jump_audio.py

Diseño Sonoro de Alto Impacto:
  - Transientes nítidos de impacto de chorro con ataque ultra-rápido (<5 ms)
  - Subgraves viscerales modulados (np.tanh) a 48-55 Hz en el frente de choque del salto
  - Barridos estéreo (whooshes reactivos) en el Doppler de las ondas convergentes
  - Campanillas de celesta pentatónicas afinadas (E-minor celestial) en los pulsos de bloqueo
  - Vaciado del rango medio (headroom -3.0 dB FS) para música de fondo en TikTok/Reels
"""

import math
from pathlib import Path
from typing import Optional
import numpy as np
from scipy.io import wavfile


def generate_hydraulic_jump_audio(
    output_wav: str,
    duration: float = 16.0,
    sample_rate: int = 44100
) -> str:
    """
    Sintetiza la pista de audio cinematográfica reactiva para el video vertical de 16.0s.
    """
    n_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1. Capa de Textura Hidrodinámica Continua (Chorro y Lámina Delgada)
    # Ruido rosa filtrado paso-bajo con modulación sutil
    rng = np.random.default_rng(2026)
    raw_noise = rng.normal(0.0, 0.25, n_samples)
    # Filtro IIR simple de paso-bajo para simular fluir continuo de agua
    water_flow = np.zeros(n_samples, dtype=np.float64)
    alpha_lowpass = 0.08
    for i in range(1, n_samples):
        water_flow[i] = water_flow[i - 1] * (1.0 - alpha_lowpass) + raw_noise[i] * alpha_lowpass

    flow_envelope = 0.18 + 0.06 * np.sin(2.0 * np.pi * t / duration)
    water_stream = water_flow * flow_envelope

    # 2. Capa de Subgraves Viscerales (Disipación del Salto y Rodillo Turbulento)
    # Oscilador 48 Hz con armónicos a 96 Hz y saturación no lineal np.tanh
    f_sub = 52.0
    sub_raw = np.sin(2.0 * np.pi * f_sub * t) + 0.35 * np.sin(2.0 * np.pi * (f_sub * 2.0) * t + 0.4)
    # Modulación de amplitud según la fase de turbulencia (intensificada en t in [3.8, 12.5])
    sub_mod = np.ones_like(t) * 0.20
    # Impulso en el bloqueo del horizonte (fase 2)
    sub_mod += 0.25 * np.exp(-0.5 * ((t - 5.5) / 1.5) ** 2)
    sub_mod += 0.30 * np.exp(-0.5 * ((t - 9.5) / 2.0) ** 2)
    sub_bass = np.tanh(sub_raw * sub_mod * 2.2) * 0.38

    # 3. Barridos Estéreo de Ondas Superficiales Convergentes (Doppler Whooshes)
    # Frecuencias moduladas exponencialmente entre 220 Hz y 680 Hz
    def synthesize_wave_whoosh(center_t: float, span_t: float = 1.6, pan_dir: float = 1.0):
        w_t = np.exp(-0.5 * ((t - center_t) / (span_t * 0.4)) ** 2)
        # Frecuencia sube progresivamente al comprimirse la onda contra el salto
        freq_sweep = 240.0 + 380.0 * np.clip((t - (center_t - span_t * 0.5)) / span_t, 0.0, 1.0)
        phase_arr = 2.0 * np.pi * np.cumsum(freq_sweep) / sample_rate
        osc = np.sin(phase_arr) * w_t * 0.22
        pan_l = 0.5 * (1.0 - pan_dir * np.sin(np.pi * (t - center_t) / span_t))
        pan_r = 1.0 - pan_l
        return osc * np.clip(pan_l, 0.0, 1.0), osc * np.clip(pan_r, 0.0, 1.0)

    wl1, wr1 = synthesize_wave_whoosh(center_t=4.6, span_t=1.4, pan_dir=-0.7)
    wl2, wr2 = synthesize_wave_whoosh(center_t=6.8, span_t=1.4, pan_dir=0.8)
    wl3, wr3 = synthesize_wave_whoosh(center_t=9.2, span_t=1.5, pan_dir=-0.5)

    # 4. Campanillas Celestiales de Resonancia Cuántica Análoga (Pentatónica de Mi menor)
    # Frecuencias de resonancia: E5 (659 Hz), G5 (784 Hz), A5 (880 Hz), B5 (988 Hz), D6 (1175 Hz), E6 (1318 Hz)
    chimes = [
        (4.2, 659.25, 0.22, -0.6),
        (5.5, 783.99, 0.26, 0.5),
        (6.9, 987.77, 0.28, -0.4),
        (8.4, 1174.66, 0.25, 0.7),
        (10.2, 880.00, 0.22, -0.3),
        (11.8, 1318.51, 0.24, 0.4),
        (13.6, 783.99, 0.20, -0.5),
        (15.2, 659.25, 0.18, 0.0),
    ]

    chime_left = np.zeros(n_samples, dtype=np.float64)
    chime_right = np.zeros(n_samples, dtype=np.float64)

    for onset, freq, amp, pan in chimes:
        mask = t >= onset
        dt_chime = t[mask] - onset
        # Envolvente exponencial con caída suave
        decay = np.exp(-dt_chime * 3.5)
        # Tono puro con armónico cristalino
        tone = (np.sin(2.0 * np.pi * freq * dt_chime) + 0.25 * np.sin(4.0 * np.pi * freq * dt_chime)) * decay
        l_factor = 0.5 * (1.0 - pan)
        r_factor = 0.5 * (1.0 + pan)
        chime_left[mask] += tone * amp * l_factor
        chime_right[mask] += tone * amp * r_factor

    # 5. Mezcla y Espacialización Estéreo
    left += water_stream * 0.75 + sub_bass + wl1 + wl2 + wl3 + chime_left
    right += water_stream * 0.75 + sub_bass + wr1 + wr2 + wr3 + chime_right

    # Paneo decorativo suave para el fluir continuo
    stereo_sway = 0.08 * np.sin(2.0 * np.pi * 0.25 * t)
    left *= (1.0 + stereo_sway)
    right *= (1.0 - stereo_sway)

    # 6. Masterización y Headroom (-3.0 dB FS = factor 0.707)
    peak_val = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-4)
    target_peak = 0.707  # -3.0 dB FS
    gain = target_peak / peak_val

    left = np.clip(left * gain, -0.999, 0.999)
    right = np.clip(right * gain, -0.999, 0.999)

    stereo_16bit = np.column_stack((
        (left * 32767.0).astype(np.int16),
        (right * 32767.0).astype(np.int16)
    ))

    Path(output_wav).parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(output_wav, sample_rate, stereo_16bit)
    print(f"[OK] Audio cinematográfico WAV exportado ({duration:.1f}s, 44.1 kHz estéreo, peak -3dB): {output_wav}")
    return output_wav
