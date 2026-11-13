"""
Continuum Lab // 01 Mecánica de Fluidos
15 Inestabilidad de Taylor-Couette y Vórtices Toroidales (Taylor-Couette Flow & Toroidal Vortices)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "33 Inestabilidad de Taylor Couette y Vortices Toroidales"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.taylor_couette_sim import TaylorCouetteSim, TaylorCouetteParameters
from src.physics.export_excel_benchmark import generate_taylor_couette_benchmark_excel
from src.audio.taylor_couette_audio import generate_taylor_couette_audio
from src.visualization.render_taylor_couette_poster import render_taylor_couette_poster
from src.visualization.render_taylor_couette_video import MasterTaylorCouetteRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECANICA DE FLUIDOS: INESTABILIDAD DE TAYLOR-COUETTE")
    print("   Bifurcacion Centrifuga, Criterio de Rayleigh y Vortices Toroidales Contrarrotantes")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = TaylorCouetteSim()
    metrics = sim.get_summary_metrics()
    print_banner()
    print("[*] Parámetros Físicos y Solución Exacta de G.I. Taylor (1923):")
    print(f"    - Radio del rotor interior R_1:      {metrics['r1_mm']:.1f} mm")
    print(f"    - Radio del estator exterior R_2:    {metrics['r2_mm']:.1f} mm")
    print(f"    - Brecha anular d:                   {metrics['gap_d_mm']:.1f} mm")
    print(f"    - Razón de radios eta:               {metrics['eta']:.3f}")
    print(f"    - Velocidad angular Omega_1:         {metrics['omega1_rad_s']:.1f} rad/s ({metrics['rpm_inner']:.0f} RPM)")
    print(f"    - Viscosidad cinemática nu:          {metrics['nu_cst']:.1f} cSt")
    print(f"    - Número de Reynolds anular Re:      {metrics['re_gap']:.0f}")
    print(f"    - Número de Taylor Ta:               {metrics['ta']:.1f} (Ta_c = {metrics['ta_c']:.0f})")
    print(f"    - Razón de supercriticidad:          {metrics['ta_ratio']:.3f} (Regimen Supercritico TVF/WVF)")
    print(f"    - Longitud de onda axial lambda_z:   {metrics['lambda_z_mm']:.1f} mm (2d)")
    print(f"    - Ondas azimutales Wavy Vortex m:    {metrics['azimuthal_waves']}\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Taylor-Couette Master Pipeline")
    parser.add_argument("--all", action="store_true", help="Ejecuta todo el pipeline (excel, póster, audio, videos)")
    parser.add_argument("--video", action="store_true", help="Renderiza los videos verticales 9:16 UHD @ 60 FPS")
    parser.add_argument("--audio", action="store_true", help="Genera el diseño sonoro procedural 44.1 kHz WAV")
    parser.add_argument("--visuals", action="store_true", help="Renderiza el póster 16:9 y capturas")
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
        xlsx_dest1 = RENDERS_DIR / "Taylor_Couette_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Taylor_Couette_Benchmark.xlsx"
        generate_taylor_couette_benchmark_excel(str(xlsx_dest1))
        generate_taylor_couette_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "taylor_couette_cinematic_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Aerodinámico 44.1 kHz...")
        generate_taylor_couette_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_dest = renders_capturas_dir / "taylor_couette_poster.png"
        render_taylor_couette_poster(str(poster_dest))

        # Capturas Hero en alta resolución para inspección multimodal obligatoria
        hero_es_path = renders_capturas_dir / "taylor_couette_hero_es.png"
        hero_en_path = renders_capturas_dir / "taylor_couette_hero_en.png"
        r_es = MasterTaylorCouetteRenderer(lang="ES")
        frame_es = r_es.render_frame(t=4.0)
        cv2.imwrite(str(hero_es_path), frame_es)

        r_en = MasterTaylorCouetteRenderer(lang="EN")
        frame_en = r_en.render_frame(t=4.0)
        cv2.imwrite(str(hero_en_path), frame_en)
        print(f"[OK] Capturas Hero generadas: {hero_es_path.name}, {hero_en_path.name}")

    # 4. Videos Cinemáticos 9:16 UHD
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Cinemáticos 9:16 Verticales @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lg in langs_to_render:
            filename = "Inestabilidad de Taylor Couette y Vortices Toroidales ES.mp4" if lg == "ES" else "Taylor Couette Instability and Toroidal Vortices EN.mp4"
            out_mp4 = str(renders_video_dir / filename)
            renderer = MasterTaylorCouetteRenderer(lang=lg)
            renderer.export_video(
                output_mp4=out_mp4,
                audio_wav=str(audio_wav_path) if os.path.exists(str(audio_wav_path)) else None,
                duration=16.0,
                verify_layout=True
            )

    print("\n" + "=" * 86)
    print(" [OK] PIPELINE COMPLETO DE PRODUCCIÓN FINALIZADO EXITOSAMENTE")
    print(f" Entregables ubicados en: {RENDERS_DIR}")
    print("=" * 86)


if __name__ == "__main__":
    main()
