"""
Continuum Lab — Manual Transmission & Brass Cone Synchromesh Entrypoint
File: main.py
"""

from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MODULE_ROOT.parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.synchromesh_sim import SynchroParams
from src.visualization.render_synchromesh_video import render_synchromesh_explainer


def main() -> int:
    render_root = PROJECT_ROOT / "RENDERS" / "52 Transmision Manual y Sincronizador"
    output_mp4 = render_root / "videos" / "Manual Transmission Synchromesh EN.mp4"
    capturas_dir = render_root / "extra" / "capturas"
    work_dir = MODULE_ROOT / "temp_cache"

    params = SynchroParams()
    result = render_synchromesh_explainer(
        output_mp4=output_mp4,
        work_dir=work_dir,
        capturas_dir=capturas_dir,
        params=params,
    )
    print(f"[DONE] Video: {result['output_mp4']}")
    print(f"[DONE] Duration: {result['total_duration_s']:.2f}s ({result['total_frames']} frames @ 60 FPS)")
    print(f"[DONE] Captures verified: {len(result['captures'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
