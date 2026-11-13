"""
Continuum Lab // 01 Mecánica de Fluidos: Salto Hidráulico Circular y Agujero Blanco
Generador del Libro Excel Benchmark Profesional (.xlsx)
File: src/physics/export_excel_benchmark.py

Cumplimiento estricto de directrices xlsx:
  - Fórmulas dinámicas nativas en mayúsculas (SQRT, IF, ROUND, AVERAGE, MAX, MIN)
  - Paleta armónica Oceanic Bioluminescence (Navy #06121E, Turquoise #2DD4BF, Ice #E0F2FE)
  - Auto-ajuste de columnas con padding generoso
  - Activación explícita de líneas de cuadrícula (showGridLines = True)
"""

import os
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.physics.hydraulic_jump_sim import CircularHydraulicJumpSim


def generate_hydraulic_jump_excel_benchmark(output_path: str) -> str:
    """
    Genera un modelo analítico y numérico completo del Salto Hidráulico Circular en Excel.
    """
    sim = CircularHydraulicJumpSim()
    wb = openpyxl.Workbook()

    # -------------------------------------------------------------
    # 1. Pestaña Principal: Modelo Hidrodinámico y Perfil Radial
    # -------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Perfil Radial y Salto"
    ws1.views.sheetView[0].showGridLines = True

    # Estilos y Paleta Oceanic Bioluminescence
    color_header_bg = "06121E"       # Abisal Profundo
    color_header_fg = "FFFFFF"       # Blanco
    color_accent_bg = "0F766E"       # Teal
    color_accent_fg = "FFFFFF"
    color_sub_bg = "CCFBF1"          # Menta Hielo
    color_zebra_bg = "F0FDFA"        # Cian Ultra Claro

    font_title = Font(name="Segoe UI", size=16, bold=True, color="06121E")
    font_subtitle = Font(name="Segoe UI", size=10, italic=True, color="475569")
    font_section = Font(name="Segoe UI", size=11, bold=True, color="0F766E")
    font_header = Font(name="Segoe UI", size=10, bold=True, color=color_header_fg)
    font_data = Font(name="Segoe UI", size=10)
    font_bold = Font(name="Segoe UI", size=10, bold=True)

    fill_header = PatternFill(start_color=color_header_bg, end_color=color_header_bg, fill_type="solid")
    fill_sub = PatternFill(start_color=color_sub_bg, end_color=color_sub_bg, fill_type="solid")
    fill_zebra = PatternFill(start_color=color_zebra_bg, end_color=color_zebra_bg, fill_type="solid")
    fill_accent = PatternFill(start_color=color_accent_bg, end_color=color_accent_bg, fill_type="solid")

    thin_border_side = Side(border_style="thin", color="CBD5E1")
    border_cell = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
    double_bottom_border = Border(top=thin_border_side, bottom=Side(border_style="double", color="06121E"))

    # Título del Bloque
    ws1["B2"] = "CONTINUUM LAB // SALTO HIDRÁULICO CIRCULAR Y AGUJERO BLANCO"
    ws1["B2"].font = font_title
    ws1["B3"] = "Modelo Analítico de Lámina Delgada Viscosa (Watson 1964) y Salto de Momento (Bélanger)"
    ws1["B3"].font = font_subtitle

    # Bloque de Parámetros Físicos (B5:C13)
    ws1["B5"] = "PARÁMETROS DEL SISTEMA"
    ws1["B5"].font = font_section
    ws1.merge_cells("B5:C5")

    params = [
        ("Densidad del fluido (rho)", sim.fluid.rho, "kg/m³", "0.0"),
        ("Viscosidad cinemática (nu)", sim.fluid.nu, "m²/s", "0.000E+00"),
        ("Tensión superficial (gamma)", sim.fluid.gamma, "N/m", "0.0000"),
        ("Aceleración de gravedad (g)", sim.fluid.g, "m/s²", "0.00"),
        ("Caudal volumétrico (Q)", sim.Q, "m³/s", "0.000E+00"),
        ("Diámetro de boquilla (d_j)", sim.d_jet, "m", "0.0000"),
        ("Velocidad de impacto (V0)", sim.V0, "m/s", "0.000"),
        ("Radio de Watson (r0)", sim.r0, "m", "0.0000"),
        ("Profundidad aguas abajo (h2)", sim.h2, "m", "0.0000"),
    ]

    for idx, (label, val, unit, num_fmt) in enumerate(params, start=6):
        ws1[f"B{idx}"] = label
        ws1[f"B{idx}"].font = font_data
        ws1[f"B{idx}"].border = border_cell

        ws1[f"C{idx}"] = val
        ws1[f"C{idx}"].font = font_bold
        ws1[f"C{idx}"].number_format = num_fmt
        ws1[f"C{idx}"].alignment = Alignment(horizontal="right")
        ws1[f"C{idx}"].border = border_cell

        ws1[f"D{idx}"] = unit
        ws1[f"D{idx}"].font = font_subtitle
        ws1[f"D{idx}"].alignment = Alignment(horizontal="left")

    # Tabla Radial de la Lámina Delgada
    start_row = 16
    headers = [
        "Radio r (mm)",
        "Espesor h1 (mm)",
        "Velocidad u1 (m/s)",
        "Onda c1 (m/s)",
        "Froude Fr1 (-)",
        "Régimen Ondulatorio",
        "h2 Bélanger (mm)",
        "u2 Posterior (m/s)",
        "Froude Fr2 (-)",
        "Disipación delta E (mJ/kg)"
    ]

    for col_idx, h_text in enumerate(headers, start=2):
        cell = ws1.cell(row=start_row, column=col_idx, value=h_text)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border_cell

    ws1.row_dimensions[start_row].height = 28

    r_vals_mm = [
        8.0, 12.0, 16.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0,
        55.0, 60.0, 65.0, 68.5, 72.0, 78.0, 85.0, 95.0, 105.0, 115.0
    ]

    for row_offset, r_mm in enumerate(r_vals_mm, start=1):
        curr_row = start_row + row_offset
        r_m = r_mm * 1e-3
        h1_m = sim.film_thickness_upstream(r_m)

        is_jump_row = (r_mm == 68.5)
        row_fill = fill_sub if is_jump_row else (fill_zebra if row_offset % 2 == 0 else PatternFill(fill_type=None))

        # Col B: Radio r (mm)
        c_r = ws1.cell(row=curr_row, column=2, value=r_mm)
        c_r.number_format = "0.0"
        c_r.alignment = Alignment(horizontal="right")
        c_r.font = font_bold if is_jump_row else font_data
        c_r.fill = row_fill
        c_r.border = border_cell

        # Col C: Espesor h1 (mm)
        c_h1 = ws1.cell(row=curr_row, column=3, value=h1_m * 1e3)
        c_h1.number_format = "0.000"
        c_h1.alignment = Alignment(horizontal="right")
        c_h1.font = font_bold if is_jump_row else font_data
        c_h1.fill = row_fill
        c_h1.border = border_cell

        # Col D: Velocidad u1 (m/s) = Q / (2 * PI * (r/1000) * (h1/1000))
        c_u1 = ws1.cell(row=curr_row, column=4)
        c_u1.value = f"=ROUND($C$10 / (2 * PI() * (B{curr_row}/1000) * (C{curr_row}/1000)), 4)"
        c_u1.number_format = "0.000"
        c_u1.alignment = Alignment(horizontal="right")
        c_u1.font = font_bold if is_jump_row else font_data
        c_u1.fill = row_fill
        c_u1.border = border_cell

        # Col E: Velocidad onda gravedad c1 (m/s) = SQRT(g * (h1/1000))
        c_c1 = ws1.cell(row=curr_row, column=5)
        c_c1.value = f"=ROUND(SQRT($C$9 * (C{curr_row}/1000)), 4)"
        c_c1.number_format = "0.000"
        c_c1.alignment = Alignment(horizontal="right")
        c_c1.font = font_bold if is_jump_row else font_data
        c_c1.fill = row_fill
        c_c1.border = border_cell

        # Col F: Froude Fr1 = u1 / c1
        c_fr1 = ws1.cell(row=curr_row, column=6)
        c_fr1.value = f"=ROUND(D{curr_row} / E{curr_row}, 3)"
        c_fr1.number_format = "0.00"
        c_fr1.alignment = Alignment(horizontal="right")
        c_fr1.font = font_bold if is_jump_row else font_data
        c_fr1.fill = row_fill
        c_fr1.border = border_cell

        # Col G: Régimen Ondulatorio
        c_reg = ws1.cell(row=curr_row, column=7)
        c_reg.value = f'=IF(F{curr_row}>1, "SUPERCRÍTICO (Agujero Blanco)", "SUBCRÍTICO")'
        c_reg.alignment = Alignment(horizontal="center")
        c_reg.font = font_bold if is_jump_row else font_data
        c_reg.fill = row_fill
        c_reg.border = border_cell

        # Col H: h2 Bélanger = 0.5 * h1 * (SQRT(1 + 8*Fr1^2) - 1)
        c_h2 = ws1.cell(row=curr_row, column=8)
        c_h2.value = f"=ROUND(0.5 * C{curr_row} * (SQRT(1 + 8 * (F{curr_row}^2)) - 1), 3)"
        c_h2.number_format = "0.000"
        c_h2.alignment = Alignment(horizontal="right")
        c_h2.font = font_bold if is_jump_row else font_data
        c_h2.fill = row_fill
        c_h2.border = border_cell

        # Col I: u2 Posterior = u1 * (h1 / h2)
        c_u2 = ws1.cell(row=curr_row, column=9)
        c_u2.value = f"=ROUND(D{curr_row} * (C{curr_row} / H{curr_row}), 4)"
        c_u2.number_format = "0.000"
        c_u2.alignment = Alignment(horizontal="right")
        c_u2.font = font_bold if is_jump_row else font_data
        c_u2.fill = row_fill
        c_u2.border = border_cell

        # Col J: Fr2 = u2 / SQRT(g * (h2/1000))
        c_fr2 = ws1.cell(row=curr_row, column=10)
        c_fr2.value = f"=ROUND(I{curr_row} / SQRT($C$9 * (H{curr_row}/1000)), 3)"
        c_fr2.number_format = "0.00"
        c_fr2.alignment = Alignment(horizontal="right")
        c_fr2.font = font_bold if is_jump_row else font_data
        c_fr2.fill = row_fill
        c_fr2.border = border_cell

        # Col K: delta E (mJ/kg) = 1000 * g * ((h2 - h1)/1000)^3 / (4 * (h1/1000) * (h2/1000))
        c_de = ws1.cell(row=curr_row, column=11)
        c_de.value = f"=ROUND(1000 * $C$9 * (((H{curr_row} - C{curr_row})/1000)^3) / (4 * (C{curr_row}/1000) * (H{curr_row}/1000)), 2)"
        c_de.number_format = "0.00"
        c_de.alignment = Alignment(horizontal="right")
        c_de.font = font_bold if is_jump_row else font_data
        c_de.fill = row_fill
        c_de.border = border_cell

    # Fila de Resumen / Promedios Dinámicos
    last_row = start_row + len(r_vals_mm)
    sum_row = last_row + 1

    ws1.cell(row=sum_row, column=2, value="PROMEDIO SUPERCRÍTICO").font = font_bold
    ws1.cell(row=sum_row, column=2).alignment = Alignment(horizontal="left")
    ws1.cell(row=sum_row, column=2).border = double_bottom_border

    for c_idx, letter in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (8, "H"), (9, "I"), (10, "J"), (11, "K")]:
        c = ws1.cell(row=sum_row, column=c_idx)
        c.value = f"=ROUND(AVERAGE({letter}{start_row+1}:{letter}{last_row}), 3)"
        c.font = font_bold
        c.border = double_bottom_border
        c.alignment = Alignment(horizontal="right")
        if c_idx in (3, 8):
            c.number_format = "0.000"
        elif c_idx in (4, 5, 9):
            c.number_format = "0.000"
        elif c_idx in (6, 10):
            c.number_format = "0.00"
        elif c_idx == 11:
            c.number_format = "0.00"

    ws1.cell(row=sum_row, column=7, value="---").border = double_bottom_border
    ws1.cell(row=sum_row, column=7).alignment = Alignment(horizontal="center")

    # -------------------------------------------------------------
    # 2. Pestaña 2: Dispersión y Horizonte de Agujero Blanco
    # -------------------------------------------------------------
    ws2 = wb.create_sheet(title="Horizonte Ondas Grav-Cap")
    ws2.views.sheetView[0].showGridLines = True

    ws2["B2"] = "RELACIÓN DE DISPERSIÓN DE ONDAS SUPERFICIALES (RAYLEIGH-BOHR)"
    ws2["B2"].font = font_title
    ws2["B3"] = "c(k) = SQRT( (g/k + gamma/rho * k) * TANH(k*h) ) // Bloqueo en Horizonte Hidrodinámico"
    ws2["B3"].font = font_subtitle

    h2_headers = [
        "Número de Onda k (rad/m)",
        "Longitud Onda lambda (mm)",
        "Término Gravedad g/k",
        "Término Capilar (gamma/rho)*k",
        "Velocidad en Lámina c1 (m/s)",
        "Velocidad en Charco c2 (m/s)",
        "u1 Chorro / c1 Onda",
        "¿Onda Bloqueada en Salto?"
    ]

    for col_idx, h_text in enumerate(h2_headers, start=2):
        cell = ws2.cell(row=5, column=col_idx, value=h_text)
        cell.font = font_header
        cell.fill = fill_accent
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border_cell

    ws2.row_dimensions[5].height = 28

    k_values = [20.0, 40.0, 60.0, 80.0, 120.0, 160.0, 200.0, 260.0, 367.0, 500.0, 750.0, 1000.0]
    h1_ref = sim.jump_metrics["h1_mm"] * 1e-3
    h2_ref = sim.jump_metrics["h2_mm"] * 1e-3
    u1_ref = sim.jump_metrics["u1_mps"]

    for idx, k in enumerate(k_values, start=6):
        lam_mm = (2.0 * 3.1415926535 / k) * 1e3
        c1_val = sim.dispersion_wave_speed(k, h1_ref)
        c2_val = sim.dispersion_wave_speed(k, h2_ref)

        ws2.cell(row=idx, column=2, value=k).number_format = "0.0"
        ws2.cell(row=idx, column=3, value=lam_mm).number_format = "0.0"
        ws2.cell(row=idx, column=4, value=9.81 / k).number_format = "0.000"
        ws2.cell(row=idx, column=5, value=(0.0728 / 998.2) * k).number_format = "0.0000"
        ws2.cell(row=idx, column=6, value=c1_val).number_format = "0.000"
        ws2.cell(row=idx, column=7, value=c2_val).number_format = "0.000"
        ws2.cell(row=idx, column=8, value=f"=ROUND({u1_ref:.4f} / F{idx}, 2)").number_format = "0.00"
        ws2.cell(row=idx, column=9, value=f'=IF(H{idx}>1, "SÍ (HORIZONTE INTRANSPASABLE)", "NO")')

        for c_i in range(2, 10):
            cell = ws2.cell(row=idx, column=c_i)
            cell.font = font_data
            cell.border = border_cell
            if c_i == 9:
                cell.font = font_bold
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(horizontal="right")

    # Ajuste automático del ancho de columnas en ambas hojas
    for ws in [ws1, ws2]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val = str(cell.value or "")
                if not val.startswith("="):
                    max_len = max(max_len, len(val))
                else:
                    max_len = max(max_len, 10)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    print(f"[OK] Libro Excel Benchmark exportado: {output_path}")
    return output_path
