"""
Master CLI y Pipeline de Ejecución: Continuum Lab // 04 Termodinámica y Calor
02 Efecto Leidenfrost y Trinquetes Térmicos (Thermal Ratchet Propulsion)
Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline
"""

import os
import sys
import argparse
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "29 Efecto Leidenfrost y Trinquetes Termicos"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.physics.leidenfrost_sim import LeidenfrostSim
from src.physics.export_excel_benchmark import generate_leidenfrost_excel_benchmark
from src.visualization.render_leidenfrost_poster import render_leidenfrost_poster
from src.visualization.render_leidenfrost_video import render_leidenfrost_video
from src.audio.leidenfrost_audio import generate_leidenfrost_audio


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 04 TERMODINÁMICA Y CALOR: EFECTO LEIDENFROST")
    print("   Cojín de Vapor, Lubricación Navier-Stokes y Autopropulsión sobre Trinquetes")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = LeidenfrostSim()
    print_banner()
    print("[*] Parámetros Físicos y Termodinámicos (Leidenfrost 1756 / Linke 2006):")
    print(f"    - Radio de la gota R0:               {sim.R0 * 1e3:.2f} mm")
    print(f"    - Temperatura substrato T_s:         {sim.T_surface:.1f} °C ({sim.T_surface + 273.15:.2f} K)")
    print(f"    - Punto de Leidenfrost T_L:          {sim.T_leidenfrost:.1f} °C (Régimen Film Boiling)")
    print(f"    - Sobrecalentamiento Delta_T:        {sim.Delta_T:.1f} K")
    print(f"    - Espesor colchón de vapor h_0:      {sim.h0 * 1e6:.1f} um")
    print(f"    - Flujo de calor de conducción q'':  {sim.q_flux / 1e3:.1f} kW/m²")
    print(f"    - Velocidad escape de vapor u_v:     {sim.u_vapor_escape:.2f} m/s")
    print(f"    - Esfuerzo cortante viscoso tau_w:   {sim.tau_shear:.2f} Pa")
    print(f"    - Fuerza de propulsión neta F_prop:  {sim.F_propulsion * 1e6:.1f} uN")
    print(f"    - Peso de la gota W:                 {sim.weight * 1e6:.1f} uN")
    print(f"    - Ángulo máximo de escalada theta:   {sim.max_climb_angle_deg:.2f}° (Desafía la gravedad)")
    print(f"    - Velocidad terminal horizontal:     {sim.v_terminal * 100.0:.1f} cm/s")
    print(f"    - Número de Marangoni Ma:            {sim.Ma:,.0f}  (Vórtices toroidales vigorosos)")
    print(f"    - Número de Bond Bo:                 {sim.Bo:.3f}  (< 1.0 Cuasi-esférica)\n")


def main():
    parser = argparse.ArgumentParser(description="Continuum Lab - Leidenfrost Master Pipeline")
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
        xlsx_dest1 = RENDERS_DIR / "Leidenfrost_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Leidenfrost_Benchmark.xlsx"
        generate_leidenfrost_excel_benchmark(str(xlsx_dest1))
        generate_leidenfrost_excel_benchmark(str(xlsx_dest2))

    # 2. Visuales y Póster Científico 16:9
    if args.visuals or args.all:
        print("\n[2/4] Renderizando Póster Científico 16:9...")
        poster_dest = renders_capturas_dir / "leidenfrost_poster.png"
        render_leidenfrost_poster(str(poster_dest))

    # 3. Audio Cinematográfico Procedural
    audio_wav_path = str(renders_audio_dir / "leidenfrost_cinematic_audio.wav")
    if args.audio or args.all:
        print("\n[3/4] Generando Paisaje Sonoro Cinematográfico (44.1 kHz Estéreo WAV)...")
        generate_leidenfrost_audio(audio_wav_path, duration=16.0)

    # 4. Videos Verticales 9:16 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            filename = "Efecto Leidenfrost y Trinquetes Termicos ES.mp4" if lang == "ES" else "Leidenfrost Effect Thermal Ratchet EN.mp4"
            out_video = str(renders_video_dir / filename)
            hero_cap = str(renders_capturas_dir / (f"leidenfrost_hero_{lang.lower()}.png"))
            render_leidenfrost_video(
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
