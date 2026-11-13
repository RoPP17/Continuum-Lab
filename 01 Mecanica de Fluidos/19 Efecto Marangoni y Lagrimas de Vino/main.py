"""
Continuum Lab // 01 Mecanica de Fluidos
19 Efecto Marangoni y Lagrimas de Vino
(The Marangoni Effect & Solutocapillary Tears of Wine)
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
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "38 Efecto Marangoni y Lagrimas de Vino"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

from src.physics.marangoni_sim import MarangoniSim, MarangoniParameters
from src.physics.export_excel_benchmark import generate_marangoni_benchmark_excel
from src.audio.marangoni_audio import generate_marangoni_audio
from src.visualization.render_marangoni_poster import render_marangoni_poster
from src.visualization.render_marangoni_video import MasterMarangoniRenderer


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECANICA DE FLUIDOS: EFECTO MARANGONI Y LAGRIMAS DE VINO")
    print("   Ascenso Solutocapilar en Paredes de Cristal e Inestabilidad de Ondas Capilares")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = MarangoniSim()
    m = sim.get_summary_metrics()
    print_banner()
    print("[*] Parametros Fisicos y Solucion de Lubricacion (Thomson 1855 / Marangoni 1871 / Troian 1989):")
    print(f"    - Graduacion alcoholica ABV:         {m['ethanol_abv_pct']:.1f} %")
    print(f"    - Densidad de la mezcla rho:         {m['rho_kg_m3']:.1f} kg/m^3")
    print(f"    - Viscosidad dinamica mu:            {m['mu_pa_s']*1e3:.2f} mPa*s")
    print(f"    - Tension superficial vino bulk:     {m['gamma_bulk_mn_m']:.2f} mN/m")
    print(f"    - Tension superficial en borde:      {m['gamma_rim_mn_m']:.2f} mN/m")
    print(f"    - Diferencia de tension Delta_gamma: {m['delta_gamma_mn_m']:.2f} mN/m")
    print(f"    - Esfuerzo cortante Marangoni tau_M: {m['tau_marangoni_pa']:.4f} Pa")
    print(f"    - Espesor inicial de film h_0:       {m['film_thickness_h0_um']:.1f} um")
    print(f"    - Espesor critico de ascenso h_c:    {m['h_crit_um']:.1f} um (h_0 < h_c => Ascenso)")
    print(f"    - Velocidad superficial u_surf:      {m['u_surface_mm_s']:.2f} mm/s")
    print(f"    - Longitud de onda capilar lambda_c: {m['lambda_capillary_mm']:.2f} mm")
    print(f"    - Numero de lagrimas estimadas:      {m['n_tears_estimated']} gotas en el borde")
    print(f"    - Velocidad descenso de lagrimas:    {m['v_tear_descent_mm_s']:.2f} mm/s")
    print(f"    - Numero de Marangoni (Ma):          {m['marangoni_number']:,.0f}")
    print(f"    - Numero Capilar (Ca):               {m['capillary_number']:.2e}")
    print(f"    - Numero de Bond en pelicula (Bo):   {m['bond_number_film']:.2e}\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Marangoni Effect Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Marangoni_Tears_of_Wine_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Marangoni_Tears_of_Wine_Benchmark.xlsx"
        generate_marangoni_benchmark_excel(str(xlsx_dest1))
        generate_marangoni_benchmark_excel(str(xlsx_dest2))

    # 2. Audio procedural
    audio_path = renders_audio_dir / "marangoni_audio.wav"
    if args.audio or args.all:
        print("\n[2/4] Sintetizando Diseno Sonoro Procedural 44.1 kHz WAV...")
        generate_marangoni_audio(str(audio_path), duration=16.0)

    # 3. Poster 16:9 y Capturas Hero
    if args.visuals or args.all:
        print("\n[3/4] Renderizando Poster 16:9 y Capturas Hero...")
        poster_dest1 = RENDERS_DIR / "poster_marangoni_tears_of_wine.png"
        poster_dest2 = renders_capturas_dir / "marangoni_poster_16_9.png"
        render_marangoni_poster(str(poster_dest1))
        render_marangoni_poster(str(poster_dest2))

        # Hero Capture ES
        r_es = MasterMarangoniRenderer(lang="ES")
        hero_es = r_es.render_frame(t=6.5, dt=1.0 / 60.0)
        cv2.imwrite(str(renders_capturas_dir / "marangoni_hero_es.png"), hero_es)

        # Hero Capture EN
        r_en = MasterMarangoniRenderer(lang="EN")
        hero_en = r_en.render_frame(t=6.5, dt=1.0 / 60.0)
        cv2.imwrite(str(renders_capturas_dir / "marangoni_hero_en.png"), hero_en)
        print("[OK] Capturas Hero y Poster guardados en RENDERS.")

    # 4. Videos Verticales 9:16 UHD @ 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            v_name = f"Tears of Wine Marangoni Effect {lang}.mp4"
            v_out = renders_video_dir / v_name
            renderer = MasterMarangoniRenderer(lang=lang)
            renderer.render_video(
                output_video_path=str(v_out),
                audio_path=str(audio_path) if os.path.exists(audio_path) else None,
                duration=16.0
            )

    print("\n" + "=" * 86)
    print("   [OK] PIPELINE DE EFECTO MARANGONI Y LAGRIMAS DE VINO FINALIZADO CON EXITO")
    print(f"   Archivos generados en: {RENDERS_DIR}")
    print("=" * 86)


if __name__ == "__main__":
    main()
