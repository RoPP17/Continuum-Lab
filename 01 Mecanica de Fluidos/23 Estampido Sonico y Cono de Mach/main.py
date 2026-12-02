"""
Continuum Lab — Sonic Boom & Compressible Mach Cone Entrypoint
File: main.py
"""

import argparse
from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MODULE_ROOT.parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.visualization.render_sonic_boom_video import render_sonic_boom_explainer


def main() -> int:
    parser = argparse.ArgumentParser(description="Continuum Lab — Sonic Boom & Mach Cone 9:16 Video Renderer")
    parser.add_argument("--preview-only", action="store_true", help="Only synthesize narration and export QA keyframe PNGs")
    args = parser.parse_args()

    render_root = PROJECT_ROOT / "RENDERS" / "56 Estampido Sonico y Cono de Mach"
    output_mp4 = render_root / "videos" / "Sonic Boom Mach Cone EN.mp4"
    capturas_dir = render_root / "extra" / "capturas"
    work_dir = MODULE_ROOT / "temp_cache"

    result = render_sonic_boom_explainer(
        output_mp4=output_mp4,
        work_dir=work_dir,
        capturas_dir=capturas_dir,
        preview_only=args.preview_only,
    )
    print(f"[DONE] Video: {result['output_mp4']}")
    print(f"[DONE] Duration: {result['total_duration_s']:.2f}s ({result['total_frames']} frames @ 60 FPS)")
    print(f"[DONE] Captures verified: {len(result['captures'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
