"""
Continuum Lab // 01 Mecánica de Fluidos
13 Gotas Caminantes y Ondas Piloto de Couder (Couder Walking Droplets & Hydrodynamic Quantum Analogs)
Master Production Pipeline (1080x1920 @ 60 FPS Vertical UHD)
"""

import os
import sys
import argparse
from pathlib import Path
import cv2

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "31 Gotas Caminantes y Ondas Piloto de Couder"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.couder_sim import CouderWalkerSim
from src.physics.export_excel_benchmark import generate_couder_excel_benchmark
from src.audio.couder_audio import generate_couder_audio
from src.visualization.render_couder_poster import render_couder_poster
from src.visualization.render_couder_video import MasterCouderRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECÁNICA DE FLUIDOS: GOTAS CAMINANTES DE COUDER")
    print("   Análogos Cuánticos Hidrodinámicos, Ondas Piloto y Cuantización Orbital")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = CouderWalkerSim()
    print_banner()
    print("[*] Parámetros Físicos y Solución Exacta de Couder & Fort (2006):")
    print(f"    - Densidad del aceite rho:          {sim.rho:.1f} kg/m³")
    print(f"    - Tensión superficial sigma:        {sim.sigma * 1e3:.2f} mN/m")
    print(f"    - Viscosidad cinemática nu:         {sim.nu * 1e6:.1f} cSt")
    print(f"    - Frecuencia del shaker f_0:        {sim.f_0:.1f} Hz")
    print(f"    - Frecuencia de Faraday f_F:        {sim.f_F:.1f} Hz")
    print(f"    - Número de onda crítico k_F:       {sim.k_F:.2f} rad/m")
    print(f"    - Longitud de onda crítica lambda_F:{sim.lambda_F * 1e3:.2f} mm")
    print(f"    - Aceleración umbral gamma_F:       {sim.gamma_f:.2f} m/s² ({sim.gamma_f / 9.81:.2f} g)")
    print(f"    - Radio cuantizado fundamental R_1: {sim.quantized_radii[0] * 1e3:.2f} mm")
    print(f"    - Radio cuantizado excitado R_2:    {sim.quantized_radii[1] * 1e3:.2f} mm\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Couder Walking Droplets Master Pipeline")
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
    os.makedirs(renders_benchmarks_dir, exist_ok=True)
    os.makedirs(renders_audio_dir, exist_ok=True)

    # 1. Benchmark Excel
    if args.benchmark or args.all:
        print("\n[1/4] Generando Libro Excel Benchmark (Directrices xlsx)...")
        xlsx_dest1 = RENDERS_DIR / "Couder_Walking_Droplets_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Couder_Walking_Droplets_Benchmark.xlsx"
        generate_couder_excel_benchmark(str(xlsx_dest1))
        generate_couder_excel_benchmark(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "couder_cinematic_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Hidrodinámico 44.1 kHz...")
        generate_couder_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_dest = renders_capturas_dir / "couder_poster.png"
        render_couder_poster(str(poster_dest))

        # Render Hero Frames for both ES and EN
        renderer_es = MasterCouderRenderer(lang="ES")
        hero_es = renderer_es.render_frame(8.0)
        hero_es_path = renders_capturas_dir / "couder_hero_es.png"
        cv2.imwrite(str(hero_es_path), hero_es)
        print(f"[OK] Hero Frame ES saved: {hero_es_path}")

        renderer_en = MasterCouderRenderer(lang="EN")
        hero_en = renderer_en.render_frame(8.0)
        hero_en_path = renders_capturas_dir / "couder_hero_en.png"
        cv2.imwrite(str(hero_en_path), hero_en)
        print(f"[OK] Hero Frame EN saved: {hero_en_path}")

    # 4. Videos 9:16 UHD @ 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Maestros 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            renderer = MasterCouderRenderer(lang=lang)
            if lang == "ES":
                vid_name = "Gotas Caminantes y Ondas Piloto de Couder ES.mp4"
            else:
                vid_name = "Couder Walking Droplets and Pilot Waves EN.mp4"

            vid_dest = renders_video_dir / vid_name
            renderer.export_video(
                output_mp4=str(vid_dest),
                audio_wav=str(audio_wav_path) if os.path.exists(str(audio_wav_path)) else None,
                duration=16.0,
                verify_layout=True
            )

    print("\n" + "=" * 86)
    print("   [PIPELINE COMPLETO] Todos los entregables generados con éxito.")
    print("=" * 86)


if __name__ == "__main__":
    main()
