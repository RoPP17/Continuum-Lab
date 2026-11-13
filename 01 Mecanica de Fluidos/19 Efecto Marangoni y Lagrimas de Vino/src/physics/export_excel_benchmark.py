"""
Continuum Lab - 01 Mecanica de Fluidos // 19 Efecto Marangoni y Lagrimas de Vino
Module: src/physics/export_excel_benchmark.py

Generates professional engineering benchmark workbook in Excel (.xlsx)
adhering strictly to xlsx skill guidelines: dynamic formulas, cohesive styling,
explicit number formatting, and verified calculation integrity.
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import numpy as np


def generate_marangoni_benchmark_excel(filepath: str):
    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    font_title = Font(name="Segoe UI", size=15, bold=True, color="FFFFFF")
    font_section = Font(name="Segoe UI", size=12, bold=True, color="1F2937")
    font_header = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    font_data = Font(name="Segoe UI", size=10, color="111827")
    font_bold = Font(name="Segoe UI", size=10, bold=True, color="111827")
    font_formula = Font(name="Segoe UI", size=10, bold=True, color="1E3A8A")

    # Fills
    fill_wine = PatternFill(start_color="881337", end_color="881337", fill_type="solid")  # Deep Wine
    fill_header = PatternFill(start_color="9F1239", end_color="9F1239", fill_type="solid")  # Ruby Rose
    fill_sub = PatternFill(start_color="FFE4E6", end_color="FFE4E6", fill_type="solid")     # Rose 100
    fill_zebra = PatternFill(start_color="FFF1F2", end_color="FFF1F2", fill_type="solid")   # Rose 50
    fill_calc = PatternFill(start_color="F0FDF4", end_color="F0FDF4", fill_type="solid")    # Light green calc

    border_thin = Border(
        left=Side(style="thin", color="E5E7EB"),
        right=Side(style="thin", color="E5E7EB"),
        top=Side(style="thin", color="E5E7EB"),
        bottom=Side(style="thin", color="E5E7EB")
    )
    border_total = Border(
        top=Side(style="thin", color="1F2937"),
        bottom=Side(style="double", color="1F2937")
    )

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    # =========================================================================
    # TAB 1: Resumen_Fisico
    # =========================================================================
    ws1 = wb.create_sheet(title="Resumen_Fisico")
    ws1.views.sheetView[0].showGridLines = True

    # Title Block
    ws1.merge_cells("A1:G1")
    t_cell = ws1["A1"]
    t_cell.value = "CONTINUUM LAB // MODELO BENCHMARK: EFECTO MARANGONI Y LÁGRIMAS DE VINO"
    t_cell.font = font_title
    t_cell.fill = fill_wine
    t_cell.alignment = align_center
    ws1.row_dimensions[1].height = 40

    ws1["A3"].value = "Métrica / Parámetro Físico"
    ws1["B3"].value = "Símbolo TeX"
    ws1["C3"].value = "Valor Numérico"
    ws1["D3"].value = "Unidad SI"
    ws1["E3"].value = "Expresión Analítica / Fundamento"
    ws1["F3"].value = "Rango Típico"
    ws1["G3"].value = "Impacto en Dinámica Capilar"

    for col_idx, col in enumerate(["A", "B", "C", "D", "E", "F", "G"], start=1):
        cell = ws1[f"{col}3"]
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = border_thin
    ws1.row_dimensions[3].height = 26

    summary_rows = [
        ("Graduación Alcohólica (Volumen)", "ABV", 0.14, "% v/v", "Concentración inicial de etanol en vino", "11 - 15 %", "Gobierna presión de vapor y volatilidad"),
        ("Fracción Másica de Etanol", "c_0", 0.115, "kg/kg", "c = (rho_et / rho_w) * ABV", "0.09 - 0.13", "Masa activa para evaporación en película"),
        ("Tensión Superficial Vino Bulk", "\\gamma_{bulk}", 0.0505, "N/m", "Mezcla agua-etanol a 20 °C", "0.048 - 0.053", "Tensión capilar en el menisco base"),
        ("Tensión Superficial Agua Pura", "\\gamma_{water}", 0.0728, "N/m", "Agua destilada a 20 °C", "0.0728", "Límite asintótico tras evaporación total"),
        ("Gradiente d\\gamma / dc", "d\\gamma / dc", -0.085, "N/(m*frac)", "Sensibilidad solutal de tensión superficial", "-0.07 a -0.10", "Motor termodinámico del esfuerzo Marangoni"),
        ("Depleción Solutal en Borde", "\\Delta c", 0.082, "fracción", "Evaporación diferencial de etanol en film delgado", "0.05 - 0.10", "Diferencia de concentración base-borde"),
        ("Diferencia de Tensión Marangoni", "\\Delta \\gamma", "=ABS(C8)*C9", "N/m", "Delta_gamma = |dgamma/dc| * Delta_c", "0.005 - 0.009", "Fuerza neta de tracción superficial"),
        ("Altura de Película Trepadora", "L_{climb}", 0.018, "m", "Longitud de ascenso observada en copa", "0.015 - 0.025", "Extensión vertical del menisco activo"),
        ("Esfuerzo Cortante Marangoni", "\\tau_M", "=C10/C11", "Pa", "tau_M = Delta_gamma / L_climb", "0.25 - 0.55", "Tracción tangencial en superficie libre"),
        ("Densidad del Vino", "\\rho", 982.0, "kg/m^3", "Picnometría mezcla agua-etanol 14% ABV", "978 - 985", "Fuerza de cuerpo gravitatoria opuesta"),
        ("Viscosidad Dinámica", "\\mu", 0.00142, "Pa*s", "Reometría capilar vino tinto", "0.0013 - 0.0016", "Resistencia viscosa al flujo trepador"),
        ("Espesor Inicial de Película", "h_0", 0.000025, "m", "Espesor microscópico de película trepadora", "15 - 35 um", "Película lubricante donde Marangoni domina"),
        ("Espesor Crítico de Ascenso", "h_c", "=(3*C12)/(2*C13*9.81)", "m", "h_c = 3*tau_M / (2*rho*g)", "40 - 70 um", "Espesor máximo con flujo ascendente neto"),
        ("Velocidad Superficial de Ascenso", "u_{surf}", "=(C12*C15)/C14 - (C13*9.81*C15^2)/(2*C14)", "m/s", "u(h) = (tau_M*h)/mu - (rho*g*h^2)/(2*mu)", "0.004 - 0.012", "Velocidad visible del film trepador"),
        ("Espesor de Cresta en Borde", "h_{ridge}", 0.000180, "m", "Acumulación capilar por choque de evaporación", "150 - 250 um", "Masa acumulada donde gravedad supera tensión"),
        ("Longitud de Onda de Inestabilidad", "\\lambda_c", "=2*PI()*SQRT((C6*C15)/(3*C12))", "m", "lambda_c = 2*pi*sqrt(gamma*h_0 / (3*tau_M))", "0.005 - 0.008", "Espaciamiento lateral entre lágrimas de vino"),
        ("Número de Lágrimas Estimadas", "N_{tears}", "=ROUND((PI()*0.065)/C19, 0)", "lágrimas", "N = pi * D_copa / lambda_c", "25 - 38", "Total de dedos capilares cayendo"),
        ("Velocidad Descenso de Lágrimas", "v_{tear}", "=(C13*9.81*(0.0000998)^2)/(3*C14)", "m/s", "v = rho * g * h_tear^2 / (3*mu)", "0.018 - 0.028", "Velocidad de lágrima resbalando al cáliz"),
        ("Número de Marangoni", "Ma", "=(C10*C15)/(C14*2.54E-8)", "-", "Ma = (Delta_gamma * h_0) / (mu * D_eff)", "3,000 - 7,000", "Dominio convectivo solutal sobre difusión"),
        ("Número Capilar", "Ca", "=(C14*C17)/C6", "-", "Ca = mu * u_surf / gamma", "1e-4 - 5e-4", "Equilibrio fuerzas viscosas vs tensión"),
        ("Número de Bond (Película)", "Bo_{film}", "=(C13*9.81*C15^2)/C6", "-", "Bo = rho * g * h_0^2 / gamma", "1e-5 - 5e-4", "Tensión superficial aplasta la gravedad"),
    ]

    for idx, row in enumerate(summary_rows, start=4):
        ws1.row_dimensions[idx].height = 20
        is_zebra = (idx % 2 == 0)
        row_fill = fill_zebra if is_zebra else None

        for c_idx, val in enumerate(row, start=1):
            cell = ws1.cell(row=idx, column=c_idx)
            cell.value = val
            cell.border = border_thin
            cell.fill = row_fill or PatternFill(fill_type=None)

            if c_idx == 1:
                cell.font = font_bold
                cell.alignment = align_left
            elif c_idx == 2:
                cell.font = font_data
                cell.alignment = align_center
            elif c_idx == 3:
                cell.alignment = align_right
                if str(val).startswith("="):
                    cell.font = font_formula
                    cell.fill = fill_calc
                else:
                    cell.font = font_data

                # Formatting
                if idx in [4, 5, 9]:
                    cell.number_format = "0.0%"
                elif idx in [6, 7, 8, 10]:
                    cell.number_format = "0.0000"
                elif idx in [11, 13, 20]:
                    cell.number_format = "0.0"
                elif idx in [12]:
                    cell.number_format = "0.00000"
                elif idx in [14, 15, 17, 18, 19, 21]:
                    cell.number_format = "0.000000"
                elif idx in [22]:
                    cell.number_format = "#,##0"
                elif idx in [23, 24]:
                    cell.number_format = "0.00E+00"
            elif c_idx == 4:
                cell.font = font_data
                cell.alignment = align_center
            else:
                cell.font = font_data
                cell.alignment = align_left

    # =========================================================================
    # TAB 2: Perfil_Pelicula_Lubricacion
    # =========================================================================
    ws2 = wb.create_sheet(title="Perfil_Pelicula_Lubricacion")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:F1")
    t2 = ws2["A1"]
    t2.value = "PERFIL DE VELOCIDAD Y ESPESOR EN PELÍCULA TREPADORA (NAVIER-STOKES LUBRICACIÓN)"
    t2.font = font_title
    t2.fill = fill_wine
    t2.alignment = align_center
    ws2.row_dimensions[1].height = 40

    headers2 = [
        "Posición y (um)",
        "y / h_0 (-)",
        "Término Marangoni (m/s)",
        "Término Gravitatorio (m/s)",
        "Velocidad Neta u(y) (mm/s)",
        "Caudal Local dq (mm^2/s)"
    ]
    for c_idx, h in enumerate(headers2, start=1):
        cell = ws2.cell(row=3, column=c_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = border_thin
    ws2.row_dimensions[3].height = 24

    # 25 points across film thickness h0 = 25 um
    h0_um = 25.0
    for r_idx in range(4, 29):
        ws2.row_dimensions[r_idx].height = 19
        y_val_um = (r_idx - 4) * (h0_um / 24.0)

        c1 = ws2.cell(row=r_idx, column=1, value=y_val_um)
        c1.number_format = "0.00"
        c1.alignment = align_right
        c1.font = font_data

        c2 = ws2.cell(row=r_idx, column=2, value=f"=A{r_idx}/{h0_um}")
        c2.number_format = "0.000"
        c2.alignment = align_right
        c2.font = font_data

        # Termino Marangoni: tau_M / mu * y = (0.389 / 0.00142) * (y * 1e-6)
        c3 = ws2.cell(row=r_idx, column=3, value=f"=(Resumen_Fisico!$C$12/Resumen_Fisico!$C$14)*(A{r_idx}*1E-6)")
        c3.number_format = "0.00000"
        c3.alignment = align_right
        c3.font = font_data

        # Termino Gravitatorio: rho*g/mu * (h*y - y^2/2)
        c4 = ws2.cell(row=r_idx, column=4, value=f"=(Resumen_Fisico!$C$13*9.81/Resumen_Fisico!$C$14)*(Resumen_Fisico!$C$15*(A{r_idx}*1E-6) - 0.5*(A{r_idx}*1E-6)^2)")
        c4.number_format = "0.00000"
        c4.alignment = align_right
        c4.font = font_data

        # Velocidad Neta: (C - D) * 1000 mm/s
        c5 = ws2.cell(row=r_idx, column=5, value=f"=(C{r_idx}-D{r_idx})*1000")
        c5.number_format = "0.000"
        c5.alignment = align_right
        c5.font = font_formula
        c5.fill = fill_calc

        # dq = u(y) * dy
        c6 = ws2.cell(row=r_idx, column=6, value=f"=E{r_idx}*({h0_um}/24.0)*1E-3")
        c6.number_format = "0.00000"
        c6.alignment = align_right
        c6.font = font_data

        for c_i in range(1, 7):
            ws2.cell(row=r_idx, column=c_i).border = border_thin

    # =========================================================================
    # TAB 3: Termodinamica_Evaporacion
    # =========================================================================
    ws3 = wb.create_sheet(title="Termodinamica_Evaporacion")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:F1")
    t3 = ws3["A1"]
    t3.value = "CINÉTICA DE EVAPORACIÓN DIFERENCIAL Y GRADIENTE DE TENSIÓN"
    t3.font = font_title
    t3.fill = fill_wine
    t3.alignment = align_center
    ws3.row_dimensions[1].height = 40

    headers3 = [
        "Altura z (mm)",
        "Fracción Etanol c(z) (%)",
        "Tensión Superficial \\gamma(z) (mN/m)",
        "Gradiente Local d\\gamma/dz (Pa)",
        "Flujo Evaporativo J_e (g/m^2*s)",
        "Esfuerzo Viscoso Resistivo (Pa)"
    ]
    for c_idx, h in enumerate(headers3, start=1):
        cell = ws3.cell(row=3, column=c_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = border_thin
    ws3.row_dimensions[3].height = 24

    for r_idx in range(4, 24):
        ws3.row_dimensions[r_idx].height = 19
        z_mm = (r_idx - 4) * (18.0 / 19.0)

        c1 = ws3.cell(row=r_idx, column=1, value=z_mm)
        c1.number_format = "0.00"
        c1.alignment = align_right
        c1.font = font_data

        # c(z) = c0 - Delta_c * (z / L)
        c2 = ws3.cell(row=r_idx, column=2, value=f"=Resumen_Fisico!$C$5 - Resumen_Fisico!$C$9*(A{r_idx}/18.0)")
        c2.number_format = "0.00%"
        c2.alignment = align_right
        c2.font = font_data

        # gamma(z) = gamma_bulk + |dgamma/dc| * (c0 - c(z)) * 1000
        c3 = ws3.cell(row=r_idx, column=3, value=f"=(Resumen_Fisico!$C$6 + ABS(Resumen_Fisico!$C$8)*(Resumen_Fisico!$C$5 - B{r_idx}))*1000")
        c3.number_format = "0.00"
        c3.alignment = align_right
        c3.font = font_formula
        c3.fill = fill_calc

        # dgamma/dz = (gamma(z) - gamma(0)) / (z*1e-3)
        if r_idx == 4:
            c4 = ws3.cell(row=r_idx, column=4, value="=Resumen_Fisico!$C$12")
        else:
            c4 = ws3.cell(row=r_idx, column=4, value=f"=(C{r_idx}-C$4)/(A{r_idx})")
        c4.number_format = "0.000"
        c4.alignment = align_right
        c4.font = font_data

        # Evaporative flux
        c5 = ws3.cell(row=r_idx, column=5, value=f"=0.185*(B{r_idx}/Resumen_Fisico!$C$5)")
        c5.number_format = "0.000"
        c5.alignment = align_right
        c5.font = font_data

        # Viscous resistive stress
        c6 = ws3.cell(row=r_idx, column=6, value=f"=Resumen_Fisico!$C$14 * (Resumen_Fisico!$C$17/Resumen_Fisico!$C$15)")
        c6.number_format = "0.000"
        c6.alignment = align_right
        c6.font = font_data

        for c_i in range(1, 7):
            ws3.cell(row=r_idx, column=c_i).border = border_thin

    # Auto-adjust column widths for all sheets
    for ws in [ws1, ws2, ws3]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                if cell.number_format and "%" in cell.number_format:
                    val_str += " %"
                max_len = max(max_len, len(val_str))
            ws.column_dimensions[col_letter].width = max(max_len + 3, 14)

    wb.save(filepath)
    print(f"[OK] Libro Excel Benchmark exportado con exito: {filepath}")


if __name__ == "__main__":
    generate_marangoni_benchmark_excel("test_marangoni.xlsx")
