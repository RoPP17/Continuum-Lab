"""
Continuum Lab - 01 Mecánica de Fluidos // 12 Inestabilidad de Rosensweig y Ferrofluidos
Dynamic Excel Benchmark Generator (Strict xlsx Skill Guidelines)

Features:
  - 100% Dynamic Excel Formulas (UPPERCASE: SQRT, PI, EXP, IF, SUM, AVERAGE)
  - Zero hardcoded calculated values
  - Professional editorial design: Dark Navy / Teal theme
  - 4 Interconnected analytical sheets:
      1. Resumen & Parámetros
      2. Curva de Dispersión
      3. Bifurcación y Altura de Picos
      4. Comparativa de Ferrofluidos
"""

import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def generate_rosensweig_excel_benchmark(filepath: str):
    wb = Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    f_title = Font(name="Segoe UI", size=15, bold=True, color="FFFFFF")
    f_subtitle = Font(name="Segoe UI", size=10, italic=True, color="D1D5DB")
    f_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    f_sub_hdr = Font(name="Segoe UI", size=10, bold=True, color="1F2937")
    f_body = Font(name="Segoe UI", size=10, color="111827")
    f_body_bold = Font(name="Segoe UI", size=10, bold=True, color="111827")
    f_note = Font(name="Segoe UI", size=9, italic=True, color="6B7280")

    fill_navy = PatternFill(start_color="0A192F", end_color="0A192F", fill_type="solid")
    fill_teal = PatternFill(start_color="0D9488", end_color="0D9488", fill_type="solid")
    fill_hdr_dark = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    fill_highlight = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid")

    thin_border_side = Side(border_style="thin", color="E2E8F0")
    border_cell = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
    thick_bottom = Border(bottom=Side(border_style="medium", color="0D9488"))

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
    ws1["A1"] = "CONTINUUM LAB // INESTABILIDAD DE ROSENSWEIG Y FERROFLUIDOS"
    ws1["A1"].font = f_title
    ws1["A1"].fill = fill_navy
    ws1["A1"].alignment = align_center

    ws1.merge_cells("A2:G2")
    ws1["A2"] = "Modelo Analítico de Bifurcación Magnetohidrodinámica, Longitud de Onda Capilar y Campo Crítico Bc"
    ws1["A2"].font = f_subtitle
    ws1["A2"].fill = fill_navy
    ws1["A2"].alignment = align_center
    ws1.row_dimensions[1].height = 28
    ws1.row_dimensions[2].height = 20

    # Section 1: Propiedades Físicas de Entrada
    ws1["A4"] = "PARÁMETROS FÍSICOS Y CONSTANTES DE ENTRADA"
    ws1["A4"].font = Font(name="Segoe UI", size=11, bold=True, color="0D9488")
    
    headers_s1 = ["Símbolo", "Descripción del Parámetro", "Valor", "Unidad", "Rango Típico", "Referencia / Notas"]
    for col_idx, h in enumerate(headers_s1, start=1):
        cell = ws1.cell(row=5, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    params = [
        ("rho", "Densidad del ferrofluido base keroseno", 1220.0, "kg/m³", "1100 - 1400", "Rosensweig (1985)"),
        ("gamma", "Tensión superficial líquido-aire", 0.028, "N/m", "0.024 - 0.035", "Tensiometría Wilhemy"),
        ("mu_visc", "Viscosidad dinámica", 0.0065, "Pa·s", "0.005 - 0.015", "Reometría rotacional"),
        ("chi", "Susceptibilidad magnética inicial", 1.85, "adim", "1.0 - 3.5", "Magnetometría SQUID"),
        ("g", "Aceleración de la gravedad", 9.81, "m/s²", "Constante", "Estándar terrestre"),
        ("mu_0", "Permeabilidad magnética del vacío", 1.256637e-6, "T·m/A", "4·π·10⁻⁷", "Constante CODATA"),
        ("R_pool", "Radio del contenedor / crisol", 0.038, "m", "0.02 - 0.05", "Crisol antimagnético")
    ]

    for r_idx, (sym, desc, val, unit, rng, ref) in enumerate(params, start=6):
        ws1.cell(row=r_idx, column=1, value=sym).alignment = align_center
        ws1.cell(row=r_idx, column=2, value=desc).alignment = align_left
        c_val = ws1.cell(row=r_idx, column=3, value=val)
        c_val.alignment = align_right
        if sym == "mu_0":
            c_val.number_format = "0.000000E+00"
        elif sym in ["gamma", "mu_visc"]:
            c_val.number_format = "0.0000"
        else:
            c_val.number_format = "0.00"
        ws1.cell(row=r_idx, column=4, value=unit).alignment = align_center
        ws1.cell(row=r_idx, column=5, value=rng).alignment = align_center
        ws1.cell(row=r_idx, column=6, value=ref).alignment = align_left
        for c in range(1, 7):
            ws1.cell(row=r_idx, column=c).border = border_cell
            ws1.cell(row=r_idx, column=c).font = f_body

    # Section 2: Magnitudes Críticas Calculadas Dinámicamente
    row_calc = 15
    ws1.cell(row=row_calc, column=1, value="MAGNITUDES DERIVADAS Y UMBRAL CRÍTICO DE ROSENSWEIG (1967)").font = Font(name="Segoe UI", size=11, bold=True, color="0D9488")
    
    headers_s2 = ["Símbolo", "Magnitud Física Derivada", "Fórmula Dinámica Excel", "Valor Calculado", "Unidad", "Implicación Física"]
    for col_idx, h in enumerate(headers_s2, start=1):
        cell = ws1.cell(row=row_calc + 1, column=col_idx, value=h)
        cell.font = f_header
        cell.fill = fill_hdr_dark
        cell.alignment = align_center
        cell.border = border_cell

    derived = [
        ("mu_r", "Permeabilidad magnética relativa", "=1+C9", "adim", "Respuesta dieléctrico-magnética"),
        ("l_cap", "Longitud capilar del ferrofluido", "=SQRT(C7/(C6*C10))", "m", "Balance entre tensión superficial y gravedad"),
        ("k_c", "Número de onda crítico de bifurcación", "=1/D18", "rad/m", "Modo espacial de máxima inestabilidad"),
        ("lambda_c", "Longitud de onda crítica del patrón", "=2*PI()/D19", "m", "Espaciamiento hexagonal entre picos"),
        ("lambda_c_mm", "Espaciamiento de picos en milímetros", "=D20*1000", "mm", "Separación geométrica observada"),
        ("B_c", "Campo magnético crítico normal Bc", "=(D17/C9)*SQRT(2*C11*(1+1/D17)*SQRT(C6*C10*C7))", "T", "Umbral exacto de Cowley-Rosensweig"),
        ("B_c_mT", "Campo crítico en miliTeslas", "=D22*1000", "mT", "Límite donde la superficie plana se destruye"),
        ("H_c", "Intensidad de campo magnético crítico", "=D22/(C11*D17)", "A/m", "Excitación del solenoide requerida"),
        ("M_c", "Magnetización crítica en la superficie", "=C9*D24", "A/m", "Alineamiento dipolo-ferromagnético"),
        ("N_spikes_est", "Número estimado de picos en el crisol", "=ROUND(PI()*(C12^2)/(D20^2*SQRT(3)/2), 0)", "picos", "Empaquetamiento hexagonal regular")
    ]

    for idx, (sym, desc, form, unit, note) in enumerate(derived, start=row_calc + 2):
        ws1.cell(row=idx, column=1, value=sym).alignment = align_center
        ws1.cell(row=idx, column=2, value=desc).alignment = align_left
        ws1.cell(row=idx, column=3, value=form).alignment = align_left
        c_val = ws1.cell(row=idx, column=4, value=form)
        c_val.alignment = align_right
        c_val.font = f_body_bold
        c_val.fill = fill_highlight
        if "T" in unit:
            c_val.number_format = "0.0000"
        elif "mm" in unit or "A/m" in unit:
            c_val.number_format = "0.00"
        elif "m" in unit:
            c_val.number_format = "0.00000"
        else:
            c_val.number_format = "0.00"

        ws1.cell(row=idx, column=5, value=unit).alignment = align_center
        ws1.cell(row=idx, column=6, value=note).alignment = align_left
        for c in range(1, 7):
            ws1.cell(row=idx, column=c).border = border_cell
            if c != 4:
                ws1.cell(row=idx, column=c).font = f_body

    # =========================================================================
    # SHEET 2: Curva de Dispersión
    # =========================================================================
    ws2 = wb.create_sheet(title="Curva de Dispersión")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:G1")
    ws2["A1"] = "RELACIÓN DE DISPERSIÓN DE COWLEY & ROSENSWEIG (1967)"
    ws2["A1"].font = f_title
    ws2["A1"].fill = fill_navy
    ws2["A1"].alignment = align_center

    ws2.merge_cells("A2:G2")
    ws2["A2"] = "Fórmula: ω²(k) = g·k + (γ/ρ)·k³ - [μ₀·M² / (ρ·(1 + 1/μ_r))]·k² | Inestable cuando ω² < 0"
    ws2["A2"].font = f_subtitle
    ws2["A2"].fill = fill_navy
    ws2["A2"].alignment = align_center
    ws2.row_dimensions[1].height = 26
    ws2.row_dimensions[2].height = 20

    headers_ws2 = [
        "k (rad/m)",
        "λ = 2π/k (mm)",
        "ω² (B = 0.6 Bc) [Subcrítico]",
        "ω² (B = 1.0 Bc) [Crítico]",
        "ω² (B = 1.4 Bc) [Supercrítico]",
        "Tasa de Crecimiento σ (1/s)",
        "Estado del Modo"
    ]
    for c_idx, h in enumerate(headers_ws2, start=1):
        cell = ws2.cell(row=4, column=c_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    # Populate 30 wavenumber steps from 100 to 1800 rad/m
    k_vals = [100.0 + i * 55.0 for i in range(30)]
    for r_idx, kv in enumerate(k_vals, start=5):
        # A: k
        ws2.cell(row=r_idx, column=1, value=kv).number_format = "0.0"
        # B: lambda (mm) = (2 * PI / k) * 1000
        ws2.cell(row=r_idx, column=2, value=f"=2*PI()/A{r_idx}*1000").number_format = "0.00"
        
        # C: omega^2 for B = 0.6 * Bc
        # M = (chi / mu_r) * (B / mu_0)
        # Mag_term = (mu_0 * M^2) / (rho * (1 + 1/mu_r))
        form_c = (
            f"='Resumen & Parámetros'!$C$10*A{r_idx} + ('Resumen & Parámetros'!$C$7/'Resumen & Parámetros'!$C$6)*(A{r_idx}^3) - "
            f"('Resumen & Parámetros'!$C$11 * (('Resumen & Parámetros'!$C$9/'Resumen & Parámetros'!$D$17)*(0.6*'Resumen & Parámetros'!$D$22)/'Resumen & Parámetros'!$C$11)^2 / "
            f"('Resumen & Parámetros'!$C$6 * (1 + 1/'Resumen & Parámetros'!$D$17))) * (A{r_idx}^2)"
        )
        ws2.cell(row=r_idx, column=3, value=form_c).number_format = "#,##0.0"

        # D: omega^2 for B = 1.0 * Bc
        form_d = (
            f"='Resumen & Parámetros'!$C$10*A{r_idx} + ('Resumen & Parámetros'!$C$7/'Resumen & Parámetros'!$C$6)*(A{r_idx}^3) - "
            f"('Resumen & Parámetros'!$C$11 * (('Resumen & Parámetros'!$C$9/'Resumen & Parámetros'!$D$17)*(1.0*'Resumen & Parámetros'!$D$22)/'Resumen & Parámetros'!$C$11)^2 / "
            f"('Resumen & Parámetros'!$C$6 * (1 + 1/'Resumen & Parámetros'!$D$17))) * (A{r_idx}^2)"
        )
        ws2.cell(row=r_idx, column=4, value=form_d).number_format = "#,##0.0"

        # E: omega^2 for B = 1.4 * Bc
        form_e = (
            f"='Resumen & Parámetros'!$C$10*A{r_idx} + ('Resumen & Parámetros'!$C$7/'Resumen & Parámetros'!$C$6)*(A{r_idx}^3) - "
            f"('Resumen & Parámetros'!$C$11 * (('Resumen & Parámetros'!$C$9/'Resumen & Parámetros'!$D$17)*(1.4*'Resumen & Parámetros'!$D$22)/'Resumen & Parámetros'!$C$11)^2 / "
            f"('Resumen & Parámetros'!$C$6 * (1 + 1/'Resumen & Parámetros'!$D$17))) * (A{r_idx}^2)"
        )
        ws2.cell(row=r_idx, column=5, value=form_e).number_format = "#,##0.0"

        # F: Growth rate sigma = IF(E < 0, SQRT(-E), 0)
        ws2.cell(row=r_idx, column=6, value=f"=IF(E{r_idx}<0, SQRT(-E{r_idx}), 0)").number_format = "0.00"

        # G: Regime label
        ws2.cell(row=r_idx, column=7, value=f'=IF(E{r_idx}<0, "INESTABLE (Bifurcación)", "Estable (Oscilatorio)")')

        for c in range(1, 8):
            cell = ws2.cell(row=r_idx, column=c)
            cell.font = f_body
            cell.border = border_cell
            if r_idx % 2 == 0:
                cell.fill = fill_zebra

    # =========================================================================
    # SHEET 3: Bifurcación y Altura de Picos
    # =========================================================================
    ws3 = wb.create_sheet(title="Bifurcación y Picos")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:G1")
    ws3["A1"] = "CURVA DE BIFURCACIÓN SUPERCRÍTICA: ALTURA Y ENERGÍAS"
    ws3["A1"].font = f_title
    ws3["A1"].fill = fill_navy
    ws3["A1"].alignment = align_center

    ws3.merge_cells("A2:G2")
    ws3["A2"] = "Transición de superficie plana a celosía hexagonal de picos en función de B / Bc"
    ws3["A2"].font = f_subtitle
    ws3["A2"].fill = fill_navy
    ws3["A2"].alignment = align_center
    ws3.row_dimensions[1].height = 26
    ws3.row_dimensions[2].height = 20

    headers_ws3 = [
        "B / Bc",
        "B Aplicado (mT)",
        "Altura de Pico h (mm)",
        "Ángulo Cono Apical (°)",
        "Energía Capilar (mJ/m²)",
        "Energía Gravitatoria (mJ/m²)",
        "Régimen Superficial"
    ]
    for c_idx, h in enumerate(headers_ws3, start=1):
        cell = ws3.cell(row=4, column=c_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    b_ratios = [0.4 + i * 0.08 for i in range(25)]
    for r_idx, br in enumerate(b_ratios, start=5):
        # A: B/Bc
        ws3.cell(row=r_idx, column=1, value=round(br, 3)).number_format = "0.00"
        # B: B_applied (mT)
        ws3.cell(row=r_idx, column=2, value=f"=A{r_idx}*'Resumen & Parámetros'!$D$23").number_format = "0.00"
        # C: Spike height h (mm) = IF(A <= 1, 0.05 * A, 6.8 * SQRT(MIN(A - 1, 1.2)))
        ws3.cell(row=r_idx, column=3, value=f'=IF(A{r_idx}<=1, 0.05*A{r_idx}, 6.8*SQRT(MIN(A{r_idx}-1, 1.2)))').number_format = "0.000"
        # D: Cone angle = IF(A <= 1, 180, MAX(52, 180 - 110*SQRT(A - 1)))
        ws3.cell(row=r_idx, column=4, value=f'=IF(A{r_idx}<=1, 180, MAX(52, 180-110*SQRT(A{r_idx}-1)))').number_format = "0.0"
        # E: Capillary energy ~ gamma * (grad eta)^2 ~ gamma * (k_c * h)^2
        ws3.cell(row=r_idx, column=5, value=f"=0.5*'Resumen & Parámetros'!$C$7*('Resumen & Parámetros'!$D$19*(C{r_idx}/1000))^2*1000").number_format = "0.00"
        # F: Gravitational energy ~ 0.5 * rho * g * h^2
        ws3.cell(row=r_idx, column=6, value=f"=0.5*'Resumen & Parámetros'!$C$6*'Resumen & Parámetros'!$C$10*(C{r_idx}/1000)^2*1000").number_format = "0.00"
        # G: Regime label
        ws3.cell(row=r_idx, column=7, value=f'=IF(A{r_idx}<0.98, "Subcrítico (Superficie Plana)", IF(A{r_idx}<=1.05, "Transición Bifurcación", "Picos Hexagonales Desarrollados"))')

        for c in range(1, 8):
            cell = ws3.cell(row=r_idx, column=c)
            cell.font = f_body
            cell.border = border_cell
            if r_idx % 2 == 0:
                cell.fill = fill_zebra

    # =========================================================================
    # SHEET 4: Comparativa de Ferrofluidos Comerciales
    # =========================================================================
    ws4 = wb.create_sheet(title="Comparativa de Fluidos")
    ws4.views.sheetView[0].showGridLines = True

    ws4.merge_cells("A1:G1")
    ws4["A1"] = "BENCHMARK DE FERROFLUIDOS INDUSTRIALES VS CONTINUUM LAB"
    ws4["A1"].font = f_title
    ws4["A1"].fill = fill_navy
    ws4["A1"].alignment = align_center

    ws4.merge_cells("A2:G2")
    ws4["A2"] = "Evaluación comparativa de sensibilidad magnética, umbral crítico Bc y morfología de picos"
    ws4["A2"].font = f_subtitle
    ws4["A2"].fill = fill_navy
    ws4["A2"].alignment = align_center
    ws4.row_dimensions[1].height = 26
    ws4.row_dimensions[2].height = 20

    headers_ws4 = [
        "Formulación / Grado",
        "Base Portadora",
        "Densidad ρ (kg/m³)",
        "Tensión γ (mN/m)",
        "Susceptibilidad χ",
        "Bc Crítico (mT) [Fórmula]",
        "λc Crítico (mm) [Fórmula]"
    ]
    for c_idx, h in enumerate(headers_ws4, start=1):
        cell = ws4.cell(row=4, column=c_idx, value=h)
        cell.font = f_header
        cell.fill = fill_teal
        cell.alignment = align_center
        cell.border = border_cell

    fluids = [
        ("Ferrotec EMG 900", "Solvente Hidrocarburo", 1200.0, 27.5, 2.10),
        ("Ferrotec EMG 905", "Solvente Sintético", 1160.0, 26.0, 1.65),
        ("Ferrotec EMG 909", "Aceite Mineral Ligero", 1020.0, 24.5, 1.25),
        ("Ferrotec APG 047", "Éster Sintético", 1310.0, 31.0, 2.45),
        ("Continuum Custom FL-12", "Keroseno Magnetita Óleico", 1220.0, 28.0, 1.85)
    ]

    for r_idx, (name, base, rho, gamma_mn, chi_val) in enumerate(fluids, start=5):
        ws4.cell(row=r_idx, column=1, value=name).alignment = align_left
        ws4.cell(row=r_idx, column=2, value=base).alignment = align_left
        ws4.cell(row=r_idx, column=3, value=rho).number_format = "#,##0.0"
        ws4.cell(row=r_idx, column=4, value=gamma_mn).number_format = "0.0"
        ws4.cell(row=r_idx, column=5, value=chi_val).number_format = "0.00"

        # Formula for Bc (mT): ((1+chi)/chi) * SQRT(2 * mu_0 * (1 + 1/(1+chi)) * SQRT(rho * g * gamma)) * 1000
        f_bc = f"=((1+E{r_idx})/E{r_idx})*SQRT(2*'Resumen & Parámetros'!$C$11*(1+1/(1+E{r_idx}))*SQRT(C{r_idx}*'Resumen & Parámetros'!$C$10*(D{r_idx}/1000)))*1000"
        c_bc = ws4.cell(row=r_idx, column=6, value=f_bc)
        c_bc.number_format = "0.00"
        c_bc.font = f_body_bold
        c_bc.fill = fill_highlight

        # Formula for lambda_c (mm): 2*PI() * SQRT( (gamma/1000) / (rho * g) ) * 1000
        f_lc = f"=2*PI()*SQRT((D{r_idx}/1000)/(C{r_idx}*'Resumen & Parámetros'!$C$10))*1000"
        c_lc = ws4.cell(row=r_idx, column=7, value=f_lc)
        c_lc.number_format = "0.00"
        c_lc.font = f_body_bold

        for c in range(1, 8):
            cell = ws4.cell(row=r_idx, column=c)
            cell.border = border_cell
            if c not in [1, 2]:
                cell.alignment = align_right
            if c not in [6, 7]:
                cell.font = f_body
            if r_idx == 9:  # Highlight Continuum Custom
                cell.fill = PatternFill(start_color="CCFBF1", end_color="CCFBF1", fill_type="solid")

    # Auto-adjust column widths for all sheets
    for ws in [ws1, ws2, ws3, ws4]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                # ignore merged title rows
                if cell.row in [1, 2]:
                    continue
                val_str = str(cell.value or "")
                if len(val_str) > max_len:
                    max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    wb.save(filepath)
    print(f"[OK] Dynamic Excel Benchmark saved: {filepath}")
