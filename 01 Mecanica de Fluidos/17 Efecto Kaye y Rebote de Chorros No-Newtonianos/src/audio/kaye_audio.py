"""
Continuum Lab // 01 Mecánica de Fluidos
17 Efecto Kaye y Rebote de Chorros No-Newtonianos (The Kaye Effect & Leaping Liquid Stream)
Módulo de Diseño Sonoro Procedural Cinematográfico (44.1 kHz Estéreo WAV)

Diseñado con amplio headroom para voz en off y música de fondo:
- Ataque percusivo inicial con transiente de enganche.
- Zumbido hidrodinámico de flujo laminar y cuerpo viscoelástico con saturación no lineal (np.tanh).
- Siseo de alta frecuencia de la micro-película de aire atrapada (lubricación por cizalla).
- Barrido acústico estéreo de la catapulta del chorro (Kaye leaping whoosh).
- Campanillas cristalinas en los vértices parabólicos del filamento eyectado.
"""

import math
import struct
import wave
from pathlib import Path
import numpy as np


def generate_kaye_audio(output_wav_path: str, duration: float = 16.0, sample_rate: int = 44100) -> str:
    """Sintetiza una pista de audio cinematográfica estéreo a 44.1 kHz optimizada para video vertical 9:16."""
    Path(output_wav_path).parent.mkdir(parents=True, exist_ok=True)
    num_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, num_samples, endpoint=False)

    # 1. Capa Subgrave Viscoelástica Modulada (48 Hz - 68 Hz) con saturación no lineal
    # Zumbido visceral del chorro continuo y el charco en resonancia
    sub_freq = 52.0 + 12.0 * np.sin(2.0 * np.pi * 0.25 * t)
    sub_phase = np.cumsum(2.0 * np.pi * sub_freq / sample_rate)
    sub_bass = 0.32 * np.tanh(1.7 * np.sin(sub_phase))

    # Envelope de respiración para el subgrave
    sub_env = 0.3 + 0.7 * np.clip(t / 1.5, 0.0, 1.0)
    sub_bass *= sub_env

    # 2. Zumbido Armónico de Cizalla y Vertido Laminar (120 Hz y 240 Hz)
    pour_f1 = 125.0
    pour_f2 = 250.0
    flutter = 1.0 + 0.02 * np.sin(2.0 * np.pi * 3.8 * t)
    pour_tone = 0.12 * np.sin(2.0 * np.pi * pour_f1 * flutter * t) + 0.06 * np.sin(2.0 * np.pi * pour_f2 * flutter * t)

    # 3. Siseo de la Micro-Película de Aire y Capa de Deslizamiento (> 3.5 kHz)
    # Ruido coloreado de alta frecuencia que simula el colchón de aire deslizante
    noise = np.random.uniform(-1.0, 1.0, num_samples)
    kernel_size = 11
    high_hiss = 0.06 * np.convolve(noise, np.ones(kernel_size) / kernel_size, mode="same")
    hiss_mod = 0.6 + 0.4 * np.sin(2.0 * np.pi * 0.5 * t)
    high_hiss *= hiss_mod

    # 4. Barrido Acústico Estéreo de Salto y Catapulta (Kaye Leaping Sweep)
    # Ciclo repetitivo de despegue y salto cada 4.0 segundos
    cycle_period = 4.0
    cycle_phase = (t % cycle_period) / cycle_period
    leap_trigger = np.clip((cycle_phase - 0.2) / 0.6, 0.0, 1.0)
    
    sweep_freq = 160.0 + 380.0 * (leap_trigger ** 1.3)
    sweep_phase = np.cumsum(2.0 * np.pi * sweep_freq / sample_rate)
    leap_whoosh = 0.18 * np.sin(sweep_phase) * np.sin(np.pi * leap_trigger)

    # Paneo estéreo reactivo: de izquierda (impacto x=460) a derecha (vértice/alcance x=880)
    pan_l = 0.7 - 0.4 * leap_trigger
    pan_r = 0.3 + 0.4 * leap_trigger

    # 5. Impacto Transiente Inicial (Hook de Retención en primeros 0.4s)
    impact_t = np.clip(t - 0.04, 0.0, 1.0)
    impact = 0.50 * np.exp(-16.0 * impact_t) * np.sin(2.0 * np.pi * 88.0 * impact_t)

    # 6. Campanillas Cristalinas de Vértice Parabólico (en hit de cada ciclo)
    chimes = np.zeros(num_samples)
    for hit_time in [2.2, 6.2, 10.2, 14.2]:
        dt_hit = t - hit_time
        mask = (dt_hit >= 0.0) & (dt_hit < 1.2)
        if np.any(mask):
            tau = dt_hit[mask]
            # Armónicos cristalinos en 2150 Hz y 3225 Hz
            chime_sig = 0.08 * np.exp(-5.0 * tau) * (
                np.sin(2.0 * np.pi * 2150.0 * tau) + 0.5 * np.sin(2.0 * np.pi * 3225.0 * tau)
            )
            chimes[mask] += chime_sig

    # Mezcla estéreo limpia con vaciado del rango medio (Headroom para música de fondo)
    left_mix = sub_bass * 0.7 + pour_tone * 0.6 + high_hiss * 0.5 + leap_whoosh * pan_l + impact * 0.6 + chimes * 0.5
    right_mix = sub_bass * 0.7 + pour_tone * 0.6 + high_hiss * 0.5 + leap_whoosh * pan_r + impact * 0.4 + chimes * 0.7

    # Envolvente cosenoidal suave de bucle infinito (0.08s en extremos)
    fade_len = int(0.08 * sample_rate)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fade_len)))

    left_mix[:fade_len] *= fade_in
    left_mix[-fade_len:] *= fade_out
    right_mix[:fade_len] *= fade_in
    right_mix[-fade_len:] *= fade_out

    # Master Limiter suave con np.tanh para evitar clipping
    peak_l = np.max(np.abs(left_mix))
    peak_r = np.max(np.abs(right_mix))
    max_peak = max(peak_l, peak_r, 1e-6)
    if max_peak > 0.92:
        left_mix = 0.92 * np.tanh(left_mix / max_peak)
        right_mix = 0.92 * np.tanh(right_mix / max_peak)

    # Conversión a enteros de 16 bits
    left_i16 = (left_mix * 32767.0).astype(np.int16)
    right_i16 = (right_mix * 32767.0).astype(np.int16)

    # Entrelazar canales estéreo (L, R, L, R)
    stereo_interleaved = np.empty((num_samples * 2,), dtype=np.int16)
    stereo_interleaved[0::2] = left_i16
    stereo_interleaved[1::2] = right_i16

    with wave.open(str(output_wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo_interleaved.tobytes())

    print(f"[OK] Audio procedural generado exitosamente: {output_wav_path} ({duration}s @ {sample_rate} Hz)")
    return str(output_wav_path)
