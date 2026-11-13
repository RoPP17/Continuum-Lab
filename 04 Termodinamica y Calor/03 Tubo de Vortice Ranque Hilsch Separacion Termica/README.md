# Tubo de Vórtice de Ranque-Hilsch y Separación Térmica Espontánea
### The Ranque-Hilsch Vortex Tube & Spontaneous Thermal Separation
**Continuum Lab // Módulo 04: Termodinámica y Calor**

---

## 1. Fundamentos Físicos y Termodinámicos

El tubo de Ranque-Hilsch (descubierto por Georges J. Ranque en 1933 y perfeccionado por Rudolf Hilsch en 1946) es un dispositivo mecánico estático sin piezas móviles capaz de dividir una corriente única de gas comprimido a temperatura ambiente ($p_0 = 6\ \mathrm{bar}$, $T_0 = 20\ ^\circ\mathrm{C}$) en dos corrientes en contracorriente térmicamente separadas:
1. **Corriente Fría Central:** $T_c \approx -40.0\ ^\circ\mathrm{C}$ ($233\ \mathrm{K}$) evacuada por el diafragma axial izquierdo.
2. **Corriente Caliente Periférica:** $T_h \approx +100.0\ ^\circ\mathrm{C}$ ($373\ \mathrm{K}$) evacuada por la válvula cónica periférica derecha.

### Mecanismos de Separación de Energía

1. **Aceleración Centrífuga y Gradiente de Presión Radial:**
   La inyección tangencial a velocidades subsónicas altas o sónicas ($v_\theta \approx 315\ \mathrm{m/s}$) induce un vórtice a más de $850{,}000\ \mathrm{RPM}$ en un radio $R = 8\ \mathrm{mm}$. El equilibrio de cantidad de movimiento radial impone:
   $$\frac{\partial p}{\partial r} = \rho \frac{v_\theta^2}{r} \implies a_c = \frac{v_\theta^2}{r} > 10^6\ g$$

2. **Modelo de Vórtice Combinado de Rankine:**
   $$v_\theta(r) = \begin{cases} \Omega r & r \le r_c \quad (\text{Núcleo de rotación forzada}) \\ v_{\max} \left(\frac{r_c}{r}\right)^n & r > r_c \quad (\text{Vórtice libre amortiguado}) \end{cases}$$

3. **Transferencia de Trabajo Viscoso por Cizalla (Kassner-Knoernschild / Ahlborn):**
   Debido al gradiente de velocidad angular $\frac{\partial}{\partial r}\left(\frac{v_\theta}{r}\right)$, los esfuerzos viscosos cortantes realizan trabajo mecánico neto desde el núcleo central hacia el anillo exterior:
   $$\dot{W}_\tau = -\tau_{r\theta} v_\theta = -\mu r \frac{\partial}{\partial r}\left(\frac{v_\theta}{r}\right) v_\theta$$
   El núcleo pierde entalpía de estancamiento al realizar trabajo sobre las capas exteriores, expandiéndose y cayendo hasta $-40\ ^\circ\mathrm{C}$, mientras que el anillo exterior absorbe este trabajo y se disipa en calor hasta $+100\ ^\circ\mathrm{C}$.

4. **Conservación Estricta de la Primera Ley de la Termodinámica:**
   $$\dot{m} h_0 = \dot{m}_c h_c + \dot{m}_h h_h \implies T_0 = y_c T_c + (1 - y_c) T_h$$
   donde $y_c = \frac{\dot{m}_c}{\dot{m}} \approx 0.38$ es la fracción másica fría.

---

## 2. Arquitectura de Código del Módulo

```
04 Termodinamica y Calor/03 Tubo de Vortice Ranque Hilsch Separacion Termica/
├── main.py                               # Orquestador del pipeline de producción
├── README.md                             # Documentación técnica completa
├── src/
│   ├── physics/
│   │   ├── ranque_hilsch_sim.py         # Solucionador analítico de vórtice y entalpía
│   │   └── export_excel_benchmark.py     # Generador dinámico de Excel según directrices xlsx
│   ├── audio/
│   │   └── ranque_hilsch_audio.py       # Síntesis procedural de audio estéreo 44.1 kHz
│   └── visualization/
│       ├── render_ranque_hilsch_video.py # Renderer cinemático vertical 9:16 UHD @ 60 FPS
│       └── render_ranque_hilsch_poster.py# Generador de póster 16:9 (1920x1080)
└── tests/
    └── test_ranque_hilsch.py            # Suite de pruebas unitarias y layout QA
```

---

## 3. Guía de Ejecución y CLI

Para compilar todo el proyecto y renderizar los entregables:
```powershell
python "04 Termodinamica y Calor/03 Tubo de Vortice Ranque Hilsch Separacion Termica/main.py" --all
```

Para ejecutar únicamente los tests unitarios:
```powershell
pytest "04 Termodinamica y Calor/03 Tubo de Vortice Ranque Hilsch Separacion Termica/tests" -v
```

---

## 4. Entregables en Directorio RENDERS

- **Videos Master 9:16 UHD @ 60 FPS:**
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/videos/Tubo de Vortice Ranque Hilsch ES.mp4`
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/videos/Ranque Hilsch Vortex Tube EN.mp4`
- **Capturas Hero y Póster Científico:**
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/extra/capturas/ranque_hero_es.png`
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/extra/capturas/ranque_hero_en.png`
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/extra/capturas/ranque_poster.png`
- **Libro Dinámico de Excel:**
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/Ranque_Hilsch_Benchmark.xlsx`
- **Audio Procedural:**
  - `RENDERS/37 Tubo de Vortice Ranque Hilsch Separacion Termica/extra/audio/ranque_hilsch_audio.wav`
