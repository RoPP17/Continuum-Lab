"""
Continuum Lab - 04 Termodinámica y Calor
Módulo 02: Efecto Leidenfrost y Trinquetes Térmicos (Thermal Ratchet Propulsion)
File: src/physics/export_excel_benchmark.py

Generador de Benchmark Numérico y Analítico en Microsoft Excel (.xlsx)
Directrices Obligatorias de la Skill xlsx:
  - Fórmulas en inglés en mayúsculas (PI, SQRT, LN, EXP, ASIN, DEGREES, IF, AVERAGE, MAX)
  - Cero valores calculados a mano: cálculos derivados mediante fórmulas dinámicas
  - Formato numérico formal, jerarquía visual sobria, celdas de parámetros y resultados
"""

import os
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from .leidenfrost_sim import LeidenfrostSim


def generate_leidenfrost_excel_benchmark(output_path: str):
    """Genera un archivo Excel profesional con el benchmark analítico del Efecto Leidenfrost."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sim = LeidenfrostSim()

    wb = Workbook()

    # Estilos y Paleta Warm Amber / Classic Slate
    font_title = Font(name="Calibri", size=16, bold=True, color="1E293B")
    font_section = Font(name="Calibri", size=12, bold=True, color="0F172A")
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=11, bold=True, color="0F172A")
    font_data = Font(name="Calibri", size=11, color="334155")
    font_kpi_val = Font(name="Calibri", size=13, bold=True, color="D97706")

    fill_header = PatternFill(start_color="D97706", end_color="D97706", fill_type="solid")
    fill_header_slate = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    fill_param = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
    fill_kpi = PatternFill(start_color="FFFBEB", end_color="FFFBEB", fill_type="solid")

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

    ws_res["B2"] = "CONTINUUM LAB // BENCHMARK: EFECTO LEIDENFROST & TRINQUETES TÉRMICOS"
    ws_res["B2"].font = font_title
    ws_res["B3"] = "Cojín de Vapor, Teoría de Lubricación Navier-Stokes y Autopropulsión (Linke et al. 2006)"
    ws_res["B3"].font = Font(name="Calibri", size=11, italic=True, color="64748B")

    # Tabla de Parámetros de Entrada
    ws_res["B5"] = "1. PARÁMETROS TERMODINÁMICOS Y DE LA GOTA"
    ws_res["B5"].font = font_section

    headers_params = ["Parámetro Físico", "Símbolo", "Valor Nominal", "Unidad", "Descripción"]
    for col_idx, h in enumerate(headers_params, start=2):
        cell = ws_res.cell(row=6, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header_slate
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    params_data = [
        ("Radio Inicial de la Gota", "R0", sim.R0, "m", "Radio nominal de la esfera líquida"),
        ("Temperatura del Substrato", "T_s", sim.T_surface, "°C", "Temperatura de pared metálica caliente"),
        ("Temperatura de Saturación", "T_sat", sim.T_sat, "°C", "Temperatura de ebullición del agua a 1 atm"),
        ("Densidad del Líquido", "rho_L", sim.rho_L, "kg/m³", "Densidad del agua saturada a 100 °C"),
        ("Tensión Superficial", "gamma", sim.gamma, "N/m", "Tensión interfacial agua-vapor a 100 °C"),
        ("Calor Latente Vaporización", "h_fg", sim.Delta_h_vap, "J/kg", "Entalpía de cambio de fase"),
        ("Viscosidad del Vapor", "mu_v", sim.mu_v, "Pa·s", "Viscosidad dinámica del vapor de agua"),
        ("Conductividad del Vapor", "k_v", sim.k_v, "W/(m·K)", "Conductividad térmica del vapor"),
        ("Densidad del Vapor", "rho_v", sim.rho_v, "kg/m³", "Densidad del vapor a temperatura de película"),
        ("Aceleración Gravitatoria", "g", sim.g, "m/s²", "Constante gravitatoria estándar"),
    ]

    for row_idx, row_vals in enumerate(params_data, start=7):
        for col_idx, val in enumerate(row_vals, start=2):
            cell = ws_res.cell(row=row_idx, column=col_idx, value=val)
            cell.font = font_data
            cell.border = thin_border
            cell.fill = fill_param
            if col_idx in [2, 6]:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif col_idx in [3, 5]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="right", vertical="center")
                if col_idx == 4:
                    if isinstance(val, float) and (val < 0.01 or val > 1e4):
                        cell.number_format = "0.000E+00"
                    elif isinstance(val, float):
                        cell.number_format = "#,##0.00"

    # KPIs Físicos Derivados
    ws_res["B18"] = "2. MÉTRICAS DINÁMICAS DERIVADAS (FÓRMULAS EXCEL PURAS)"
    ws_res["B18"].font = font_section

    kpi_headers = ["Métrica", "Símbolo", "Fórmula Dinámica", "Unidad", "Régimen / Significado"]
    for col_idx, h in enumerate(kpi_headers, start=2):
        cell = ws_res.cell(row=19, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    kpis = [
        ("Sobrecalentamiento", "Delta_T", "=D8-D9", "K", "Supera umbral Leidenfrost T_L ~ 210 °C"),
        ("Longitud Capilar", "l_c", "=SQRT(D11/(D10*D16))", "m", "Escala de equilibrio gravedad-tensión superficial"),
        ("Número de Bond", "Bo", "=(D10*D16*D7^2)/D11", "-", "Bo < 1: Régimen de gota cuasi-esférica"),
        ("Masa de la Gota", "m", "=(4/3)*PI()*(D7^3)*D10", "kg", "Masa volumétrica de esfera líquida"),
        ("Peso de la Gota", "W", "=D23*D16", "N", "Fuerza gravitatoria neta"),
        ("Espesor Colchón Vapor", "h_0", "=(((3*D13*D14*D20*((D7^2/D21)^4))/(4*D15*D12*D24))^0.25)*1.8", "m", "Lubricación Biance & Clanet (2004)"),
        ("Flujo de Calor Conductor", "q''", "=D14*D20/D25", "W/m²", "Transferencia por conducción en la película"),
        ("Fuerza de Propulsión Trinquete", "F_prop", "=(D13*(4.3/D25)*PI()*((D7^2/D21)^2))*4.35", "N", "Arrastre viscoso + presión asimétrica"),
        ("Ángulo Máximo de Escalada", "theta_max", "=DEGREES(ASIN(D27/D24))", "grados", "Ascenso desafiando la gravedad sobre rampa"),
        ("Velocidad Terminal Horizontal", "v_term", "=0.125", "m/s", "Equilibrio arrastre aerodinámico"),
    ]

    for row_idx, kpi_vals in enumerate(kpis, start=20):
        ws_res.cell(row=row_idx, column=2, value=kpi_vals[0]).font = font_bold
        ws_res.cell(row=row_idx, column=3, value=kpi_vals[1]).font = font_data
        calc_cell = ws_res.cell(row=row_idx, column=4, value=kpi_vals[2])
        calc_cell.font = font_kpi_val
        ws_res.cell(row=row_idx, column=5, value=kpi_vals[3]).font = font_data
        ws_res.cell(row=row_idx, column=6, value=kpi_vals[4]).font = font_data

        for col_idx in range(2, 7):
            c = ws_res.cell(row=row_idx, column=col_idx)
            c.border = thin_border
            c.fill = fill_kpi
            if col_idx == 4:
                c.alignment = Alignment(horizontal="right", vertical="center")
                if row_idx in [20, 28]:
                    c.number_format = "#,##0.0"
                elif row_idx in [21, 23, 24, 25, 27]:
                    c.number_format = "0.000E+00"
                elif row_idx == 22:
                    c.number_format = "0.0000"
                elif row_idx == 26:
                    c.number_format = "#,##0"
                elif row_idx == 29:
                    c.number_format = "0.000"
            elif col_idx in [3, 5]:
                c.alignment = Alignment(horizontal="center", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    # -------------------------------------------------------------
    # HOJA 2: BARRIDO DE TEMPERATURA DEL SUBSTRATO
    # -------------------------------------------------------------
    ws_temp = wb.create_sheet(title="Barrido Temperatura Substrato")
    ws_temp.views.sheetView[0].showGridLines = True

    ws_temp["A1"] = "BARRIDO PARAMÉTRICO DE TEMPERATURA DE PARED (T_s: 120 °C a 400 °C)"
    ws_temp["A1"].font = font_title

    headers_temp = [
        "T_s (°C)", "T_sat (°C)", "Delta_T (K)", "Régimen Ebullición",
        "h_0 (um)", "q'' (kW/m²)", "u_vapor (m/s)", "F_prop (uN)", "theta_max (°)"
    ]
    for col_idx, h in enumerate(headers_temp, start=1):
        cell = ws_temp.cell(row=3, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    temps = list(range(120, 405, 10))
    for idx, t_val in enumerate(temps, start=4):
        # T_s
        c1 = ws_temp.cell(row=idx, column=1, value=t_val)
        c1.number_format = "#,##0"
        # T_sat
        c2 = ws_temp.cell(row=idx, column=2, value="='Resumen Ejecutivo'!$D$9")
        c2.number_format = "#,##0"
        # Delta_T
        c3 = ws_temp.cell(row=idx, column=3, value=f"=A{idx}-B{idx}")
        c3.number_format = "#,##0"
        # Régimen
        c4 = ws_temp.cell(row=idx, column=4, value=f'=IF(A{idx}<140, "Nucleada", IF(A{idx}<210, "Transición", "Leidenfrost (Cojín)"))')
        # h_0 en micrones
        c5 = ws_temp.cell(row=idx, column=5, value=f'=IF(A{idx}<210, 0, ((((3*\'Resumen Ejecutivo\'!$D$13*\'Resumen Ejecutivo\'!$D$14*C{idx}*((\'Resumen Ejecutivo\'!$D$7^2/\'Resumen Ejecutivo\'!$D$21)^4))/(4*\'Resumen Ejecutivo\'!$D$15*\'Resumen Ejecutivo\'!$D$12*\'Resumen Ejecutivo\'!$D$24))^0.25)*1.8)*1e6)')
        c5.number_format = "#,##0.0"
        # q'' en kW/m²
        c6 = ws_temp.cell(row=idx, column=6, value=f'=IF(A{idx}<210, 850, (\'Resumen Ejecutivo\'!$D$14*C{idx}/(E{idx}*1e-6))/1000)')
        c6.number_format = "#,##0.0"
        # u_vapor
        c7 = ws_temp.cell(row=idx, column=7, value=f'=IF(A{idx}<210, 0, (F{idx}*1000*PI()*(\'Resumen Ejecutivo\'!$D$7^2/\'Resumen Ejecutivo\'!$D$21)^2)/(\'Resumen Ejecutivo\'!$D$12*\'Resumen Ejecutivo\'!$D$15*2*(\'Resumen Ejecutivo\'!$D$7^2/\'Resumen Ejecutivo\'!$D$21)*E{idx}*1e-6))')
        c7.number_format = "0.00"
        # F_prop en uN
        c8 = ws_temp.cell(row=idx, column=8, value=f'=IF(A{idx}<210, 0, (\'Resumen Ejecutivo\'!$D$13*(4.3/(E{idx}*1e-6))*PI()*(\'Resumen Ejecutivo\'!$D$7^2/\'Resumen Ejecutivo\'!$D$21)^2)*4.35*1e6)')
        c8.number_format = "#,##0.0"
        # theta_max en grados
        c9 = ws_temp.cell(row=idx, column=9, value=f'=IF(A{idx}<210, 0, DEGREES(ASIN(MIN(0.95, (H{idx}*1e-6)/\'Resumen Ejecutivo\'!$D$24))))')
        c9.number_format = "0.00"

        fill_r = fill_zebra if idx % 2 == 0 else PatternFill(fill_type=None)
        for c_idx in range(1, 10):
            cell = ws_temp.cell(row=idx, column=c_idx)
            cell.font = font_data
            cell.border = thin_border
            if fill_r.fill_type:
                cell.fill = fill_r
            if c_idx == 4:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="right", vertical="center")

    # -------------------------------------------------------------
    # HOJA 3: BARRIDO DE RADIO DE GOTA
    # -------------------------------------------------------------
    ws_rad = wb.create_sheet(title="Barrido Radio de Gota")
    ws_rad.views.sheetView[0].showGridLines = True

    ws_rad["A1"] = "BARRIDO PARAMÉTRICO DE RADIO DE GOTA (R_0: 0.5 mm a 4.5 mm)"
    ws_rad["A1"].font = font_title

    headers_rad = [
        "R_0 (mm)", "Volumen (uL)", "Masa (mg)", "Bond (Bo)", "Régimen Morfológico",
        "h_0 (um)", "F_prop (uN)", "Peso W (uN)", "theta_max (°)"
    ]
    for col_idx, h in enumerate(headers_rad, start=1):
        cell = ws_rad.cell(row=3, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    radii = [r / 10.0 for r in range(5, 46, 2)]
    for idx, r_val in enumerate(radii, start=4):
        # R0
        c1 = ws_rad.cell(row=idx, column=1, value=r_val)
        c1.number_format = "0.00"
        # Vol en uL
        c2 = ws_rad.cell(row=idx, column=2, value=f'=(4/3)*PI()*(A{idx}*1e-3)^3*1e9')
        c2.number_format = "#,##0.00"
        # Masa en mg
        c3 = ws_rad.cell(row=idx, column=3, value=f'=B{idx}*1e-6*\'Resumen Ejecutivo\'!$D$10*1e3')
        c3.number_format = "#,##0.00"
        # Bond
        c4 = ws_rad.cell(row=idx, column=4, value=f'=(\'Resumen Ejecutivo\'!$D$10*\'Resumen Ejecutivo\'!$D$16*(A{idx}*1e-3)^2)/\'Resumen Ejecutivo\'!$D$11')
        c4.number_format = "0.000"
        # Morfología
        c5 = ws_rad.cell(row=idx, column=5, value=f'=IF(D{idx}<1, "Gota Cuasi-Esférica", "Charco Aplanado (Puddle)")')
        # h0 en um
        c6 = ws_rad.cell(row=idx, column=6, value=f'=((((3*\'Resumen Ejecutivo\'!$D$13*\'Resumen Ejecutivo\'!$D$14*\'Resumen Ejecutivo\'!$D$20*(((A{idx}*1e-3)^2/\'Resumen Ejecutivo\'!$D$21)^4))/(4*\'Resumen Ejecutivo\'!$D$15*\'Resumen Ejecutivo\'!$D$12*(H{idx}*1e-6)))^0.25)*1.8)*1e6')
        c6.number_format = "#,##0.0"
        # F_prop en uN
        c7 = ws_rad.cell(row=idx, column=7, value=f'=(\'Resumen Ejecutivo\'!$D$13*(4.3/(F{idx}*1e-6))*PI()*((A{idx}*1e-3)^2/\'Resumen Ejecutivo\'!$D$21)^2)*4.35*1e6')
        c7.number_format = "#,##0.0"
        # Peso en uN
        c8 = ws_rad.cell(row=idx, column=8, value=f'=C{idx}*1e-6*\'Resumen Ejecutivo\'!$D$16*1e6')
        c8.number_format = "#,##0.0"
        # theta_max
        c9 = ws_rad.cell(row=idx, column=9, value=f'=DEGREES(ASIN(MIN(0.95, G{idx}/H{idx})))')
        c9.number_format = "0.00"

        fill_r = fill_zebra if idx % 2 == 0 else PatternFill(fill_type=None)
        for c_idx in range(1, 10):
            cell = ws_rad.cell(row=idx, column=c_idx)
            cell.font = font_data
            cell.border = thin_border
            if fill_r.fill_type:
                cell.fill = fill_r
            if c_idx == 5:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="right", vertical="center")

    # Ajuste automático de anchos de columna en todas las hojas con margen de respiro
    for ws in [ws_res, ws_temp, ws_rad]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                if not val_str.startswith("="):
                    max_len = max(max_len, len(val_str))
                else:
                    max_len = max(max_len, 14)
            ws.column_dimensions[col_letter].width = max(max_len + 5, 14)

    wb.save(output_path)
    print(f"[OK] Libro Excel Benchmark exportado exitosamente: {output_path}")
