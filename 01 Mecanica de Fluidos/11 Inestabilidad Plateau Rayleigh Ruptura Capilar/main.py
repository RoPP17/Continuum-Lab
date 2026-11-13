"""
Master CLI y Pipeline de Ejecución: Continuum Lab // 01 Mecánica de Fluidos
11 Inestabilidad de Plateau-Rayleigh y Ruptura Capilar (Capillary Jet Breakup)
Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline
"""

import os
import sys
import argparse
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "28 Inestabilidad Plateau Rayleigh Ruptura Capilar"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.physics.plateau_rayleigh_sim import PlateauRayleighSim
from src.physics.export_excel_benchmark import generate_plateau_rayleigh_excel_benchmark
from src.visualization.render_rayleigh_poster import render_plateau_rayleigh_poster
from src.visualization.render_rayleigh_video import render_plateau_rayleigh_video
from src.audio.plateau_rayleigh_audio import generate_plateau_rayleigh_audio


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECÁNICA DE FLUIDOS: INESTABILIDAD PLATEAU-RAYLEIGH")
    print("   Ruptura Capilar de Chorros, Singularidad de Pellizco y Gotas Satélite")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = PlateauRayleighSim()
    print_banner()
    print("[*] Parámetros Capilares y Solución Exacta de Rayleigh (1878):")
    print(f"    - Radio del orificio tobera R0:      {sim.R0 * 1e3:.2f} mm")
    print(f"    - Velocidad del chorro v_jet:        {sim.v_jet:.2f} m/s")
    print(f"    - Caudal volumétrico Q:              {sim.Q * 6e4:.2f} L/min ({sim.Q:,.3e} m³/s)")
    print(f"    - Escala de tiempo capilar tau_cap:  {sim.tau_cap * 1e3:.2f} ms")
    print(f"    - Número de Ohnesorge Oh:            {sim.Oh:.4f}  (RÉGIMEN INERCIAL-CAPILAR)")
    print(f"    - Número de Weber We:                {sim.We:.1f}")
    print(f"    - Longitud de onda óptima lambda_opt:{sim.lambda_opt * 1e3:.2f} mm ({sim.lambda_opt / sim.R0:.3f} R0)")
    print(f"    - Wavenumber adimensional k*R0:      {sim.x_opt:.4f}  (< 1.0 INESTABLE)")
    print(f"    - Tasa de crecimiento máxima omega:  {sim.omega_max:.1f} s⁻¹")
    print(f"    - Tiempo estimado de rotura t_b:     {sim.t_breakup * 1e3:.1f} ms")
    print(f"    - Longitud de ruptura axial L_b:     {sim.L_breakup * 1e3:.1f} mm")
    print(f"    - Radio gota primaria equivalente:   {sim.R_primary * 1e3:.2f} mm ({sim.R_primary / sim.R0:.2f} R0)")
    print(f"    - Radio gota satélite secundaria:    {sim.R_satellite * 1e3:.2f} mm")
    print(f"    - Frecuencia de oscilación Kelvin:   {sim.f_kelvin_hz:.1f} Hz (l = 2 prolate/oblate)\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Plateau-Rayleigh Master Pipeline")
    parser.add_argument("--all", action="store_true", help="Ejecuta todo el pipeline (excel, póster, audio, videos)")
    parser.add_argument("--video", action="store_true", help="Renderiza los videos verticales 9:16 UHD @ 60 FPS")
    parser.add_argument("--audio", action="store_true", help="Genera el diseño sonoro procedural 44.1 kHz WAV")
    parser.add_argument("--visuals", action="store_true", help="Renderiza el póster 16:9")
    parser.add_argument("--benchmark", action="store_true", help="Exporta el modelo Excel benchmark")
    parser.add_argument("--lang", choices=["ES", "EN", "ALL"], default="ALL", help="Idioma de entrega (ES, EN o ALL)")

    args = parser.parse_args()

    # Si no se pasan argumentos, ejecutar por defecto --all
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
        xlsx_dest1 = RENDERS_DIR / "Plateau_Rayleigh_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Plateau_Rayleigh_Benchmark.xlsx"
        generate_plateau_rayleigh_excel_benchmark(str(xlsx_dest1))
        generate_plateau_rayleigh_excel_benchmark(str(xlsx_dest2))

    # 2. Visuales y Póster Científico 16:9
    if args.visuals or args.all:
        print("\n[2/4] Renderizando Póster Científico 16:9...")
        poster_dest = renders_capturas_dir / "plateau_rayleigh_poster.png"
        render_plateau_rayleigh_poster(str(poster_dest))

    # 3. Audio Cinematográfico Procedural
    audio_wav_path = str(renders_audio_dir / "plateau_rayleigh_cinematic_audio.wav")
    if args.audio or args.all:
        print("\n[3/4] Generando Paisaje Sonoro Cinematográfico (44.1 kHz Estéreo WAV)...")
        generate_plateau_rayleigh_audio(audio_wav_path, duration=16.0)

    # 4. Videos Verticales 9:16 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            filename = "Inestabilidad Plateau Rayleigh ES.mp4" if lang == "ES" else "Plateau Rayleigh Instability EN.mp4"
            out_video = str(renders_video_dir / filename)
            hero_cap = str(renders_capturas_dir / (f"plateau_rayleigh_hero_{lang.lower()}.png"))
            render_plateau_rayleigh_video(
                output_mp4=out_video,
                audio_wav=audio_wav_path if os.path.exists(audio_wav_path) else None,
                duration=16.0,
                fps=60,
                lang=lang,
                hero_capture_path=hero_cap
            )

    print("=" * 86)
    print("   [+] PIPELINE CONTINUUM LAB COMPLETADO EXITOSAMENTE")
    print(f"   [+] Salidas generadas en: {RENDERS_DIR}")
    print("=" * 86)


if __name__ == "__main__":
    main()
