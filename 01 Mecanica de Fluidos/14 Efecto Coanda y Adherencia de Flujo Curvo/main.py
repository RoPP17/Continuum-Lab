"""
Continuum Lab // 01 Mecánica de Fluidos
14 Efecto Coandă y Adherencia de Flujo Curvo (Coandă Effect & Curved Wall Jet Deflection)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "32 Efecto Coanda y Adherencia de Flujo Curvo"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.coanda_sim import CoandaSim, CoandaParameters
from src.physics.export_excel_benchmark import generate_coanda_benchmark_excel
from src.audio.coanda_audio import generate_coanda_audio
from src.visualization.render_coanda_poster import render_coanda_poster
from src.visualization.render_coanda_video import MasterCoandaRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECANICA DE FLUIDOS: EFECTO COANDA Y ADHERENCIA DE FLUJO")
    print("   Curvatura Parietal, Depresion Subatmosferica y Deflexion de Cantidad de Movimiento")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = CoandaSim()
    print_banner()
    print("[*] Parámetros Físicos y Solución Exacta de Newman (1961) & Glauert (1956):")
    print(f"    - Radio del cilindro R:              {sim.r * 1e3:.1f} mm")
    print(f"    - Altura de la tobera b_0:           {sim.b_0 * 1e3:.1f} mm")
    print(f"    - Velocidad del chorro U_0:          {sim.u_0:.1f} m/s")
    print(f"    - Densidad del fluido rho:           {sim.rho:.3f} kg/m³")
    print(f"    - Viscosidad cinemática nu:          {sim.nu * 1e6:.2f} cSt")
    print(f"    - Número de Reynolds Re_b0:          {sim.re_b0:.0f} (Turbulento)")
    print(f"    - Flujo másico por envergadura m_dot:{sim.m_dot:.3f} kg/(s·m)")
    print(f"    - Depresión característica Delta p_0:{sim.delta_p_char:.1f} Pa")
    print(f"    - Ángulo de deflexión máximo:        {sim.p.max_deflection_deg:.1f}°\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Coandă Effect Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Coanda_Effect_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Coanda_Effect_Benchmark.xlsx"
        generate_coanda_benchmark_excel(str(xlsx_dest1))
        generate_coanda_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "coanda_cinematic_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Aerodinámico 44.1 kHz...")
        generate_coanda_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_dest = renders_capturas_dir / "coanda_poster.png"
        render_coanda_poster(str(poster_dest))

        # Capturas Hero en alta resolución para inspección multimodal obligatoria
        hero_es_path = renders_capturas_dir / "coanda_hero_es.png"
        hero_en_path = renders_capturas_dir / "coanda_hero_en.png"
        r_es = MasterCoandaRenderer(lang="ES")
        frame_es = r_es.render_frame(t=8.0)
        cv2.imwrite(str(hero_es_path), frame_es)

        r_en = MasterCoandaRenderer(lang="EN")
        frame_en = r_en.render_frame(t=8.0)
        cv2.imwrite(str(hero_en_path), frame_en)
        print(f"[OK] Capturas Hero generadas: {hero_es_path.name}, {hero_en_path.name}")

    # 4. Videos Cinemáticos 9:16 UHD
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Cinemáticos 9:16 Verticales @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lg in langs_to_render:
            filename = "Efecto Coanda y Adherencia de Flujo Curvo ES.mp4" if lg == "ES" else "Coanda Effect and Curved Jet Deflection EN.mp4"
            out_mp4 = str(renders_video_dir / filename)
            renderer = MasterCoandaRenderer(lang=lg)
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
