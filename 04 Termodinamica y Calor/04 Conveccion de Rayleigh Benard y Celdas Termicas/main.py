"""
Continuum Lab // 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
(Rayleigh-Benard Convection & Thermal Convection Cells)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "39 Conveccion de Rayleigh Benard y Celdas Termicas"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.rayleigh_benard_sim import RayleighBenardSim, RayleighBenardParameters
from src.physics.export_excel_benchmark import generate_rayleigh_benard_benchmark_excel
from src.audio.rayleigh_benard_audio import generate_rayleigh_benard_audio
from src.visualization.render_rayleigh_benard_poster import render_rayleigh_benard_poster
from src.visualization.render_rayleigh_benard_video import MasterRayleighBenardRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 04 TERMODINAMICA Y CALOR: CONVECCION DE RAYLEIGH-BENARD")
    print("   Inestabilidad Termica, Celdas Hexagonales y Ley de Potencia de Nusselt")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = RayleighBenardSim()
    m = sim.get_summary_metrics()
    print_banner()
    print("[*] Parametros Fisicos y Solucion Boussinesq (Rayleigh 1916 / Chandrasekhar 1961):")
    print(f"    - Espesor de capa fluida d:          {m['cell_depth_d_mm']:.1f} mm")
    print(f"    - Ancho del dominio W:               {m['cell_width_w_mm']:.2f} mm")
    print(f"    - Relacion de aspecto Gamma:         {m['aspect_ratio_gamma']:.3f} (2 rodillos criticos)")
    print(f"    - Temperatura caliente inferior:     {m['t_hot_c']:.1f} deg C")
    print(f"    - Temperatura fria superior:         {m['t_cold_c']:.1f} deg C")
    print(f"    - Salto termico Delta_T:             {m['delta_t_k']:.1f} K")
    print(f"    - Numero de Prandtl (Pr):            {m['prandtl_number']:.2f}")
    print(f"    - Numero de Rayleigh Critico (Ra_c): {m['rayleigh_critical']:,.2f}")
    print(f"    - Numero de Rayleigh Operativo (Ra): {m['rayleigh_max']:,.0f} (Supercritico)")
    print(f"    - Longitud de onda critica lambda_c: {m['critical_wavelength_mm']:.2f} mm")
    print(f"    - Numero de Nusselt maximo (Nu):     {m['nusselt_number_max']:.2f} (x3.82 de conduccion)")
    print(f"    - Espesor capa limite termica:       {m['boundary_layer_thickness_mm']:.2f} mm")
    print(f"    - Velocidad maxima convectiva:       {m['u_max_mm_s']:.2f} mm/s")
    print(f"    - Flujo de calor conduccion q_cond:  {m['q_conduction_w_m2']:.1f} W/m^2")
    print(f"    - Flujo de calor conveccion q_conv:  {m['q_convection_w_m2']:.1f} W/m^2\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Rayleigh-Benard Convection Master Pipeline")
    parser.add_argument("--all", action="store_true", help="Ejecuta todo el pipeline (excel, poster, audio, videos)")
    parser.add_argument("--video", action="store_true", help="Renderiza los videos verticales 9:16 UHD @ 60 FPS")
    parser.add_argument("--audio", action="store_true", help="Genera el diseno sonoro procedural 44.1 kHz WAV")
    parser.add_argument("--visuals", action="store_true", help="Renderiza el poster 16:9 y capturas hero")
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
        xlsx_dest1 = RENDERS_DIR / "Rayleigh_Benard_Convection_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Rayleigh_Benard_Convection_Benchmark.xlsx"
        generate_rayleigh_benard_benchmark_excel(str(xlsx_dest1))
        generate_rayleigh_benard_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_path = renders_audio_dir / "rayleigh_benard_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Sintetizando Diseno Sonoro Procedural 44.1 kHz WAV...")
        generate_rayleigh_benard_audio(str(audio_path), duration=16.0)

    # 3. Poster 16:9 y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Poster 16:9 y Capturas Hero...")
        poster_dest1 = RENDERS_DIR / "poster_rayleigh_benard_convection.png"
        poster_dest2 = renders_capturas_dir / "rayleigh_benard_poster_16_9.png"
        render_rayleigh_benard_poster(str(poster_dest1))
        render_rayleigh_benard_poster(str(poster_dest2))

        # Hero Capture ES
        r_es = MasterRayleighBenardRenderer(lang="ES")
        hero_es = r_es.render_frame(t=8.0, dt=1.0 / 60.0)
        cv2.imwrite(str(renders_capturas_dir / "rayleigh_benard_hero_es.png"), hero_es)

        # Hero Capture EN
        r_en = MasterRayleighBenardRenderer(lang="EN")
        hero_en = r_en.render_frame(t=8.0, dt=1.0 / 60.0)
        cv2.imwrite(str(renders_capturas_dir / "rayleigh_benard_hero_en.png"), hero_en)
        print("[OK] Capturas Hero y Poster guardados en RENDERS.")

    # 4. Videos Verticales 9:16 UHD @ 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            v_name = f"Rayleigh Benard Convection {lang}.mp4"
            v_out = renders_video_dir / v_name
            renderer = MasterRayleighBenardRenderer(lang=lang)
            renderer.render_video(
                output_video_path=str(v_out),
                audio_path=str(audio_path) if os.path.exists(audio_path) else None,
                duration=16.0
            )

    print("\n" + "=" * 86)
    print("   [OK] PIPELINE DE CONVECCION DE RAYLEIGH-BENARD FINALIZADO CON EXITO")
    print(f"   Archivos generados en: {RENDERS_DIR}")
    print("=" * 86)


if __name__ == "__main__":
    main()
