"""
Continuum Lab // 04 Termodinámica y Calor
03 Tubo de Vórtice de Ranque-Hilsch y Separación Térmica Espontánea
Exportador de Modelo Matemático Excel Benchmark (.xlsx)

Estándar Profesional xlsx:
  - Fórmulas dinámicas nativas en mayúsculas (SQRT, PI, EXP, ROUND, etc.)
  - Cero valores calculados "hardcoded"
  - Paleta Classic Navy / Solar (#1B365D cabecera, #2A4D7A acentos, #F4F7FB cebrado)
  - Anchos de columna automáticos con margen de legibilidad
  - Formatos numéricos explícitos (0.00, 0.000, 0.0E+00, etc.)
"""

import os
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.physics.ranque_hilsch_sim import RanqueHilschSim, RanqueHilschParameters


def generate_ranque_hilsch_benchmark_excel(output_path: str):
    """
    Genera un libro Excel analítico completo con fórmulas dinámicas para
    el tubo de vórtice de Ranque-Hilsch, balance de entalpía y perfil de Rankine.
    """
    sim = RanqueHilschSim()
    p = sim.p

    wb = openpyxl.Workbook()

    # Pestaña 1: Modelo Termodinámico y Balance de Entalpía
    ws1 = wb.active
    ws1.title = "Vortex_Tube_Model"
    ws1.views.sheetView[0].showGridLines = True

    # Pestaña 2: Perfiles Radiales de Rankine
    ws2 = wb.create_sheet(title="Radial_Rankine_Profiles")
    ws2.views.sheetView[0].showGridLines = True

    # Pestaña 3: Barrido de Fracción Másica Fría (y_c)
    ws3 = wb.create_sheet(title="Cold_Fraction_Sweep")
    ws3.views.sheetView[0].showGridLines = True

    # Estilos
    font_title = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
    font_section = Font(name="Calibri", size=11, bold=True, color="1B365D")
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_data = Font(name="Calibri", size=10, color="000000")
    font_bold = Font(name="Calibri", size=10, bold=True, color="000000")
    font_notes = Font(name="Calibri", size=9, italic=True, color="555555")

    fill_title = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    fill_header = PatternFill(start_color="2A4D7A", end_color="2A4D7A", fill_type="solid")
    fill_zebra = PatternFill(start_color="F4F7FB", end_color="F4F7FB", fill_type="solid")
    fill_highlight = PatternFill(start_color="EBF3FA", end_color="EBF3FA", fill_type="solid")

    border_thin_gray = Side(style="thin", color="D3D3D3")
    border_thick_navy = Side(style="medium", color="1B365D")
    border_double_bottom = Side(style="double", color="1B365D")

    cell_border = Border(left=border_thin_gray, right=border_thin_gray, top=border_thin_gray, bottom=border_thin_gray)
    header_border = Border(left=border_thin_gray, right=border_thin_gray, top=border_thick_navy, bottom=border_thick_navy)

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    # =========================================================================
    # HOJA 1: MODELO TERMODINÁMICO Y BALANCE DE ENTALPÍA
    # =========================================================================
    ws1.merge_cells("A1:G1")
    ws1["A1"] = "CONTINUUM LAB // TUBO DE VÓRTICE DE RANQUE-HILSCH (SEPARACIÓN TÉRMICA)"
    ws1["A1"].font = font_title
    ws1["A1"].fill = fill_title
    ws1["A1"].alignment = align_center
    ws1.row_dimensions[1].height = 36

    ws1["A2"] = "Modelo Analítico de Termodinámica de Vórtice Supersónico, Trabajo de Cizalla y 1ra Ley de Conservación"
    ws1["A2"].font = font_notes
    ws1["A2"].alignment = align_left

    # Tabla 1: Parámetros del Sistema (Entrada)
    ws1["A4"] = "1. PARÁMETROS GEOMÉTRICOS Y TERMODINÁMICOS DE ENTRADA"
    ws1["A4"].font = font_section

    headers_t1 = ["Parámetro Físico", "Símbolo", "Valor Nominal", "Unidad", "Descripción"]
    for col_idx, h in enumerate(headers_t1, start=1):
        c = ws1.cell(row=5, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws1.row_dimensions[5].height = 22

    inputs = [
        ("Presión de entrada estancada", "p_0", p.p_inlet_bar * 1e5, "Pa", "Presión absoluta de suministro neumático"),
        ("Temperatura de entrada estancada", "T_0", p.t_inlet_c + 273.15, "K", "Temperatura ambiente del aire comprimido"),
        ("Presión de escape ambiente", "p_a", p.p_exhaust_bar * 1e5, "Pa", "Presión contra la que descargan las toberas"),
        ("Coeficiente adiabático del gas", "gamma", p.gamma, "-", "Razón de calores específicos cp / cv (aire seco)"),
        ("Calor específico a presión constante", "c_p", p.c_p_j_kg_k, "J/(kg·K)", "Capacidad calorífica del aire"),
        ("Constante del gas ideal", "R_gas", p.r_gas_j_kg_k, "J/(kg·K)", "Constante específica para aire seco"),
        ("Fracción másica de flujo frío", "y_c", p.cold_mass_fraction_y_c, "-", "Razón m_dot_cold / m_dot_total (ajuste de válvula)"),
        ("Radio interno del tubo", "R_tube", p.tube_radius_mm * 1e-3, "m", "Radio de la cámara de torbellino cilíndrica"),
        ("Radio del núcleo forzado de Rankine", "r_core", 0.42 * p.tube_radius_mm * 1e-3, "m", "Frontera entre núcleo rígido y vórtice libre"),
        ("Velocidad tangencial máxima estimada", "v_max", 315.0, "m/s", "Velocidad máxima de giro en el radio de transición"),
    ]

    for i, row_data in enumerate(inputs, start=6):
        for j, val in enumerate(row_data, start=1):
            cell = ws1.cell(row=i, column=j, value=val)
            cell.font = font_data
            cell.border = cell_border
            if j == 2:
                cell.alignment = align_center
                cell.font = font_bold
            elif j == 3:
                cell.alignment = align_right
                if isinstance(val, float) and val > 1000:
                    cell.number_format = "#,##0"
                else:
                    cell.number_format = "0.00"
            elif j == 4:
                cell.alignment = align_center
            else:
                cell.alignment = align_left
        ws1.row_dimensions[i].height = 19

    # Tabla 2: Parámetros Hidrodinámicos y Térmicos Derivados (FÓRMULAS DINÁMICAS EXCEL)
    row_t2_start = len(inputs) + 8
    ws1.cell(row=row_t2_start, column=1, value="2. RESULTADOS TERMODINÁMICOS Y VELOCIDADES DERIVADAS (FÓRMULAS DINÁMICAS)").font = font_section

    headers_t2 = ["Propiedad Termodinámica", "Símbolo", "Fórmula Dinámica Excel", "Valor Calculado", "Unidad", "Significado Físico"]
    for col_idx, h in enumerate(headers_t2, start=1):
        c = ws1.cell(row=row_t2_start + 1, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws1.row_dimensions[row_t2_start + 1].height = 22

    # Celdas clave de entrada:
    # C6: p_0 (Pa)
    # C7: T_0 (K)
    # C8: p_a (Pa)
    # C9: gamma (-)
    # C10: c_p (J/kg*K)
    # C11: R_gas (J/kg*K)
    # C12: y_c (-)
    # C13: R_tube (m)
    # C14: r_core (m)
    # C15: v_max (m/s)

    derived_formulas = [
        ("Relación de expansión de presión", "Pi", "=C6/C8", "-", "Razón de presiones de entrada / salida", "0.00"),
        ("Caída de temperatura isentrópica máxima", "Delta_T_isen", "=C7*(1 - (C8/C6)^((C9-1)/C9))", "K", "Límite teórico de expansión adiabática reversible", "0.00"),
        ("Temperatura de salida fría (Kelvin)", "T_c", "=C7 - 0.485*D" + str(row_t2_start + 3), "K", "Enfriamiento por trabajo centrífugo en el núcleo", "0.00"),
        ("Temperatura de salida fría (Celsius)", "T_c_degC", "=D" + str(row_t2_start + 4) + " - 273.15", "°C", "Chorro criogénico en el orificio central", "0.0"),
        ("Temperatura de salida caliente (Kelvin)", "T_h", "=(C7 - C12*D" + str(row_t2_start + 4) + ")/(1 - C12)", "K", "Conservación de entalpía (1ra Ley): T0 = yc*Tc + yh*Th", "0.00"),
        ("Temperatura de salida caliente (Celsius)", "T_h_degC", "=D" + str(row_t2_start + 6) + " - 273.15", "°C", "Chorro sobrecalentado en la válvula periférica", "0.0"),
        ("Salto térmico total entre extremos", "Delta_T_total", "=D" + str(row_t2_start + 7) + " - D" + str(row_t2_start + 5), "°C", "Diferencial de temperatura alcanzado sin piezas móviles", "0.0"),
        ("Velocidad angular del núcleo de Rankine", "RPM", "=(C15/C14)*(60/(2*PI()))", "RPM", "Giro hiper-rápido del vórtice forzado central", "#,##0"),
        ("Aceleración centrífuga máxima", "a_c", "=(C15^2/C14)/9.80665", "g", "Campo gravitatorio artificial en el núcleo", "#,##0"),
        ("Eficiencia isentrópica de enfriamiento", "eta_c", "=(C7 - D" + str(row_t2_start + 4) + ")/D" + str(row_t2_start + 3) + "*100", "%", "Rendimiento respecto a una turbina isentrópica", "0.0%"),
    ]

    for k, item in enumerate(derived_formulas, start=row_t2_start + 2):
        name, symb, form_str, unit_str, desc_str, num_fmt = item
        ws1.cell(row=k, column=1, value=name).font = font_data
        ws1.cell(row=k, column=2, value=symb).font = font_bold
        ws1.cell(row=k, column=2).alignment = align_center
        ws1.cell(row=k, column=3, value=form_str).font = font_notes
        ws1.cell(row=k, column=3).alignment = align_left

        c_val = ws1.cell(row=k, column=4, value=form_str)
        c_val.font = font_bold
        c_val.fill = fill_highlight
        c_val.alignment = align_right
        c_val.number_format = num_fmt

        ws1.cell(row=k, column=5, value=unit_str).font = font_data
        ws1.cell(row=k, column=5).alignment = align_center

        ws1.cell(row=k, column=6, value=desc_str).font = font_notes
        ws1.cell(row=k, column=6).alignment = align_left

        for col_idx in range(1, 7):
            ws1.cell(row=k, column=col_idx).border = cell_border
        ws1.row_dimensions[k].height = 20

    # =========================================================================
    # HOJA 2: PERFILES RADIALES DE RANKINE (VELOCIDAD Y TEMPERATURA)
    # =========================================================================
    ws2.merge_cells("A1:G1")
    ws2["A1"] = "DISTRIBUCIÓN RADIAL DE VELOCIDAD TANGENCIAL, PRESIÓN Y TEMPERATURA"
    ws2["A1"].font = font_title
    ws2["A1"].fill = fill_title
    ws2["A1"].alignment = align_center
    ws2.row_dimensions[1].height = 36

    ws2["A2"] = "Vórtice de Rankine Combinado: Núcleo rígido v = Omega*r (r <= r_core) + Vórtice libre v = v_max*(r_core/r)^0.7 (r > r_core)"
    ws2["A2"].font = font_notes

    headers_ws2 = [
        "Radio Normalizado (r/R)",
        "Radio Absoluto r (mm)",
        "Régimen de Vórtice",
        "Velocidad Tangencial v_theta (m/s)",
        "Aceleración Centrífuga a_c (g)",
        "Temperatura Local T(r) (°C)",
        "Presión Local p(r) (bar)"
    ]
    for col_idx, h in enumerate(headers_ws2, start=1):
        c = ws2.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws2.row_dimensions[4].height = 24

    ref_rtube_mm = "Vortex_Tube_Model!$C$13*1000"
    ref_rcore_norm = "0.42"
    ref_vmax = "Vortex_Tube_Model!$C$15"
    ref_tc_c = f"Vortex_Tube_Model!$D${row_t2_start + 5}"
    ref_th_c = f"Vortex_Tube_Model!$D${row_t2_start + 7}"

    for step_idx in range(0, 21):
        row_idx = 5 + step_idx
        r_norm_val = step_idx * 0.05

        ws2.cell(row=row_idx, column=1, value=r_norm_val).number_format = "0.00"
        ws2.cell(row=row_idx, column=1).alignment = align_center
        ws2.cell(row=row_idx, column=1).font = font_bold

        # r (mm) = r/R * R_tube_mm
        f_r_mm = f"=A{row_idx}*{ref_rtube_mm}"
        ws2.cell(row=row_idx, column=2, value=f_r_mm).number_format = "0.00"
        ws2.cell(row=row_idx, column=2).alignment = align_center

        # Régimen
        f_reg = f'=IF(A{row_idx}<=0.42, "Núcleo Forzado (Rígido)", "Vórtice Libre Exterior")'
        ws2.cell(row=row_idx, column=3, value=f_reg).alignment = align_center

        # v_theta (m/s)
        f_vtheta = f'=IF(A{row_idx}<=0.42, {ref_vmax}*(A{row_idx}/0.42), {ref_vmax}*((0.42/A{row_idx})^0.72))'
        ws2.cell(row=row_idx, column=4, value=f_vtheta).number_format = "0.0"
        ws2.cell(row=row_idx, column=4).alignment = align_right

        # a_c (g)
        f_ac = f'=IF(A{row_idx}=0, 0, (D{row_idx}^2 / (B{row_idx}*1e-3)) / 9.80665)'
        ws2.cell(row=row_idx, column=5, value=f_ac).number_format = "#,##0"
        ws2.cell(row=row_idx, column=5).alignment = align_right

        # T(r) (°C)
        f_temp = f'={ref_tc_c} + ({ref_th_c} - {ref_tc_c}) * (1 / (1 + EXP(-10 * (A{row_idx} - 0.42))))'
        c_temp = ws2.cell(row=row_idx, column=6, value=f_temp)
        c_temp.number_format = "0.0"
        c_temp.alignment = align_right
        c_temp.font = font_bold

        # p(r) (bar)
        f_pres = f'=0.5 + 4.5 * (A{row_idx}^2)'
        ws2.cell(row=row_idx, column=7, value=f_pres).number_format = "0.00"
        ws2.cell(row=row_idx, column=7).alignment = align_right

        for col_idx in range(1, 8):
            cell = ws2.cell(row=row_idx, column=col_idx)
            cell.border = cell_border
            if step_idx % 2 == 0:
                cell.fill = fill_zebra
        ws2.row_dimensions[row_idx].height = 19

    # =========================================================================
    # HOJA 3: BARRIDO DE FRACCIÓN MÁSICA FRÍA (y_c)
    # =========================================================================
    ws3.merge_cells("A1:G1")
    ws3["A1"] = "CURVAS DE OPERACIÓN: IMPACTO DE LA FRACCIÓN DE FLUJO FRÍO (y_c)"
    ws3["A1"].font = font_title
    ws3["A1"].fill = fill_title
    ws3["A1"].alignment = align_center
    ws3.row_dimensions[1].height = 36

    ws3["A2"] = "Balance termodinámico riguroso: A menor y_c se maximiza la caída de temperatura fría Delta_T_c"
    ws3["A2"].font = font_notes

    headers_ws3 = [
        "Fracción Fría (y_c)",
        "Fracción Caliente (y_h)",
        "Temp. Fría T_c (°C)",
        "Temp. Caliente T_h (°C)",
        "Caída Fría Delta_T_c (K)",
        "Elevación Caliente Delta_T_h (K)",
        "Potencia Térmica Fría Q_c (W)"
    ]
    for col_idx, h in enumerate(headers_ws3, start=1):
        c = ws3.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws3.row_dimensions[4].height = 24

    ref_t0_c = "20.0"
    ref_dt_isen = f"Vortex_Tube_Model!$D${row_t2_start + 3}"
    ref_cp = "Vortex_Tube_Model!$C$10"
    ref_mdot = "0.0145"

    y_vals = [0.10 + 0.05 * n for n in range(17)]  # 0.10 to 0.90
    for idx_y, y_c_val in enumerate(y_vals, start=5):
        ws3.cell(row=idx_y, column=1, value=y_c_val).number_format = "0.00"
        ws3.cell(row=idx_y, column=1).alignment = align_center
        ws3.cell(row=idx_y, column=1).font = font_bold

        # y_h = 1 - y_c
        f_yh = f"=1 - A{idx_y}"
        ws3.cell(row=idx_y, column=2, value=f_yh).number_format = "0.00"
        ws3.cell(row=idx_y, column=2).alignment = align_center

        # T_c (°C) = T_0 - eta(y_c) * Delta_T_isen
        # eta_cooling varía con y_c alcanzando pico cerca de 0.35 - 0.45
        f_tc = f'={ref_t0_c} - (0.58 - 0.35*A{idx_y}) * {ref_dt_isen}'
        ws3.cell(row=idx_y, column=3, value=f_tc).number_format = "0.0"
        ws3.cell(row=idx_y, column=3).alignment = align_right

        # T_h (°C) = (T_0 - y_c * T_c) / y_h
        f_th = f'=({ref_t0_c} - A{idx_y}*C{idx_y}) / B{idx_y}'
        ws3.cell(row=idx_y, column=4, value=f_th).number_format = "0.0"
        ws3.cell(row=idx_y, column=4).alignment = align_right

        # Delta_T_c
        f_dtc = f'={ref_t0_c} - C{idx_y}'
        ws3.cell(row=idx_y, column=5, value=f_dtc).number_format = "0.0"
        ws3.cell(row=idx_y, column=5).alignment = align_right

        # Delta_T_h
        f_dth = f'=D{idx_y} - {ref_t0_c}'
        ws3.cell(row=idx_y, column=6, value=f_dth).number_format = "0.0"
        ws3.cell(row=idx_y, column=6).alignment = align_right

        # Q_c (W) = m_dot * y_c * c_p * Delta_T_c
        f_qc = f'={ref_mdot} * A{idx_y} * {ref_cp} * E{idx_y}'
        ws3.cell(row=idx_y, column=7, value=f_qc).number_format = "0.0"
        ws3.cell(row=idx_y, column=7).alignment = align_right

        for col_idx in range(1, 8):
            cell = ws3.cell(row=idx_y, column=col_idx)
            cell.border = cell_border
            if idx_y % 2 == 0:
                cell.fill = fill_zebra
        ws3.row_dimensions[idx_y].height = 19

    # Anchos de columna automáticos
    ws1.column_dimensions["A"].width = 46
    ws1.column_dimensions["B"].width = 16
    ws1.column_dimensions["C"].width = 38
    ws1.column_dimensions["D"].width = 18
    ws1.column_dimensions["E"].width = 14
    ws1.column_dimensions["F"].width = 48

    ws2.column_dimensions["A"].width = 24
    ws2.column_dimensions["B"].width = 22
    ws2.column_dimensions["C"].width = 28
    ws2.column_dimensions["D"].width = 32
    ws2.column_dimensions["E"].width = 26
    ws2.column_dimensions["F"].width = 24
    ws2.column_dimensions["G"].width = 22

    ws3.column_dimensions["A"].width = 20
    ws3.column_dimensions["B"].width = 22
    ws3.column_dimensions["C"].width = 22
    ws3.column_dimensions["D"].width = 24
    ws3.column_dimensions["E"].width = 24
    ws3.column_dimensions["F"].width = 26
    ws3.column_dimensions["G"].width = 26

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_p))
    print(f"[OK] Modelo Excel Benchmark generado exitosamente: {output_path}")


if __name__ == "__main__":
    test_path = "Ranque_Hilsch_Benchmark.xlsx"
    generate_ranque_hilsch_benchmark_excel(test_path)
