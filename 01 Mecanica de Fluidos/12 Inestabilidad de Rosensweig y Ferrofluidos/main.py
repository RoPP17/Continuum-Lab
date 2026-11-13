"""
Continuum Lab // 01 Mecánica de Fluidos
12 Inestabilidad de Rosensweig y Ferrofluidos (Ferrohydrodynamic Normal-Field Instability)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "30 Inestabilidad de Rosensweig y Picos de Ferrofluido"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.rosensweig_sim import RosensweigSim
from src.physics.export_excel_benchmark import generate_rosensweig_excel_benchmark
from src.audio.rosensweig_audio import generate_rosensweig_audio
from src.visualization.render_rosensweig_poster import render_rosensweig_poster
from src.visualization.render_rosensweig_video import MasterRosensweigRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECÁNICA DE FLUIDOS: INESTABILIDAD DE ROSENSWEIG")
    print("   Ferrohidrodinámica, Celosía Hexagonal de Picos y Umbral Crítico Bc")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = RosensweigSim()
    print_banner()
    print("[*] Parámetros Físicos y Solución Exacta de Cowley & Rosensweig (1967):")
    print(f"    - Densidad del ferrofluido rho:      {sim.rho:.1f} kg/m³")
    print(f"    - Tensión superficial gamma:         {sim.gamma * 1e3:.2f} mN/m")
    print(f"    - Susceptibilidad magnética chi:     {sim.chi:.2f}  (mu_r = {sim.mu_r:.2f})")
    print(f"    - Longitud capilar l_cap:            {sim.l_cap * 1e3:.2f} mm")
    print(f"    - Número de onda crítico k_c:        {sim.k_c:.2f} rad/m")
    print(f"    - Longitud de onda crítica lambda_c: {sim.lambda_c * 1e3:.2f} mm")
    print(f"    - Campo magnético crítico Bc:        {sim.B_c * 1e3:.2f} mT ({sim.B_c * 1e4:.1f} Gauss)")
    print(f"    - Intensidad crítica H_c:            {sim.H_c:.1f} A/m")
    print(f"    - Magnetización crítica M_c:         {sim.M_c:.1f} A/m\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Rosensweig Instability Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Rosensweig_Ferrofluid_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Rosensweig_Ferrofluid_Benchmark.xlsx"
        generate_rosensweig_excel_benchmark(str(xlsx_dest1))
        generate_rosensweig_excel_benchmark(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "rosensweig_cinematic_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Magnetohidrodinámico 44.1 kHz...")
        generate_rosensweig_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_dest = renders_capturas_dir / "rosensweig_poster.png"
        render_rosensweig_poster(str(poster_dest))

        # Render Hero Frames for both ES and EN
        renderer_es = MasterRosensweigRenderer(lang="ES")
        hero_es = renderer_es.render_frame(8.0)
        hero_es_path = renders_capturas_dir / "rosensweig_hero_es.png"
        cv2.imwrite(str(hero_es_path), hero_es)
        print(f"[OK] Hero Frame ES saved: {hero_es_path}")

        renderer_en = MasterRosensweigRenderer(lang="EN")
        hero_en = renderer_en.render_frame(8.0)
        hero_en_path = renders_capturas_dir / "rosensweig_hero_en.png"
        cv2.imwrite(str(hero_en_path), hero_en)
        print(f"[OK] Hero Frame EN saved: {hero_en_path}")

    # 4. Videos 9:16 UHD @ 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Maestros 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            renderer = MasterRosensweigRenderer(lang=lang)
            if lang == "ES":
                vid_name = "Inestabilidad de Rosensweig y Picos de Ferrofluido ES.mp4"
            else:
                vid_name = "Rosensweig Instability and Ferrofluid Spikes EN.mp4"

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
