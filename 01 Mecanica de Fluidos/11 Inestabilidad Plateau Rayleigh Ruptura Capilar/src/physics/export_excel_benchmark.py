"""
Continuum Lab - 01 Mecánica de Fluidos
Módulo 11: Inestabilidad de Plateau-Rayleigh
File: src/physics/export_excel_benchmark.py

Generador de Benchmark Numérico y Analítico en Microsoft Excel (.xlsx)
Directrices Obligatorias de la Skill xlsx:
  - Fórmulas en inglés en mayúsculas (PI, SQRT, LN, EXP, AVERAGE, MAX)
  - Cero valores calculados a mano: cálculos derivados mediante fórmulas dinámicas
  - Formato numérico formal, jerarquía visual sobria, celdas de parámetros y resultados
"""

import os
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from .plateau_rayleigh_sim import PlateauRayleighSim


def generate_plateau_rayleigh_excel_benchmark(output_path: str):
    """Genera un archivo Excel profesional con el benchmark analítico de Plateau-Rayleigh."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = PlateauRayleighSim()

    wb = Workbook()

    # Estilos
    font_title = Font(name="Calibri", size=16, bold=True, color="1E293B")
    font_section = Font(name="Calibri", size=12, bold=True, color="0F172A")
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=11, bold=True, color="0F172A")
    font_data = Font(name="Calibri", size=11, color="334155")
    font_kpi_val = Font(name="Calibri", size=14, bold=True, color="0284C7")

    fill_header = PatternFill(start_color="0284C7", end_color="0284C7", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    fill_param = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    fill_kpi = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid")

    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    # -------------------------------------------------------------
    # HOJA 1: RESUMEN EJECUTIVO & PARÁMETROS FÍSICOS
    # -------------------------------------------------------------
    ws_res = wb.active
    ws_res.title = "Resumen Ejecutivo"
    ws_res.views.sheetView[0].showGridLines = True

    ws_res["B2"] = "CONTINUUM LAB // BENCHMARK: INESTABILIDAD PLATEAU-RAYLEIGH"
    ws_res["B2"].font = font_title
    ws_res["B3"] = "Ruptura Capilar de Chorros Cilíndricos y Formación de Gotas (Rayleigh 1878)"
    ws_res["B3"].font = Font(name="Calibri", size=11, italic=True, color="64748B")

    # Tabla de Parámetros de Entrada
    ws_res["B5"] = "1. PARÁMETROS TERMODINÁMICOS Y DE TOBERA"
    ws_res["B5"].font = font_section

    headers_params = ["Parámetro Físico", "Símbolo", "Valor Nominal", "Unidad", "Descripción"]
    for col_idx, h in enumerate(headers_params, start=2):
        cell = ws_res.cell(row=6, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    params_data = [
        ("Radio Inicial del Chorro", "R0", sim.R0, "m", "Radio del orificio de la tobera cilíndrica"),
        ("Velocidad de Flujo", "v_jet", sim.v_jet, "m/s", "Velocidad media de salida del líquido"),
        ("Densidad del Fluido", "rho", sim.rho, "kg/m³", "Densidad del agua pura a 20 °C"),
        ("Tensión Superficial", "gamma", sim.gamma, "N/m", "Tensión interfacial agua-aire"),
        ("Viscosidad Dinámica", "mu", sim.mu, "Pa·s", "Viscosidad de cizallamiento a 20 °C"),
        ("Amplitud Ruido Tobera", "eps0/R0", sim.eps0_ratio, "-", "Perturbación inicial acústica relativa"),
    ]

    for row_idx, row_vals in enumerate(params_data, start=7):
        for col_idx, val in enumerate(row_vals, start=2):
            cell = ws_res.cell(row=row_idx, column=col_idx, value=val)
            cell.font = font_data
            cell.border = thin_border
            cell.fill = fill_param
            if col_idx in [2, 5]:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif col_idx in [3, 4]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            if col_idx == 4 and isinstance(val, (int, float)):
                cell.number_format = "0.000E+00" if val < 0.01 else "0.000"

    # Tabla de Resultados Derivados (Fórmulas)
    ws_res["B14"] = "2. PARÁMETROS ADIMENSIONALES Y ESCALAS DE ROTURA (FÓRMULAS DINÁMICAS)"
    ws_res["B14"].font = font_section

    headers_results = ["Métrica / Escala", "Símbolo", "Fórmula Excel", "Unidad", "Cálculo Dinámico"]
    for col_idx, h in enumerate(headers_results, start=2):
        cell = ws_res.cell(row=15, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # Celdas referenciadas: R0=D7, v_jet=D8, rho=D9, gamma=D10, mu=D11, eps=D12
    deriv_data = [
        ("Caudal Volumétrico", "Q", "=PI()*(D7^2)*D8", "m³/s", "Caudal total transportado"),
        ("Escala de Tiempo Capilar", "tau_cap", "=SQRT(D9*(D7^3)/D10)", "s", "Tiempo inercial-capilar característico"),
        ("Número de Ohnesorge", "Oh", "=D11/SQRT(D9*D10*D7)", "-", "Ratio de fuerzas viscosas a inercia-capilaridad"),
        ("Número de Weber", "We", "=(D9*(D8^2)*(2*D7))/D10", "-", "Ratio inercia dinámica a tensión superficial"),
        ("Longitud de Onda Óptima", "lambda_opt", "=9.015*D7", "m", "Longitud de onda de máxima amplificación Rayleigh"),
        ("Radio Gota Primaria", "R_prim", "=((3/4)*9.015*(D7^3)*0.92)^(1/3)", "m", "Radio esférico equivalente de gota principal"),
        ("Tasa de Crecimiento Máx", "omega_max", "=0.3433*SQRT(D10/(D9*(D7^3)))", "s⁻¹", "Exponente de crecimiento temporal del modo"),
        ("Tiempo de Ruptura", "t_breakup", "=(LN(1/D12))/E22", "s", "Tiempo hasta el colapso del filamento (pinch-off)"),
        ("Longitud de Ruptura", "L_breakup", "=D8*E23", "m", "Distancia axial desde la tobera hasta la primera gota"),
    ]

    for row_idx, (name, sym, form, unit, desc) in enumerate(deriv_data, start=16):
        c1 = ws_res.cell(row=row_idx, column=2, value=name)
        c2 = ws_res.cell(row=row_idx, column=3, value=sym)
        c3 = ws_res.cell(row=row_idx, column=4, value=form)
        c4 = ws_res.cell(row=row_idx, column=5, value=form)  # La fórmula ejecuta el cálculo
        c5 = ws_res.cell(row=row_idx, column=6, value=unit)

        for c in [c1, c2, c3, c4, c5]:
            c.font = font_data
            c.border = thin_border
            c.fill = fill_kpi if row_idx in [20, 21, 24] else PatternFill(fill_type=None)

        c1.alignment = Alignment(horizontal="left", vertical="center")
        c2.alignment = Alignment(horizontal="center", vertical="center")
        c3.alignment = Alignment(horizontal="left", vertical="center")
        c3.font = Font(name="Consolas", size=9, color="0369A1")
        c4.alignment = Alignment(horizontal="right", vertical="center")
        c4.font = font_bold
        c4.number_format = "0.000E+00" if row_idx in [16, 17, 18] else "0.000"
        c5.alignment = Alignment(horizontal="center", vertical="center")

    # Autoajuste de anchos en Hoja 1
    for col in ws_res.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = max(len(str(c.value or "")) for c in col)
        ws_res.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # -------------------------------------------------------------
    # HOJA 2: CURVA DE DISPERSIÓN DE RAYLEIGH (TABLA NUMÉRICA)
    # -------------------------------------------------------------
    ws_disp = wb.create_sheet(title="Curva Dispersion")
    ws_disp.views.sheetView[0].showGridLines = True

    ws_disp["B2"] = "RELACIÓN DE DISPERSIÓN EXACTA DE LORD RAYLEIGH (1878)"
    ws_disp["B2"].font = font_title
    ws_disp["B3"] = "omega^2 = (gamma / rho R0^3) * x * (1 - x^2) * [I_1(x) / I_0(x)]"
    ws_disp["B3"].font = Font(name="Calibri", size=11, italic=True, color="64748B")

    disp_headers = [
        "Wavenumber Adim. (k·R0)",
        "Longitud de Onda (lambda/R0)",
        "Longitud de Onda Real (mm)",
        "Tasa de Crecimiento omega (s⁻¹)",
        "Tasa Normalizada (omega / omega_max)",
        "Régimen de Estabilidad"
    ]

    for col_idx, h in enumerate(disp_headers, start=2):
        cell = ws_disp.cell(row=5, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    xs, lambdas_ratio, omegas = sim.get_dispersion_curve(n_pts=60)
    omega_max_val = max(omegas)

    for i in range(len(xs)):
        r = 6 + i
        x_val = float(xs[i])
        l_ratio = float(lambdas_ratio[i]) if x_val > 0 else 0.0
        l_real_mm = l_ratio * (sim.R0 * 1e3)
        om_val = float(omegas[i])
        om_norm = om_val / max(1e-9, omega_max_val)
        regime = "INESTABLE (Ruptura)" if x_val < 1.0 else "ESTABLE (Capilar)"

        vals = [x_val, l_ratio, l_real_mm, om_val, om_norm, regime]
        fill = fill_zebra if i % 2 == 1 else PatternFill(fill_type=None)

        for col_idx, val in enumerate(vals, start=2):
            cell = ws_disp.cell(row=r, column=col_idx, value=val)
            cell.font = font_data
            cell.border = thin_border
            cell.fill = fill
            if col_idx == 7:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(name="Calibri", size=11, bold=True, color="16A34A" if x_val < 1.0 else "DC2626")
            else:
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "0.000"

    for col in ws_disp.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = max(len(str(c.value or "")) for c in col)
        ws_disp.column_dimensions[col_letter].width = max(max_len + 4, 12)

    wb.save(output_path)
    print(f"[OK] Libro Excel generado exitosamente: {output_path}")
