"""
Continuum Lab // 01 Mecánica de Fluidos
16 Efecto Weissenberg y Varilla Trepadora (Weissenberg Effect & Rod Climbing Flow)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "34 Efecto Weissenberg y Varilla Trepadora"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.weissenberg_sim import WeissenbergSim, WeissenbergParameters
from src.physics.export_excel_benchmark import generate_weissenberg_benchmark_excel
from src.audio.weissenberg_audio import generate_weissenberg_audio
from src.visualization.render_weissenberg_poster import render_weissenberg_poster
from src.visualization.render_weissenberg_video import MasterWeissenbergRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECANICA DE FLUIDOS: EL EFECTO WEISSENBERG")
    print("   Flujo de Varilla Trepadora, Tension Normal N_1 > 0 y Estrangulamiento Elastico")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = WeissenbergSim()
    m = sim.get_summary_metrics()
    print_banner()
    print("[*] Parámetros Físicos y Solución Exacta de Joseph & Fosdick (1973):")
    print(f"    - Radio de la varilla R_1:          {m['r_rod_mm']:.1f} mm")
    print(f"    - Radio del contenedor exterior R_2: {m['r_cup_mm']:.1f} mm")
    print(f"    - Velocidad angular Omega_1:         {m['omega_rad_s']:.1f} rad/s ({m['rpm']:.0f} RPM)")
    print(f"    - Viscosidad a tasa cero eta_0:      {m['eta_0']:.2f} Pa*s")
    print(f"    - Tiempo de relajación lambda_1:     {m['lambda_s']:.2f} s")
    print(f"    - Primer coef. normal Psi_1:         {m['psi_1']:.2f} Pa*s²")
    print(f"    - Tasa de cizalla máxima dot{{gamma}}: {m['gamma_dot_max_s_inv']:.1f} s⁻¹")
    print(f"    - Tensión normal azimutal N_1:       {m['n1_max_pa']:,.0f} Pa")
    print(f"    - Número de Weissenberg Wi:          {m['weissenberg_number']:.2f}")
    print(f"    - Número de Reynolds Re:             {m['reynolds_number']:.2f}")
    print(f"    - Altura de trepado h(R_1):          {m['h_climb_mm']:.1f} mm")
    print(f"    - Depresión newtoniana h_dip:        {m['h_newton_dip_mm']:.1f} mm")
    print(f"    - Dominancia elástica vs inercia:    {m['elasticity_ratio']:.1f}x\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Weissenberg Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Weissenberg_Effect_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Weissenberg_Effect_Benchmark.xlsx"
        generate_weissenberg_benchmark_excel(str(xlsx_dest1))
        generate_weissenberg_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "weissenberg_cinematic_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Reológico 44.1 kHz...")
        generate_weissenberg_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster 16:9 y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_path = renders_capturas_dir / "weissenberg_poster.png"
        render_weissenberg_poster(str(poster_path))

        # Capturas Hero directas desde los renderizadores
        ren_es = MasterWeissenbergRenderer(lang="ES")
        frame_hero_es = ren_es.render_single_frame(t=4.5, dt=1.0/60.0)
        hero_es_path = renders_capturas_dir / "weissenberg_hero_es.png"
        cv2.imwrite(str(hero_es_path), frame_hero_es)

        ren_en = MasterWeissenbergRenderer(lang="EN")
        frame_hero_en = ren_en.render_single_frame(t=4.5, dt=1.0/60.0)
        hero_en_path = renders_capturas_dir / "weissenberg_hero_en.png"
        cv2.imwrite(str(hero_en_path), frame_hero_en)

    # 4. Renderizado de Videos Verticales 9:16 UHD
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lg in langs:
            name = (
                "Efecto Weissenberg y Varilla Trepadora ES.mp4"
                if lg == "ES" else
                "The Weissenberg Effect and Rod Climbing EN.mp4"
            )
            v_dest = renders_video_dir / name
            renderer = MasterWeissenbergRenderer(lang=lg)
            renderer.render_video(output_path=str(v_dest), duration=16.0, audio_path=str(audio_wav_path))

    print("\n" + "=" * 86)
    print("   PRODUCCION FINALIZADA CON EXITO // SUITE WEISSENBERG LISTA PARA BROADCAST")
    print("=" * 86)


if __name__ == "__main__":
    main()
