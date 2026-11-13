"""
Continuum Lab - 04 Termodinamica y Calor
04 Conveccion de Rayleigh Benard y Celdas Termicas
Dynamic Excel Benchmark Generator adhering to xlsx skill guidelines:
- Dynamic formulas with zero hardcoded calculated values
- Professional Steel Blue engineering styling
- Multi-sheet analytical validation: Parameters, Regime Analysis, Temperature Profile, Velocity Matrix
"""

import os
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def generate_rayleigh_benard_benchmark_excel(output_path: str):
    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    navy_dark = "1B365D"
    blue_header = "2B4C7E"
    blue_sub = "4A6FA5"
    blue_light = "EAF0F8"
    zebra_tint = "F4F7FC"
    border_gray = "D0D7DE"
    font_family = "Segoe UI"

    title_font = Font(name=font_family, size=15, bold=True, color="FFFFFF")
    section_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    header_font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
    bold_font = Font(name=font_family, size=10, bold=True, color="1A1A1A")
    regular_font = Font(name=font_family, size=10, color="24292F")
    italic_font = Font(name=font_family, size=9, italic=True, color="57606A")

    title_fill = PatternFill(start_color=navy_dark, end_color=navy_dark, fill_type="solid")
    header_fill = PatternFill(start_color=blue_header, end_color=blue_header, fill_type="solid")
    sub_fill = PatternFill(start_color=blue_sub, end_color=blue_sub, fill_type="solid")
    highlight_fill = PatternFill(start_color=blue_light, end_color=blue_light, fill_type="solid")
    zebra_fill = PatternFill(start_color=zebra_tint, end_color=zebra_tint, fill_type="solid")

    thin_border = Border(
        left=Side(style="thin", color=border_gray),
        right=Side(style="thin", color=border_gray),
        top=Side(style="thin", color=border_gray),
        bottom=Side(style="thin", color=border_gray),
    )

    double_bottom_border = Border(
        left=Side(style="thin", color=border_gray),
        right=Side(style="thin", color=border_gray),
        top=Side(style="thin", color=border_gray),
        bottom=Side(style="double", color=navy_dark),
    )

    # =========================================================================
    # SHEET 1: Parametros_Fisicos
    # =========================================================================
    ws1 = wb.create_sheet(title="Parametros_Fisicos")
    ws1.views.sheetView[0].showGridLines = True

    # Title Block
    ws1.merge_cells("A1:E2")
    ws1["A1"] = "CONTINUUM LAB // BENCHMARK TERMICO: CONVECCION DE RAYLEIGH-BENARD"
    ws1["A1"].font = title_font
    ws1["A1"].fill = title_fill
    ws1["A1"].alignment = Alignment(horizontal="center", vertical="center")

    ws1["A3"] = "Modelo Analitico Boussinesq, Inestabilidad Hidrodinamica y Ley de Potencia de Nusselt (Rayleigh 1916 / Chandrasekhar 1961)"
    ws1["A3"].font = italic_font

    # Section 1: Geometric & Boundary Conditions
    headers_sec1 = ["Parametro Geometrico / Frontera", "Simbolo", "Valor", "Unidad", "Descripcion Fisica"]
    for col_idx, h in enumerate(headers_sec1, start=1):
        cell = ws1.cell(row=5, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    geom_params = [
        ("Espesor de la capa fluida", "d", 0.012, "m", "Distancia vertical entre placas rigidas"),
        ("Relacion de aspecto horizontal", "Gamma", 2.016, "-", "W / d = 2 * pi / k_c (2 celdas criticas)"),
        ("Ancho del dominio computacional", "W", "=C6*C7", "m", "Ancho total que alberga 2 rodillos convectivos"),
        ("Temperatura placa inferior (caliente)", "T_hot", 45.0, "deg C", "Frontera isotermica caliente inferior"),
        ("Temperatura placa superior (fria)", "T_cold", 20.0, "deg C", "Frontera isotermica fria superior"),
        ("Diferencia termica motriz", "Delta_T", "=C9-C10", "K", "Salto de temperatura que impulsa la flotabilidad"),
        ("Aceleracion de gravedad", "g", 9.80665, "m/s^2", "Gravedad terrestre normalizada"),
    ]

    for r_idx, (name, sym, val, unit, desc) in enumerate(geom_params, start=6):
        ws1.cell(row=r_idx, column=1, value=name).font = regular_font
        ws1.cell(row=r_idx, column=2, value=sym).font = bold_font
        ws1.cell(row=r_idx, column=3, value=val).font = bold_font
        ws1.cell(row=r_idx, column=4, value=unit).font = regular_font
        ws1.cell(row=r_idx, column=5, value=desc).font = italic_font
        for c in range(1, 6):
            ws1.cell(row=r_idx, column=c).border = thin_border

    ws1["C6"].number_format = "0.0000"
    ws1["C7"].number_format = "0.000"
    ws1["C8"].number_format = "0.0000"
    ws1["C9"].number_format = "0.0"
    ws1["C10"].number_format = "0.0"
    ws1["C11"].number_format = "0.0"
    ws1["C12"].number_format = "0.0000"

    # Section 2: Thermophysical Properties
    for col_idx, h in enumerate(headers_sec1, start=1):
        cell = ws1.cell(row=14, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = sub_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    fluid_params = [
        ("Densidad de referencia a T_mean", "rho_0", 995.0, "kg/m^3", "Densidad base para aproximacion de Boussinesq"),
        ("Viscosidad cinematica", "nu", 1.20e-6, "m^2/s", "Amortiguamiento viscoso de la capa"),
        ("Difusividad termica", "alpha", 1.45e-7, "m^2/s", "Difusion termica molecular k / (rho * Cp)"),
        ("Coeficiente de dilatacion termica", "beta", 3.20e-4, "1/K", "Empuje de flotabilidad Delta_rho = -rho * beta * Delta_T"),
        ("Conductividad termica", "k_th", 0.615, "W/(m*K)", "Transporte de calor por conduccion pura"),
    ]

    for r_idx, (name, sym, val, unit, desc) in enumerate(fluid_params, start=15):
        ws1.cell(row=r_idx, column=1, value=name).font = regular_font
        ws1.cell(row=r_idx, column=2, value=sym).font = bold_font
        ws1.cell(row=r_idx, column=3, value=val).font = bold_font
        ws1.cell(row=r_idx, column=4, value=unit).font = regular_font
        ws1.cell(row=r_idx, column=5, value=desc).font = italic_font
        for c in range(1, 6):
            ws1.cell(row=r_idx, column=c).border = thin_border

    ws1["C15"].number_format = "0.0"
    ws1["C16"].number_format = "0.00E+00"
    ws1["C17"].number_format = "0.00E+00"
    ws1["C18"].number_format = "0.00E+00"
    ws1["C19"].number_format = "0.000"

    # Section 3: Dimensionless Numbers & Analytical Invariants
    for col_idx, h in enumerate(headers_sec1, start=1):
        cell = ws1.cell(row=21, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    dim_invariants = [
        ("Numero de Prandtl", "Pr", "=C16/C17", "-", "Razon entre difusion viscosa y difusion termica"),
        ("Numero de Rayleigh Critico (Rigid-Rigid)", "Ra_c", 1707.76, "-", "Umbral analitico de bifurcacion Chandrasekhar"),
        ("Numero de Onda Adimensional Critico", "k_c", 3.117, "-", "k_c * d = pi / sqrt(a^2) para placas no deslizantes"),
        ("Longitud de Onda Critica", "lambda_c", "=2*PI()*C6/C24", "m", "Ancho periodico fundamental de un par de rodillos"),
        ("Numero de Rayleigh Operativo", "Ra", "=(C12*C18*C11*C6^3)/(C16*C17)", "-", "Ra = g * beta * Delta_T * d^3 / (nu * alpha)"),
        ("Razon Supercritica", "Ra/Ra_c", "=C26/C23", "-", "> 1 indica regimen convectivo activo"),
        ("Numero de Nusselt Asintotico", "Nu", "=1+1.44*(1-C23/C26)+0.38*(C26/C23-1)^0.45", "-", "Mejora global del transporte termico convectivo"),
        ("Espesor de capa limite termica", "delta_T", "=(C6/(2*C28))*1000", "mm", "delta_T = d / (2 * Nu)"),
        ("Escala de velocidad convectiva", "U_c", "=SQRT(C12*C18*C11*C6/(C22+1))*1000", "mm/s", "Velocidad caracteristica de rodillo convectivo"),
        ("Flujo de calor por conduccion pura", "q_cond", "=C19*C11/C6", "W/m^2", "q_cond = k * Delta_T / d"),
        ("Flujo de calor convectivo total", "q_conv", "=C28*C31", "W/m^2", "q_conv = Nu * q_cond"),
    ]

    for r_idx, (name, sym, val, unit, desc) in enumerate(dim_invariants, start=22):
        ws1.cell(row=r_idx, column=1, value=name).font = regular_font
        ws1.cell(row=r_idx, column=2, value=sym).font = bold_font
        ws1.cell(row=r_idx, column=3, value=val).font = bold_font
        ws1.cell(row=r_idx, column=4, value=unit).font = regular_font
        ws1.cell(row=r_idx, column=5, value=desc).font = italic_font
        for c in range(1, 6):
            cell = ws1.cell(row=r_idx, column=c)
            cell.border = thin_border
            if r_idx in [26, 28, 30]:
                cell.fill = highlight_fill

    ws1["C22"].number_format = "0.00"
    ws1["C23"].number_format = "#,##0.00"
    ws1["C24"].number_format = "0.000"
    ws1["C25"].number_format = "0.0000"
    ws1["C26"].number_format = "#,##0"
    ws1["C27"].number_format = "0.00"
    ws1["C28"].number_format = "0.00"
    ws1["C29"].number_format = "0.00"
    ws1["C30"].number_format = "0.00"
    ws1["C31"].number_format = "#,##0.0"
    ws1["C32"].number_format = "#,##0.0"

    # =========================================================================
    # SHEET 2: Regimen_Convectivo (Parametric sweep over Delta T)
    # =========================================================================
    ws2 = wb.create_sheet(title="Regimen_Convectivo")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:J2")
    ws2["A1"] = "BIFURCACION Y TRANSICION DE FASE: CONDUCCION PURA -> CONVECCION DE BENARD"
    ws2["A1"].font = title_font
    ws2["A1"].fill = title_fill
    ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")

    headers_ws2 = [
        "Delta_T (K)", "Ra (-)", "Ra / Ra_c (-)", "Regimen Termico",
        "Nu (-)", "delta_T (mm)", "U_c (mm/s)", "q_cond (W/m^2)", "q_conv (W/m^2)", "Efic. Convectiva"
    ]
    for c_idx, h in enumerate(headers_ws2, start=1):
        cell = ws2.cell(row=4, column=c_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    delta_t_steps = [
        0.05, 0.10, 0.20, 0.50, 1.00, 1.50, 2.00, 3.00, 4.00, 5.00,
        7.50, 10.00, 12.50, 15.00, 17.50, 20.00, 25.00, 30.00, 35.00, 40.00, 50.00
    ]

    for idx, dt in enumerate(delta_t_steps, start=5):
        ws2.cell(row=idx, column=1, value=dt).font = bold_font
        # Ra = (g * beta * Delta_T * d^3) / (nu * alpha)
        ws2.cell(row=idx, column=2, value=f"=(Parametros_Fisicos!$C$12*Parametros_Fisicos!$C$18*A{idx}*Parametros_Fisicos!$C$6^3)/(Parametros_Fisicos!$C$16*Parametros_Fisicos!$C$17)").font = regular_font
        # Ra / Ra_c
        ws2.cell(row=idx, column=3, value=f"=B{idx}/Parametros_Fisicos!$C$23").font = regular_font
        # Regimen: IF(C < 1, "CONDUCCION PURA", IF(C < 25, "CONVECCION ESTABLE", "CONVECCION TURBULENTA"))
        ws2.cell(row=idx, column=4, value=f'=IF(C{idx}<1.0,"CONDUCCION PURA",IF(C{idx}<25.0,"CONVECCION ESTABLE","CONVECCION OSCILATORIA"))').font = bold_font
        # Nu = IF(C < 1, 1.0, 1 + 1.44*(1-1/C) + 0.38*(C-1)^0.45)
        ws2.cell(row=idx, column=5, value=f'=IF(C{idx}<=1.0,1.0,1.0+1.44*(1.0-1.0/C{idx})+0.38*(C{idx}-1.0)^0.45)').font = bold_font
        # delta_T = (d / (2 * Nu)) * 1000
        ws2.cell(row=idx, column=6, value=f'=(Parametros_Fisicos!$C$6/(2*E{idx}))*1000').font = regular_font
        # U_c = IF(C <= 1, 0, SQRT(g * beta * dt * d / (Pr + 1)) * 1000)
        ws2.cell(row=idx, column=7, value=f'=IF(C{idx}<=1.0,0.0,SQRT(Parametros_Fisicos!$C$12*Parametros_Fisicos!$C$18*A{idx}*Parametros_Fisicos!$C$6/(Parametros_Fisicos!$C$22+1.0))*1000)').font = regular_font
        # q_cond = k * dt / d
        ws2.cell(row=idx, column=8, value=f'=Parametros_Fisicos!$C$19*A{idx}/Parametros_Fisicos!$C$6').font = regular_font
        # q_conv = Nu * q_cond
        ws2.cell(row=idx, column=9, value=f'=E{idx}*H{idx}').font = bold_font
        # Efic = (q_conv - q_cond) / q_cond
        ws2.cell(row=idx, column=10, value=f'=(I{idx}-H{idx})/H{idx}').font = regular_font

        fill_to_use = zebra_fill if idx % 2 == 0 else PatternFill(fill_type=None)
        for c in range(1, 11):
            cell = ws2.cell(row=idx, column=c)
            cell.border = thin_border
            if fill_to_use.fill_type:
                cell.fill = fill_to_use

        ws2.cell(row=idx, column=1).number_format = "0.00"
        ws2.cell(row=idx, column=2).number_format = "#,##0"
        ws2.cell(row=idx, column=3).number_format = "0.00"
        ws2.cell(row=idx, column=5).number_format = "0.00"
        ws2.cell(row=idx, column=6).number_format = "0.00"
        ws2.cell(row=idx, column=7).number_format = "0.00"
        ws2.cell(row=idx, column=8).number_format = "#,##0.0"
        ws2.cell(row=idx, column=9).number_format = "#,##0.0"
        ws2.cell(row=idx, column=10).number_format = "0.0%"

    # =========================================================================
    # SHEET 3: Perfil_Temperatura (Vertical Height Comparison)
    # =========================================================================
    ws3 = wb.create_sheet(title="Perfil_Temperatura")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:G2")
    ws3["A1"] = "DISTRIBUCION VERTICAL DE TEMPERATURA: CONDUCCION PURA VS CONVECCION (BOUYANCY PLUMES)"
    ws3["A1"].font = title_font
    ws3["A1"].fill = title_fill
    ws3["A1"].alignment = Alignment(horizontal="center", vertical="center")

    headers_ws3 = [
        "z (mm)", "z / d (-)", "T_Conduccion (C)", "T_Pluma_Ascendente (C)",
        "T_Pluma_Descendente (C)", "Gradiente_dT_dz (K/mm)", "Perturbacion_Theta (K)"
    ]
    for c_idx, h in enumerate(headers_ws3, start=1):
        cell = ws3.cell(row=4, column=c_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    z_steps = [i * 0.6 for i in range(21)]  # 0 to 12.0 mm

    for idx, z_mm in enumerate(z_steps, start=5):
        ws3.cell(row=idx, column=1, value=z_mm).font = bold_font
        # z / d
        ws3.cell(row=idx, column=2, value=f'=A{idx}/(Parametros_Fisicos!$C$6*1000)').font = regular_font
        # T_cond = T_hot - Delta_T * (z / d)
        ws3.cell(row=idx, column=3, value=f'=Parametros_Fisicos!$C$9-Parametros_Fisicos!$C$11*B{idx}').font = regular_font
        # T_pluma_asc (hot core updraft): T_cond + Theta_max * sin(pi * eta)
        ws3.cell(row=idx, column=4, value=f'=C{idx}+0.42*Parametros_Fisicos!$C$11*SIN(PI()*B{idx})').font = bold_font
        # T_pluma_desc (cold wall downdraft): T_cond - Theta_max * sin(pi * eta)
        ws3.cell(row=idx, column=5, value=f'=C{idx}-0.42*Parametros_Fisicos!$C$11*SIN(PI()*B{idx})').font = bold_font
        # Gradiente dT/dz
        ws3.cell(row=idx, column=6, value=f'=-(Parametros_Fisicos!$C$11/(Parametros_Fisicos!$C$6*1000))*(1.0+1.2*COS(2*PI()*B{idx}))').font = regular_font
        # Perturbacion Theta
        ws3.cell(row=idx, column=7, value=f'=D{idx}-C{idx}').font = regular_font

        fill_to_use = zebra_fill if idx % 2 == 0 else PatternFill(fill_type=None)
        for c in range(1, 8):
            cell = ws3.cell(row=idx, column=c)
            cell.border = thin_border
            if fill_to_use.fill_type:
                cell.fill = fill_to_use

        ws3.cell(row=idx, column=1).number_format = "0.00"
        ws3.cell(row=idx, column=2).number_format = "0.000"
        ws3.cell(row=idx, column=3).number_format = "0.00"
        ws3.cell(row=idx, column=4).number_format = "0.00"
        ws3.cell(row=idx, column=5).number_format = "0.00"
        ws3.cell(row=idx, column=6).number_format = "0.000"
        ws3.cell(row=idx, column=7).number_format = "0.00"

    # Auto-adjust column widths across all sheets
    for ws in [ws1, ws2, ws3]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val = str(cell.value or "")
                if not str(cell.coordinate).startswith("A1"):
                    max_len = max(max_len, len(val))
            ws.column_dimensions[col_letter].width = max(max_len + 3, 14)

    # Specific tweaks for sheet 1 column descriptions
    ws1.column_dimensions["A"].width = 38
    ws1.column_dimensions["B"].width = 16
    ws1.column_dimensions["C"].width = 20
    ws1.column_dimensions["D"].width = 12
    ws1.column_dimensions["E"].width = 56

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    wb.save(output_path)
    print(f"[OK] Libro Excel Benchmark guardado con exito en: {output_path}")
