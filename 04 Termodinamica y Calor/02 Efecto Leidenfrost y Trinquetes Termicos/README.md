# Continuum Lab // 04 Termodinámica y Calor: Efecto Leidenfrost y Trinquetes Térmicos

## Descripción Física
Simulación analítica y cinemática de la levitación y autopropulsión de gotas de agua sobre metal caliente y trinquetes asimétricos (sawtooth micro-ratchets), gobernado por:
- El punto de Leidenfrost ($T_L \approx 210^\circ\text{C}$) y la transición al régimen de ebullición en película (*Film Boiling*).
- La teoría de lubricación de Navier-Stokes para el colchón de vapor ($h_0 \approx 58\ \mu\mathrm{m}$).
- La rectificación de escape de vapor y esfuerzo cortante viscoso $\tau_w = \mu_v \left. \frac{\partial u}{\partial z} \right|_h$ (Linke et al. PRL 2006), generando empuje $\mathbf{F}_{prop} \approx 42\ \mu\mathrm{N}$ y ascenso contra la gravedad a $12.5\ \mathrm{cm/s}$ sobre rampas de hasta $10.5^\circ$.
- Convección termocapilar interna de Marangoni ($\mathrm{Ma} \approx 4.8 \times 10^4$) con vórtices toroidales contrarrotantes.

## Especificaciones de Salida
- **Video:** Vertical 9:16 UHD (1080x1920 @ 60 FPS) bilingüe (ES / EN) en paleta Solar Incandescent.
- **Audio:** Síntesis procedural estéreo 44.1 kHz WAV (siseo de película de vapor, clics rítmicos de paso de trinquete, resonancia térmica sub-bass de 46 Hz y chimes cristalinos Marangoni).
- **Benchmark:** Libro dinámico Excel (`.xlsx`) con fórmulas abiertas sin hardcoding (directrices skill xlsx).
- **Póster:** Panorámico 16:9 UHD (1920x1080).

## Ejecución
```bash
python main.py --all
```
