"""
Continuum Lab - 4-Stroke Engine Narrated Explainer Entrypoint
File: main.py
"""

from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MODULE_ROOT.parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.export_excel_benchmark import generate_engine_benchmark_excel
from src.visualization.render_engine_video import render_engine_explainer


def main() -> int:
    render_root = PROJECT_ROOT / "RENDERS" / "41 Motor Combustion Interna 4 Tiempos"
    output_mp4 = render_root / "videos" / "Four Stroke Engine Dynamics EN.mp4"
    capturas_dir = render_root / "extra" / "capturas"
    bench_xlsx = render_root / "extra" / "benchmarks" / "Four_Stroke_Engine_Benchmark.xlsx"
    work_dir = MODULE_ROOT / "temp_cache"

    generate_engine_benchmark_excel(bench_xlsx)
    result = render_engine_explainer(
        output_mp4=output_mp4,
        work_dir=work_dir,
        capturas_dir=capturas_dir,
    )
    print(f"[DONE] Video: {result['output_mp4']}")
    print(f"[DONE] Duration: {result['total_duration_s']:.2f}s ({result['total_frames']} frames @ 60 FPS)")
    print(f"[DONE] Captures verified: {len(result['captures'])}")
    print(f"[DONE] Benchmark Excel: {bench_xlsx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
