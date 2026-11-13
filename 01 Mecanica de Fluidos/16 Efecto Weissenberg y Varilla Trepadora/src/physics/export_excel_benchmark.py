"""
Continuum Lab // 01 Mecánica de Fluidos
16 Efecto Weissenberg y Varilla Trepadora (Weissenberg Effect & Rod Climbing)
Módulo de Exportación de Benchmark a Excel (Directrices de Skill xlsx)

Crea un modelo de cálculo analítico completo en formato .xlsx con fórmulas dinámicas,
sin valores hardcodeados en columnas calculadas, formateo numérico profesional y estética editorial.
"""

import os
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from .weissenberg_sim import WeissenbergSim, WeissenbergParameters


def generate_weissenberg_benchmark_excel(file_path: str) -> str:
    """Genera el libro Excel profesional con fórmulas vivas según el estándar Continuum Lab / xlsx."""
    out_path = Path(file_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    # Eliminar hoja por defecto
    default_sheet = wb.active

    # Paleta de Colores Continuum Lab (Tema Abisal Marino / Oceanic)
    header_fill = PatternFill(start_color="0A2540", end_color="0A2540", fill_type="solid")
    sub_fill = PatternFill(start_color="1E3A5F", end_color="1E3A5F", fill_type="solid")
    zebra_fill = PatternFill(start_color="F4F7FB", end_color="F4F7FB", fill_type="solid")
    accent_fill = PatternFill(start_color="E6FFFA", end_color="E6FFFA", fill_type="solid")
    alert_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")

    font_title = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    font_section = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=10, bold=True, color="000000")
    font_normal = Font(name="Calibri", size=10, color="000000")
    font_formula = Font(name="Calibri", size=10, italic=True, color="1E3A5F")

    thin_border_side = Side(border_style="thin", color="D1D5DB")
    double_border_side = Side(border_style="double", color="1E3A5F")
    border_cell = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
    border_total = Border(top=thin_border_side, bottom=double_border_side)

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")

    # =========================================================================
    # HOJA 1: Parámetros y Reología
    # =========================================================================
    ws1 = wb.create_sheet(title="Parámetros y Reología")
    ws1.views.sheetView[0].showGridLines = True

    ws1.merge_cells("A1:E1")
    title_cell = ws1["A1"]
    title_cell.value = "CONTINUUM LAB // EFECTO WEISSENBERG: PARÁMETROS REOLÓGICOS Y GEOMETRÍA"
    title_cell.font = font_title
    title_cell.fill = header_fill
    title_cell.alignment = align_center
    ws1.row_dimensions[1].height = 36

    headers1 = ["Símbolo", "Descripción del Parámetro", "Valor Base", "Unidad", "Fórmula / Referencia"]
    for col_idx, h in enumerate(headers1, start=1):
        c = ws1.cell(row=3, column=col_idx, value=h)
        c.font = font_section
        c.fill = sub_fill
        c.alignment = align_center
        c.border = border_cell
    ws1.row_dimensions[3].height = 24

    params_data = [
        ("R_1", "Radio de la varilla cilíndrica giratoria", 0.0080, "m", "Radio nominal (8.0 mm)"),
        ("R_2", "Radio del recipiente cilíndrico exterior", 0.0650, "m", "Radio del contenedor (65.0 mm)"),
        ("H_0", "Profundidad estática inicial del baño", 0.0600, "m", "Nivel de reposo (60.0 mm)"),
        ("Omega", "Velocidad angular de rotación de la varilla", 28.0, "rad/s", "Frecuencia impuesta (~267.4 RPM)"),
        ("rho", "Densidad del fluido viscoelástico", 1045.0, "kg/m³", "Solución Boger (Poliacrilamida)"),
        ("eta_0", "Viscosidad de cizalla a tasa cero", 1.85, "Pa·s", "Reometría rotacional"),
        ("lambda_1", "Tiempo característico de relajación elástica", 0.22, "s", "Tiempo de relajación de Maxwell"),
        ("Psi_1", "Primer coeficiente de tensiones normales", "=2*C9*C10", "Pa·s²", "Modelo Oldroyd-B: 2 * eta_0 * lambda_1"),
        ("Psi_2_ratio", "Razón de coeficientes normales (Psi_2 / Psi_1)", -0.10, "-", "Propiedad empírica (~ -0.10)"),
        ("Psi_2", "Segundo coeficiente de tensiones normales", "=C11*C12", "Pa·s²", "Psi_1 * Psi_2_ratio"),
        ("g", "Aceleración de la gravedad terrestre", 9.80665, "m/s²", "Constante física estándar"),
        ("gamma", "Tensión superficial líquido-aire", 0.0580, "N/m", "Tensiometría de gota pendiente")
    ]

    for idx, (sym, desc, val, unit, ref) in enumerate(params_data, start=4):
        c1 = ws1.cell(row=idx, column=1, value=sym)
        c2 = ws1.cell(row=idx, column=2, value=desc)
        c3 = ws1.cell(row=idx, column=3, value=val)
        c4 = ws1.cell(row=idx, column=4, value=unit)
        c5 = ws1.cell(row=idx, column=5, value=ref)

        c1.alignment = align_center
        c2.alignment = align_left
        c3.alignment = align_right
        c4.alignment = align_center
        c5.alignment = align_left

        for c in (c1, c2, c3, c4, c5):
            c.font = font_normal
            c.border = border_cell

        if str(val).startswith("="):
            c3.font = font_bold
            c3.fill = accent_fill

        if unit == "m":
            c3.number_format = "0.0000"
        elif unit == "kg/m³" or unit == "rad/s":
            c3.number_format = "0.0"
        elif unit in ("Pa·s", "Pa·s²", "s", "N/m", "m/s²"):
            c3.number_format = "0.0000"
        elif unit == "-":
            c3.number_format = "0.00"

    # =========================================================================
    # HOJA 2: Perfil de Elevación Radial
    # =========================================================================
    ws2 = wb.create_sheet(title="Perfil de Elevación Radial")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:H1")
    t2 = ws2["A1"]
    t2.value = "SOLUCIÓN EXACTA DE ELEVACIÓN DE SUPERFICIE LIBRE: WEISSENBERG VS. NEWTON"
    t2.font = font_title
    t2.fill = header_fill
    t2.alignment = align_center
    ws2.row_dimensions[1].height = 36

    headers2 = [
        "Radio r [m]",
        "Tasa Cizalla dot{gamma} [s⁻¹]",
        "Velocidad v_theta [m/s]",
        "Tensión Normal N_1 [Pa]",
        "Tensión Normal N_2 [Pa]",
        "Elevación Viscoelástica h_VE [mm]",
        "Depresión Newtoniana h_NEW [mm]",
        "Delta Neto de Trepado [mm]"
    ]

    for col_idx, h in enumerate(headers2, start=1):
        c = ws2.cell(row=3, column=col_idx, value=h)
        c.font = font_section
        c.fill = sub_fill
        c.alignment = align_center
        c.border = border_cell
    ws2.row_dimensions[3].height = 28

    sim = WeissenbergSim()
    r_radii = [
        sim.r_rod,
        0.0090, 0.0100, 0.0120, 0.0150, 0.0180, 0.0220, 0.0260, 0.0300,
        0.0350, 0.0400, 0.0450, 0.0500, 0.0550, 0.0600, sim.r_cup
    ]

    # Referencias a constantes de Hoja 1:
    # R1: 'Parámetros y Reología'!$C$4
    # R2: 'Parámetros y Reología'!$C$5
    # Omega: 'Parámetros y Reología'!$C$7
    # rho: 'Parámetros y Reología'!$C$8
    # Psi_1: 'Parámetros y Reología'!$C$11
    # Psi_2: 'Parámetros y Reología'!$C$13
    # g: 'Parámetros y Reología'!$C$14

    for i, r_val in enumerate(r_radii, start=4):
        row_str = str(i)
        ws2.cell(row=i, column=1, value=r_val).number_format = "0.0000"

        # Coeficientes A y B en Couette:
        # A = -Omega * R1^2 / (R2^2 - R1^2)
        # B = Omega * R1^2 * R2^2 / (R2^2 - R1^2)
        # v_theta = A * r + B / r
        # dot{gamma} = 2 * B / r^2
        formula_gamma = (
            f"=2*('Parámetros y Reología'!$C$7 * 'Parámetros y Reología'!$C$4^2 * 'Parámetros y Reología'!$C$5^2 / "
            f"('Parámetros y Reología'!$C$5^2 - 'Parámetros y Reología'!$C$4^2)) / (A{row_str}^2)"
        )
        ws2.cell(row=i, column=2, value=formula_gamma).number_format = "0.00"

        formula_v_theta = (
            f"=(-'Parámetros y Reología'!$C$7*'Parámetros y Reología'!$C$4^2/('Parámetros y Reología'!$C$5^2-'Parámetros y Reología'!$C$4^2))*A{row_str} + "
            f"('Parámetros y Reología'!$C$7*'Parámetros y Reología'!$C$4^2*'Parámetros y Reología'!$C$5^2/('Parámetros y Reología'!$C$5^2-'Parámetros y Reología'!$C$4^2))/A{row_str}"
        )
        ws2.cell(row=i, column=3, value=formula_v_theta).number_format = "0.000"

        # N_1 = Psi_1 * dot{gamma}^2
        formula_n1 = f"='Parámetros y Reología'!$C$11 * (B{row_str}^2)"
        ws2.cell(row=i, column=4, value=formula_n1).number_format = "0.0"

        # N_2 = Psi_2 * dot{gamma}^2
        formula_n2 = f"='Parámetros y Reología'!$C$13 * (B{row_str}^2)"
        ws2.cell(row=i, column=5, value=formula_n2).number_format = "0.0"

        # h_VE [mm] = 1000 * [ - (v_theta^2 - v_theta_R2^2)/(2*g) + (B^2*(Psi_1+Psi_2)/(rho*g))*(1/r^4 - 1/R2^4) + Psi_2*(dot{gamma}^2 - dot{gamma}_R2^2)/(rho*g) ]
        # Usamos B = ('Parámetros y Reología'!$C$7 * 'Parámetros y Reología'!$C$4^2 * 'Parámetros y Reología'!$C$5^2 / ('Parámetros y Reología'!$C$5^2 - 'Parámetros y Reología'!$C$4^2))
        formula_h_ve = (
            f"=1000 * ( "
            f"-(C{row_str}^2)/(2*'Parámetros y Reología'!$C$14) + "
            f"(('Parámetros y Reología'!$C$7*'Parámetros y Reología'!$C$4^2*'Parámetros y Reología'!$C$5^2/('Parámetros y Reología'!$C$5^2-'Parámetros y Reología'!$C$4^2))^2 * "
            f"('Parámetros y Reología'!$C$11 + 'Parámetros y Reología'!$C$13) / ('Parámetros y Reología'!$C$8 * 'Parámetros y Reología'!$C$14)) * "
            f"(1/(A{row_str}^4) - 1/('Parámetros y Reología'!$C$5^4)) + "
            f"('Parámetros y Reología'!$C$13 * (B{row_str}^2)) / ('Parámetros y Reología'!$C$8 * 'Parámetros y Reología'!$C$14) "
            f")"
        )
        ws2.cell(row=i, column=6, value=formula_h_ve).number_format = "0.00"

        # h_NEW [mm] = 1000 * [ -(v_theta^2)/(2*g) ]
        formula_h_new = f"=1000 * ( -(C{row_str}^2)/(2*'Parámetros y Reología'!$C$14) )"
        ws2.cell(row=i, column=7, value=formula_h_new).number_format = "0.00"

        # Delta [mm] = h_VE - h_NEW
        formula_delta = f"=F{row_str} - G{row_str}"
        ws2.cell(row=i, column=8, value=formula_delta).number_format = "0.00"

        # Estilo de fila
        fill_row = zebra_fill if (i % 2 == 0) else PatternFill(fill_type=None)
        for col_idx in range(1, 9):
            cell = ws2.cell(row=i, column=col_idx)
            cell.font = font_normal
            cell.alignment = align_right if col_idx > 1 else align_center
            cell.border = border_cell
            if fill_row.fill_type:
                cell.fill = fill_row

    # =========================================================================
    # HOJA 3: Sensibilidad a la Velocidad de Rotación (RPM)
    # =========================================================================
    ws3 = wb.create_sheet(title="Sensibilidad a RPM")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:G1")
    t3 = ws3["A1"]
    t3.value = "SENSIBILIDAD DE LA ALTURA DE TREPADO EN FUNCIÓN DE LA VELOCIDAD ANGULAR"
    t3.font = font_title
    t3.fill = header_fill
    t3.alignment = align_center
    ws3.row_dimensions[1].height = 36

    headers3 = [
        "Velocidad Omega [rad/s]",
        "Frecuencia [RPM]",
        "Número de Weissenberg Wi",
        "Número de Reynolds Re",
        "Altura Trepado h_VE [mm]",
        "Depresión Inercial h_NEW [mm]",
        "Factor de Dominancia Elástica"
    ]

    for col_idx, h in enumerate(headers3, start=1):
        c = ws3.cell(row=3, column=col_idx, value=h)
        c.font = font_section
        c.fill = sub_fill
        c.alignment = align_center
        c.border = border_cell
    ws3.row_dimensions[3].height = 28

    omegas = [5.0, 10.0, 15.0, 20.0, 25.0, 28.0, 32.0, 36.0, 40.0, 45.0]

    for idx, w_val in enumerate(omegas, start=4):
        r_str = str(idx)
        ws3.cell(row=idx, column=1, value=w_val).number_format = "0.0"

        # RPM = Omega * 60 / (2 * PI)
        ws3.cell(row=idx, column=2, value=f"=A{r_str}*60/(2*PI())").number_format = "0.0"

        # Wi = lambda_1 * dot{gamma}(R1)
        # dot{gamma}(R1) = 2 * (Omega * R1^2 * R2^2 / (R2^2 - R1^2)) / R1^2 = 2 * Omega * R2^2 / (R2^2 - R1^2)
        formula_wi = (
            f"='Parámetros y Reología'!$C$10 * (2 * A{r_str} * 'Parámetros y Reología'!$C$5^2 / "
            f"('Parámetros y Reología'!$C$5^2 - 'Parámetros y Reología'!$C$4^2))"
        )
        ws3.cell(row=idx, column=3, value=formula_wi).number_format = "0.00"

        # Re = rho * Omega * R1^2 / eta_0
        formula_re = (
            f"=('Parámetros y Reología'!$C$8 * A{r_str} * 'Parámetros y Reología'!$C$4^2) / 'Parámetros y Reología'!$C$9"
        )
        ws3.cell(row=idx, column=4, value=formula_re).number_format = "0.00"

        # h_VE(R1) [mm] ~ 1000 * [ (Omega^2 * R1^2 / g) * ( (2*Psi_1 + 4*Psi_2)/(rho*R1^2) - 0.5 ) ]
        formula_h_ve_rod = (
            f"=1000 * ( (A{r_str}^2 * 'Parámetros y Reología'!$C$4^2 / 'Parámetros y Reología'!$C$14) * "
            f"( (2*'Parámetros y Reología'!$C$11 + 4*'Parámetros y Reología'!$C$13) / ('Parámetros y Reología'!$C$8 * 'Parámetros y Reología'!$C$4^2) - 0.5 ) )"
        )
        ws3.cell(row=idx, column=5, value=formula_h_ve_rod).number_format = "0.00"

        # h_NEW(R1) [mm] = - 1000 * (A{r_str}^2 * 'Parámetros y Reología'!$C$4^2 / (2*'Parámetros y Reología'!$C$14))
        formula_h_new_rod = f"=-1000 * (A{r_str}^2 * 'Parámetros y Reología'!$C$4^2 / (2*'Parámetros y Reología'!$C$14))"
        ws3.cell(row=idx, column=6, value=formula_h_new_rod).number_format = "0.00"

        # Factor = - E{r_str} / F{r_str}
        ws3.cell(row=idx, column=7, value=f"=-E{r_str}/F{r_str}").number_format = "0.0"

        fill_row = zebra_fill if (idx % 2 == 0) else PatternFill(fill_type=None)
        for col_idx in range(1, 8):
            cell = ws3.cell(row=idx, column=col_idx)
            cell.font = font_normal
            cell.alignment = align_right if col_idx > 1 else align_center
            cell.border = border_cell
            if fill_row.fill_type:
                cell.fill = fill_row

    # =========================================================================
    # Auto-ajuste de columnas
    # =========================================================================
    for sheet in [ws1, ws2, ws3]:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 13)

    wb.save(str(out_path))
    return str(out_path)
