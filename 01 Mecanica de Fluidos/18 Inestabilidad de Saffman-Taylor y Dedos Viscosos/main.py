"""
Continuum Lab // 01 Mecánica de Fluidos
18 Inestabilidad de Saffman-Taylor y Dedos Viscosos (Saffman-Taylor Instability & Viscous Fingering)
Master Production Pipeline (1080x1920 @ 60 FPS Vertical UHD)
"""

import os
import sys

if sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8")
import argparse
from pathlib import Path
import cv2

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "36 Inestabilidad de Saffman Taylor y Dedos Viscosos"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.saffman_taylor_sim import SaffmanTaylorSim, SaffmanTaylorParameters
from src.physics.export_excel_benchmark import generate_saffman_taylor_benchmark_excel
from src.audio.saffman_taylor_audio import generate_saffman_taylor_audio
from src.visualization.render_saffman_taylor_poster import render_saffman_taylor_poster
from src.visualization.render_saffman_taylor_video import MasterSaffmanTaylorRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECANICA DE FLUIDOS: INESTABILIDAD DE SAFFMAN-TAYLOR")
    print("   Dedos Viscosos, Celda de Hele-Shaw, Ley de Darcy y Crecimiento Fractal Laplaciano")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = SaffmanTaylorSim()
    m = sim.get_summary_metrics()
    print_banner()
    print("[*] Parámetros Físicos y Solución Analítica de Paterson (1981) / Homsy (1987):")
    print(f"    - Espaciamiento capilar b:          {m['gap_b_mm']:.2f} mm")
    print(f"    - Radio de celda R_cell:            {m['cell_radius_mm']:.1f} mm")
    print(f"    - Permeabilidad de Darcy k:         {m['darcy_permeability_k_m2']:.3e} m²")
    print(f"    - Viscosidad fluido 1 (agua):       {m['mu_1_mPa_s']:.2f} mPa*s")
    print(f"    - Viscosidad fluido 2 (aceite):     {m['mu_2_Pa_s']:.2f} Pa*s")
    print(f"    - Contraste de viscosidades M:      {m['viscosity_contrast_M']:.1f}x (>> 1)")
    print(f"    - Tensión interfacial gamma:        {m['surface_tension_mN_m']:.1f} mN/m")
    print(f"    - Caudal volumétrico Q:             {m['flow_rate_mL_s']:.2f} mL/s")
    print(f"    - Radio del frente a t=8s:          {m['mean_radius_ref_mm']:.2f} mm")
    print(f"    - Velocidad frontal U(R):           {m['radial_velocity_ref_m_s'] * 1e3:.2f} mm/s")
    print(f"    - Número Capilar Ca:                {m['capillary_number_Ca']:.4f}")
    print(f"    - Modo de corte azimutal m_c:       {m['cutoff_mode_m_c']:.1f}")
    print(f"    - Modo dominante m*:                {m['dominant_mode_m_star']} dedos iniciales")
    print(f"    - Longitud crítica tip-split:       {m['critical_wavelength_lambda_c_mm']:.2f} mm")
    print(f"    - Caída de presión Darcy Delta_p:   {m['darcy_pressure_drop_kPa']:.2f} kPa")
    print(f"    - Dimensión fractal D_f:            {m['fractal_dimension_D_f']:.2f} (DLA universality)\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Saffman-Taylor Master Pipeline")
    parser.add_argument("--all", action="store_true", help="Ejecuta todo el pipeline (excel, póster, audio, videos)")
    parser.add_argument("--video", action="store_true", help="Renderiza los videos verticales 9:16 UHD @ 60 FPS")
    parser.add_argument("--audio", action="store_true", help="Genera el diseño sonoro procedural 44.1 kHz WAV")
    parser.add_argument("--visuals", action="store_true", help="Renderiza el póster 16:9 y capturas hero")
    parser.add_argument("--benchmark", action="store_true", help="Exporta el modelo Excel benchmark")
    parser.add_argument("--lang", choices=["ES", "EN", "ALL"], default="ALL", help="Idioma de entrega (ES, EN o ALL)")

    args = parser.parse_args()

    if not any([args.all, args.video, args.audio, args.visuals, args.benchmark]):
        args.all = True

    run_summary()

    renders_video_dir = RENDERS_DIR / "videos"
    renders_capturas_dir = RENDERS_DIR / "extra" / "capturas"
    renders_benchmarks_dir = RENDERS_DIR / "extra" / "benchmarks"
    renders_audio_dir = RENDERS_DIR / "extra" / "audio"

    os.makedirs(renders_video_dir, exist_ok=True)
    os.makedirs(renders_capturas_dir, exist_ok=True)
    renders_benchmarks_dir.mkdir(parents=True, exist_ok=True)
    renders_audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Benchmark Excel
    if args.benchmark or args.all:
        print("\n[1/4] Generando Libro Excel Benchmark (Directrices xlsx)...")
        xlsx_dest1 = RENDERS_DIR / "Saffman_Taylor_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Saffman_Taylor_Benchmark.xlsx"
        generate_saffman_taylor_benchmark_excel(str(xlsx_dest1))
        generate_saffman_taylor_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "saffman_taylor_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Reológico 44.1 kHz...")
        generate_saffman_taylor_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster 16:9 y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_path = renders_capturas_dir / "saffman_poster.png"
        render_saffman_taylor_poster(str(poster_path))

        # Capturas Hero directas desde los renderizadores
        ren_es = MasterSaffmanTaylorRenderer(lang="ES")
        frame_hero_es = ren_es.render_single_frame(t=8.0, dt=1.0 / 60.0)
        hero_es_path = renders_capturas_dir / "saffman_hero_es.png"
        cv2.imwrite(str(hero_es_path), frame_hero_es)

        ren_en = MasterSaffmanTaylorRenderer(lang="EN")
        frame_hero_en = ren_en.render_single_frame(t=8.0, dt=1.0 / 60.0)
        hero_en_path = renders_capturas_dir / "saffman_hero_en.png"
        cv2.imwrite(str(hero_en_path), frame_hero_en)

    # 4. Renderizado de Videos Verticales 9:16 UHD
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lg in langs:
            name = (
                "Inestabilidad de Saffman-Taylor ES.mp4"
                if lg == "ES" else
                "Saffman-Taylor Instability EN.mp4"
            )
            v_dest = renders_video_dir / name
            renderer = MasterSaffmanTaylorRenderer(lang=lg)
            renderer.render_video(output_path=str(v_dest), duration=16.0, audio_path=str(audio_wav_path))

    print("\n" + "=" * 86)
    print("   PRODUCCION FINALIZADA CON EXITO // SUITE SAFFMAN-TAYLOR LISTA PARA BROADCAST")
    print("=" * 86)


if __name__ == "__main__":
    main()
