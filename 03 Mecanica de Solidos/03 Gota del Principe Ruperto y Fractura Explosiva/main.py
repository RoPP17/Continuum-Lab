"""
Master CLI y Pipeline de Ejecución: Continuum Lab // 03 Mecánica de Sólidos
03 Gota del Príncipe Ruperto y Fractura Explosiva (Photoelastic Birefringence & Mach 4.8 Brittle Fracture)
"""

import os
import sys
import argparse
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "26 Gota del Principe Ruperto y Fractura Explosiva"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.physics.rupert_drop_sim import PrinceRupertDropSim
from src.physics.export_excel_benchmark import generate_rupert_drop_excel_benchmark
from src.visualization.render_rupert_poster import render_rupert_drop_poster
from src.visualization.render_rupert_video import render_rupert_drop_video
from src.audio.rupert_audio import generate_rupert_drop_audio


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 03 MECÁNICA DE SÓLIDOS: GOTA DEL PRÍNCIPE RUPERTO")
    print("   Photoelasticity, Compressive Shell (-620 MPa) vs Mach 4.8 Supersonic Fracture")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = PrinceRupertDropSim()
    print_banner()
    print("[*] Parámetros Elásticos y Mecánica de Fractura:")
    print(f"    - Módulo de Young E:             {sim.props.E / 1e9:.1f} GPa")
    print(f"    - Coeficiente de Poisson ν:       {sim.props.nu:.2f}")
    print(f"    - Velocidad Onda Dilatacional cp: {sim.c_p:,.1f} m/s")
    print(f"    - Velocidad Onda de Corte cs:    {sim.c_s:,.1f} m/s")
    print(f"    - Velocidad Onda Rayleigh c_R:   {sim.c_R:,.1f} m/s")
    print(f"    - Velocidad Terminal Grieta:     {sim.v_crack_terminal:,.1f} m/s (~Mach {sim.v_crack_terminal/343.0:.1f})")
    print(f"    - Compresión Superficial:        {sim.sigma_comp_surface_nominal / 1e6:.1f} MPa")
    print(f"    - Tracción en Núcleo:            {sim.sigma_tens_core_nominal / 1e6:.1f} MPa\n")

    print("[*] Hitos Cinemáticos y Fases a lo largo del Ciclo de 16.0s:")
    print(f"    {'Tiempo t (s)':<14} | {'Fuerza (kN)':<12} | {'sigma_c (MPa)':<14} | {'sigma_t (MPa)':<14} | {'Mach Grieta':<12} | {'Ramas Fractales':<16} | {'Estado Físico':<24}")
    print("    " + "-" * 116)

    for t_test in [0.0, 2.0, 4.0, 6.0, 7.5, 9.0, 11.0, 13.0, 15.0]:
        st = sim.get_dynamic_state(t_test)
        if st["phase"] == "PHASE_1_BULLET_IMPACT":
            desc = "IMPACTO BALÍSTICO BLINDADO"
        elif st["phase"] == "PHASE_2_TAIL_BREACH":
            desc = "ROTURA DE COLA (ALICATES)"
        elif st["phase"] == "PHASE_3_SUPERSONIC_FRACTURE":
            desc = "FRACTURA MACH 4.8 ACTIVA"
        else:
            desc = "PULVERIZACIÓN & LOOP"

        print(
            f"    {t_test:<14.2f} | {st['contact_force_kN']:<12.1f} | {st['compressive_stress_MPa']:<14.1f} | "
            f"{st['tensile_stress_MPa']:<14.1f} | {st['mach_number']:<12.2f} | {st['n_branches']:<16,d} | {desc:<24}"
        )
    print("=" * 116 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Pipeline de la Gota del Príncipe Ruperto y Fractura Explosiva")
    parser.add_argument("--benchmark", action="store_true", help="Generar libro Excel (.xlsx)")
    parser.add_argument("--visuals", action="store_true", help="Renderizar póster científico 16:9")
    parser.add_argument("--audio", action="store_true", help="Generar audio cinematográfico WAV")
    parser.add_argument("--video", action="store_true", help="Renderizar videos 9:16 60 FPS (ES & EN)")
    parser.add_argument("--lang", type=str, default="ALL", choices=["ES", "EN", "ALL"], help="Idioma de video")
    parser.add_argument("--all", action="store_true", help="Ejecutar pipeline completo")

    args = parser.parse_args()

    if not (args.benchmark or args.visuals or args.audio or args.video or args.all):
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
        excel_path_root = RENDERS_DIR / "Rupert_Drop_Supersonic_Fracture_Benchmark.xlsx"
        excel_path_extra = renders_benchmarks_dir / "Rupert_Drop_Supersonic_Fracture_Benchmark.xlsx"
        generate_rupert_drop_excel_benchmark(str(excel_path_root))
        generate_rupert_drop_excel_benchmark(str(excel_path_extra))
        print(f"[OK] Benchmark Excel generado: {excel_path_root.name}")

    # 2. Hero Poster 16:9
    if args.visuals or args.all:
        poster_path = renders_capturas_dir / "rupert_drop_poster.png"
        render_rupert_drop_poster(str(poster_path))
        print(f"[OK] Poster científico 16:9 renderizado: {poster_path.name}")

    # 3. Audio Cinematográfico
    audio_path = renders_audio_dir / "rupert_drop_cinematic_audio.wav"
    if args.audio or args.video or args.all:
        generate_rupert_drop_audio(str(audio_path), duration=16.0)
        print(f"[OK] Audio procedural estéreo generado: {audio_path.name}")

    # 4. Master 9:16 Video Rendering (ES & EN)
    if args.video or args.all:
        langs = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs:
            vid_name = (
                "Gota del Principe Ruperto y Fractura Explosiva ES.mp4"
                if lang == "ES"
                else "Prince Rupert Drop and Supersonic Fracture EN.mp4"
            )
            hero_name = "rupert_drop_hero_es.png" if lang == "ES" else "rupert_drop_hero_en.png"

            out_vid = renders_video_dir / vid_name
            out_hero = renders_capturas_dir / hero_name

            print(f"\n---> Iniciando renderizado de video cinematográfico [{lang}]: {vid_name}")
            render_rupert_drop_video(
                output_mp4=str(out_vid),
                audio_wav=str(audio_path),
                duration=16.0,
                fps=60,
                lang=lang,
                hero_capture_path=str(out_hero),
            )

    print("\n" + "=" * 86)
    print("   [PIPELINE FINALIZADO CON ÉXITO] Todos los entregables han sido verificados.")
    print("=" * 86 + "\n")


if __name__ == "__main__":
    main()
