"""
Unit tests for 4-Stroke Internal Combustion Engine physics, kinematics, and Excel export.
"""

import math
from pathlib import Path
import sys

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.physics.engine_cycle_sim import (
    EngineParameters,
    evaluate_four_stroke_state,
    generate_pv_curve,
    slider_crank_kinematics,
)
from src.physics.export_excel_benchmark import generate_engine_benchmark_excel


def test_slider_crank_boundary_positions():
    params = EngineParameters()
    disp_tdc, phi_tdc, _ = slider_crank_kinematics(0.0, params)
    disp_bdc, phi_bdc, _ = slider_crank_kinematics(math.pi, params)
    assert abs(disp_tdc) < 1e-9
    assert abs(phi_tdc) < 1e-9
    assert abs(disp_bdc - params.stroke_m) < 1e-9
    assert abs(phi_bdc) < 1e-9


def test_four_stroke_thermodynamic_peaks():
    params = EngineParameters()
    vols, press = generate_pv_curve(params, n_points=360)
    assert len(vols) == 360
    assert max(press) > 4.5  # > 4.5 MPa peak combustion pressure
    st_intake = evaluate_four_stroke_state(0.5 * math.pi, params)
    st_exhaust = evaluate_four_stroke_state(3.5 * math.pi, params)
    assert st_intake["intake_valve"] > 0.8
    assert st_exhaust["exhaust_valve"] > 0.8
    assert 0.50 < params.ideal_otto_efficiency < 0.62


def test_excel_benchmark_uses_dynamic_formulas(tmp_path):
    xlsx_path = generate_engine_benchmark_excel(tmp_path / "engine_bench.xlsx")
    assert xlsx_path.exists()
    import openpyxl

    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws = wb["Engine Summary"]
    assert str(ws["C15"].value).startswith("=1-")
    assert str(ws["C16"].value).startswith("=MAX(")
