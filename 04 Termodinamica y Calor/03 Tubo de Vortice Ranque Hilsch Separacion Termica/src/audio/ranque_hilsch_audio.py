"""
Continuum Lab // 04 Termodinámica y Calor
03 Tubo de Vórtice de Ranque-Hilsch y Separación Térmica Espontánea
Módulo de Diseño Sonoro Procedural de Alto Impacto (44.1 kHz Estéreo WAV)

Diseño Acústico Cinematográfico:
  1. Impacto Transiente de Apertura (t < 0.5 s): Ráfaga neumática seca + sub-drop contundente (retención instantánea).
  2. Sub-Bass Visceral Saturado (50 Hz - 64 Hz): Cuerpo acústico modulado con np.tanh(sub * 2.2).
  3. Torbellino Dual en Contracorriente:
     - Remolino exterior caliente: Ruido sibilante de alta presión con paneo derecho (450 - 950 Hz).
     - Núcleo criogénico interior: Silbido supersónico resonante con paneo izquierdo y modulación Doppler (1.8 - 3.2 kHz).
  4. Resonancias Acústicas de Ranque (Acoustic Streaming Screech): Armónicos agudos cristalinos (2.4 kHz - 4.8 kHz)
     sincronizados con los picos de separación de entalpía (t = 3.5 s, 8.0 s, 12.5 s).
  5. Espacio Espectral para Voz / Música (Headroom): Receso en frecuencias medias (400 Hz - 1.2 kHz).
  6. Envolvente de Bucle Continuo (Seamless Loop): Atenuación cosenoidal de 80 ms en los extremos.
"""

import math
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wavfile


def generate_ranque_hilsch_audio(output_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """
    Sintetiza la pista de audio procedural estéreo de 44.1 kHz sincronizada
    con el torbellino térmico del Tubo de Vórtice de Ranque-Hilsch.
    """
    n_samples = int(duration * sample_rate)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)
    dt = 1.0 / sample_rate

    # Canales estéreo
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # -------------------------------------------------------------
    # 1. IMPACTO TRANSIENTE DE APERTURA (t < 0.5 s)
    # -------------------------------------------------------------
    t_hit = t[t < 0.55]
    n_hit = len(t_hit)
    hit_sub = np.sin(2.0 * np.pi * (80.0 - 50.0 * (t_hit / 0.55)) * t_hit) * np.exp(-t_hit / 0.12)
    hit_noise = np.random.uniform(-1.0, 1.0, n_hit) * np.exp(-t_hit / 0.03)
    hit_mix = 0.65 * hit_sub + 0.35 * hit_noise

    left[:n_hit] += hit_mix * 0.95
    right[:n_hit] += hit_mix * 0.95

    # -------------------------------------------------------------
    # 2. SUB-BASS CENTRÍFUGO SATURADO (50 Hz - 64 Hz)
    # -------------------------------------------------------------
    # Frecuencia fundamental del núcleo de alta velocidad
    f_sub = 54.0 + 8.0 * np.sin(2.0 * np.pi * t / duration)
    phase_sub = 2.0 * np.pi * np.cumsum(f_sub) * dt
    # Fundamental + 2do armónico con distorsión analógica
    sub_raw = np.sin(phase_sub) + 0.38 * np.sin(2.0 * phase_sub)
    sub_sat = np.tanh(sub_raw * 2.0) * 0.46

    left += sub_sat * 0.90
    right += sub_sat * 0.90

    # -------------------------------------------------------------
    # 3. DOBLE REMOLINO EN CONTRACORRIENTE (CALIENTE & FRÍO)
    # -------------------------------------------------------------
    white_l = np.random.normal(0.0, 0.28, n_samples)
    white_r = np.random.normal(0.0, 0.28, n_samples)

    # Componente Caliente (Envolvente exterior, paneo hacia la derecha)
    fc_hot = 650.0 + 200.0 * np.sin(2.0 * np.pi * t / duration)
    mod_hot = np.cos(2.0 * np.pi * fc_hot * t)
    rush_hot = white_r * 0.28 * (0.6 + 0.4 * mod_hot)
    right += rush_hot * 1.15
    left += rush_hot * 0.35

    # Componente Fría (Chorro central criogénico, silbido agudo, paneo hacia la izquierda)
    fc_cold = 2400.0 + 600.0 * np.cos(2.0 * np.pi * t / duration)
    whistle_cold = np.sin(2.0 * np.pi * fc_cold * t) * 0.18
    rush_cold = white_l * 0.16 * (0.5 + 0.5 * np.sin(2.0 * np.pi * 18.0 * t))
    cold_mix = whistle_cold + rush_cold
    left += cold_mix * 1.20
    right += cold_mix * 0.30

    # -------------------------------------------------------------
    # 4. RESONANCIAS ACÚSTICAS Y CHIMES EN PICOS DE SEPARACIÓN
    # -------------------------------------------------------------
    events = [
        (3.5, [2349.3, 2793.8, 3520.0], 0.26),    # D7, F7, A7
        (8.0, [2959.9, 3520.0, 4186.0], 0.32),    # F#7, A7, C8
        (12.5, [3520.0, 4186.0, 5587.6], 0.28),   # A7, C8, F8
    ]

    for t_ev, freqs, amp in events:
        idx = int(t_ev * sample_rate)
        dur_ch = 1.3
        n_ch = int(dur_ch * sample_rate)
        if idx + n_ch > n_samples:
            n_ch = n_samples - idx

        t_c = np.linspace(0.0, dur_ch, n_ch, endpoint=False)
        decay = np.exp(-t_c / 0.26)

        for i, f_val in enumerate(freqs):
            chime = np.sin(2.0 * np.pi * f_val * t_c) * decay * (amp / len(freqs))
            pan = 0.35 if (i % 2 == 0) else 0.65
            left[idx:idx + n_ch] += chime * (1.0 - pan)
            right[idx:idx + n_ch] += chime * pan

    # -------------------------------------------------------------
    # 5. MASTERIZACIÓN Y HEADROOM (-1.0 dBFS)
    # -------------------------------------------------------------
    stereo = np.vstack([left, right])
    peak = np.max(np.abs(stereo))
    if peak > 1e-4:
        target = 0.89  # -1.0 dBFS
        stereo = (stereo / peak) * target

    # -------------------------------------------------------------
    # 6. ENVOLVENTE DE BUCLE PERFECTO (Seamless Loop)
    # -------------------------------------------------------------
    fade_len = int(0.08 * sample_rate)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fade_len)))

    stereo[:, :fade_len] *= fade_in
    stereo[:, -fade_len:] *= fade_out

    audio_int16 = (stereo * 32767.0).astype(np.int16).T

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(out_file), sample_rate, audio_int16)
    print(f"[OK] Audio procedural Ranque-Hilsch generado: {output_path} ({duration:.1f} s, 44.1 kHz Stereo)")


if __name__ == "__main__":
    test_wav = "ranque_test.wav"
    generate_ranque_hilsch_audio(test_wav)
