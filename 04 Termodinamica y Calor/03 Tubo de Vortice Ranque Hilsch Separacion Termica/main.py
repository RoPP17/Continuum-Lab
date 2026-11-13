"""
Continuum Lab // 04 Termodinámica y Calor
03 Tubo de Vórtice de Ranque-Hilsch y Separación Térmica Espontánea
(The Ranque-Hilsch Vortex Tube & Spontaneous Thermal Separation)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "37 Tubo de Vortice Ranque Hilsch Separacion Termica"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(skills_dir) if "skills_dir" in locals() else str(SKILLS_DIR))

from src.physics.ranque_hilsch_sim import RanqueHilschSim, RanqueHilschParameters
from src.physics.export_excel_benchmark import generate_ranque_hilsch_benchmark_excel
from src.audio.ranque_hilsch_audio import generate_ranque_hilsch_audio
from src.visualization.render_ranque_hilsch_poster import render_ranque_hilsch_poster
from src.visualization.render_ranque_hilsch_video import MasterRanqueHilschRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 04 TERMODINAMICA Y CALOR: TUBO DE VORTICE DE RANQUE-HILSCH")
    print("   Separacion Termica Espontanea en Flujo Supersonico Helicoidal en Contracorriente")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = RanqueHilschSim()
    m = sim.get_summary_metrics()
    print_banner()
    print("[*] Parámetros Físicos y Solución Termodinámica (Ranque 1933 / Hilsch 1946 / Ahlborn):")
    print(f"    - Presión de entrada estancada p_0: {m['p_inlet_bar']:.1f} bar ({m['p_inlet_bar']*1e5:.0f} Pa)")
    print(f"    - Temperatura de entrada T_0:       {m['t_inlet_c']:.1f} °C ({m['t_inlet_c']+273.15:.2f} K)")
    print(f"    - Relación de presión p_0 / p_a:    {m['pressure_ratio']:.2f}")
    print(f"    - Fracción másica fría y_c:         {m['cold_mass_fraction_y_c']*100:.1f} %")
    print(f"    - Fracción másica caliente y_h:     {m['hot_mass_fraction_y_h']*100:.1f} %")
    print(f"    - Temperatura Corriente Fría T_c:   {m['t_cold_c']:.1f} °C ({m['t_cold_c']+273.15:.2f} K)")
    print(f"    - Temperatura Corriente Caliente:   {m['t_hot_c']:.1f} °C ({m['t_hot_c']+273.15:.2f} K)")
    print(f"    - Caída de Temperatura Fría Delta_Tc: {m['delta_t_cold_k']:.1f} K")
    print(f"    - Alza de Temperatura Caliente Delta_Th: {m['delta_t_hot_k']:.1f} K")
    print(f"    - Velocidad tangencial v_theta,max: {m['v_theta_max_m_s']:.1f} m/s (Mach ~ 0.92)")
    print(f"    - Velocidad angular del vórtice:    {m['angular_velocity_rpm']:,.0f} RPM")
    print(f"    - Aceleración centrífuga a_c:       {m['centrifugal_acc_g']:,.0f} g (> 10⁶ g)")
    print(f"    - Eficiencia isentrópica eta_c:     {m['isentropic_eff_pct']:.1f} %\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Ranque-Hilsch Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Ranque_Hilsch_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Ranque_Hilsch_Benchmark.xlsx"
        generate_ranque_hilsch_benchmark_excel(str(xlsx_dest1))
        generate_ranque_hilsch_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_path = renders_audio_dir / "ranque_hilsch_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Sintetizando Diseño Sonoro Procedural 44.1 kHz Estéreo...")
        generate_ranque_hilsch_audio(output_path=str(audio_path), duration=16.0)

    # 3. Visuales & Póster
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Póster Científico 16:9 y Capturas Hero...")
        poster_path = renders_capturas_dir / "ranque_poster.png"
        render_ranque_hilsch_poster(str(poster_path))

        # Capturas Hero en alta resolución para inspección multimodal
        renderer_es = MasterRanqueHilschRenderer(width=1080, height=1920, fps=60, lang="ES")
        hero_es = renderer_es.render_single_frame(t=8.0)
        hero_es_path = renders_capturas_dir / "ranque_hero_es.png"
        cv2.imwrite(str(hero_es_path), hero_es)
        print(f"[OK] Captura Hero ES guardada: {hero_es_path}")

        renderer_en = MasterRanqueHilschRenderer(width=1080, height=1920, fps=60, lang="EN")
        hero_en = renderer_en.render_single_frame(t=8.0)
        hero_en_path = renders_capturas_dir / "ranque_hero_en.png"
        cv2.imwrite(str(hero_en_path), hero_en)
        print(f"[OK] Captura Hero EN guardada: {hero_en_path}")

    # 4. Videos Master 9:16 UHD @ 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Master 9:16 UHD @ 60 FPS (Piped FFmpeg)...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            if lang == "ES":
                vid_filename = "Tubo de Vortice Ranque Hilsch ES.mp4"
            else:
                vid_filename = "Ranque Hilsch Vortex Tube EN.mp4"

            vid_dest = renders_video_dir / vid_filename
            renderer = MasterRanqueHilschRenderer(width=1080, height=1920, fps=60, lang=lang)
            renderer.render_video(
                output_path=str(vid_dest),
                duration=16.0,
                audio_path=str(audio_path)
            )

    print("\n" + "=" * 86)
    print("   [OK] PIPELINE DE PRODUCCION DE CONTINUUM LAB COMPLETADO EXITOSAMENTE")
    print(f"   Destino Oficial: {RENDERS_DIR}")
    print("=" * 86 + "\n")


if __name__ == "__main__":
    main()
