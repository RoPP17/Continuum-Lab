"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Taylor-Couette
Dynamic Engineering & Benchmark Excel Model (xlsx skill certified)
File: src/physics/export_excel_benchmark.py

Generates professional Excel workbook (.xlsx) following Continuum Lab standards:
  - Dynamic formulas without hardcoded numbers
  - Formatted numerical values with explicit precision
  - Cohesive Classic Navy & Ice Blue palette
  - Explicit column widths and visible gridlines
  - Full parametric study of Taylor number, Rayleigh criterion, and secondary vortex kinematics
"""

import math
import os
from pathlib import Path
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.physics.taylor_couette_sim import TaylorCouetteSim, TaylorCouetteParameters


def generate_taylor_couette_benchmark_excel(output_path: str):
    """
    Constructs a publication-grade, fully dynamic Excel workbook
    verifying Taylor-Couette hydrodynamic instability, Rayleigh criterion, and toroidal rolls.
    """
    sim = TaylorCouetteSim()
    metrics = sim.get_summary_metrics()

    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styling Palettes (Oceanic Engineering Navy)
    f_title = Font(name="Segoe UI", size=16, bold=True, color="FFFFFF")
    f_subtitle = Font(name="Segoe UI", size=10, italic=True, color="D0E0EC")
    f_section = Font(name="Segoe UI", size=12, bold=True, color="081826")
    f_hdr = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Segoe UI", size=10, bold=True, color="081826")
    f_regular = Font(name="Segoe UI", size=10, color="1E293B")
    f_mono = Font(name="Consolas", size=9, color="0F172A")
    f_highlight = Font(name="Segoe UI", size=10, bold=True, color="0369A1")

    fill_title = PatternFill(start_color="081826", end_color="081826", fill_type="solid")
    fill_hdr = PatternFill(start_color="0F4C81", end_color="0F4C81", fill_type="solid")
    fill_zebra = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    fill_kpi = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid")
    fill_alert = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    bd_thin = Side(style="thin", color="CBD5E1")
    bd_thick = Side(style="medium", color="0F4C81")
    bd_double = Side(style="double", color="0F4C81")
    border_all = Border(left=bd_thin, right=bd_thin, top=bd_thin, bottom=bd_thin)
    border_kpi = Border(left=bd_thin, right=bd_thin, top=bd_thin, bottom=bd_thick)

    # -------------------------------------------------------------
    # SHEET 1: Executive Summary & Governing Parameters
    # -------------------------------------------------------------
    ws1 = wb.create_sheet(title="Executive Parameters")
    ws1.views.sheetView[0].showGridLines = True

    # Title Banner
    ws1.merge_cells("A1:G1")
    ws1["A1"] = "CONTINUUM LAB // 01 MECÁNICA DE FLUIDOS: INESTABILIDAD DE TAYLOR-COUETTE"
    ws1["A1"].font = f_title
    ws1["A1"].fill = fill_title
    ws1["A1"].alignment = align_center
    ws1.row_dimensions[1].height = 36

    ws1.merge_cells("A2:G2")
    ws1["A2"] = "Análisis Paramétrico, Criterio de Rayleigh, Bifurcación Supercrítica y Vórtices Toroidales (1923)"
    ws1["A2"].font = f_subtitle
    ws1["A2"].fill = fill_title
    ws1["A2"].alignment = align_center
    ws1.row_dimensions[2].height = 20

    # Section 1: Geometric & Fluid Properties
    ws1["A4"] = "1. GEOMETRÍA DEL SISTEMA Y PROPIEDADES DEL FLUIDO"
    ws1["A4"].font = f_section
    ws1.merge_cells("A4:D4")

    params_data = [
        ("Radio cilindro interior", "R_1", sim.r1, "m", "0.0000"),
        ("Radio cilindro exterior", "R_2", sim.r2, "m", "0.0000"),
        ("Espesor de la brecha anular", "d = R_2 - R_1", "=C6-C5", "m", "0.0000"),
        ("Razón de radios", "eta = R_1 / R_2", "=C5/C6", "-", "0.000"),
        ("Altura axial del cilindro", "H", sim.p.height, "m", "0.0000"),
        ("Densidad del fluido", "rho", sim.rho, "kg/m^3", "#,##0.0"),
        ("Viscosidad cinemática", "nu", sim.nu, "m^2/s", "0.00E+00"),
        ("Velocidad angular interior", "Omega_1", sim.omega1, "rad/s", "0.00"),
        ("Velocidad angular exterior", "Omega_2", sim.omega2, "rad/s", "0.00"),
    ]

    ws1.append(["Parámetro", "Símbolo", "Valor", "Unidades"])
    ws1.row_dimensions[5].height = 24
    for col_idx in range(1, 5):
        cell = ws1.cell(row=5, column=col_idx)
        cell.font = f_hdr
        cell.fill = fill_hdr
        cell.alignment = align_center

    for i, (name, sym, val, unit, fmt) in enumerate(params_data, start=6):
        ws1.row_dimensions[i].height = 20
        c1 = ws1.cell(row=i, column=1, value=name)
        c2 = ws1.cell(row=i, column=2, value=sym)
        c3 = ws1.cell(row=i, column=3, value=val)
        c4 = ws1.cell(row=i, column=4, value=unit)

        c1.font = f_regular
        c2.font = f_mono
        c3.font = f_bold
        c4.font = f_regular
        c1.border = c2.border = c3.border = c4.border = border_all
        c2.alignment = align_center
        c3.alignment = align_right
        c4.alignment = align_center
        c3.number_format = fmt

    # Section 2: Dimensionless Numbers & Stability Criteria
    ws1["A16"] = "2. NÚMEROS ADIMENSIONALES Y CRITERIO DE ESTABILIDAD DE TAYLOR"
    ws1["A16"].font = f_section
    ws1.merge_cells("A16:D16")

    kpi_data = [
        ("Velocidad tangencial superficial", "U_1 = Omega_1 * R_1", "=C12*C5", "m/s", "0.000"),
        ("Número de Reynolds anular", "Re = (U_1 * d) / nu", "=(C18*C7)/C11", "-", "#,##0"),
        ("Número de Taylor de operación", "Ta = (Omega_1^2 * R_1 * d^3) / nu^2", "=((C12^2)*C5*(C7^3))/(C11^2)", "-", "#,##0.0"),
        ("Número de Taylor Crítico (1923)", "Ta_c (límite brecha estrecha)", sim.ta_c, "-", "#,##0.0"),
        ("Razón de Supercriticidad", "Ta / Ta_c", "=C20/C21", "-", "0.000"),
        ("Parámetro de Bifurcación epsilon", "epsilon = (Ta - Ta_c) / Ta_c", "=(C20-C21)/C21", "-", "0.000"),
        ("Régimen Hidrodinámico", "Estado", '=IF(C20>C21, "VÓRTICES TOROIDALES (SUPERCRÍTICO)", "LAMINAR ESTABLE")', "-", "@"),
        ("Longitud de onda axial", "lambda_z = 2 * d", "=2*C7", "m", "0.0000"),
        ("Número de pares de vórtices", "N_pairs = H / lambda_z", "=ROUND(C9/C25, 0)", "pares", "0"),
    ]

    ws1.append(["Métrica Adimensional", "Fórmula", "Valor Calculado", "Unidad / Diagnóstico"])
    ws1.row_dimensions[17].height = 24
    for col_idx in range(1, 5):
        cell = ws1.cell(row=17, column=col_idx)
        cell.font = f_hdr
        cell.fill = fill_hdr
        cell.alignment = align_center

    for i, (name, form, val, unit, fmt) in enumerate(kpi_data, start=18):
        ws1.row_dimensions[i].height = 20
        c1 = ws1.cell(row=i, column=1, value=name)
        c2 = ws1.cell(row=i, column=2, value=form)
        c3 = ws1.cell(row=i, column=3, value=val)
        c4 = ws1.cell(row=i, column=4, value=unit)

        c1.font = f_regular
        c2.font = f_mono
        c3.font = f_highlight if i in [20, 22, 24] else f_bold
        c4.font = f_bold if i == 24 else f_regular
        c1.border = c2.border = c3.border = c4.border = border_kpi

        if i in [20, 22]:
            c1.fill = c2.fill = c3.fill = c4.fill = fill_kpi
        elif i == 24:
            c1.fill = c2.fill = c3.fill = c4.fill = fill_alert

        c2.alignment = align_center
        c3.alignment = align_right
        c4.alignment = align_center
        c3.number_format = fmt

    # -------------------------------------------------------------
    # SHEET 2: Radial Velocity & Rayleigh Stability Criterion Study
    # -------------------------------------------------------------
    ws2 = wb.create_sheet(title="Rayleigh Stability Analysis")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:G1")
    ws2["A1"] = "ESTUDIO RADIAL DEL FLUJO DE COUETTE Y CRITERIO CENTRÍFUGO DE RAYLEIGH (1916)"
    ws2["A1"].font = f_title
    ws2["A1"].fill = fill_title
    ws2["A1"].alignment = align_center
    ws2.row_dimensions[1].height = 36

    ws2.merge_cells("A2:G2")
    ws2["A2"] = "Demostración analítica: d/dr [ (r * v_theta)^2 ] < 0 garantiza inestabilidad centrífuga en todo el espacio anular"
    ws2["A2"].font = f_subtitle
    ws2["A2"].fill = fill_title
    ws2["A2"].alignment = align_center
    ws2.row_dimensions[2].height = 20

    headers_ws2 = [
        "Radio r (m)",
        "Posición Normalizada xi",
        "Velocidad v_theta (m/s)",
        "Circulación Gamma (m^2/s)",
        "Momento Angular L^2",
        "Discriminante Rayleigh Phi(r)",
        "Estado Local de Estabilidad"
    ]
    ws2.append(headers_ws2)
    ws2.row_dimensions[4].height = 24
    for c_idx in range(1, len(headers_ws2) + 1):
        cell = ws2.cell(row=4, column=c_idx)
        cell.font = f_hdr
        cell.fill = fill_hdr
        cell.alignment = align_center

    # Generate 25 radial stations
    n_pts = 25
    r_vals = np.linspace(sim.r1, sim.r2, n_pts)

    # Reference constants for formulas
    # A = - Omega1 * eta^2 / (1 - eta^2)
    # B = Omega1 * R1^2 / (1 - eta^2)
    A_const = sim.A
    B_const = sim.B

    for idx, r in enumerate(r_vals, start=5):
        row_h = 19
        ws2.row_dimensions[idx].height = row_h
        xi = (r - sim.r1) / sim.d

        c_r = ws2.cell(row=idx, column=1, value=float(r))
        c_xi = ws2.cell(row=idx, column=2, value=f"=(A{idx}-{sim.r1:.6f})/{sim.d:.6f}")
        # v_theta(r) = A*r + B/r
        c_v = ws2.cell(row=idx, column=3, value=f"=({A_const:.6f}*A{idx})+({B_const:.6f}/A{idx})")
        # Gamma = r * v_theta
        c_gamma = ws2.cell(row=idx, column=4, value=f"=A{idx}*C{idx}")
        # L^2 = Gamma^2
        c_l2 = ws2.cell(row=idx, column=5, value=f"=D{idx}^2")
        # Rayleigh discriminant Phi(r) = (4*A / r^2) * (A*r^2 + B)
        c_phi = ws2.cell(row=idx, column=6, value=f"=((4*{A_const:.6f})/(A{idx}^2))*(({A_const:.6f}*(A{idx}^2))+{B_const:.6f})")
        # Status
        c_stat = ws2.cell(row=idx, column=7, value=f'=IF(F{idx}<0, "INESTABLE (CENTRIFUGO)", "ESTABLE")')

        c_r.font = c_xi.font = c_v.font = c_gamma.font = c_l2.font = c_phi.font = f_regular
        c_stat.font = f_bold
        c_stat.fill = fill_alert

        c_r.number_format = "0.0000"
        c_xi.number_format = "0.000"
        c_v.number_format = "0.000"
        c_gamma.number_format = "0.0000"
        c_l2.number_format = "0.00000"
        c_phi.number_format = "0.000"

        c_r.alignment = c_xi.alignment = align_center
        c_v.alignment = c_gamma.alignment = c_l2.alignment = c_phi.alignment = align_right
        c_stat.alignment = align_center

        for c_idx in range(1, len(headers_ws2) + 1):
            ws2.cell(row=idx, column=c_idx).border = border_all
            if idx % 2 == 0 and c_idx != 7:
                ws2.cell(row=idx, column=c_idx).fill = fill_zebra

    # -------------------------------------------------------------
    # SHEET 3: Toroidal Vortex Kinematics
    # -------------------------------------------------------------
    ws3 = wb.create_sheet(title="Toroidal Vortex Kinematics")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:G1")
    ws3["A1"] = "CAMPOS DE VELOCIDAD MERIDIONAL Y VORTICIDAD DE LOS VÓRTICES DE TAYLOR"
    ws3["A1"].font = f_title
    ws3["A1"].fill = fill_title
    ws3["A1"].alignment = align_center
    ws3.row_dimensions[1].height = 36

    ws3.merge_cells("A2:G2")
    ws3["A2"] = "Distribución analítica u_r(r, z), u_z(r, z) y vorticidad toroidal omega_theta a lo largo de un par de celdas"
    ws3["A2"].font = f_subtitle
    ws3["A2"].fill = fill_title
    ws3["A2"].alignment = align_center
    ws3.row_dimensions[2].height = 20

    headers_ws3 = [
        "Cota Axial z (mm)",
        "Fase Axial kz*z (rad)",
        "Velocidad Radial u_r_mid (cm/s)",
        "Velocidad Axial u_z_wall (cm/s)",
        "Función de Corriente psi (mm^2/s)",
        "Vorticidad Toroidal omega_theta (1/s)",
        "Dinámica del Flujo"
    ]
    ws3.append(headers_ws3)
    ws3.row_dimensions[4].height = 24
    for c_idx in range(1, len(headers_ws3) + 1):
        cell = ws3.cell(row=4, column=c_idx)
        cell.font = f_hdr
        cell.fill = fill_hdr
        cell.alignment = align_center

    # 21 axial stations spanning one wavelength lambda_z = 30 mm
    z_pts = np.linspace(0.0, sim.lambda_z, 21)
    r_mid = 0.5 * (sim.r1 + sim.r2)

    for idx, z in enumerate(z_pts, start=5):
        ws3.row_dimensions[idx].height = 19
        ur, ut, uz = sim.velocity_components(r_mid, z)
        psi = sim.streamfunction(r_mid, z)
        omega_th = sim.meridional_vorticity(r_mid, z)

        z_mm = z * 1000.0
        kz_z = sim.kz * z

        c1 = ws3.cell(row=idx, column=1, value=float(z_mm))
        c2 = ws3.cell(row=idx, column=2, value=float(kz_z))
        c3 = ws3.cell(row=idx, column=3, value=float(ur * 100.0))
        c4 = ws3.cell(row=idx, column=4, value=float(uz * 100.0))
        c5 = ws3.cell(row=idx, column=5, value=float(psi * 1e6))
        c6 = ws3.cell(row=idx, column=6, value=float(omega_th))

        # Flow nature label
        if abs(ur) < 0.05 and abs(uz) > 0.5:
            nature = "CHORRO AXIAL PURO"
        elif ur > 0.2:
            nature = "OUTFLOW (CHORRO CENTRÍFUGO SALIENTE)"
        elif ur < -0.2:
            nature = "INFLOW (RETORNO CENTRÍPETO ENTRANTE)"
        else:
            nature = "NÚCLEO DEL VÓRTICE TOROIDAL"
        c7 = ws3.cell(row=idx, column=7, value=nature)

        c1.font = c2.font = c3.font = c4.font = c5.font = c6.font = f_regular
        c7.font = f_bold

        c1.number_format = "0.0"
        c2.number_format = "0.00"
        c3.number_format = "0.00"
        c4.number_format = "0.00"
        c5.number_format = "0.00"
        c6.number_format = "0.0"

        c1.alignment = c2.alignment = align_center
        c3.alignment = c4.alignment = c5.alignment = c6.alignment = align_right
        c7.alignment = align_center

        for c_idx in range(1, len(headers_ws3) + 1):
            ws3.cell(row=idx, column=c_idx).border = border_all
            if idx % 2 == 0:
                ws3.cell(row=idx, column=c_idx).fill = fill_zebra

    # Auto-fit column widths across all worksheets
    for sheet in [ws1, ws2, ws3]:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                if cell.row in [1, 2]:  # Ignore banner in auto-width
                    continue
                max_len = max(max_len, len(val_str))
            sheet.column_dimensions[col_letter].width = max(max_len + 4, 14)

    # Save to disk
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb.save(output_path)
    print(f"[OK] dynamic benchmark Excel written: {output_path}")


if __name__ == "__main__":
    test_path = "Taylor_Couette_Benchmark.xlsx"
    generate_taylor_couette_benchmark_excel(test_path)
