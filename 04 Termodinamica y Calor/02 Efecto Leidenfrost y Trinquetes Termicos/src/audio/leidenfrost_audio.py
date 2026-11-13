"""
Continuum Lab - 04 Termodinámica y Calor
Módulo 02: Efecto Leidenfrost y Trinquetes Térmicos (Thermal Ratchet Propulsion)
File: src/audio/leidenfrost_audio.py

Generador de Audio Cinematográfico Procedural de Alto Impacto (44.1 kHz Estéreo WAV)
Estándares de Diseño Sonoro de Continuum Lab:
  1. Impactos y Transientes Nítidos: Clics rítmicos de paso de diente de trinquete y micro-burbujas iniciales.
  2. Sub-bass Cinemático Visceral: Resonancia térmica profunda (48 Hz modulado con saturación no lineal np.tanh).
  3. Textura Física Continua: Siseo suave del chorro de vapor laminar bajo la gota (fricción cero).
  4. Resonancias Marangoni: Chimes cristalinos en 2.8 kHz y 4.2 kHz sincronizados con gradientes térmicos.
  5. Espacio Acústico (Headroom): Recorte suave en frecuencias medias para voz y música de fondo.
  6. Envolvente de Bucle Continuo C^1 de 16.0s.
"""

import math
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wavfile


def generate_leidenfrost_audio(output_wav_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """
    Sintetiza el paisaje sonoro estéreo procedural para la simulación del Efecto Leidenfrost.
    """
    Path(output_wav_path).parent.mkdir(parents=True, exist_ok=True)
    n_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    # 1. Capa de Vapor Laminar: Siseo de Ebullición en Película (Film Boiling Hiss)
    rng = np.random.default_rng(2026)
    raw_noise = rng.normal(0.0, 1.0, n_samples)
    kernel_size = 48
    kernel = np.ones(kernel_size) / kernel_size
    vapor_hiss = np.convolve(raw_noise, kernel, mode="same") * 0.16

    # Modulación armónica suave del flujo de vapor a lo largo del ciclo de 16s
    vapor_mod = 1.0 + 0.18 * np.sin(2.0 * np.pi * t / duration) + 0.08 * np.sin(4.0 * np.pi * t / duration)
    vapor_hiss *= vapor_mod

    # 2. Capa Sub-bass Cinemático: Resonancia Térmica Incandescente (46 Hz con saturación np.tanh)
    sub_freq = 46.0
    sub_raw = np.sin(2.0 * np.pi * sub_freq * t) * (1.0 + 0.35 * np.sin(2.0 * np.pi * 2.0 * t / duration))
    # Armónico de segundo orden cálido
    sub_raw += 0.3 * np.sin(2.0 * np.pi * (sub_freq * 2.0) * t)
    sub_bass = np.tanh(sub_raw * 1.7) * 0.34

    # 3. Capa Transientes de Trinquete (Sawtooth Ratchet Step Whooshes)
    ratchet_transients = np.zeros(n_samples)
    # Rampa rítmica de dientes: frecuencia de cruce f_step ~ 8.0 Hz
    step_interval = 0.125  # Cada 125 ms la gota cruza un trinquete
    step_times = np.arange(0.1, duration - 0.1, step_interval)
    decay_len = int(0.018 * sample_rate)  # 18 ms decay

    for st in step_times:
        idx_start = int(st * sample_rate)
        idx_end = min(n_samples, idx_start + decay_len)
        actual_len = idx_end - idx_start
        if actual_len > 0:
            dt_step = np.linspace(0, 0.018, actual_len)
            freq_step = 1850.0 * np.exp(-dt_step * 160.0)
            step_env = np.exp(-dt_step * 210.0)
            step_wave = np.sin(2.0 * np.pi * freq_step * dt_step) * step_env
            ratchet_transients[idx_start:idx_end] += step_wave * 0.38

    # 4. Capa Cristalina: Resonancia de Convección Marangoni & Calor Radiante (2.8 kHz y 4.2 kHz)
    chime_carrier1 = np.sin(2.0 * np.pi * 2840.0 * t)
    chime_carrier2 = np.sin(2.0 * np.pi * 4250.0 * t)
    chime_mod = np.maximum(0.0, np.sin(2.0 * np.pi * 1.5 * t)) ** 3
    marangoni_chimes = (chime_carrier1 * 0.55 + chime_carrier2 * 0.45) * chime_mod * 0.18

    # 5. Paneo Espacial Estéreo Dinámico (la gota avanza de izquierda a derecha sobre el trinquete)
    tau = (t % duration) / duration
    # Movimiento hacia la derecha en cada ciclo
    pan_r = 0.35 + 0.30 * ((t * 0.5) % 1.0)
    pan_l = 1.0 - pan_r

    left_ch = (vapor_hiss * 0.75 + sub_bass * 0.90 + ratchet_transients * pan_l + marangoni_chimes * 0.70)
    right_ch = (vapor_hiss * 0.75 + sub_bass * 0.90 + ratchet_transients * pan_r + marangoni_chimes * 0.85)

    # 6. Envolvente de Bucle Infinito Perfecto (Fade in/out de 0.08 s en bordes)
    fade_len = int(0.08 * sample_rate)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0, np.pi, fade_len)))

    left_ch[:fade_len] *= fade_in
    left_ch[-fade_len:] *= fade_out
    right_ch[:fade_len] *= fade_in
    right_ch[-fade_len:] *= fade_out

    # Normalización con Headroom (-1.2 dB = 0.87)
    stereo = np.column_stack([left_ch, right_ch])
    max_peak = np.max(np.abs(stereo))
    if max_peak > 1e-6:
        stereo = stereo * (0.87 / max_peak)

    stereo_int16 = (stereo * 32767.0).astype(np.int16)
    wavfile.write(output_wav_path, sample_rate, stereo_int16)
    print(f"[OK] Audio procedural cinematográfico exportado: {output_wav_path}")
