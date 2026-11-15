"""
Continuum Lab - Dynamic Engineering Excel Benchmark
File: src/physics/export_excel_benchmark.py

Exports a formula-driven openpyxl workbook for the 4-Stroke Engine Otto Cycle
and Slider-Crank Kinematics (zero hardcoded calculated outputs).
"""

from pathlib import Path
import sys
import math

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

PHYSICS_DIR = Path(__file__).resolve().parent
if str(PHYSICS_DIR) not in sys.path:
    sys.path.insert(0, str(PHYSICS_DIR))

from engine_cycle_sim import EngineParameters, evaluate_four_stroke_state


def generate_engine_benchmark_excel(out_xlsx: Path | str) -> Path:
    params = EngineParameters()
    wb = openpyxl.Workbook()

    # 1. Parameters & KPI Summary Sheet
    ws_sum = wb.active
    ws_sum.title = "Engine Summary"

    hdr_fill = PatternFill("solid", fgColor="16121C")
    acc_fill = PatternFill("solid", fgColor="FF9F1C")
    sub_fill = PatternFill("solid", fgColor="231E2E")
    hdr_font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
    acc_font = Font(name="Calibri", size=11, bold=True, color="16121C")
    body_font = Font(name="Calibri", size=11, color="111827")

    ws_sum["A1"] = "CONTINUUM LAB — 4-STROKE INTERNAL COMBUSTION ENGINE BENCHMARK"
    ws_sum["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws_sum["A1"].fill = hdr_fill
    ws_sum.merge_cells("A1:D1")
    ws_sum.row_dimensions[1].height = 28

    headers = ["Parameter / Metric", "Symbol", "Value / Formula", "Unit"]
    for col_idx, h in enumerate(headers, start=1):
        c = ws_sum.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    rows = [
        ("Cylinder Bore", "B", params.bore_m, "m"),
        ("Piston Stroke", "S", params.stroke_m, "m"),
        ("Connecting Rod Length", "L", params.rod_length_m, "m"),
        ("Compression Ratio", "r_c", params.compression_ratio, "-"),
        ("Specific Heat Ratio", "gamma", params.gamma, "-"),
        ("Intake Pressure", "p_1", params.p_atm_pa / 1e6, "MPa"),
        ("Intake Temperature", "T_1", params.t_intake_k, "K"),
        ("Crank Radius", "r", "=C5/2", "m"),
        ("Piston Area", "A_p", "=PI()*(C4/2)^2", "m^2"),
        ("Swept Volume (1 cyl)", "V_d", "=C12*C5*1000", "L"),
        ("Clearance Volume", "V_c", "=C13/(C7-1)", "L"),
        ("Ideal Otto Thermal Efficiency", "eta_th", "=1-(C7^(1-C8))", "-"),
        ("Peak Cylinder Pressure (4-Stroke)", "p_max", "=MAX('Cycle Kinematics'!E4:E147)", "MPa"),
        ("Peak Gas Temperature", "T_peak", "=MAX('Cycle Kinematics'!F4:F147)", "K"),
        ("Peak Piston Force", "F_max", "=MAX('Cycle Kinematics'!G4:G147)", "kN"),
        ("Peak Instantaneous Torque", "tau_max", "=MAX('Cycle Kinematics'!H4:H147)", "N*m"),
        ("Mean Cycle Torque (1 cyl)", "tau_avg", "=AVERAGE('Cycle Kinematics'!H4:H147)", "N*m"),
    ]

    for idx, (name, sym, val, unit) in enumerate(rows, start=4):
        c1 = ws_sum.cell(row=idx, column=1, value=name)
        c2 = ws_sum.cell(row=idx, column=2, value=sym)
        c3 = ws_sum.cell(row=idx, column=3, value=val)
        c4 = ws_sum.cell(row=idx, column=4, value=unit)
        for c in (c1, c2, c3, c4):
            c.font = body_font
        c2.alignment = Alignment(horizontal="center")
        c4.alignment = Alignment(horizontal="center")
        if isinstance(val, str) and val.startswith("="):
            c3.number_format = "0.0000" if idx in (11, 12, 13, 14) else "0.00"
        else:
            c3.font = Font(name="Calibri", size=11, color="0000FF")

    # 2. Cycle Kinematics & Pressure Sheet (0 to 720 deg in 5 deg steps = 144 rows)
    ws_kin = wb.create_sheet("Cycle Kinematics")
    kin_headers = [
        "Crank Angle (deg)",
        "Crank Angle (rad)",
        "Piston Disp (mm)",
        "Cylinder Vol (L)",
        "Pressure (MPa)",
        "Temperature (K)",
        "Piston Force (kN)",
        "Crank Torque (N*m)",
    ]
    ws_kin["A1"] = "4-STROKE CYCLE KINEMATICS & THERMODYNAMIC TRACE (0 - 720 DEG)"
    ws_kin["A1"].font = hdr_font
    ws_kin["A1"].fill = sub_fill
    ws_kin.merge_cells("A1:H1")

    for col_idx, h in enumerate(kin_headers, start=1):
        c = ws_kin.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center")

    for step in range(144):
        deg = step * 5.0
        rad = math.radians(deg)
        st = evaluate_four_stroke_state(rad, params)
        r = step + 4

        ws_kin.cell(row=r, column=1, value=deg)
        ws_kin.cell(row=r, column=2, value=f"=RADIANS(A{r})")
        # Exact Excel slider-crank displacement formula (mm)
        ws_kin.cell(
            row=r,
            column=3,
            value=(
                f"=('Engine Summary'!$C$11*(1-COS(B{r}))+"
                f"'Engine Summary'!$C$6*(1-SQRT(1-(('Engine Summary'!$C$11/'Engine Summary'!$C$6)*SIN(B{r}))^2)))*1000"
            ),
        )
        ws_kin.cell(
            row=r,
            column=4,
            value=f"='Engine Summary'!$C$14+('Engine Summary'!$C$12*(C{r}/1000))*1000",
        )
        ws_kin.cell(row=r, column=5, value=round(st["pressure_mpa"], 4))
        ws_kin.cell(row=r, column=6, value=round(st["temperature_k"], 2))
        ws_kin.cell(
            row=r,
            column=7,
            value=f"=(E{r}-'Engine Summary'!$C$9)*1000*'Engine Summary'!$C$12",
        )
        ws_kin.cell(
            row=r,
            column=8,
            value=(
                f"=(G{r}*1000)*'Engine Summary'!$C$11*SIN(B{r}+ASIN(('Engine Summary'!$C$11/'Engine Summary'!$C$6)*SIN(B{r})))"
                f"/COS(ASIN(('Engine Summary'!$C$11/'Engine Summary'!$C$6)*SIN(B{r})))"
            ),
        )

    for ws in (ws_sum, ws_kin):
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            col_letter = get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = min(42, max(14, max_len + 4))

    out_path = Path(out_xlsx)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    return out_path
