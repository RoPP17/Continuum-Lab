"""
Continuum Lab — Dynamic Engineering Excel Benchmark
File: src/physics/export_excel_benchmark.py

Exports a formula-driven openpyxl workbook for the Planetary Gearset & Epicyclic Transmission:
  - Sheet 1: Planetary Gearset Summary (Blue inputs, Black formulas, Green cross-sheet links)
  - Sheet 2: Operating Modes & Willis Law (Underdrive, Overdrive, Reverse, Direct Drive + BarChart)
  - Sheet 3: Hybrid e-CVT Nomogram Sweep (25 power-split points + LineChart)
"""

from pathlib import Path
import sys
from typing import Optional

import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

PHYSICS_DIR = Path(__file__).resolve().parent
if str(PHYSICS_DIR) not in sys.path:
    sys.path.insert(0, str(PHYSICS_DIR))

from planetary_gearset_sim import PlanetaryGearParams, compute_hybrid_ecvt_sweep


def generate_planetary_benchmark_excel(
    out_xlsx: Path | str,
    params: Optional[PlanetaryGearParams] = None,
) -> Path:
    """Generates a dynamic, zero-hardcode engineering Excel benchmark for the Planetary Gearset."""
    p = params or PlanetaryGearParams()
    out_path = Path(out_xlsx)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    ws_sum = wb.active
    ws_sum.title = "Planetary Gearset Summary"

    hdr_fill = PatternFill("solid", fgColor="16191E")
    acc_fill = PatternFill("solid", fgColor="FDE047")
    sub_fill = PatternFill("solid", fgColor="1E222A")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")

    title_font = Font(name="Arial", size=14, bold=True, color="FFFFFF")
    hdr_font = Font(name="Arial", size=12, bold=True, color="FFFFFF")
    acc_font = Font(name="Arial", size=11, bold=True, color="16191E")
    body_font = Font(name="Arial", size=11, color="000000")
    input_font = Font(name="Arial", size=11, color="0000FF")
    link_font = Font(name="Arial", size=11, color="008000")
    note_font = Font(name="Arial", size=10, italic=True, color="475569")

    ws_sum["A1"] = "CONTINUUM LAB — PLANETARY GEARSET & EPICYCLIC TRANSMISSION BENCHMARK"
    ws_sum["A1"].font = title_font
    ws_sum["A1"].fill = hdr_fill
    ws_sum.merge_cells("A1:E1")
    ws_sum.row_dimensions[1].height = 28

    ws_sum["A2"] = "Legend: Blue = Editable Input | Black = Dynamic Formula | Green = Cross-Sheet Telemetry Link"
    ws_sum["A2"].font = note_font
    ws_sum.merge_cells("A2:E2")

    headers = ["Parameter / Metric", "Symbol", "Value / Formula", "Unit", "Engineering Basis / Notes"]
    for col_idx, h in enumerate(headers, start=1):
        c = ws_sum.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws_sum.row_dimensions[3].height = 22

    # Rows 4..15: Editable Blue Inputs
    rows = [
        ("Involute Gear Module", "m", p.module_mm, "mm", "0.00", "Standard ISO 54 metric tooth module", "input"),
        ("Involute Pressure Angle", "alpha", p.pressure_angle_deg, "deg", "0.0", "Standard full-depth involute pressure angle", "input"),
        ("Sun Gear Tooth Count", "Z_S", p.z_sun, "-", "0", "Central sun pinion teeth", "input"),
        ("Planet Gear Tooth Count", "Z_P", p.z_planet, "-", "0", "Symmetrical planetary idler/pinion teeth", "input"),
        ("Internal Ring Tooth Count", "Z_R", p.z_ring, "-", "0", "Coaxial internal ring gear teeth (Z_S + 2*Z_P)", "input"),
        ("Number of Planet Gears", "N_P", p.n_planets, "-", "0", "120-degree balanced planetary carrier count", "input"),
        ("Gear Face Width", "b", p.face_width_mm, "mm", "0.0", "Axial contact width of hardened steel gears", "input"),
        ("Reference Input Shaft Speed", "omega_in", p.omega_in_rpm, "RPM", "#,##0", "Reference input angular velocity", "input"),
        ("Reference Input Shaft Torque", "tau_in", p.torque_in_nm, "N*m", "#,##0.0", "Reference input shaft torque", "input"),
        ("Effective Tooth Mesh Friction", "mu_m", p.mesh_friction_mu, "-", "0.000", "Lubricated aerospace/automotive mesh friction", "input"),
        ("Lewis Bending Form Factor (Z=24)", "Y", p.lewis_form_y, "-", "0.000", "20-deg full-depth involute tooth form factor", "input"),
        ("AGMA Elastic Coefficient (Steel)", "Z_E", p.elastic_coeff_ze, "sqrt(MPa)", "0.0", "Hertzian contact elasticity (steel-on-steel)", "input"),
        # Rows 16..36: Dynamic Black Formulas & Green Cross-Sheet Links
        ("Basic Epicyclic Ratio", "k", "=C8/C6", "-", "0.000", "Characteristic ratio Z_R / Z_S", "formula"),
        ("Sun Pitch Radius", "r_S", "=0.5*C4*C6", "mm", "0.00", "0.5 * m * Z_S", "formula"),
        ("Planet Pitch Radius", "r_P", "=0.5*C4*C7", "mm", "0.00", "0.5 * m * Z_P", "formula"),
        ("Ring Pitch Radius", "r_R", "=0.5*C4*C8", "mm", "0.00", "0.5 * m * Z_R", "formula"),
        ("Carrier Orbit Center Distance", "r_C", "=C17+C18", "mm", "0.00", "r_S + r_P coaxially matching r_R - r_P", "formula"),
        ("Coaxial Assembly Residual", "dZ_coax", "=C8-(C6+2*C7)", "-", "0", "Must equal 0 for exact geometric assembly", "formula"),
        ("Equal-Spacing Assembly Check", "mod_NP", "=MOD(C6+C8,C9)", "-", "0", "Must equal 0 for symmetric 120-deg meshing", "formula"),
        ("Adjacent Planet Tip Clearance", "c_P", "=2*C20*SIN(PI()/C9)-2*(C18+C4)", "mm", "0.00", "Center-chord minus adjacent planet outer diameter", "formula"),
        ("Sun-Planet Contact Ratio", "eps_SP", "=(SQRT((C17+C4)^2-(C17*COS(RADIANS(C5)))^2)+SQRT((C18+C4)^2-(C18*COS(RADIANS(C5)))^2)-(C17+C18)*SIN(RADIANS(C5)))/(PI()*C4*COS(RADIANS(C5)))", "-", "0.000", "External involute transverse contact ratio", "formula"),
        ("Planet-Ring Contact Ratio", "eps_PR", "=(SQRT((C18+C4)^2-(C18*COS(RADIANS(C5)))^2)-SQRT((C19-C4)^2-(C19*COS(RADIANS(C5)))^2)+(C19-C18)*SIN(RADIANS(C5)))/(PI()*C4*COS(RADIANS(C5)))", "-", "0.000", "Internal involute transverse contact ratio", "formula"),
        ("Carrier-Fixed Base Efficiency", "eta_0", "=(1-C13*PI()*(1/C6+1/C7)*(1-C24+0.5*C24^2))*(1-C13*PI()*(1/C7-1/C8)*(1-C25+0.5*C25^2))", "-", "0.00%", "Merritt / Tuplin base epicyclic mesh efficiency", "formula"),
        ("Input Shaft Power", "P_in", "=C12*(C11*2*PI()/60)/1000", "kW", "0.00", "Mechanical power tau_in * omega_in", "formula"),
        ("Tangential Force per Planet", "F_t", "=(C12/(C17/1000))/C9", "N", "#,##0.0", "Total Sun tangential force split across N_P meshes", "formula"),
        ("Radial Force per Planet", "F_r", "=C28*TAN(RADIANS(C5))", "N", "#,##0.0", "Separating force balanced symmetrically to 0 N", "formula"),
        ("Single-Mesh Bending Stress", "sigma_b1", "=(C12/(C17/1000))/(C10*C4*C14)", "MPa", "0.0", "Lewis bending stress without planet load split", "formula"),
        ("3-Planet Bending Stress", "sigma_b3", "=C28/(C10*C4*C14)", "MPa", "0.0", "Shared Lewis bending stress across N_P teeth", "formula"),
        ("Bending Stress Reduction Factor", "f_b", "=C30/C31", "x", "0.00", "Exact load-sharing reduction factor (= N_P)", "formula"),
        ("Single-Mesh Contact Stress", "sigma_H1", "=C15*SQRT((C12/(C17/1000))*((C7/C6)+1)/(C10*(2*C17)*(C7/C6)*COS(RADIANS(C5))*SIN(RADIANS(C5))))", "MPa", "0.0", "AGMA Hertzian surface stress (1-mesh baseline)", "formula"),
        ("3-Planet Contact Stress", "sigma_H3", "=C15*SQRT(C28*((C7/C6)+1)/(C10*(2*C17)*(C7/C6)*COS(RADIANS(C5))*SIN(RADIANS(C5))))", "MPa", "0.0", "AGMA Hertzian surface stress (sqrt(N_P) lower)", "formula"),
        ("Peak Mode Output Torque", "tau_max", "=MAX('Operating Modes & Willis Law'!I4:I7)", "N*m", "#,##0.0", "Linked to Operating Modes sheet (Underdrive)", "link"),
        ("Peak Epicyclic Efficiency", "eta_max", "=MAX('Operating Modes & Willis Law'!G4:G7)", "-", "0.00%", "Linked to Operating Modes sheet", "link"),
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

    # Sheet 2: Operating Modes & Willis Law
    ws_modes = wb.create_sheet("Operating Modes & Willis Law")
    ws_modes["A1"] = "WILLIS EPICYCLIC OPERATING MODES, TORQUE MULTIPLICATION & MERRITT EFFICIENCY"
    ws_modes["A1"].font = hdr_font
    ws_modes["A1"].fill = sub_fill
    ws_modes.merge_cells("A1:M1")
    ws_modes.row_dimensions[1].height = 24

    mode_headers = [
        "Operating Mode",
        "Fixed Brake",
        "Input -> Output",
        "Ratio i (-)",
        "Output Speed (RPM)",
        "Planet Abs Speed (RPM)",
        "Efficiency (-)",
        "Ideal Torque (N*m)",
        "Actual Torque (N*m)",
        "Sun Torque (N*m)",
        "Carrier Torque (N*m)",
        "Ring Torque (N*m)",
        "Equilibrium Sum (N*m)",
    ]
    for col_idx, h in enumerate(mode_headers, start=1):
        c = ws_modes.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    s1 = "'Planetary Gearset Summary'"
    modes_rows = [
        (
            "Underdrive", "Ring", "Sun -> Carrier",
            f"=1+{s1}!$C$16",
            f"={s1}!$C$11/D4",
            f"=E4-({s1}!$C$6/{s1}!$C$7)*({s1}!$C$11-E4)",
            f"=(1+{s1}!$C$16*{s1}!$C$26)/(1+{s1}!$C$16)",
            f"={s1}!$C$12*D4",
            "=H4*G4",
            f"={s1}!$C$12",
            f"=-{s1}!$C$12*(1+{s1}!$C$16)",
            f"={s1}!$C$12*{s1}!$C$16",
            "=J4+K4+L4",
        ),
        (
            "Overdrive", "Sun", "Carrier -> Ring",
            f"={s1}!$C$16/(1+{s1}!$C$16)",
            f"={s1}!$C$11/D5",
            f"={s1}!$C$11-({s1}!$C$6/{s1}!$C$7)*(0-{s1}!$C$11)",
            f"=((1+{s1}!$C$16)*{s1}!$C$26)/(1+{s1}!$C$16*{s1}!$C$26)",
            f"={s1}!$C$12*D5",
            "=H5*G5",
            f"=-{s1}!$C$12/(1+{s1}!$C$16)",
            f"={s1}!$C$12",
            f"=-{s1}!$C$12*D5",
            "=J5+K5+L5",
        ),
        (
            "Reverse", "Carrier", "Sun -> Ring",
            f"=-{s1}!$C$16",
            f"={s1}!$C$11/D6",
            f"=-({s1}!$C$6/{s1}!$C$7)*{s1}!$C$11",
            f"={s1}!$C$26",
            f"={s1}!$C$12*D6",
            "=H6*G6",
            f"={s1}!$C$12",
            f"=-{s1}!$C$12*(1+{s1}!$C$16)",
            f"={s1}!$C$12*{s1}!$C$16",
            "=J6+K6+L6",
        ),
        (
            "Direct Drive", "Sun-Carrier Lock", "Locked -> All",
            "=1",
            f"={s1}!$C$11",
            f"={s1}!$C$11",
            "=1",
            f"={s1}!$C$12",
            "=H7*G7",
            f"={s1}!$C$12/(1+{s1}!$C$16)",
            f"=-{s1}!$C$12",
            f"={s1}!$C$12*({s1}!$C$16/(1+{s1}!$C$16))",
            "=J7+K7+L7",
        ),
    ]

    fmts_m = [None, None, None, "0.000", "#,##0.0", "#,##0.0", "0.00%", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "0.0000"]
    for row_off, row_vals in enumerate(modes_rows):
        r_idx = 4 + row_off
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws_modes.cell(row=r_idx, column=c_idx, value=val)
            cell.font = body_font
            if fmts_m[c_idx - 1]:
                cell.number_format = fmts_m[c_idx - 1]

    chart_modes = BarChart()
    chart_modes.title = "Actual Output Torque (N*m) Across Epicyclic Modes"
    chart_modes.y_axis.title = "Torque (N*m)"
    chart_modes.x_axis.title = "Operating Mode"
    data_m = Reference(ws_modes, min_col=9, max_col=9, min_row=3, max_row=7)
    cats_m = Reference(ws_modes, min_col=1, min_row=4, max_row=7)
    chart_modes.add_data(data_m, titles_from_data=True)
    chart_modes.set_categories(cats_m)
    chart_modes.width = 16
    chart_modes.height = 9
    ws_modes.add_chart(chart_modes, "B10")

    # Sheet 3: Hybrid e-CVT Nomogram Sweep (25 rows: rows 4..28)
    ws_ecvt = wb.create_sheet("Hybrid e-CVT Nomogram Sweep")
    ws_ecvt["A1"] = "HYBRID POWER-SPLIT e-CVT WILLIS LEVER NOMOGRAM (ZERO CLUTCH LAUNCH -> OVERDRIVE)"
    ws_ecvt["A1"].font = hdr_font
    ws_ecvt["A1"].fill = sub_fill
    ws_ecvt.merge_cells("A1:F1")
    ws_ecvt.row_dimensions[1].height = 24

    ecvt_headers = [
        "Sun MG1 Speed w_S (RPM)",
        "Carrier ICE Speed w_C (RPM)",
        "Ring Wheel Speed w_R (RPM)",
        "Planet Abs Speed w_P (RPM)",
        "Ring Power Split P_R/P_C (-)",
        "Effective Ratio w_C/w_R (-)",
    ]
    for col_idx, h in enumerate(ecvt_headers, start=1):
        c = ws_ecvt.cell(row=3, column=col_idx, value=h)
        c.font = acc_font
        c.fill = acc_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    sweep = compute_hybrid_ecvt_sweep(p, n_points=25)
    for row_off, (ws_val, wc_val) in enumerate(zip(sweep["omega_sun_rpm"], sweep["omega_carrier_rpm"])):
        r_idx = 4 + row_off
        c_ws = ws_ecvt.cell(row=r_idx, column=1, value=float(ws_val))
        c_ws.font = input_font
        c_ws.number_format = "#,##0.0"

        c_wc = ws_ecvt.cell(row=r_idx, column=2, value=float(wc_val))
        c_wc.font = input_font
        c_wc.number_format = "#,##0.0"

        c_wr = ws_ecvt.cell(
            row=r_idx,
            column=3,
            value=f"=(({s1}!$C$6+{s1}!$C$8)*B{r_idx}-{s1}!$C$6*A{r_idx})/{s1}!$C$8",
        )
        c_wr.font = body_font
        c_wr.number_format = "#,##0.0"

        c_wp = ws_ecvt.cell(
            row=r_idx,
            column=4,
            value=f"=B{r_idx}-({s1}!$C$6/{s1}!$C$7)*(A{r_idx}-B{r_idx})",
        )
        c_wp.font = body_font
        c_wp.number_format = "#,##0.0"

        c_pr = ws_ecvt.cell(
            row=r_idx,
            column=5,
            value=f"=({s1}!$C$16/(1+{s1}!$C$16))*(C{r_idx}/B{r_idx})",
        )
        c_pr.font = body_font
        c_pr.number_format = "0.00%"

        c_rat = ws_ecvt.cell(
            row=r_idx,
            column=6,
            value=f"=IF(ABS(C{r_idx})<1E-6,0,B{r_idx}/C{r_idx})",
        )
        c_rat.font = body_font
        c_rat.number_format = "0.000"

    chart_ecvt = LineChart()
    chart_ecvt.title = "Hybrid Wheel Speed w_R (RPM) vs Sun MG1 Control Speed w_S (RPM)"
    chart_ecvt.y_axis.title = "Output Speed w_R (RPM)"
    chart_ecvt.x_axis.title = "Sun MG1 Speed w_S (RPM)"
    data_e = Reference(ws_ecvt, min_col=3, max_col=3, min_row=3, max_row=28)
    cats_e = Reference(ws_ecvt, min_col=1, min_row=4, max_row=28)
    chart_ecvt.add_data(data_e, titles_from_data=True)
    chart_ecvt.set_categories(cats_e)
    chart_ecvt.width = 16
    chart_ecvt.height = 10
    ws_ecvt.add_chart(chart_ecvt, "H3")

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
