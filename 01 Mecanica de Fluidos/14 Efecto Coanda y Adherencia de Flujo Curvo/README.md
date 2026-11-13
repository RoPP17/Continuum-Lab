# Continuum Lab // 01 Mecánica de Fluidos: 14 Efecto Coandă y Adherencia de Flujo Curvo

## Resumen Ejecutivo
Simulación analítico-numérica y producción audiovisual de alta fidelidad del **Efecto Coandă** y la **Adherencia de Chorros Parietales Curvos** (Curved Wall Jets).
Un chorro plano de aire a alta velocidad ($U_0 = 32.5\ \mathrm{m/s}$, $\mathrm{Re}_{b0} = 32{,}285$) incide tangencialmente sobre un cilindro convexo ($R = 120\ \mathrm{mm}$). Debido a la restricción de arrastre de fluido entre el chorro y la pared, se genera una bolsa de succión subatmosférica localizada ($\Delta p_{\mathrm{wall}} < 0$).

Por equilibrio centrífugo normal a las líneas de corriente ($\partial p/\partial n = \rho u^2 / R$), el chorro se adhiere rígidamente a la superficie curva hasta ángulos de deflexión de $\theta_d \approx 84.5^\circ$. La desviación hacia abajo del flujo genera una fuerza de reacción neta ascendente ($F_L \approx 48.6\ \mathrm{N/m}$), ilustrando la base física del control de circulación, alas sopladas (Boeing YC-14, C-17 Globemaster) y colas de helicóptero NOTAR.

## Entregables
- **Videos Cinemáticos 9:16 UHD (1080x1920 @ 60 FPS)**:
  - `Efecto Coanda y Adherencia de Flujo Curvo ES.mp4`
  - `Coanda Effect and Curved Jet Deflection EN.mp4`
- **Póster Científico 16:9 UHD**: `coanda_poster.png`
- **Audio Procedural Stereo 44.1 kHz**: `coanda_cinematic_audio.wav`
- **Libro Excel Dinámico Benchmark**: `Coanda_Effect_Benchmark.xlsx`
- **Batería de Pruebas Unitarias**: `tests/test_coanda_effect.py`
