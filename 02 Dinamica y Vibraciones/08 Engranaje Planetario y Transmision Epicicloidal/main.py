"""
Continuum Lab — Planetary Gearset & Epicyclic Transmission Entrypoint
File: main.py
"""

from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MODULE_ROOT.parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.export_excel_benchmark import generate_planetary_benchmark_excel
from src.physics.planetary_gearset_sim import PlanetaryGearParams
from src.visualization.render_planetary_video import render_planetary_explainer


def main() -> int:
    render_root = PROJECT_ROOT / "RENDERS" / "47 Engranaje Planetario y Transmision Epicicloidal"
    output_mp4 = render_root / "videos" / "Planetary Gearset EN.mp4"
    capturas_dir = render_root / "extra" / "capturas"
    bench_xlsx = render_root / "extra" / "benchmarks" / "Planetary_Gearset_Benchmark.xlsx"
    work_dir = MODULE_ROOT / "temp_cache"

    params = PlanetaryGearParams()
    generate_planetary_benchmark_excel(bench_xlsx, params=params)
    result = render_planetary_explainer(
        output_mp4=output_mp4,
        work_dir=work_dir,
        capturas_dir=capturas_dir,
        params=params,
    )
    print(f"[DONE] Video: {result['output_mp4']}")
    print(f"[DONE] Duration: {result['total_duration_s']:.2f}s ({result['total_frames']} frames @ 60 FPS)")
    print(f"[DONE] Captures verified: {len(result['captures'])}")
    print(f"[DONE] Benchmark Excel: {bench_xlsx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
