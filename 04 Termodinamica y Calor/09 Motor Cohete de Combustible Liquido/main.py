"""
Continuum Lab — Liquid Rocket Engine Narrated Explainer Entrypoint
File: main.py
"""

from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MODULE_ROOT.parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.export_excel_benchmark import generate_rocket_benchmark_excel
from src.physics.liquid_rocket_sim import RocketEngineParams, compute_nozzle_axial_profile
from src.visualization.render_rocket_video import render_rocket_explainer


def main() -> int:
    render_root = PROJECT_ROOT / "RENDERS" / "46 Motor Cohete de Combustible Liquido"
    output_mp4 = render_root / "videos" / "Liquid Rocket Engine EN.mp4"
    capturas_dir = render_root / "extra" / "capturas"
    bench_xlsx = render_root / "extra" / "benchmarks" / "Liquid_Rocket_Engine_Benchmark.xlsx"
    work_dir = MODULE_ROOT / "temp_cache"

    params = RocketEngineParams()
    profile = compute_nozzle_axial_profile(params, n_pts=201)
    generate_rocket_benchmark_excel(bench_xlsx, profile=profile, params=params)
    result = render_rocket_explainer(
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
