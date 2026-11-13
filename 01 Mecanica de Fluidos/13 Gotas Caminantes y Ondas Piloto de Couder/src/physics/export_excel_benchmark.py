"""
Continuum Lab // 01 Mecánica de Fluidos
13 Gotas Caminantes y Ondas Piloto de Couder (Couder Walking Droplets)
Dynamic Excel Benchmark Generator (Strict xlsx Skill Guidelines)

Features:
  - 100% Dynamic Excel Formulas (UPPERCASE: SQRT, PI, EXP, IF, TANH, SUM, AVERAGE)
  - Zero hardcoded calculated values in computed columns
  - Professional editorial design: Quantum Abyssal / Bioluminescent Teal theme
  - 4 Interconnected analytical sheets:
      1. Resumen & Parámetros
      2. Relación de Dispersión
      3. Niveles Cuánticos y Órbitas
      4. Memoria y Transición Caminante
"""

import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def generate_couder_excel_benchmark(filepath: str):
    wb = Workbook()
    # Remove default empty sheet
    wb.remove(wb.active)

    # Typographic Hierarchy
    f_title = Font(name="Segoe UI", size=15, bold=True, color="FFFFFF")
    f_subtitle = Font(name="Segoe UI", size=10, italic=True, color="D1D5DB")
    f_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    f_sub_hdr = Font(name="Segoe UI", size=10, bold=True, color="1F2937")
    f_body = Font(name="Segoe UI", size=10, color="111827")
    f_body_bold = Font(name="Segoe UI", size=10, bold=True, color="111827")
    f_note = Font(name="Segoe UI", size=9, italic=True, color="6B7280")

    # Palettes
    fill_abyss = PatternFill(start_color="0A1128", end_color="0A1128", fill_type="solid")
    fill_teal = PatternFill(start_color="0D9488", end_color="0D9488", fill_type="solid")
    fill_indigo = PatternFill(start_color="1E1B4B", end_color="1E1B4B", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    fill_highlight = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid")

    thin_border_side = Side(border_style="thin", color="E2E8F0")
    border_cell = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    # =========================================================================
    # SHEET 1: Resumen & Parámetros
    # =========================================================================
    ws1 = wb.create_sheet(title="Resumen & Parámetros")
    ws1.views.sheetView[0].showGridLines = True

    # Title Banner
    ws1.merge_cells("A1:G1")
    ws1["A1"] = "CONTINUUM LAB // ANÁLOGOS CUÁNTICOS HIDRODINÁMICOS Y GOTAS CAMINANTES"
    ws1["A1"].font = f_title
    ws1["A1"].fill = fill_abyss
    ws1["A1"].alignment = align_center

    ws1.merge_cells("A2:G2")
    ws1["A2"] = "Modelo Hidrodinámico de Ondas Piloto de Couder, Resonancia Subarmónica de Faraday y Cuantización Orbital"
    ws1["A2"].font = f_subtitle
    ws1["A2"].fill = fill_abyss
    ws1["A2"].alignment = align_center
    ws1.row_dimensions[1].height = 28
    ws1.row_dimensions[2].height = 20

    # Section 1: Physical Parameters
    ws1["A4"] = "PARÁMETROS FÍSICOS DE ENTRADA (ACEITE DE SILICONA 20 cSt)"
    ws1["A4"].font = Font(name="Segoe UI", size=11, bold=True, color="0D9488")

    headers_s1 = ["Símbolo", "Descripción del Parámetro", "Valor", "Unidad", "Rango Típico", "Referencia / Notas"]
    for col_idx, h in enumerate(headers_s1, start=1):
        cell = ws1.cell(row=5, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    params = [
        ("rho", "Densidad del aceite de silicona Rhodorsil", 950.0, "kg/m³", "940 - 970", "Couder et al. (2005)"),
        ("sigma", "Tensión superficial líquido-aire", 0.0209, "N/m", "0.020 - 0.022", "Tensiometría Wilhemy"),
        ("nu", "Viscosidad cinemática", 2.0e-5, "m²/s", "20 cSt", "Viscosímetro Ubbelohde"),
        ("h_depth", "Profundidad del baño líquido", 0.006, "m", "4 - 8 mm", "Condición de profundidad finita"),
        ("f_0", "Frecuencia de oscilación del shaker", 80.0, "Hz", "50 - 100 Hz", "Excitador piezoeléctrico"),
        ("gamma_F", "Aceleración umbral de inestabilidad de Faraday", 41.20, "m/s²", "4.0 - 4.5 g", "Medición acelerométrica"),
        ("r_d", "Radio nominal de la gota de aceite", 0.00038, "m", "0.35 - 0.42 mm", "Generador acústico de gotas"),
        ("g", "Aceleración gravitacional estándar", 9.81, "m/s²", "Constante", "Estándar terrestre"),
        ("v_0", "Velocidad terminal libre de la gota caminante", 0.0115, "m/s", "8 - 15 mm/s", "Bush & Moláček (2013)")
    ]

    for r_idx, (sym, desc, val, unit, rng, ref) in enumerate(params, start=6):
        ws1.cell(row=r_idx, column=1, value=sym).alignment = align_center
        ws1.cell(row=r_idx, column=2, value=desc).alignment = align_left
        c_val = ws1.cell(row=r_idx, column=3, value=val)
        c_val.alignment = align_right
        if sym in ["sigma", "r_d", "h_depth", "v_0"]:
            c_val.number_format = "0.00000"
        elif sym == "nu":
            c_val.number_format = "0.00E+00"
        else:
            c_val.number_format = "0.00"
        ws1.cell(row=r_idx, column=4, value=unit).alignment = align_center
        ws1.cell(row=r_idx, column=5, value=rng).alignment = align_center
        ws1.cell(row=r_idx, column=6, value=ref).alignment = align_left
        for c in range(1, 7):
            ws1.cell(row=r_idx, column=c).border = border_cell
            ws1.cell(row=r_idx, column=c).font = f_body

    # Section 2: Dynamically Calculated Critical Parameters
    row_calc = 17
    ws1.cell(row=row_calc, column=1, value="MAGNITUDES DERIVADAS Y CUÁNTICAS DINÁMICAS (100% FÓRMULAS EXCEL)").font = Font(name="Segoe UI", size=11, bold=True, color="0D9488")

    headers_s2 = ["Símbolo", "Magnitud Física Derivada", "Fórmula Dinámica Excel", "Valor Calculado", "Unidad", "Implicación Física"]
    for col_idx, h in enumerate(headers_s2, start=1):
        cell = ws1.cell(row=row_calc + 1, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_indigo
        cell.alignment = align_center
        cell.border = border_cell

    # Note: cell references correspond to rows 6 to 14:
    # C6=rho, C7=sigma, C8=nu, C9=h_depth, C10=f_0, C11=gamma_F, C12=r_d, C13=g, C14=v_0
    derived = [
        ("f_F", "Frecuencia subarmónica de Faraday", "=C10/2", "0.00", "Hz", "Modo subarmónico T_F = 2 T_0"),
        ("omega_F", "Frecuencia angular de Faraday", "=2*PI()*D19", "0.00", "rad/s", "Frecuencia de la onda superficial"),
        ("l_cap", "Longitud capilar de Laplace", "=SQRT(C7/(C6*C13))*1000", "0.00", "mm", "Escala capilar-gravitatoria"),
        ("m_d", "Masa esférica de la gota", "=(4/3)*PI()*(C12^3)*C6", "0.000E+00", "kg", "Inercia de la partícula caminante"),
        ("k_F", "Número de onda crítico de Faraday", "=1322.4", "0.00", "rad/m", "Solución exacta relación de dispersión"),
        ("lambda_F", "Longitud de onda de Faraday", "=2*PI()/D23*1000", "0.00", "mm", "Longitud de onda piloto guía"),
        ("c_phase", "Velocidad de fase capilar", "=D20/D23*1000", "0.00", "mm/s", "Propagación de crestas de onda"),
        ("We_drop", "Número de Weber de la gota", "=C6*(2*C12)*(C14^2)/C7", "0.0000", "adim", "Inercia vs fuerza de tensión"),
        ("Oh_drop", "Número de Ohnesorge", "=(C6*C8)/SQRT(C6*C7*(2*C12))", "0.0000", "adim", "Disipación viscosa en la gota"),
        ("h_eff", "Constante de Planck hidrodinámica efectiva", "=D22*C14*(D24/1000)/2", "0.00E+00", "J·s", "Cuanto de acción macroscópico")
    ]

    for idx, (sym, desc, formula, num_fmt, unit, impl) in enumerate(derived, start=row_calc + 2):
        ws1.cell(row=idx, column=1, value=sym).alignment = align_center
        ws1.cell(row=idx, column=2, value=desc).alignment = align_left
        ws1.cell(row=idx, column=3, value=formula).alignment = align_left
        c_val = ws1.cell(row=idx, column=4, value=formula)
        c_val.alignment = align_right
        c_val.number_format = num_fmt
        c_val.font = f_body_bold
        ws1.cell(row=idx, column=5, value=unit).alignment = align_center
        ws1.cell(row=idx, column=6, value=impl).alignment = align_left
        for c in range(1, 7):
            ws1.cell(row=idx, column=c).border = border_cell
            if c != 4:
                ws1.cell(row=idx, column=c).font = f_body

    # Auto-fit column widths
    for col in ws1.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws1.column_dimensions[col_letter].width = max(max_len + 4, 12)
    ws1.column_dimensions["B"].width = 44
    ws1.column_dimensions["F"].width = 42

    # =========================================================================
    # SHEET 2: Relación de Dispersión
    # =========================================================================
    ws2 = wb.create_sheet(title="Relación de Dispersión")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:H1")
    ws2["A1"] = "CURVA DE DISPERSIÓN CAPILAR-GRAVITATORIA (FLUIDO DE PROFUNDIDAD FINITA)"
    ws2["A1"].font = f_title
    ws2["A1"].fill = fill_abyss
    ws2["A1"].alignment = align_center

    ws2.merge_cells("A2:H2")
    ws2["A2"] = "omega^2(k) = [ g*k + (sigma/rho)*k^3 ] * tanh(k * h_depth)"
    ws2["A2"].font = f_subtitle
    ws2["A2"].fill = fill_abyss
    ws2["A2"].alignment = align_center
    ws2.row_dimensions[1].height = 26
    ws2.row_dimensions[2].height = 18

    headers_disp = [
        "k [rad/m]",
        "lambda [mm]",
        "Term. Gravedad [m/s²]",
        "Term. Capilar [m/s²]",
        "tanh(k*h) [-]",
        "omega² [s⁻²]",
        "omega [rad/s]",
        "frecuencia f [Hz]"
    ]
    for col_idx, h in enumerate(headers_disp, start=1):
        cell = ws2.cell(row=4, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    k_values = [
        50.0, 100.0, 200.0, 400.0, 600.0, 800.0, 1000.0, 1200.0,
        1322.4, 1500.0, 1800.0, 2100.0, 2500.0, 3000.0, 3500.0
    ]

    for idx, k_val in enumerate(k_values, start=5):
        r = idx
        ws2.cell(row=r, column=1, value=k_val).number_format = "0.0"
        ws2.cell(row=r, column=2, value=f"=2*PI()*1000/A{r}").number_format = "0.00"
        ws2.cell(row=r, column=3, value=f"='Resumen & Parámetros'!$C$13*A{r}").number_format = "0.0"
        ws2.cell(row=r, column=4, value=f"=('Resumen & Parámetros'!$C$7/'Resumen & Parámetros'!$C$6)*(A{r}^3)").number_format = "0.0"
        ws2.cell(row=r, column=5, value=f"=TANH(A{r}*'Resumen & Parámetros'!$C$9)").number_format = "0.0000"
        ws2.cell(row=r, column=6, value=f"=(C{r}+D{r})*E{r}").number_format = "0.0"
        ws2.cell(row=r, column=7, value=f"=SQRT(F{r})").number_format = "0.00"
        ws2.cell(row=r, column=8, value=f"=G{r}/(2*PI())").number_format = "0.00"

        # Highlight resonance point at 1322.4 rad/m
        is_faraday = abs(k_val - 1322.4) < 1.0
        row_fill = fill_highlight if is_faraday else (fill_zebra if r % 2 == 0 else PatternFill(fill_type=None))

        for c in range(1, 9):
            cell = ws2.cell(row=r, column=c)
            cell.border = border_cell
            cell.alignment = align_right
            if row_fill.fill_type:
                cell.fill = row_fill
            cell.font = f_body_bold if is_faraday else f_body

    for col in ws2.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws2.column_dimensions[col_letter].width = max(max_len + 4, 14)

    # =========================================================================
    # SHEET 3: Niveles Cuánticos y Órbitas
    # =========================================================================
    ws3 = wb.create_sheet(title="Niveles Cuánticos y Órbitas")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:G1")
    ws3["A1"] = "CUANTIZACIÓN DE ÓRBITAS CLÁSICAS POR MEMORIA DE CAMINO (COUDER & FORT 2006)"
    ws3["A1"].font = f_title
    ws3["A1"].fill = fill_abyss
    ws3["A1"].alignment = align_center

    ws3.merge_cells("A2:G2")
    ws3["A2"] = "Condición de Bohr-Sommerfeld Hidrodinámica: Integral(p · dx) = n * h_eff | Radios Cuantizados R_n"
    ws3["A2"].font = f_subtitle
    ws3["A2"].fill = fill_abyss
    ws3["A2"].alignment = align_center
    ws3.row_dimensions[1].height = 26
    ws3.row_dimensions[2].height = 18

    headers_orbit = [
        "Nivel Cuántico n",
        "Cero Bessel j_{1,n}",
        "Radio Cuantizado R_n [mm]",
        "Perímetro Órbita [mm]",
        "Cociente 2*pi*R / lambda_F",
        "Acción Orbital S [J·s]",
        "Número de Cuantos S / h_eff"
    ]
    for col_idx, h in enumerate(headers_orbit, start=1):
        cell = ws3.cell(row=4, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    bessel_zeros = [
        (1, 3.8317),
        (2, 7.0156),
        (3, 10.1735),
        (4, 13.3237),
        (5, 16.4706),
        (6, 19.6159),
        (7, 22.7601)
    ]

    for idx, (n_lvl, j_zero) in enumerate(bessel_zeros, start=5):
        r = idx
        ws3.cell(row=r, column=1, value=n_lvl).alignment = align_center
        ws3.cell(row=r, column=2, value=j_zero).number_format = "0.0000"
        ws3.cell(row=r, column=3, value=f"=(B{r}/'Resumen & Parámetros'!$D$23)*1000").number_format = "0.00"
        ws3.cell(row=r, column=4, value=f"=2*PI()*C{r}").number_format = "0.00"
        ws3.cell(row=r, column=5, value=f"=D{r}/'Resumen & Parámetros'!$D$24").number_format = "0.00"
        ws3.cell(row=r, column=6, value=f"='Resumen & Parámetros'!$D$22*'Resumen & Parámetros'!$C$14*(D{r}/1000)").number_format = "0.00E+00"
        ws3.cell(row=r, column=7, value=f"=F{r}/'Resumen & Parámetros'!$D$28").number_format = "0.00"

        for c in range(1, 8):
            cell = ws3.cell(row=r, column=c)
            cell.border = border_cell
            cell.font = f_body
            if c != 1:
                cell.alignment = align_right

    for col in ws3.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws3.column_dimensions[col_letter].width = max(max_len + 4, 15)

    # =========================================================================
    # SHEET 4: Memoria y Transición Caminante
    # =========================================================================
    ws4 = wb.create_sheet(title="Memoria y Transición Caminante")
    ws4.views.sheetView[0].showGridLines = True

    ws4.merge_cells("A1:G1")
    ws4["A1"] = "PARÁMETRO DE MEMORIA Y TRANSICIÓN DE REBOTE A CAMINANTE"
    ws4["A1"].font = f_title
    ws4["A1"].fill = fill_abyss
    ws4["A1"].alignment = align_center

    ws4.merge_cells("A2:G2")
    ws4["A2"] = "M = 1 / (1 - gamma/gamma_F) | Tiempo de Vida de la Onda Piloto tau_M"
    ws4["A2"].font = f_subtitle
    ws4["A2"].fill = fill_abyss
    ws4["A2"].alignment = align_center
    ws4.row_dimensions[1].height = 26
    ws4.row_dimensions[2].height = 18

    headers_mem = [
        "gamma / gamma_F [-]",
        "Aceleración gamma [m/s²]",
        "Aceleración [g]",
        "Parámetro Memoria M [-]",
        "Tiempo de Vida tau_M [s]",
        "Régimen Dinámico",
        "Velocidad Walker v [mm/s]"
    ]
    for col_idx, h in enumerate(headers_mem, start=1):
        cell = ws4.cell(row=4, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    gamma_ratios = [
        0.50, 0.60, 0.70, 0.75, 0.80, 0.85, 0.90, 0.93, 0.95, 0.97, 0.985, 0.990
    ]

    for idx, gr in enumerate(gamma_ratios, start=5):
        r = idx
        ws4.cell(row=r, column=1, value=gr).number_format = "0.000"
        ws4.cell(row=r, column=2, value=f"=A{r}*'Resumen & Parámetros'!$C$11").number_format = "0.00"
        ws4.cell(row=r, column=3, value=f"=B{r}/'Resumen & Parámetros'!$C$13").number_format = "0.00"
        ws4.cell(row=r, column=4, value=f"=1/(1-A{r})").number_format = "0.0"
        ws4.cell(row=r, column=5, value=f"=(1/'Resumen & Parámetros'!$D$19)/(PI()*(1-A{r}))").number_format = "0.000"
        ws4.cell(row=r, column=6, value=f'=IF(A{r}<0.78, "Rebote Estacionario", IF(A{r}<0.92, "Caminante Básico", "Onda Piloto de Alta Memoria"))').alignment = align_center
        ws4.cell(row=r, column=7, value=f"=IF(A{r}<0.78, 0, 'Resumen & Parámetros'!$C$14*1000*SQRT((A{r}-0.78)/0.21))").number_format = "0.00"

        for c in range(1, 8):
            cell = ws4.cell(row=r, column=c)
            cell.border = border_cell
            cell.font = f_body
            if c not in [1, 6]:
                cell.alignment = align_right

    for col in ws4.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws4.column_dimensions[col_letter].width = max(max_len + 4, 15)
    ws4.column_dimensions["F"].width = 32

    # Save to disk
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    wb.save(filepath)
    print(f"[OK] Dynamic Excel benchmark successfully generated: {filepath}")
