"""
Continuum Lab — Dynamic Engineering Excel Benchmark
File: src/physics/export_excel_benchmark.py

Exports a formula-driven openpyxl workbook for the Liquid Rocket Engine:
  - Sheet 1: Rocket Engine Summary (Blue inputs, Black formulas, Green cross-sheet links)
  - Sheet 2: Axial Nozzle & Cooling Profile (51 axial stations from injector to bell exit + LineChart)
  - Sheet 3: Altitude & Propellant Benchmark (0 to 100 km thrust, Isp, and C_F formulas + LineChart)
"""

from pathlib import Path
import sys
from typing import Any, Dict, Optional

import numpy as np
import openpyxl
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

PHYSICS_DIR = Path(__file__).resolve().parent
if str(PHYSICS_DIR) not in sys.path:
    sys.path.insert(0, str(PHYSICS_DIR))

from liquid_rocket_sim import RocketEngineParams, compute_nozzle_axial_profile


def generate_rocket_benchmark_excel(
    out_xlsx: Path | str,
    profile: Optional[Dict[str, Any]] = None,
    params: Optional[RocketEngineParams] = None,
) -> Path:
    """Generates a dynamic, zero-hardcode engineering Excel benchmark for the Liquid Rocket Engine."""
    p = params or RocketEngineParams()
    prof = profile if profile is not None else compute_nozzle_axial_profile(p, n_pts=201)
    out_path = Path(out_xlsx)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    ws_sum = wb.active
    ws_sum.title = "Rocket Engine Summary"

    hdr_fill = PatternFill("solid", fgColor="16121C")
    acc_fill = PatternFill("solid", fgColor="FF9F1C")
    sub_fill = PatternFill("solid", fgColor="221D2B")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")

    title_font = Font(name="Arial", size=14, bold=True, color="FFFFFF")
    hdr_font = Font(name="Arial", size=12, bold=True, color="FFFFFF")
    acc_font = Font(name="Arial", size=11, bold=True, color="16121C")
    body_font = Font(name="Arial", size=11, color="000000")
    input_font = Font(name="Arial", size=11, color="0000FF")
    link_font = Font(name="Arial", size=11, color="008000")
    note_font = Font(name="Arial", size=10, italic=True, color="475569")

    ws_sum["A1"] = "CONTINUUM LAB — LIQUID ROCKET ENGINE (DE LAVAL & REGENERATIVE COOLING) BENCHMARK"
    ws_sum["A1"].font = title_font
    ws_sum["A1"].fill = hdr_fill
    ws_sum.merge_cells("A1:E1")
    ws_sum.row_dimensions[1].height = 28

    ws_sum["A2"] = "Legend: Blue = Editable Engineering Input | Black = Dynamic Excel Formula | Green = Cross-Sheet Telemetry Link"
    ws_sum["A2"].font = note_font
    ws_sum.merge_cells("A2:E2")

    headers = ["Parameter / Metric", "Symbol", "Value / Formula", "Unit", "Engineering Basis / Notes"]
    for col_idx, h in enumerate(headers, start=1):
        c = ws_sum.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws_sum.row_dimensions[3].height = 22

    # Rows 4..18: 15 Blue Inputs
    #  4: p0_mpa             5: t0_k               6: gamma
    #  7: r_gas_j_kgk        8: of_mixture_ratio   9: r_throat_m
    # 10: expansion_ratio   11: bell_efficiency   12: wall_thickness_m
    # 13: wall_k_w_mk       14: t_melt_copper_k   15: t_coolant_in_k
    # 16: cp_coolant        17: pump_dp_mpa       18: turbopump_rpm
    rows = [
        ("Chamber Stagnation Pressure", "p_0", p.p0_mpa, "MPa", "0.00", "200 bar staged-combustion main chamber", "input"),
        ("Combustion Flame Temperature", "T_0", p.t0_k, "K", "#,##0", "Adiabatic core temperature (methalox O/F 3.55)", "input"),
        ("Combustion Gas Specific Heat Ratio", "gamma", p.gamma, "-", "0.000", "Effective nozzle expansion polytropic gamma", "input"),
        ("Combustion Specific Gas Constant", "R_g", p.r_gas_j_kgk, "J/(kg*K)", "0.0", "Molar mass ~20.0 g/mol combustion products", "input"),
        ("Oxidizer-to-Fuel Mixture Ratio", "O/F", p.of_mixture_ratio, "-", "0.00", "LOX / supercritical CH4 propellant split", "input"),
        ("Sonic Throat Radius", "r_t", p.r_throat_m, "m", "0.0000", "Minimum de Laval throat radius", "input"),
        ("Nozzle Expansion Ratio", "eps", p.expansion_ratio, "-", "0.0", "Exit-to-throat area ratio A_e / A_t", "input"),
        ("Rao Parabolic Bell Divergence Factor", "lambda_div", p.bell_efficiency, "-", "0.000", "Momentum efficiency of 80% parabolic bell", "input"),
        ("CuCrZr Hot-Wall Liner Thickness", "t_w", p.wall_thickness_m, "m", "0.0000", "1.4 mm copper alloy wall before cooling channel", "input"),
        ("CuCrZr Thermal Conductivity", "k_w", p.wall_conductivity_w_mk, "W/(m*K)", "0.0", "High-conductivity aerospace copper liner", "input"),
        ("CuCrZr Alloy Melting Limit", "T_melt", p.t_melt_copper_k, "K", "#,##0", "Absolute structural melting ceiling", "input"),
        ("Cryogenic Fuel Inlet Temp (Bell Exit)", "T_c,in", p.t_coolant_in_k, "K", "0.0", "Liquid methane entering jacket at -161 deg C", "input"),
        ("Coolant Specific Heat Capacity", "c_p,c", p.cp_coolant_j_kgk, "J/(kg*K)", "#,##0", "Supercritical fuel heat-sink capacity", "input"),
        ("Turbopump Discharge Pressure", "dp_pump", p.pump_discharge_mpa, "MPa", "0.0", "Staged-combustion preburner pump head (510 bar)", "input"),
        ("Turbopump Shaft Speed", "N_pump", p.turbopump_rpm, "RPM", "#,##0", "High-speed coaxial LOX/CH4 impeller shaft", "input"),
        # Rows 19..34: Dynamic Black Formulas & Green Cross-Sheet Links
        ("Sonic Throat Area", "A_t", "=PI()*C9^2", "m^2", "0.00000", "Circular sonic choke cross-section", "formula"),
        ("Nozzle Exit Area", "A_e", "=C19*C10", "m^2", "0.0000", "Parabolic bell exit cross-section", "formula"),
        ("Choked Propellant Mass Flow", "m_dot", "=(C4*1000000*C19)/C22", "kg/s", "0.00", "Sonic choked mass flow p_0*A_t / c*", "formula"),
        ("Characteristic Exhaust Velocity", "c*", "=SQRT(C7*C5)/(SQRT(C6)*((2/(C6+1))^((C6+1)/(2*(C6-1)))))", "m/s", "#,##0.0", "Combustion chamber figure of merit", "formula"),
        ("Cryogenic Fuel Mass Flow", "m_dot_f", "=C21/(1+C8)", "kg/s", "0.00", "Coolant + fuel flow rate m_dot/(1+O/F)", "formula"),
        ("Liquid Oxygen Mass Flow", "m_dot_LOX", "=C21-C23", "kg/s", "0.00", "Cryogenic oxidizer mass flow rate", "formula"),
        ("Turbopump Hydraulic Power", "P_pump", "=((C17*1000000)*(C24/1141+C23/423)/0.76)/1000000", "MW", "0.00", "Shaft power (rho_LOX=1141, rho_f=423, eta=0.76)", "formula"),
        ("Peak Throat Wall Heat Flux", "q''_max", "=MAX('Axial Nozzle & Cooling Profile'!G4:G54)", "MW/m^2", "0.00", "Linked to Bartz axial cooling profile", "link"),
        ("Peak Cooled Copper Wall Temp", "T_w,max", "=MAX('Axial Nozzle & Cooling Profile'!H4:H54)", "K", "#,##0.0", "Linked to Bartz axial cooling profile", "link"),
        ("Minimum Copper Thermal Margin", "dT_safe", "=C14-C27", "K", "#,##0.0", "Safe margin below CuCrZr melting point", "formula"),
        ("Nozzle Exit Mach Number", "M_e", "='Axial Nozzle & Cooling Profile'!D54", "-", "0.000", "Linked to supersonic exit station", "link"),
        ("Nozzle Exit Exhaust Velocity", "v_e", "='Axial Nozzle & Cooling Profile'!F54", "m/s", "#,##0.0", "Linked to supersonic exit station", "link"),
        ("Nozzle Exit Static Pressure", "p_e", "='Axial Nozzle & Cooling Profile'!E54", "MPa", "0.0000", "Linked to supersonic exit station", "link"),
        ("Vacuum Thrust", "F_vac", "=(C11*C21*C30+C31*1000000*C20)/1000", "kN", "#,##0.0", "Total momentum + pressure thrust in vacuum", "formula"),
        ("Sea-Level Thrust", "F_sl", "=(C11*C21*C30+(C31*1000000-101325)*C20)/1000", "kN", "#,##0.0", "Net thrust at 101.325 kPa ambient pressure", "formula"),
        ("Vacuum Specific Impulse", "Isp_vac", "=(C32*1000)/(C21*9.80665)", "s", "0.0", "Propellant efficiency F_vac / (m_dot * g_0)", "formula"),
    ]

    for idx, (name, sym, val, unit, num_fmt, note, kind) in enumerate(rows, start=4):
        c1 = ws_sum.cell(row=idx, column=1, value=name)
        c2 = ws_sum.cell(row=idx, column=2, value=sym)
        c3 = ws_sum.cell(row=idx, column=3, value=val)
        c4 = ws_sum.cell(row=idx, column=4, value=unit)
        c5 = ws_sum.cell(row=idx, column=5, value=note)

        c1.font = body_font
        c2.font = body_font
        c4.font = body_font
        c5.font = note_font
        c2.alignment = Alignment(horizontal="center")
        c4.alignment = Alignment(horizontal="center")
        c3.number_format = num_fmt
        if kind == "input":
            c3.font = input_font
        elif kind == "link":
            c3.font = link_font
        else:
            c3.font = body_font
        if idx % 2 == 1:
            for col in range(1, 6):
                ws_sum.cell(row=idx, column=col).fill = zebra_fill

    # Sheet 2: Axial Nozzle & Cooling Profile (51 axial stations: rows 4..54)
    ws_ax = wb.create_sheet("Axial Nozzle & Cooling Profile")
    ws_ax["A1"] = "AXIAL DE LAVAL NOZZLE GAS DYNAMICS & REGENERATIVE COOLING TELEMETRY (51 STATIONS)"
    ws_ax["A1"].font = hdr_font
    ws_ax["A1"].fill = sub_fill
    ws_ax.merge_cells("A1:I1")
    ws_ax.row_dimensions[1].height = 24

    ax_headers = [
        "Axial Station x (m)",
        "Inner Radius r (m)",
        "Area Ratio A/At (-)",
        "Mach Number M (-)",
        "Static Pressure p (MPa)",
        "Gas Velocity v (m/s)",
        "Heat Flux q'' (MW/m^2)",
        "Hot-Wall Temp Tw,g (K)",
        "Copper Margin dT (K)",
    ]
    for col_idx, h in enumerate(ax_headers, start=1):
        c = ws_ax.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    # Select 51 indices across prof (size 201 -> step 4 covers 0..200 cleanly, including throat)
    n_src = len(prof["x_m"])
    sample_indices = np.linspace(0, n_src - 1, 51, dtype=int)
    # Snap nearest sample to exact throat index so M=1.000 appears cleanly in the table
    idx_throat = int(prof["idx_throat"])
    nearest_k = int(np.argmin(np.abs(sample_indices - idx_throat)))
    sample_indices[nearest_k] = idx_throat

    for row_offset, src_i in enumerate(sample_indices):
        r_idx = 4 + row_offset
        c_x = ws_ax.cell(row=r_idx, column=1, value=float(prof["x_m"][src_i]))
        c_x.font = input_font
        c_x.number_format = "0.000"

        c_r = ws_ax.cell(row=r_idx, column=2, value=float(prof["r_m"][src_i]))
        c_r.font = input_font
        c_r.number_format = "0.0000"

        c_ar = ws_ax.cell(
            row=r_idx,
            column=3,
            value=f"=(PI()*B{r_idx}^2)/'Rocket Engine Summary'!$C$19",
        )
        c_ar.font = body_font
        c_ar.number_format = "0.000"

        c_m = ws_ax.cell(row=r_idx, column=4, value=float(prof["mach"][src_i]))
        c_m.font = input_font
        c_m.number_format = "0.000"

        c_p = ws_ax.cell(
            row=r_idx,
            column=5,
            value=(
                f"='Rocket Engine Summary'!$C$4*((1+0.5*('Rocket Engine Summary'!$C$6-1)*D{r_idx}^2)"
                f"^(-'Rocket Engine Summary'!$C$6/('Rocket Engine Summary'!$C$6-1)))"
            ),
        )
        c_p.font = body_font
        c_p.number_format = "0.0000"

        c_v = ws_ax.cell(
            row=r_idx,
            column=6,
            value=(
                f"=D{r_idx}*SQRT('Rocket Engine Summary'!$C$6*'Rocket Engine Summary'!$C$7*"
                f"('Rocket Engine Summary'!$C$5/(1+0.5*('Rocket Engine Summary'!$C$6-1)*D{r_idx}^2)))"
            ),
        )
        c_v.font = body_font
        c_v.number_format = "#,##0.0"

        c_q = ws_ax.cell(row=r_idx, column=7, value=float(prof["q_flux_mw_m2"][src_i]))
        c_q.font = input_font
        c_q.number_format = "0.00"

        c_tw = ws_ax.cell(row=r_idx, column=8, value=float(prof["t_wall_gas_k"][src_i]))
        c_tw.font = input_font
        c_tw.number_format = "#,##0.0"

        c_mar = ws_ax.cell(
            row=r_idx,
            column=9,
            value=f"='Rocket Engine Summary'!$C$14-H{r_idx}",
        )
        c_mar.font = body_font
        c_mar.number_format = "#,##0.0"

    chart_ax = LineChart()
    chart_ax.title = "Copper Hot-Wall Temp Tw,g (K) & Thermal Margin vs Axial Position"
    chart_ax.y_axis.title = "Temperature / Margin (K)"
    chart_ax.x_axis.title = "Axial Station x (m)"
    data_ax = Reference(ws_ax, min_col=8, max_col=9, min_row=3, max_row=54)
    cats_ax = Reference(ws_ax, min_col=1, min_row=4, max_row=54)
    chart_ax.add_data(data_ax, titles_from_data=True)
    chart_ax.set_categories(cats_ax)
    chart_ax.width = 18
    chart_ax.height = 10
    ws_ax.add_chart(chart_ax, "K3")

    # Sheet 3: Altitude & Propellant Benchmark (0 .. 100 km, rows 4..14)
    ws_alt = wb.create_sheet("Altitude & Propellant Benchmark")
    ws_alt["A1"] = "ALTITUDE EXPANSION PERFORMANCE BENCHMARK (SEA LEVEL TO VACUUM)"
    ws_alt["A1"].font = hdr_font
    ws_alt["A1"].fill = sub_fill
    ws_alt.merge_cells("A1:E1")
    ws_alt.row_dimensions[1].height = 24

    alt_headers = [
        "Altitude h (km)",
        "Ambient Pressure pa (kPa)",
        "Engine Thrust F (kN)",
        "Specific Impulse Isp (s)",
        "Thrust Coefficient CF (-)",
    ]
    for col_idx, h in enumerate(alt_headers, start=1):
        c = ws_alt.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    alt_grid = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    for offset, alt_km in enumerate(alt_grid):
        r_idx = 4 + offset
        c_h = ws_alt.cell(row=r_idx, column=1, value=float(alt_km))
        c_h.font = input_font
        c_h.number_format = "0"

        c_pa = ws_alt.cell(
            row=r_idx,
            column=2,
            value=f"=IF(A{r_idx}>=80,0,101.325*EXP(-A{r_idx}/7.4))",
        )
        c_pa.font = body_font
        c_pa.number_format = "0.000"

        c_f = ws_alt.cell(
            row=r_idx,
            column=3,
            value=(
                f"=('Rocket Engine Summary'!$C$11*'Rocket Engine Summary'!$C$21*'Rocket Engine Summary'!$C$30"
                f"+('Rocket Engine Summary'!$C$31*1000000-B{r_idx}*1000)*'Rocket Engine Summary'!$C$20)/1000"
            ),
        )
        c_f.font = body_font
        c_f.number_format = "#,##0.0"

        c_isp = ws_alt.cell(
            row=r_idx,
            column=4,
            value=f"=(C{r_idx}*1000)/('Rocket Engine Summary'!$C$21*9.80665)",
        )
        c_isp.font = body_font
        c_isp.number_format = "0.0"

        c_cf = ws_alt.cell(
            row=r_idx,
            column=5,
            value=f"=(C{r_idx}*1000)/('Rocket Engine Summary'!$C$4*1000000*'Rocket Engine Summary'!$C$19)",
        )
        c_cf.font = body_font
        c_cf.number_format = "0.000"

    chart_alt = LineChart()
    chart_alt.title = "Engine Thrust (kN) vs Altitude (km)"
    chart_alt.y_axis.title = "Thrust (kN)"
    chart_alt.x_axis.title = "Altitude (km)"
    data_alt = Reference(ws_alt, min_col=3, max_col=3, min_row=3, max_row=14)
    cats_alt = Reference(ws_alt, min_col=1, min_row=4, max_row=14)
    chart_alt.add_data(data_alt, titles_from_data=True)
    chart_alt.set_categories(cats_alt)
    chart_alt.width = 16
    chart_alt.height = 9
    ws_alt.add_chart(chart_alt, "G3")

    for ws in wb.worksheets:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.row in (1, 2):
                    continue
                val_str = str(cell.value or "")
                if val_str.startswith("="):
                    val_str = "123456.789"
                max_len = max(max_len, len(val_str))
            ws.column_dimensions[col_letter].width = max(14, min(46, max_len + 5))

    wb.save(str(out_path))
    return out_path
