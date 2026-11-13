"""
Continuum Lab // 01 Mecánica de Fluidos
16 Efecto Weissenberg y Varilla Trepadora (Weissenberg Effect & Rod Climbing)
Módulo de Diseño Sonoro Procedural Cinematográfico (44.1 kHz Estéreo WAV)

Diseñado con amplio headroom para voz en off y música de fondo:
- Ataque percusivo inicial con transiente de enganche.
- Zumbido armónico de motor y cizalla viscoelástica con saturación no lineal (np.tanh).
- Barrido elástico ascendente (Weissenberg rising tension) conforme el fluido trepa.
- Resonancias cristalinas agudas en picos de estrangulamiento elástico.
"""

import math
import struct
import wave
import numpy as np


def generate_weissenberg_audio(output_wav_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """Sintetiza una pista de audio cinematográfica estéreo a 44.1 kHz optimizada para video vertical 9:16."""
    num_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, num_samples, endpoint=False)

    # 1. Capa Subgrave Viscoelástica Modulada (50 Hz - 75 Hz) con saturación no lineal
    # El fluido viscoso gira y se comprime hacia adentro
    sub_freq = 55.0 + 15.0 * np.sin(2.0 * np.pi * 0.25 * t)
    sub_phase = np.cumsum(2.0 * np.pi * sub_freq / sample_rate)
    sub_bass = 0.35 * np.tanh(1.8 * np.sin(sub_phase))

    # Envelope de respiración para el subgrave
    sub_env = 0.2 + 0.8 * np.clip(t / 2.0, 0.0, 1.0)
    sub_bass *= sub_env

    # 2. Zumbido Armónico de la Varilla Giratoria (Motor & Cizalla)
    # Frecuencia fundamental del rotor: ~28 rad/s -> ~4.5 Hz, con armónicos acústicos a 135 Hz y 270 Hz
    rotor_f1 = 135.0
    rotor_f2 = 270.0
    flutter = 1.0 + 0.03 * np.sin(2.0 * np.pi * 4.5 * t)
    rotor_tone = 0.15 * np.sin(2.0 * np.pi * rotor_f1 * flutter * t) + 0.08 * np.sin(2.0 * np.pi * rotor_f2 * flutter * t)

    # 3. Tensión Elástica Ascendente (Rod-Climbing Shepard/Sweep)
    # A medida que el fluido trepa entre t = 1.5s y 11.0s, la tensión azimutal N_1 produce un ascenso acústico
    sweep_progress = np.clip((t - 1.5) / 9.5, 0.0, 1.0)
    sweep_freq = 180.0 + 420.0 * (sweep_progress ** 1.5)
    sweep_phase = np.cumsum(2.0 * np.pi * sweep_freq / sample_rate)
    climbing_whoosh = 0.18 * np.sin(sweep_phase) * np.sin(np.pi * sweep_progress)

    # Vaciado del rango medio (Notch / Headroom Filter entre 600 Hz y 2000 Hz)
    # Añadimos siseo hidrodinámico en altas frecuencias (> 3 kHz)
    noise = np.random.uniform(-1.0, 1.0, num_samples)
    high_hiss = 0.05 * np.convolve(noise, np.ones(8) / 8.0, mode="same")
    high_hiss *= (0.3 + 0.7 * sweep_progress)

    # 4. Impacto Transiente Inicial (Gancho Auditivo t = 0.0s - 0.5s)
    impact_t = np.clip(t - 0.05, 0.0, 1.0)
    impact = 0.55 * np.exp(-18.0 * impact_t) * np.sin(2.0 * np.pi * 85.0 * impact_t)

    # 5. Campanillas de Resonancia Cuántica / Picos Cristalinos (en hit t = 4.0s, 8.0s, 12.0s)
    chimes = np.zeros(num_samples)
    for hit_time in [3.8, 7.5, 11.2]:
        dt = t - hit_time
        mask = dt > 0
        ring = np.exp(-4.5 * np.clip(dt, 0.0, 5.0)) * (
            0.12 * np.sin(2.0 * np.pi * 2100.0 * dt) +
            0.08 * np.sin(2.0 * np.pi * 3350.0 * dt)
        )
        chimes += np.where(mask, ring, 0.0)

    # Mezcla mono base
    raw_mono = sub_bass + rotor_tone + climbing_whoosh + high_hiss + impact + chimes

    # Normalización con margen de pico dinámico a -1.5 dBFS (~0.84)
    peak = np.max(np.abs(raw_mono))
    if peak > 0:
        raw_mono = (raw_mono / peak) * 0.84

    # Generación Estéreo con Paneo Dinámico
    # El movimiento giratorio rota suavemente de izquierda a derecha
    pan_l = 0.5 + 0.35 * np.sin(2.0 * np.pi * 1.2 * t)
    pan_r = 0.5 - 0.35 * np.sin(2.0 * np.pi * 1.2 * t)

    left_channel = raw_mono * pan_l
    right_channel = raw_mono * pan_r

    # Empaquetado en formato WAV PCM 16-bit
    left_int16 = np.clip(left_channel * 32767.0, -32768.0, 32767.0).astype(np.int16)
    right_int16 = np.clip(right_channel * 32767.0, -32768.0, 32767.0).astype(np.int16)

    stereo_interleaved = np.empty((num_samples * 2,), dtype=np.int16)
    stereo_interleaved[0::2] = left_int16
    stereo_interleaved[1::2] = right_int16

    with wave.open(output_wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo_interleaved.tobytes())

    return output_wav_path
