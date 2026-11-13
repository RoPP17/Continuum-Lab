"""
Continuum Lab // 01 Mecánica de Fluidos
18 Inestabilidad de Saffman-Taylor y Dedos Viscosos en Celda de Hele-Shaw
Exportador de Modelo Matemático Excel Benchmark (.xlsx)

Estándar Profesional xlsx:
  - Fórmulas dinámicas nativas en mayúsculas (SQRT, PI, LN, ROUND, etc.)
  - Cero valores calculados "hardcoded"
  - Paleta Classic Navy (Cabecera #1B365D, Acentos #4A90E2, Filas alternas #F4F7FB)
  - Anchos de columna automáticos con margen de legibilidad
  - Formatos numéricos explícitos (0.00, 0.000, 0.00E+00, etc.)
"""

import os
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.physics.saffman_taylor_sim import SaffmanTaylorSim, SaffmanTaylorParameters


def generate_saffman_taylor_benchmark_excel(output_path: str):
    """
    Genera un libro Excel analítico completo con fórmulas dinámicas para
    la inestabilidad de Saffman-Taylor y flujo de Darcy en celda de Hele-Shaw.
    """
    sim = SaffmanTaylorSim()
    p = sim.p

    wb = openpyxl.Workbook()
    # Pestaña 1: Modelo Físico y Análisis Lineal
    ws1 = wb.active
    ws1.title = "Saffman_Taylor_Model"
    ws1.views.sheetView[0].showGridLines = True

    # Pestaña 2: Espectro de Modos Azimutales
    ws2 = wb.create_sheet(title="Azimuthal_Dispersion")
    ws2.views.sheetView[0].showGridLines = True

    # Pestaña 3: Evolución Temporal
    ws3 = wb.create_sheet(title="Transient_Evolution")
    ws3.views.sheetView[0].showGridLines = True

    # Estilos de Paleta Classic Navy
    font_title = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
    font_section = Font(name="Calibri", size=11, bold=True, color="1B365D")
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_data = Font(name="Calibri", size=10, color="000000")
    font_bold = Font(name="Calibri", size=10, bold=True, color="000000")
    font_notes = Font(name="Calibri", size=9, italic=True, color="555555")

    fill_title = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    fill_header = PatternFill(start_color="2A4D7A", end_color="2A4D7A", fill_type="solid")
    fill_sub_hdr = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
    fill_zebra = PatternFill(start_color="F4F7FB", end_color="F4F7FB", fill_type="solid")
    fill_highlight = PatternFill(start_color="EBF3FA", end_color="EBF3FA", fill_type="solid")

    border_thin_gray = Side(style="thin", color="D3D3D3")
    border_thick_navy = Side(style="medium", color="1B365D")
    border_double_bottom = Side(style="double", color="1B365D")

    cell_border = Border(left=border_thin_gray, right=border_thin_gray, top=border_thin_gray, bottom=border_thin_gray)
    header_border = Border(left=border_thin_gray, right=border_thin_gray, top=border_thick_navy, bottom=border_thick_navy)
    total_border = Border(top=border_thin_gray, bottom=border_double_bottom)

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    # =========================================================================
    # HOJA 1: MODELO FISICO Y PARAMETROS DERIVADOS
    # =========================================================================
    ws1.merge_cells("A1:G1")
    ws1["A1"] = "CONTINUUM LAB // INESTABILIDAD DE SAFFMAN-TAYLOR EN CELDA DE HELE-SHAW"
    ws1["A1"].font = font_title
    ws1["A1"].fill = fill_title
    ws1["A1"].alignment = align_center
    ws1.row_dimensions[1].height = 36

    ws1["A2"] = "Modelo Analítico de Flujo Potencial Darcyano, Salto Capilar Young-Laplace y Bifurcación Dendrítica"
    ws1["A2"].font = font_notes
    ws1["A2"].alignment = align_left

    # Tabla 1: Parámetros del Sistema (Entrada)
    ws1["A4"] = "1. PARÁMETROS GEOMÉTRICOS Y REOLÓGICOS DEL SISTEMA (ENTRADAS)"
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
        ("Espaciamiento entre placas de Hele-Shaw", "b", p.gap_b_mm * 1e-3, "m", "Espesor capilar de la celda de vidrio"),
        ("Radio total de la celda", "R_cell", p.cell_radius_mm * 1e-3, "m", "Radio del disco de confinamiento"),
        ("Radio del puerto central de inyección", "r_0", p.nozzle_radius_mm * 1e-3, "m", "Radio de la boquilla interior"),
        ("Viscosidad del fluido 1 (agua teñida)", "mu_1", p.mu_1_mPa_s * 1e-3, "Pa*s", "Fluido de baja viscosidad (desplazante)"),
        ("Viscosidad del fluido 2 (aceite/glicerina)", "mu_2", p.mu_2_Pa_s, "Pa*s", "Fluido de alta viscosidad (desplazado)"),
        ("Densidad del fluido 1", "rho_1", p.rho_1_kg_m3, "kg/m³", "Densidad fase acuosa"),
        ("Densidad del fluido 2", "rho_2", p.rho_2_kg_m3, "kg/m³", "Densidad fase viscosa"),
        ("Tensión interfacial", "gamma", p.surface_tension_mN_m * 1e-3, "N/m", "Tensión superficial en la interfase"),
        ("Caudal volumétrico de inyección", "Q", p.flow_rate_mL_s * 1e-6, "m³/s", "Inyección central constante"),
        ("Tiempo de referencia para evaluación", "t_ref", 8.0, "s", "Instante intermedio de observación"),
        ("Dimensión fractal teórica", "D_f", p.fractal_dimension_d_f, "-", "Dimensión de Hausdorff-Besicovitch"),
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
                if isinstance(val, float) and val < 0.01:
                    cell.number_format = "0.000000"
                else:
                    cell.number_format = "0.00"
            elif j == 4:
                cell.alignment = align_center
            else:
                cell.alignment = align_left
        ws1.row_dimensions[i].height = 19

    # Tabla 2: Parámetros Hidrodinámicos Derivados (FÓRMULAS DINÁMICAS EXCEL)
    row_t2_start = len(inputs) + 8
    ws1.cell(row=row_t2_start, column=1, value="2. PARÁMETROS HIDRODINÁMICOS Y ADIMENSIONALES DERIVADOS (FÓRMULAS DINÁMICAS)").font = font_section

    headers_t2 = ["Propiedad Hidrodinámica", "Símbolo", "Fórmula Dinámica Excel", "Valor Calculado", "Unidad", "Significado Físico"]
    for col_idx, h in enumerate(headers_t2, start=1):
        c = ws1.cell(row=row_t2_start + 1, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws1.row_dimensions[row_t2_start + 1].height = 22

    # Filas de entrada:
    # C6: b (m)
    # C7: R_cell (m)
    # C8: r_0 (m)
    # C9: mu_1 (Pa*s)
    # C10: mu_2 (Pa*s)
    # C11: rho_1 (kg/m³)
    # C12: rho_2 (kg/m³)
    # C13: gamma (N/m)
    # C14: Q (m³/s)
    # C15: t_ref (s)
    # C16: D_f (-)

    derived_formulas = [
        ("Permeabilidad intrínseca de Hele-Shaw", "k", "=C6^2/12", "m²", "Ley de Darcy: k = b² / 12", "0.00E+00"),
        ("Razón de contraste de viscosidades", "M", "=C10/C9", "-", "M = mu_2 / mu_1 >> 1 (Causa raíz de inestabilidad)", "0.0"),
        ("Radio medio del frente inyectado a t_ref", "R_mean", "=SQRT(C8^2 + (C14*C15)/(PI()*C6))", "m", "Balance de masa: pi*(R² - r_0²)*b = Q*t", "0.0000"),
        ("Velocidad radial media a t_ref", "U_mean", "=C14/(2*PI()*C6*D" + str(row_t2_start + 4) + ")", "m/s", "U(R) = Q / (2*pi*b*R)", "0.0000"),
        ("Número Capilar en el frente", "Ca", "=C10*D" + str(row_t2_start + 5) + "/C13", "-", "Ca = mu_2 * U / gamma", "0.00000"),
        ("Número de onda de corte azimutal", "m_c", "=SQRT(1 + (12*(C10-C9)*D" + str(row_t2_start + 5) + "*(D" + str(row_t2_start + 4) + ")^2)/(C6^2 * C13))", "-", "Modo neutro donde sigma(m_c) = 0", "0.00"),
        ("Modo azimutal de máximo crecimiento", "m*", "=ROUND(D" + str(row_t2_start + 7) + "/SQRT(3), 0)", "-", "m* ≈ m_c / sqrt(3) (Dedos primarios iniciales)", "0"),
        ("Longitud de onda de bifurcación de puntas", "lambda_c", "=2*PI()*C6*SQRT(C13/(12*C10*D" + str(row_t2_start + 5) + "))", "m", "lambda_c = 2*pi*b*sqrt(gamma / (12*mu_2*U))", "0.0000"),
        ("Caída de presión total radial Darcy", "Delta_p", "=(C10*C14/(2*PI()*D" + str(row_t2_start + 2) + "*C6))*LN(C7/C8)", "Pa", "Resistencia viscosa total en la celda", "0.0"),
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
    # HOJA 2: ESPECTRO DE MODOS AZIMUTALES (PATERSON 1981)
    # =========================================================================
    ws2.merge_cells("A1:G1")
    ws2["A1"] = "ESPECTRO DE DISPERSIÓN LINEAL AZIMUTAL // RELACIÓN DE PATERSON (1981)"
    ws2["A1"].font = font_title
    ws2["A1"].fill = fill_title
    ws2["A1"].alignment = align_center
    ws2.row_dimensions[1].height = 36

    ws2["A2"] = "sigma(m) = (U/R)*(m-1)*((M-1)/(M+1)) - [b²*gamma / (12*(mu_1+mu_2)*R³)] * m*(m²-1)"
    ws2["A2"].font = font_notes

    headers_ws2 = [
        "Modo Azimutal (m)",
        "Término Desestabilizante (s⁻¹)",
        "Término Estabilizante (s⁻¹)",
        "Tasa Neta sigma(m) (s⁻¹)",
        "Régimen Dinámico",
        "Clasificación Morfológica",
        "Amplitud Relativa"
    ]
    for col_idx, h in enumerate(headers_ws2, start=1):
        c = ws2.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws2.row_dimensions[4].height = 24

    # Referencias en Saffman_Taylor_Model:
    # b: Saffman_Taylor_Model!$C$6
    # mu_1: Saffman_Taylor_Model!$C$9
    # mu_2: Saffman_Taylor_Model!$C$10
    # gamma: Saffman_Taylor_Model!$C$13
    # Q: Saffman_Taylor_Model!$C$14
    # R_mean: Saffman_Taylor_Model!$D$21 (or dynamic cell)
    # U_mean: Saffman_Taylor_Model!$D$22
    ref_b = "Saffman_Taylor_Model!$C$6"
    ref_mu1 = "Saffman_Taylor_Model!$C$9"
    ref_mu2 = "Saffman_Taylor_Model!$C$10"
    ref_gamma = "Saffman_Taylor_Model!$C$13"
    ref_r = f"Saffman_Taylor_Model!$D${row_t2_start + 4}"
    ref_u = f"Saffman_Taylor_Model!$D${row_t2_start + 5}"

    for m in range(1, 31):
        row_idx = 4 + m
        ws2.cell(row=row_idx, column=1, value=m).font = font_bold
        ws2.cell(row=row_idx, column=1).alignment = align_center

        # Desestabilizante: (U/R)*(m-1)*((mu_2-mu_1)/(mu_1+mu_2))
        f_destab = f"=({ref_u}/{ref_r})*(A{row_idx}-1)*(({ref_mu2}-{ref_mu1})/({ref_mu1}+{ref_mu2}))"
        # Estabilizante: (b^2 * gamma / (12*(mu_1+mu_2)*R^3)) * m * (m^2 - 1)
        f_stab = f"=({ref_b}^2 * {ref_gamma} / (12*({ref_mu1}+{ref_mu2})*{ref_r}^3)) * A{row_idx} * (A{row_idx}^2 - 1)"
        # Tasa Neta: B - C
        f_net = f"=B{row_idx}-C{row_idx}"
        # Régimen
        f_reg = f'=IF(D{row_idx}>0, "INESTABLE (Crece)", IF(D{row_idx}=0, "NEUTRO", "ESTABLE (Amortiguado)"))'
        # Clasificación
        f_clas = f'=IF(A{row_idx}=1, "Traslación Pura", IF(D{row_idx}>0, IF(A{row_idx}<=10, "Dedo Primario", "Ramificación Fina"), "Amortiguado Capilar"))'
        # Amplitud relativa
        f_amp = f"=MAX(0, D{row_idx})"

        ws2.cell(row=row_idx, column=2, value=f_destab).number_format = "0.0000"
        ws2.cell(row=row_idx, column=3, value=f_stab).number_format = "0.0000"
        c_net = ws2.cell(row=row_idx, column=4, value=f_net)
        c_net.number_format = "0.0000"
        c_net.font = font_bold
        if m in [7, 8, 9]:
            c_net.fill = fill_highlight

        ws2.cell(row=row_idx, column=5, value=f_reg).alignment = align_center
        ws2.cell(row=row_idx, column=6, value=f_clas).alignment = align_left
        ws2.cell(row=row_idx, column=7, value=f_amp).number_format = "0.0000"

        for col_idx in range(1, 8):
            cell = ws2.cell(row=row_idx, column=col_idx)
            cell.border = cell_border
            if m % 2 == 0 and m not in [7, 8, 9]:
                cell.fill = fill_zebra
        ws2.row_dimensions[row_idx].height = 19

    # =========================================================================
    # HOJA 3: EVOLUCION TEMPORAL Y BIFURCACION DENDRITICA
    # =========================================================================
    ws3.merge_cells("A1:G1")
    ws3["A1"] = "TRAYECTORIA TEMPORAL DE AVANCE, RAMIFICACIÓN Y ESCALA FRACTAL"
    ws3["A1"].font = font_title
    ws3["A1"].fill = fill_title
    ws3["A1"].alignment = align_center
    ws3.row_dimensions[1].height = 36

    ws3["A2"] = "Evaluación paso a paso de 0 a 16 segundos con fórmulas analíticas continuas"
    ws3["A2"].font = font_notes

    headers_ws3 = [
        "Tiempo t (s)",
        "Radio Medio R(t) (mm)",
        "Velocidad Frontal U(t) (mm/s)",
        "Número Capilar Ca(t)",
        "Modo Dominante m*(t)",
        "Longitud Tip-Split lambda_c (mm)",
        "Fase de Formación Morfológica"
    ]
    for col_idx, h in enumerate(headers_ws3, start=1):
        c = ws3.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = fill_header
        c.alignment = align_center
        c.border = header_border
    ws3.row_dimensions[4].height = 24

    times = [0.5 * k for k in range(0, 33)]  # 0.0 to 16.0 s
    ref_r0 = "Saffman_Taylor_Model!$C$8"
    ref_q = "Saffman_Taylor_Model!$C$14"

    for idx, t_val in enumerate(times, start=5):
        ws3.cell(row=idx, column=1, value=t_val).number_format = "0.0"
        ws3.cell(row=idx, column=1).alignment = align_center
        ws3.cell(row=idx, column=1).font = font_bold

        # Radio R(t) [mm] = 1000 * SQRT(r_0^2 + (Q*t)/(PI*b))
        f_rt = f"=1000 * SQRT({ref_r0}^2 + ({ref_q}*A{idx})/(PI()*{ref_b}))"
        # Velocidad U(t) [mm/s] = 1000 * (Q / (2*PI*b*(R(t)/1000)))
        f_ut = f"=1000 * ({ref_q} / (2*PI()*{ref_b}*(B{idx}/1000)))"
        # Ca(t) = mu_2 * (U(t)/1000) / gamma
        f_ca = f"={ref_mu2} * (C{idx}/1000) / {ref_gamma}"
        # Modo m* = ROUND(SQRT(1 + (12*(mu_2-mu_1)*(C{idx}/1000)*(B{idx}/1000)^2)/(b^2 * gamma)) / SQRT(3), 0)
        f_mstar = f"=ROUND(SQRT(1 + (12*({ref_mu2}-{ref_mu1})*(C{idx}/1000)*(B{idx}/1000)^2)/({ref_b}^2 * {ref_gamma})) / SQRT(3), 0)"
        # lambda_c [mm] = 1000 * (2*PI*b * SQRT(gamma / (12*mu_2*(C{idx}/1000))))
        f_lc = f"=1000 * (2*PI()*{ref_b} * SQRT({ref_gamma} / (12*{ref_mu2}*(C{idx}/1000))))"
        # Fase
        f_phase = f'=IF(A{idx}<=3.5, "Inyección & Perturbación Inicial", IF(A{idx}<=8.5, "Elongación de Dedos (Saffman-Taylor)", IF(A{idx}<=13.0, "Tip-Splitting & Apantallamiento", "Árbol Fractal Dendrítico")))'

        ws3.cell(row=idx, column=2, value=f_rt).number_format = "0.00"
        ws3.cell(row=idx, column=3, value=f_ut).number_format = "0.00"
        ws3.cell(row=idx, column=4, value=f_ca).number_format = "0.00000"
        ws3.cell(row=idx, column=5, value=f_mstar).number_format = "0"
        ws3.cell(row=idx, column=5).alignment = align_center
        ws3.cell(row=idx, column=6, value=f_lc).number_format = "0.00"
        ws3.cell(row=idx, column=7, value=f_phase).alignment = align_left

        for col_idx in range(1, 8):
            cell = ws3.cell(row=idx, column=col_idx)
            cell.border = cell_border
            if idx % 2 == 0:
                cell.fill = fill_zebra
        ws3.row_dimensions[idx].height = 19

    # Ajuste automático de anchos de columna en las 3 hojas
    for ws in [ws1, ws2, ws3]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val = cell.value
                if val is not None:
                    s_val = str(val)
                    if not s_val.startswith("="):
                        max_len = max(max_len, len(s_val))
                    else:
                        max_len = max(max_len, 12)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # Anchos específicos optimizados
    ws1.column_dimensions["A"].width = 46
    ws1.column_dimensions["B"].width = 14
    ws1.column_dimensions["C"].width = 38
    ws1.column_dimensions["D"].width = 18
    ws1.column_dimensions["E"].width = 12
    ws1.column_dimensions["F"].width = 46

    ws2.column_dimensions["A"].width = 18
    ws2.column_dimensions["B"].width = 30
    ws2.column_dimensions["C"].width = 28
    ws2.column_dimensions["D"].width = 24
    ws2.column_dimensions["E"].width = 24
    ws2.column_dimensions["F"].width = 26
    ws2.column_dimensions["G"].width = 20

    ws3.column_dimensions["A"].width = 16
    ws3.column_dimensions["B"].width = 22
    ws3.column_dimensions["C"].width = 28
    ws3.column_dimensions["D"].width = 22
    ws3.column_dimensions["E"].width = 22
    ws3.column_dimensions["F"].width = 28
    ws3.column_dimensions["G"].width = 36

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_p))
    print(f"[OK] Modelo Excel Benchmark generado exitosamente: {output_path}")


if __name__ == "__main__":
    test_path = "Saffman_Taylor_Benchmark.xlsx"
    generate_saffman_taylor_benchmark_excel(test_path)
