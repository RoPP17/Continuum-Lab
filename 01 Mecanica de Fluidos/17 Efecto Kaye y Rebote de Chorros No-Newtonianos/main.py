"""
Continuum Lab // 01 Mecánica de Fluidos
17 Efecto Kaye y Rebote de Chorros No-Newtonianos (The Kaye Effect & Leaping Liquid Jet)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "35 Efecto Kaye y Rebote de Chorros No-Newtonianos"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.kaye_sim import KayeSim, KayeParameters
from src.physics.export_excel_benchmark import generate_kaye_benchmark_excel
from src.audio.kaye_audio import generate_kaye_audio
from src.visualization.render_kaye_poster import render_kaye_poster
from src.visualization.render_kaye_video import MasterKayeRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECANICA DE FLUIDOS: EL EFECTO KAYE")
    print("   Chorros Saltarines No-Newtonianos, Película de Aire y Catapulta por Cizalla Extrema")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = KayeSim()
    m = sim.get_summary_metrics()
    print_banner()
    print("[*] Parámetros Físicos y Solución Analítica de Versluis et al. (Nature 2006):")
    print(f"    - Altura de caída H:                 {m['h_fall_mm']:.1f} mm")
    print(f"    - Velocidad inicial v_0:             {m['v_0_m_s']:.2f} m/s")
    print(f"    - Velocidad de impacto v_impact:     {m['v_impact_m_s']:.2f} m/s")
    print(f"    - Radio del chorro al impacto:       {m['r_impact_mm']:.2f} mm")
    print(f"    - Viscosidad a cizalla cero eta_0:   {m['eta_0_pa_s']:.2f} Pa*s")
    print(f"    - Índice de flujo n (pseudoplástico): {m['flow_index_n']:.2f} (< 1)")
    print(f"    - Tasa de cizalla en hoyuelo:        {m['gamma_dot_s_inv']:,.0f} s⁻¹")
    print(f"    - Viscosidad aparente slip:          {m['eta_slip_pa_s']:.4f} Pa*s")
    print(f"    - Desplome de viscosidad:            {m['viscosity_drop_ratio']:.0f}x")
    print(f"    - Película de aire atrapada:         {m['delta_air_um']:.1f} um")
    print(f"    - Ángulo de despegue theta_leap:     {m['leap_angle_deg']:.1f}°")
    print(f"    - Velocidad de despegue v_leap:      {m['v_leap_m_s']:.2f} m/s")
    print(f"    - Altura máxima de salto h_max:      {m['h_leap_mm']:.1f} mm")
    print(f"    - Alcance horizontal R:              {m['range_leap_mm']:.1f} mm")
    print(f"    - Número de Deborah De:              {m['deborah_number']:.0f} (Cohesión elástica >> 1)\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Kaye Effect Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Kaye_Effect_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Kaye_Effect_Benchmark.xlsx"
        generate_kaye_benchmark_excel(str(xlsx_dest1))
        generate_kaye_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_wav_path = renders_audio_dir / "kaye_cinematic_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Generando Audio Procedural Reológico 44.1 kHz...")
        generate_kaye_audio(str(audio_wav_path), duration=16.0)

    # 3. Póster 16:9 y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_path = renders_capturas_dir / "kaye_poster.png"
        render_kaye_poster(str(poster_path))

        # Capturas Hero directas desde los renderizadores
        ren_es = MasterKayeRenderer(lang="ES")
        frame_hero_es = ren_es.render_single_frame(t=4.0, dt=1.0/60.0)
        hero_es_path = renders_capturas_dir / "kaye_hero_es.png"
        cv2.imwrite(str(hero_es_path), frame_hero_es)

        ren_en = MasterKayeRenderer(lang="EN")
        frame_hero_en = ren_en.render_single_frame(t=4.0, dt=1.0/60.0)
        hero_en_path = renders_capturas_dir / "kaye_hero_en.png"
        cv2.imwrite(str(hero_en_path), frame_hero_en)

    # 4. Renderizado de Videos Verticales 9:16 UHD
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lg in langs:
            name = (
                "Efecto Kaye y Rebote de Chorros ES.mp4"
                if lg == "ES" else
                "The Kaye Effect and Leaping Liquid EN.mp4"
            )
            v_dest = renders_video_dir / name
            renderer = MasterKayeRenderer(lang=lg)
            renderer.render_video(output_path=str(v_dest), duration=16.0, audio_path=str(audio_wav_path))

    print("\n" + "=" * 86)
    print("   PRODUCCION FINALIZADA CON EXITO // SUITE KAYE LISTA PARA BROADCAST")
    print("=" * 86)


if __name__ == "__main__":
    main()
