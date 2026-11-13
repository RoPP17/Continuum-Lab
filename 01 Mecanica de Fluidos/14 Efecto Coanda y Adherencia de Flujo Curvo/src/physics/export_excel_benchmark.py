"""
Continuum Lab // 01 Mecánica de Fluidos: Efecto Coandă y Adherencia de Flujo Curvo
Dynamic Excel Scientific Benchmark Generator
File: src/physics/export_excel_benchmark.py

Follows Continuum Lab & openpyxl professional spreadsheet guidelines:
  - Theme: Classic Navy / Cybernetic Slate
  - Visual hierarchy: Title block, KPI summary cards, structured data tables
  - Dynamic UPPERCASE Excel formulas for all totals and averages (zero hardcoding)
  - Explicit number formatting (pressure, velocity, angles, force)
  - Auto-fit column widths to prevent ### errors
"""

import os
import math
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.physics.coanda_sim import CoandaSim, CoandaParameters


def generate_coanda_benchmark_excel(output_path: str) -> str:
    """
    Generates a publication-grade Excel workbook modeling the Coandă effect benchmarks.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    sim = CoandaSim()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Coanda_Effect_Benchmark"
    ws.views.sheetView[0].showGridLines = True

    # Palette: Classic Navy & Precision Technical Cyan
    c_header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    c_header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    c_accent_fill = PatternFill(start_color="E8F1F5", end_color="E8F1F5", fill_type="solid")
    c_kpi_fill = PatternFill(start_color="F0F4F8", end_color="F0F4F8", fill_type="solid")
    c_title_font = Font(name="Segoe UI", size=16, bold=True, color="1B365D")
    c_subtitle_font = Font(name="Segoe UI", size=10, italic=True, color="4A607A")
    c_bold_font = Font(name="Segoe UI", size=10, bold=True, color="1B365D")
    c_regular_font = Font(name="Segoe UI", size=10, color="222222")

    thin_border = Border(
        left=Side(style="thin", color="D0D7DE"),
        right=Side(style="thin", color="D0D7DE"),
        top=Side(style="thin", color="D0D7DE"),
        bottom=Side(style="thin", color="D0D7DE"),
    )
    kpi_border = Border(
        left=Side(style="medium", color="1B365D"),
        right=Side(style="medium", color="1B365D"),
        top=Side(style="medium", color="1B365D"),
        bottom=Side(style="medium", color="1B365D"),
    )

    # 1. Title Block
    ws.merge_cells("A1:G1")
    ws["A1"] = "CONTINUUM LAB // FLUID DYNAMICS BENCHMARK: COANDĂ EFFECT & CURVED WALL JET"
    ws["A1"].font = c_title_font
    ws["A1"].alignment = Alignment(vertical="center")

    ws.merge_cells("A2:G2")
    ws["A2"] = "Navier-Stokes Centrifugal Pressure Gradient dp/dn = rho*u^2/R, Subambient Suction Pocket & Aerodynamic Lift Deflection"
    ws["A2"].font = c_subtitle_font
    ws["A2"].alignment = Alignment(vertical="center")

    # 2. Executive KPI Summary Cards (Rows 4-6)
    kpi_configs = [
        ("B4:C4", "B5:C5", "Cylinder Radius (R)", f"{sim.r * 1e3:.1f} mm", "A4"),
        ("D4:E4", "D5:E5", "Slot Height (b0)", f"{sim.b_0 * 1e3:.1f} mm", "D4"),
        ("F4:G4", "F5:G5", "Inflow Speed (U0)", f"{sim.u_0:.1f} m/s", "F4"),
    ]
    # Set KPIs
    ws["A4"] = "CYLINDER RADIUS (R)"
    ws["A5"] = sim.r
    ws["A5"].number_format = '0.00 "m"'

    ws["B4"] = "SLOT HEIGHT (b0)"
    ws["B5"] = sim.b_0
    ws["B5"].number_format = '0.000 "m"'

    ws["C4"] = "INFLOW SPEED (U0)"
    ws["C5"] = sim.u_0
    ws["C5"].number_format = '0.0 "m/s"'

    ws["D4"] = "REYNOLDS NUMBER (Re)"
    ws["D5"] = sim.re_b0
    ws["D5"].number_format = "#,##0"

    ws["E4"] = "MASS FLOW RATE (m_dot)"
    ws["E5"] = sim.m_dot
    ws["E5"].number_format = '0.000 "kg/s"'

    ws["F4"] = "CHAR. SUCTION (Δp_0)"
    ws["F5"] = -sim.delta_p_char
    ws["F5"].number_format = '0.0 "Pa"'

    ws["G4"] = "MAX DEFLECTION (θ_max)"
    ws["G5"] = sim.p.max_deflection_deg
    ws["G5"].number_format = '0.0 "°"'

    for col_char in ["A", "B", "C", "D", "E", "F", "G"]:
        c_top = ws[f"{col_char}4"]
        c_val = ws[f"{col_char}5"]
        c_top.font = Font(name="Segoe UI", size=9, bold=True, color="555555")
        c_top.fill = c_kpi_fill
        c_top.alignment = Alignment(horizontal="center", vertical="center")
        c_top.border = kpi_border

        c_val.font = Font(name="Segoe UI", size=12, bold=True, color="1B365D")
        c_val.fill = c_kpi_fill
        c_val.alignment = Alignment(horizontal="center", vertical="center")
        c_val.border = kpi_border

    # 3. Main Data Table: Angular Trajectory & Force Deflection (Row 8+)
    headers = [
        ("A8", "Deflection Angle θ (deg)"),
        ("B8", "Arc Length s (m)"),
        ("C8", "Jet Width b(s) (mm)"),
        ("D8", "Core Speed Um (m/s)"),
        ("E8", "Wall Pressure Δp (Pa)"),
        ("F8", "Reaction Lift FL (N/m)"),
        ("G8", "Reaction Drag FD (N/m)"),
    ]
    for cell_id, text in headers:
        cell = ws[cell_id]
        cell.value = text
        cell.font = c_header_font
        cell.fill = c_header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border

    angles_deg = [0.0, 5.0, 10.0, 15.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 75.0, 80.0, 84.5]
    start_row = 9

    for i, th_deg in enumerate(angles_deg):
        row = start_row + i
        th_rad = math.radians(th_deg)
        props = sim.get_jet_properties(th_rad)
        u_exit = props["u_m"]

        # Angle deg
        ws[f"A{row}"] = th_deg
        ws[f"A{row}"].number_format = "0.0"

        # Arc length s = R * RADIANS(A{row})
        ws[f"B{row}"] = f"=$A$5*RADIANS(A{row})"
        ws[f"B{row}"].number_format = "0.000"

        # Jet width b(s) = (b_0 * (1 + 0.095*(B{row}/b_0))) * 1000 in mm
        ws[f"C{row}"] = f"=($B$5*(1+0.095*(B{row}/$B$5)))*1000"
        ws[f"C{row}"].number_format = "0.00"

        # Core speed Um = U0 / SQRT(1 + 0.075*(B{row}/b_0))
        ws[f"D{row}"] = f"=$C$5/SQRT(1+0.075*(B{row}/$B$5))"
        ws[f"D{row}"].number_format = "0.00"

        # Wall suction pressure Δp = -0.885 * rho * D{row}^2 * (C{row}/1000) / R
        ws[f"E{row}"] = f"=-0.885*1.204*(D{row}^2)*(C{row}/1000)/$A$5"
        ws[f"E{row}"].number_format = "#,##0.0"

        # Reaction Lift FL = m_dot * D{row} * SIN(RADIANS(A{row}))
        ws[f"F{row}"] = f"=$E$5*D{row}*SIN(RADIANS(A{row}))"
        ws[f"F{row}"].number_format = "0.00"

        # Reaction Drag FD = m_dot * ($C$5 - D{row}*COS(RADIANS(A{row})))
        ws[f"G{row}"] = f"=$E$5*($C$5-D{row}*COS(RADIANS(A{row})))"
        ws[f"G{row}"].number_format = "0.00"

        # Styling
        fill = c_accent_fill if (i % 2 == 1) else PatternFill(fill_type=None)
        for col_char in ["A", "B", "C", "D", "E", "F", "G"]:
            c = ws[f"{col_char}{row}"]
            c.font = c_regular_font
            if fill.fill_type:
                c.fill = fill
            c.alignment = Alignment(horizontal="right", vertical="center")
            c.border = thin_border
        ws[f"A{row}"].alignment = Alignment(horizontal="center", vertical="center")

    # 4. Summary Statistics Block with Dynamic Excel Formulas
    end_row = start_row + len(angles_deg) - 1
    sum_row_1 = end_row + 2
    sum_row_2 = end_row + 3

    ws[f"A{sum_row_1}"] = "MAXIMUM"
    ws[f"A{sum_row_1}"].font = c_bold_font
    ws[f"A{sum_row_1}"].alignment = Alignment(horizontal="center")
    ws[f"C{sum_row_1}"] = f"=MAX(C{start_row}:C{end_row})"
    ws[f"C{sum_row_1}"].number_format = "0.00"
    ws[f"D{sum_row_1}"] = f"=MAX(D{start_row}:D{end_row})"
    ws[f"D{sum_row_1}"].number_format = "0.00"
    ws[f"E{sum_row_1}"] = f"=MIN(E{start_row}:E{end_row})"  # Peak negative suction
    ws[f"E{sum_row_1}"].number_format = "#,##0.0"
    ws[f"F{sum_row_1}"] = f"=MAX(F{start_row}:F{end_row})"
    ws[f"F{sum_row_1}"].number_format = "0.00"
    ws[f"G{sum_row_1}"] = f"=MAX(G{start_row}:G{end_row})"
    ws[f"G{sum_row_1}"].number_format = "0.00"

    ws[f"A{sum_row_2}"] = "AVERAGE"
    ws[f"A{sum_row_2}"].font = c_bold_font
    ws[f"A{sum_row_2}"].alignment = Alignment(horizontal="center")
    ws[f"C{sum_row_2}"] = f"=AVERAGE(C{start_row}:C{end_row})"
    ws[f"C{sum_row_2}"].number_format = "0.00"
    ws[f"D{sum_row_2}"] = f"=AVERAGE(D{start_row}:D{end_row})"
    ws[f"D{sum_row_2}"].number_format = "0.00"
    ws[f"E{sum_row_2}"] = f"=AVERAGE(E{start_row}:E{end_row})"
    ws[f"E{sum_row_2}"].number_format = "#,##0.0"
    ws[f"F{sum_row_2}"] = f"=AVERAGE(F{start_row}:F{end_row})"
    ws[f"F{sum_row_2}"].number_format = "0.00"
    ws[f"G{sum_row_2}"] = f"=AVERAGE(G{start_row}:G{end_row})"
    ws[f"G{sum_row_2}"].number_format = "0.00"

    double_bottom_border = Border(
        top=Side(style="thin", color="1B365D"),
        bottom=Side(style="double", color="1B365D"),
    )
    for col_char in ["A", "B", "C", "D", "E", "F", "G"]:
        ws[f"{col_char}{sum_row_1}"].font = c_bold_font
        ws[f"{col_char}{sum_row_2}"].font = c_bold_font
        ws[f"{col_char}{sum_row_2}"].border = double_bottom_border

    # 5. Auto-fit column widths
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 22
    ws.column_dimensions["F"].width = 22
    ws.column_dimensions["G"].width = 22

    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[4].height = 20
    ws.row_dimensions[5].height = 26
    ws.row_dimensions[8].height = 28

    wb.save(output_path)
    print(f"[OK] Coanda Effect Excel Benchmark generated: {output_path}")
    return output_path


if __name__ == "__main__":
    test_out = r"C:\Users\andre\OneDrive\Desktop\Continuum Lab\RENDERS\32 Efecto Coanda y Adherencia de Flujo Curvo\extra\benchmarks\Coanda_Effect_Benchmark.xlsx"
    generate_coanda_benchmark_excel(test_out)
