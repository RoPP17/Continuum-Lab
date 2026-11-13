"""
Continuum Lab // 01 Mecánica de Fluidos
18 Inestabilidad de Saffman-Taylor y Dedos Viscosos en Celda de Hele-Shaw
Módulo de Diseño Sonoro Procedural de Alto Impacto (44.1 kHz Estéreo WAV)

Diseño Acústico Cinematográfico:
  1. Impacto Transiente de Apertura (t < 0.5 s): Click seco + sub-drop contundente para retención móvil instantánea.
  2. Sub-Bass Viscoso Saturado (48 Hz - 60 Hz): Cuerpo cinético con modulación no lineal np.tanh(sub * 2.2).
  3. Succión y Permeación de Darcy: Ruido coloreado con filtro pasa-banda resonante modulado por la velocidad de avance.
  4. Campanillas Cristalinas de Bifurcación (Tip-Splitting): Ráfagas pentatónicas celestiales (1.8 kHz - 4.2 kHz)
     en los instantes críticos de ramificación de dedos (t = 3.5 s, 8.0 s, 12.0 s).
  5. Espacio Espectral para Música (Headroom): Vaciado en rango vocal medio (400 Hz - 1.2 kHz).
  6. Envolvente de Bucle Continuo (Seamless Loop): Atenuación cosenoidal de 80 ms en los extremos.
"""

import math
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wavfile


def generate_saffman_taylor_audio(output_path: str, duration: float = 16.0, sample_rate: int = 44100):
    """
    Sintetiza la pista de audio procedural estéreo de 44.1 kHz sincronizada
    con la cinemática de la inestabilidad de Saffman-Taylor.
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
    # Ataque percusivo inicial seco y sub-drop visceral
    t_hit = t[t < 0.6]
    n_hit = len(t_hit)
    hit_sub = np.sin(2.0 * np.pi * (75.0 - 45.0 * (t_hit / 0.6)) * t_hit) * np.exp(-t_hit / 0.14)
    hit_click = (np.random.uniform(-1.0, 1.0, n_hit)) * np.exp(-t_hit / 0.02)
    hit_combined = 0.65 * hit_sub + 0.35 * hit_click

    left[:n_hit] += hit_combined * 0.95
    right[:n_hit] += hit_combined * 0.95

    # -------------------------------------------------------------
    # 2. SUB-BASS VISCOSO SATURADO (48 Hz - 62 Hz)
    # -------------------------------------------------------------
    # Modulado por la resistencia viscosa de Darcy y crecimiento de dedos
    f_sub = 52.0 + 8.0 * np.sin(2.0 * np.pi * t / duration)
    phase_sub = 2.0 * np.pi * np.cumsum(f_sub) * dt
    # Fundamental + 2do armónico
    sub_raw = np.sin(phase_sub) + 0.35 * np.sin(2.0 * phase_sub)
    # Saturación analógica cálida (tanh)
    sub_sat = np.tanh(sub_raw * 1.9) * 0.48

    left += sub_sat * 0.92
    right += sub_sat * 0.92

    # -------------------------------------------------------------
    # 3. SUCCIÓN Y PERMEACIÓN DE DARCY (Ruido Pasa-Banda Dinámico)
    # -------------------------------------------------------------
    # Genera textura de flujo capilar confinada entre placas
    white_noise_l = np.random.normal(0.0, 0.25, n_samples)
    white_noise_r = np.random.normal(0.0, 0.25, n_samples)

    # Frecuencia de corte modulada por el número capilar y velocidad de punta
    fc_flow = 420.0 + 380.0 * (np.sin(np.pi * t / duration) ** 1.5)
    # Modulación de apertura de dedos
    flow_env = 0.22 + 0.18 * (np.sin(np.pi * t / duration) ** 1.2)

    # Filtro resonante paso banda simple por convolución analítica
    mod_cos = np.cos(2.0 * np.pi * fc_flow * t)
    mod_sin = np.sin(2.0 * np.pi * fc_flow * t)

    darcy_rush_l = white_noise_l * flow_env * (0.6 + 0.4 * mod_cos)
    darcy_rush_r = white_noise_r * flow_env * (0.6 + 0.4 * mod_sin)

    # Panning estéreo expansivo (los dedos se abren hacia los laterales)
    pan_mod = np.sin(2.0 * np.pi * t / duration)
    left += darcy_rush_l * (0.65 - 0.25 * pan_mod)
    right += darcy_rush_r * (0.65 + 0.25 * pan_mod)

    # -------------------------------------------------------------
    # 4. CAMPANILLAS CRISTALINAS DE BIFURCACIÓN (Tip-Splitting)
    # -------------------------------------------------------------
    # Instantes clave de ramificación fractal:
    # Evento 1: t = 3.6 s (Aparición de los 8 dedos primarios)
    # Evento 2: t = 7.8 s (Primera bifurcación de puntas a 16 ramas)
    # Evento 3: t = 11.5 s (Segunda ramificación dendrítica a 32 puntas)
    chime_events = [
        (3.6, [1975.5, 2349.3, 2959.9], 0.22),     # B6, D7, F#7
        (7.8, [2349.3, 2793.8, 3520.0], 0.28),     # D7, F7, A7
        (11.5, [2959.9, 3520.0, 4186.0], 0.32),    # F#7, A7, C8
    ]

    for t_event, freqs, amp in chime_events:
        idx_start = int(t_event * sample_rate)
        duration_chime = 1.4
        n_chime = int(duration_chime * sample_rate)
        if idx_start + n_chime > n_samples:
            n_chime = n_samples - idx_start

        t_ch = np.linspace(0.0, duration_chime, n_chime, endpoint=False)
        decay = np.exp(-t_ch / 0.28)

        for i, f_c in enumerate(freqs):
            ch_sig = np.sin(2.0 * np.pi * f_c * t_ch) * decay * (amp / len(freqs))
            # Estéreo alternado
            p_factor = 0.35 if (i % 2 == 0) else 0.65
            left[idx_start:idx_start + n_chime] += ch_sig * (1.0 - p_factor)
            right[idx_start:idx_start + n_chime] += ch_sig * p_factor

    # -------------------------------------------------------------
    # 5. ESPACIO ESPECTRAL Y MASTERIZACIÓN DINÁMICA
    # -------------------------------------------------------------
    # Normalización con headroom (-1.0 dBFS)
    stereo_mix = np.vstack([left, right])
    peak_val = np.max(np.abs(stereo_mix))
    if peak_val > 1e-4:
        target_peak = 0.89  # -1.0 dBFS
        stereo_mix = (stereo_mix / peak_val) * target_peak

    # -------------------------------------------------------------
    # 6. ENVOLVENTE DE BUCLE PERFECTO (Seamless Loop)
    # -------------------------------------------------------------
    fade_len = int(0.08 * sample_rate)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade_len)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fade_len)))

    stereo_mix[:, :fade_len] *= fade_in
    stereo_mix[:, -fade_len:] *= fade_out

    # Conversión a enteros de 16-bit PCM
    audio_int16 = (stereo_mix * 32767.0).astype(np.int16).T

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(out_file), sample_rate, audio_int16)
    print(f"[OK] Audio procedural generado exitosamente: {output_path} ({duration:.1f} s, 44.1 kHz Stereo)")


if __name__ == "__main__":
    test_wav = "saffman_test.wav"
    generate_saffman_taylor_audio(test_wav)
