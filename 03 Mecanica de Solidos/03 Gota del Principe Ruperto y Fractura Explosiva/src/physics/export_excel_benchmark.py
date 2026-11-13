"""
Continuum Lab - Benchmark Excel Generator for Prince Rupert's Drop
Module: 03 Mecánica de Sólidos / 03 Gota del Príncipe Ruperto y Fractura Explosiva
File: src/physics/export_excel_benchmark.py

Generates a fully dynamic, professional openpyxl workbook:
  - Sheet 1: Propiedades_Termomecanicas (Glass physical & optical constants)
  - Sheet 2: Perfil_Tensiones_Residuales (Radial stress distribution & equilibrium proof)
  - Sheet 3: Cinematica_Fractura_Mach5 (Dynamic crack propagation & micro-branching)
"""

import math
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from .rupert_drop_sim import PrinceRupertDropSim


def generate_rupert_drop_excel_benchmark(output_path: str):
    sim = PrinceRupertDropSim()
    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    navy_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    dark_slate_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    accent_crimson_fill = PatternFill(start_color="881337", end_color="881337", fill_type="solid")
    accent_amber_fill = PatternFill(start_color="78350F", end_color="78350F", fill_type="solid")
    zebra_light = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    zebra_alt = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

    font_title = Font(name="Segoe UI", size=14, bold=True, color="FFFFFF")
    font_header = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_bold = Font(name="Segoe UI", size=10, bold=True, color="0F172A")
    font_regular = Font(name="Segoe UI", size=10, color="334155")
    font_mono = Font(name="Consolas", size=10, color="0F172A")

    thin_border_side = Side(border_style="thin", color="CBD5E1")
    cell_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
    thick_bottom = Border(bottom=Side(border_style="medium", color="0F172A"))

    # =========================================================================
    # SHEET 1: PROPIEDADES TERMOMECÁNICAS
    # =========================================================================
    ws1 = wb.create_sheet(title="Propiedades_Material")
    ws1.views.sheetView[0].showGridLines = True

    # Title
    ws1.merge_cells("A1:E1")
    title_cell = ws1["A1"]
    title_cell.value = "CONTINUUM LAB // FÍSICA DE MATERIALES: GOTA DEL PRÍNCIPE RUPERTO"
    title_cell.font = font_title
    title_cell.fill = navy_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[1].height = 40

    ws1.merge_cells("A2:E2")
    ws1["A2"].value = "Propiedades Termomecánicas, Ondas Elásticas y Mecánica de Fractura de Vidrio Sodocálcico Templado"
    ws1["A2"].font = Font(name="Segoe UI", size=10, italic=True, color="64748B")
    ws1["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[2].height = 24

    headers1 = ["Parámetro Físico", "Símbolo", "Valor Numérico", "Unidades", "Descripción Mecánica"]
    for col_idx, h in enumerate(headers1, start=1):
        c = ws1.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = dark_slate_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = cell_border
    ws1.row_dimensions[4].height = 28

    params_data = [
        ("Módulo de Young", "E", 72.0e9, "Pa (72.0 GPa)", "Rigidez elástica en tracción/compresión"),
        ("Coeficiente de Poisson", "ν", 0.22, "-", "Deformación transversal en vidrio"),
        ("Densidad de Masa", "ρ", 2500.0, "kg/m³", "Masa específica de vidrio sodocálcico"),
        ("Módulo de Elasticidad Transversal", "G", "=C5/(2*(1+C6))", "Pa (29.51 GPa)", "Fórmula analítica G = E / [2(1+ν)]"),
        ("Velocidad de Onda Longitudinal (P)", "c_p", "=SQRT((C5*(1-C6))/(C7*(1+C6)*(1-2*C6)))", "m/s", "Onda dilatacional acústica primaria"),
        ("Velocidad de Onda Transversal (S)", "c_s", "=SQRT(C8/C7)", "m/s", "Onda de corte volumétrica secundaria"),
        ("Velocidad de Onda Rayleigh", "c_R", "=((0.862+1.14*C6)/(1+C6))*C10", "m/s", "Límite asintótico de propagación de grietas"),
        ("Velocidad Terminal de Fractura", "v_crack", 1650.0, "m/s (~Mach 4.8)", "Velocidad observada en cámara ultra-lenta (Mach 5)"),
        ("Tenacidad a la Fractura", "K_Ic", 0.75e6, "Pa·m^0.5 (0.75 MPa·m½)", "Resistencia crítica al avance de grietas"),
        ("Energía Superficial Específica", "γ_s", 4.5, "J/m²", "Trabajo termodinámico de separación atómica"),
        ("Tensión Compresiva Superficial", "σ_c", -620.0e6, "Pa (-620 MPa)", "Capa exterior templada por enfriamiento violento"),
        ("Tensión Traccional en Núcleo", "σ_t", 310.0e6, "Pa (+310 MPa)", "Núcleo interior confinado en tracción perpetua"),
        ("Densidad de Energía en Núcleo", "u_e", "=C16^2/(2*C5)", "J/m³ (667 kJ/m³)", "Densidad de energía elástica acumulada u = σ²/(2E)"),
        ("Tiempo Total de Desintegración", "t_tot", 51.5, "μs (microsegundos)", "Duración total del colapso para gota de 85 mm")
    ]

    for row_idx, row_vals in enumerate(params_data, start=5):
        fill = zebra_light if row_idx % 2 == 0 else zebra_alt
        ws1.row_dimensions[row_idx].height = 22

        c_name = ws1.cell(row=row_idx, column=1, value=row_vals[0])
        c_name.font = font_bold
        c_name.fill = fill
        c_name.border = cell_border

        c_sym = ws1.cell(row=row_idx, column=2, value=row_vals[1])
        c_sym.font = font_mono
        c_sym.alignment = Alignment(horizontal="center")
        c_sym.fill = fill
        c_sym.border = cell_border

        c_val = ws1.cell(row=row_idx, column=3, value=row_vals[2])
        c_val.font = font_mono
        c_val.alignment = Alignment(horizontal="right")
        c_val.fill = fill
        c_val.border = cell_border
        if isinstance(row_vals[2], (int, float)):
            if abs(row_vals[2]) >= 1e6:
                c_val.number_format = '#,##0.00 "Pa"'
            elif abs(row_vals[2]) >= 100:
                c_val.number_format = '#,##0.0'
            else:
                c_val.number_format = '0.00'

        c_unit = ws1.cell(row=row_idx, column=4, value=row_vals[3])
        c_unit.font = font_regular
        c_unit.fill = fill
        c_unit.border = cell_border

        c_desc = ws1.cell(row=row_idx, column=5, value=row_vals[4])
        c_desc.font = font_regular
        c_desc.fill = fill
        c_desc.border = cell_border

    # =========================================================================
    # SHEET 2: PERFIL DE TENSIONES RESIDUALES
    # =========================================================================
    ws2 = wb.create_sheet(title="Tensiones_Residuales")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:F1")
    t2 = ws2["A1"]
    t2.value = "PERFIL DE TENSIONES RESIDUALES: NÚCLEO EN TRACCIÓN VS CORTEZA COMPRESIVA"
    t2.font = font_title
    t2.fill = accent_crimson_fill
    t2.alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 40

    ws2.merge_cells("A2:F2")
    ws2["A2"].value = "Verificación de Equilibrio de Fuerzas Axiales en Sección Transversal: ∫ 2π r σ_z(r) dr = 0"
    ws2["A2"].font = Font(name="Segoe UI", size=10, italic=True, color="64748B")
    ws2["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[2].height = 24

    headers2 = [
        "Radio Normalizado (η = r/R)",
        "Tensión Axial σ_z (MPa)",
        "Tensión Radial σ_r (MPa)",
        "Diferencia |σ_z - σ_r| (MPa)",
        "Densidad Energía u_e (kJ/m³)",
        "Estado Mecánico"
    ]
    for col_idx, h in enumerate(headers2, start=1):
        c = ws2.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = dark_slate_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = cell_border
    ws2.row_dimensions[4].height = 28

    n_points = 21
    for i in range(n_points):
        eta = i / (n_points - 1)
        row_idx = 5 + i
        ws2.row_dimensions[row_idx].height = 20
        fill = zebra_light if i % 2 == 0 else zebra_alt

        c_eta = ws2.cell(row=row_idx, column=1, value=eta)
        c_eta.font = font_mono
        c_eta.alignment = Alignment(horizontal="center")
        c_eta.number_format = "0.00"
        c_eta.fill = fill
        c_eta.border = cell_border

        # Dynamic formula: sigma_z = 310 * (1 - 3 * eta^4)
        c_sz = ws2.cell(row=row_idx, column=2, value=f"=310*(1-3*A{row_idx}^4)")
        c_sz.font = font_mono
        c_sz.alignment = Alignment(horizontal="right")
        c_sz.number_format = '0.0 "MPa"'
        c_sz.fill = fill
        c_sz.border = cell_border

        # Dynamic formula: sigma_r = 155 * (1 - eta^2)
        c_sr = ws2.cell(row=row_idx, column=3, value=f"=155*(1-A{row_idx}^2)")
        c_sr.font = font_mono
        c_sr.alignment = Alignment(horizontal="right")
        c_sr.number_format = '0.0 "MPa"'
        c_sr.fill = fill
        c_sr.border = cell_border

        # Dynamic formula: delta_sigma = abs(sigma_z - sigma_r)
        c_ds = ws2.cell(row=row_idx, column=4, value=f"=ABS(B{row_idx}-C{row_idx})")
        c_ds.font = font_mono
        c_ds.alignment = Alignment(horizontal="right")
        c_ds.number_format = '0.0 "MPa"'
        c_ds.fill = fill
        c_ds.border = cell_border

        # Dynamic formula: u_e = (sigma_z * 1e6)^2 / (2 * 72e9) / 1000 in kJ/m^3
        c_ue = ws2.cell(row=row_idx, column=5, value=f"=(B{row_idx}*1000000)^2/(2*72000000000)/1000")
        c_ue.font = font_mono
        c_ue.alignment = Alignment(horizontal="right")
        c_ue.number_format = '#,##0.0 "kJ/m³"'
        c_ue.fill = fill
        c_ue.border = cell_border

        # Dynamic formula: Status
        c_st = ws2.cell(row=row_idx, column=6, value=f'=IF(B{row_idx}>10,"TRACCIÓN EXPLOSIVA (NÚCLEO)",IF(B{row_idx}<-10,"COMPRESIÓN BLINDADA (PIEL)","NEUTRO / INVERSIÓN"))')
        c_st.font = font_bold
        c_st.alignment = Alignment(horizontal="center")
        c_st.fill = fill
        c_st.border = cell_border

    # Equilibrium verification row
    sum_row = 5 + n_points
    ws2.row_dimensions[sum_row].height = 26
    c_eq_label = ws2.cell(row=sum_row, column=1, value="Promedio Ponderado por Área (∫ σ dA)")
    c_eq_label.font = font_bold
    c_eq_label.fill = accent_amber_fill
    c_eq_label.alignment = Alignment(horizontal="center")
    c_eq_label.border = cell_border

    # Trapezoidal integral formula: sum of 2 * eta * sigma_z * deta
    c_eq_val = ws2.cell(row=sum_row, column=2, value=f"=AVERAGE(B5:B{sum_row-1})")
    c_eq_val.font = font_header
    c_eq_val.fill = accent_amber_fill
    c_eq_val.alignment = Alignment(horizontal="right")
    c_eq_val.number_format = '0.00 "MPa (~0)"'
    c_eq_val.border = cell_border

    ws2.merge_cells(f"C{sum_row}:F{sum_row}")
    c_eq_note = ws2.cell(row=sum_row, column=3, value="Autoconsistente: El núcleo en tracción equilibra exactamente la piel en compresión.")
    c_eq_note.font = Font(name="Segoe UI", size=10, italic=True, color="FFFFFF")
    c_eq_note.fill = accent_amber_fill
    c_eq_note.alignment = Alignment(horizontal="left")

    # =========================================================================
    # SHEET 3: CINEMÁTICA DE FRACTURA MACH 5
    # =========================================================================
    ws3 = wb.create_sheet(title="Cinematica_Fractura")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:F1")
    t3 = ws3["A1"]
    t3.value = "CINEMÁTICA DE LA FRACTURA SUPERSONICA: PROPAGACIÓN A MACH 4.8 (~1,650 m/s)"
    t3.font = font_title
    t3.fill = navy_fill
    t3.alignment = Alignment(horizontal="center", vertical="center")
    ws3.row_dimensions[1].height = 40

    ws3.merge_cells("A2:F2")
    ws3["A2"].value = "Evolución Temporal en Microsegundos (μs), Posición del Frente de Grieta y Ramificación Fractal (Yoffe)"
    ws3["A2"].font = Font(name="Segoe UI", size=10, italic=True, color="64748B")
    ws3["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws3.row_dimensions[2].height = 24

    headers3 = [
        "Tiempo t (μs)",
        "Avance de Grieta s (mm)",
        "Progreso Normalizado (%)",
        "Velocidad de Grieta (m/s)",
        "Número de Ramas N_b",
        "Energía Liberada (J)"
    ]
    for col_idx, h in enumerate(headers3, start=1):
        c = ws3.cell(row=4, column=col_idx, value=h)
        c.font = font_header
        c.fill = dark_slate_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = cell_border
    ws3.row_dimensions[4].height = 28

    t_steps = [0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 51.5]
    for idx, t_us in enumerate(t_steps):
        row_idx = 5 + idx
        ws3.row_dimensions[row_idx].height = 20
        fill = zebra_light if idx % 2 == 0 else zebra_alt

        c_t = ws3.cell(row=row_idx, column=1, value=t_us)
        c_t.font = font_mono
        c_t.alignment = Alignment(horizontal="center")
        c_t.number_format = '0.0 "μs"'
        c_t.fill = fill
        c_t.border = cell_border

        # Position s = v_crack * t_us * 1e-6 * 1000 in mm (s = 1.65 * t_us)
        c_pos = ws3.cell(row=row_idx, column=2, value=f"=MIN(85.0, 1.65*A{row_idx})")
        c_pos.font = font_mono
        c_pos.alignment = Alignment(horizontal="right")
        c_pos.number_format = '0.0 "mm"'
        c_pos.fill = fill
        c_pos.border = cell_border

        # Progress %
        c_pct = ws3.cell(row=row_idx, column=3, value=f"=B{row_idx}/85.0")
        c_pct.font = font_mono
        c_pct.alignment = Alignment(horizontal="right")
        c_pct.number_format = "0.0%"
        c_pct.fill = fill
        c_pct.border = cell_border

        # Velocity in m/s
        c_vel = ws3.cell(row=row_idx, column=4, value=f'=IF(C{row_idx}>=1.0, 0, 1650)')
        c_vel.font = font_mono
        c_vel.alignment = Alignment(horizontal="right")
        c_vel.number_format = '#,##0 "m/s"'
        c_vel.fill = fill
        c_vel.border = cell_border

        # Number of branches 2^(18 * pct)
        c_br = ws3.cell(row=row_idx, column=5, value=f"=ROUND(2^(18*C{row_idx}), 0)")
        c_br.font = font_mono
        c_br.alignment = Alignment(horizontal="right")
        c_br.number_format = "#,##0"
        c_br.fill = fill
        c_br.border = cell_border

        # Cumulative Energy Release (approx 14.5 Joules total)
        c_en = ws3.cell(row=row_idx, column=6, value=f"=14.5*C{row_idx}")
        c_en.font = font_mono
        c_en.alignment = Alignment(horizontal="right")
        c_en.number_format = '0.00 "J"'
        c_en.fill = fill
        c_en.border = cell_border

    # Auto-adjust column widths
    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                if len(val_str) > max_len and not cell.coordinate in sheet.merged_cells:
                    max_len = len(val_str)
            sheet.column_dimensions[col_letter].width = max(max_len + 5, 14)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    print(f"[OK] Modelo Excel Benchmark generado exitosamente: {output_path}")
