"""
Continuum Lab - 01 Mecánica de Fluidos
Módulo 11: Inestabilidad de Plateau-Rayleigh
File: src/audio/plateau_rayleigh_audio.py

Generador de Audio Cinematográfico Procedural de Alto Impacto (44.1 kHz Estéreo WAV)
Estándares de Diseño Sonoro de Continuum Lab:
  1. Impactos y Transientes Nítidos: Clics y chasquidos de pellizco capilar (pinch-off, ataque < 5 ms).
  2. Sub-bass Cinemático Visceral: Oscilación gravitatoria-inercial (40-60 Hz con saturación np.tanh).
  3. Textura Física Continua: Hiss hidrodinámico del chorro laminar con modulación de velocidad.
  4. Resonancias de Kelvin: Chimes cristalinos de oscilación de gotas (1.5 kHz - 3.8 kHz).
  5. Headroom para Música de Fondo: Ecualización con recorte suave en rango medio.
  6. Envolvente de Bucle Perfecto de 16.0s.
"""

import math
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wavfile


def generate_plateau_rayleigh_audio(output_wav_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """
    Sintetiza el paisaje sonoro estéreo para la simulación de Plateau-Rayleigh.
    """
    Path(output_wav_path).parent.mkdir(parents=True, exist_ok=True)
    n_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    # 1. Capa Continua: Flujo Laminar y Siseo Hidrodinámico
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, 1.0, n_samples)
    # Suavizado de ruido para emular chorro líquido continuo
    kernel_size = 64
    kernel = np.ones(kernel_size) / kernel_size
    fluid_hiss = np.convolve(noise, kernel, mode="same") * 0.18

    # Modulación armónica del flujo a lo largo del ciclo de 16s
    flow_mod = 1.0 + 0.15 * np.sin(2.0 * np.pi * t / duration)
    fluid_hiss *= flow_mod

    # 2. Capa Sub-bass: Pulsos Inerciales de Pinch-Off (45 Hz con np.tanh)
    # Eventos periódicos de desprendimiento de gota: f_drop ~ 88 Hz (reducido a escala audible ritmada)
    sub_freq = 48.0
    sub_raw = np.sin(2.0 * np.pi * sub_freq * t) * (1.0 + 0.4 * np.sin(2.0 * np.pi * 3.0 * t))
    sub_bass = np.tanh(sub_raw * 1.8) * 0.32

    # 3. Capa Transientes de Pellizco Capilar (Pinch-off snaps)
    pinch_transients = np.zeros(n_samples)
    # Generar chasquidos nítidos en momentos periódicos de rotura del filamento
    snap_interval = 0.45  # Cada 450 ms se produce un pinch-off
    snap_times = np.arange(0.2, duration - 0.2, snap_interval)
    decay_len = int(0.025 * sample_rate)  # 25 ms decay

    for st in snap_times:
        idx_start = int(st * sample_rate)
        idx_end = min(n_samples, idx_start + decay_len)
        actual_len = idx_end - idx_start
        if actual_len > 0:
            dt_snap = np.linspace(0, 0.025, actual_len)
            # Frecuencia alta cayendo rápidamente (chasquido capilar de tensión superficial)
            freq_snap = 3200.0 * np.exp(-dt_snap * 140.0)
            snap_env = np.exp(-dt_snap * 180.0)
            snap_wave = np.sin(2.0 * np.pi * freq_snap * dt_snap) * snap_env
            pinch_transients[idx_start:idx_end] += snap_wave * 0.45

    # 4. Capa Chimes de Resonancia de Kelvin (Modo l=2 Gotas Oscilantes)
    # Campanas armónicas en 2.4 kHz y 3.6 kHz
    chime_carrier1 = np.sin(2.0 * np.pi * 2420.0 * t)
    chime_carrier2 = np.sin(2.0 * np.pi * 3650.0 * t)
    chime_mod = np.maximum(0.0, np.sin(2.0 * np.pi * 2.2 * t)) ** 3
    crystalline_chimes = (chime_carrier1 * 0.5 + chime_carrier2 * 0.5) * chime_mod * 0.16

    # 5. Mezcla Estéreo y Paneo Espacial
    # El fluido viaja de arriba hacia abajo; el paneo oscila sutilmente de izquierda a derecha
    pan_l = 0.5 + 0.25 * np.sin(2.0 * np.pi * 1.1 * t)
    pan_r = 1.0 - pan_l

    left_ch = (fluid_hiss * 0.8 + sub_bass * 0.9 + pinch_transients * pan_l + crystalline_chimes * 0.7)
    right_ch = (fluid_hiss * 0.8 + sub_bass * 0.9 + pinch_transients * pan_r + crystalline_chimes * 0.9)

    # 6. Envolvente de Bucle Perfecto (Fade in/out de 0.08s en extremos)
    fade_len = int(0.08 * sample_rate)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0, np.pi, fade_len)))

    left_ch[:fade_len] *= fade_in
    left_ch[-fade_len:] *= fade_out
    right_ch[:fade_len] *= fade_in
    right_ch[-fade_len:] *= fade_out

    # Normalización sin saturación (Peak a -1.2 dB = 0.87)
    stereo = np.column_stack([left_ch, right_ch])
    max_peak = np.max(np.abs(stereo))
    if max_peak > 1e-6:
        stereo = stereo * (0.87 / max_peak)

    # Conversión a PCM 16-bit
    stereo_int16 = (stereo * 32767.0).astype(np.int16)
    wavfile.write(output_wav_path, sample_rate, stereo_int16)
    print(f"[OK] Audio cinematográfico exportado: {output_wav_path}")
