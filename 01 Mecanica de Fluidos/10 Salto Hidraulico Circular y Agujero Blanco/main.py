"""
Master CLI y Pipeline de Ejecución: Continuum Lab // 01 Mecánica de Fluidos
10 Salto Hidráulico Circular y Agujero Blanco (Hydrodynamic White Hole & Thin-Film Shock)
Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline
"""

import os
import sys
import argparse
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = CURRENT_DIR.parent.parent
SKILLS_DIR = PROJECT_DIR / "Skills e Instrucciones" / "skill_continuum_cinematic_video"
RENDERS_DIR = PROJECT_DIR / "RENDERS" / "27 Salto Hidraulico Circular y Agujero Blanco"

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src.physics.hydraulic_jump_sim import CircularHydraulicJumpSim
from src.physics.export_excel_benchmark import generate_hydraulic_jump_excel_benchmark
from src.visualization.render_hydraulic_poster import render_hydraulic_jump_poster
from src.visualization.render_hydraulic_video import render_hydraulic_jump_video
from src.audio.hydraulic_jump_audio import generate_hydraulic_jump_audio


def print_banner():
    print("=" * 86)
    print("   CONTINUUM LAB // 01 MECÁNICA DE FLUIDOS: SALTO HIDRÁULICO CIRCULAR")
    print("   Lámina Supercrítica Viscosa (Watson 1964) y Horizonte de Agujero Blanco Análogo")
    print("   Vertical 9:16 UHD (1080x1920 @ 60 FPS) Master Production Pipeline")
    print("=" * 86)


def run_summary():
    sim = CircularHydraulicJumpSim()
    print_banner()
    m = sim.jump_metrics
    print("[*] Parámetros Hidrodinámicos y Discontinuidad del Salto:")
    print(f"    - Caudal volumétrico Q:          {sim.jet.flow_rate_lpm:.2f} L/min ({sim.Q:,.3e} m³/s)")
    print(f"    - Velocidad de impacto V0:       {sim.V0:.3f} m/s")
    print(f"    - Reynolds del chorro Re:        {sim.Re_jet:,.1f}")
    print(f"    - Longitud de Watson r0:         {sim.r0 * 1e3:.2f} mm")
    print(f"    - Radio del salto R_jump:        {m['R_jump_mm']:.1f} mm")
    print(f"    - Espesor lámina supercrítica h1:{m['h1_mm']:.3f} mm")
    print(f"    - Velocidad media aguas arriba u1:{m['u1_mps']:.3f} m/s")
    print(f"    - Velocidad onda gravedad c1:    {m['c1_mps']:.3f} m/s")
    print(f"    - Froude aguas arriba Fr1:       {m['Fr1']:.2f}  (SUPERCRÍTICO // AGUJERO BLANCO)")
    print(f"    - Espesor aguas abajo h2:        {m['h2_mm']:.3f} mm  (Relación h2/h1: {m['height_ratio']:.2f})")
    print(f"    - Velocidad aguas abajo u2:      {m['u2_mps']:.3f} m/s")
    print(f"    - Froude aguas abajo Fr2:        {m['Fr2']:.2f}  (SUBCRÍTICO)")
    print(f"    - Disipación turbulenta delta E: {m['delta_E_mJ_kg']:.2f} mJ/kg\n")

    print("[*] Fases Dinámicas del Ciclo de 16.0s:")
    print(f"    {'Tiempo t (s)':<14} | {'R_jump (mm)':<13} | {'Fr1 (-)':<10} | {'h1 (mm)':<10} | {'h2 (mm)':<10} | {'Onda Bloqueada':<16} | {'Fase Cinemática':<30}")
    print("    " + "-" * 115)

    for t_test in [0.0, 2.0, 4.5, 6.5, 9.0, 11.5, 14.0, 15.5]:
        st = sim.get_dynamic_state(t_test)
        if st["phase"] == "PHASE_1_STEADY_SUPERCRITICAL":
            desc = "LÁMINA ESTACIONARIA"
            wave_status = "NO"
        elif st["phase"] == "PHASE_2_HORIZON_WAVE_BLOCKING":
            desc = "BLOQUEO EN HORIZONTE"
            wave_status = "SÍ (u = c)"
        elif st["phase"] == "PHASE_3_TURBULENT_ROLLER_DISSIPATION":
            desc = "DISIPACIÓN TURBULENTA"
            wave_status = "REFLEJADA"
        else:
            desc = "RESONANCIA & LOOP"
            wave_status = "EQUILIBRIO"

        print(
            f"    {t_test:<14.2f} | {st['r_jump_mm']:<13.2f} | {st['Fr1']:<10.2f} | "
            f"{st['h1_mm']:<10.3f} | {st['h2_mm']:<10.3f} | {wave_status:<16} | {desc:<30}"
        )
    print("=" * 115 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Pipeline del Salto Hidráulico Circular y Agujero Blanco")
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
        print("\n[1/4] Generando Libro Excel Benchmark (Directrices xlsx)...")
        xlsx_dest1 = RENDERS_DIR / "Circular_Hydraulic_Jump_Benchmark.xlsx"
        xlsx_dest2 = renders_benchmarks_dir / "Circular_Hydraulic_Jump_Benchmark.xlsx"
        generate_hydraulic_jump_excel_benchmark(str(xlsx_dest1))
        generate_hydraulic_jump_excel_benchmark(str(xlsx_dest2))

    # 2. Visuales y Póster Científico 16:9
    if args.visuals or args.all:
        print("\n[2/4] Renderizando Póster Científico 16:9...")
        poster_dest = renders_capturas_dir / "hydraulic_jump_poster.png"
        render_hydraulic_jump_poster(str(poster_dest))

    # 3. Audio Cinematográfico Procedural
    audio_wav_path = str(renders_audio_dir / "hydraulic_jump_cinematic_audio.wav")
    if args.audio or args.all:
        print("\n[3/4] Generando Paisaje Sonoro Cinematográfico (44.1 kHz Estéreo WAV)...")
        generate_hydraulic_jump_audio(audio_wav_path, duration=16.0)

    # 4. Videos Verticales 9:16 60 FPS
    if args.video or args.all:
        print("\n[4/4] Renderizando Videos Verticales 9:16 UHD @ 60 FPS...")
        langs_to_render = ["ES", "EN"] if args.lang == "ALL" else [args.lang]

        for lang in langs_to_render:
            filename = "Salto Hidraulico Circular ES.mp4" if lang == "ES" else "Circular Hydraulic Jump EN.mp4"
            out_video = str(renders_video_dir / filename)
            hero_cap = str(renders_capturas_dir / (f"hydraulic_jump_hero_{lang.lower()}.png"))
            render_hydraulic_jump_video(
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
