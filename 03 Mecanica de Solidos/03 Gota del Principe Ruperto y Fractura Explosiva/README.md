# Continuum Lab // 03 Mecánica de Sólidos: Gota del Príncipe Ruperto y Fractura Explosiva

## 1. Descripción del Proyecto
Simulación computacional, análisis elastodinámico y renderizado cinemático de ultra-alta definición (9:16 UHD a 60 FPS) de la **Gota del Príncipe Ruperto** (*Prince Rupert's Drop*). 

Este fenómeno físico representa una de las mayores paradojas de la ciencia de materiales:
- **Cabeza Indestructible:** Resiste martillazos, proyectiles balísticos (.38 Special) y presiones hidráulicas de más de $18.5\text{ kN}$ sin romperse, gracias a una coraza residual de compresión de $-620\text{ MPa}$.
- **Talón de Aquiles:** Al quebrar levemente la punta de la cola ($< 35\ \mu\text{m}$), se libera una grieta catastrófica que viaja a velocidad supersónica terminal de $1,650\text{ m/s}$ ($\approx \text{Mach } 4.8$), pulverizando la totalidad del vidrio en una explosión fractal gobernada por la inestabilidad de Yoffe.

---

## 2. Fundamentos Físicos y Matemáticos

### 2.1 Templado Térmico y Tensiones Residuales Autoconsistentes
Cuando el vidrio fundido a $1,400^\circ\text{C}$ cae en agua fría a $20^\circ\text{C}$, la corteza exterior se solidifica casi instantáneamente mientras el núcleo sigue líquido. Al enfriarse el núcleo, este intenta contraerse pero la coraza rígida se lo impide, estableciendo un campo autoequilibrado:
$$\int_0^R 2\pi r \sigma_z(r)\, dr = 0$$

Distribución radial adimensional en función de $\eta = r/R \in [0, 1]$:
$$\sigma_z(\eta) = \sigma_{\text{tens}} \left(1 - 3\eta^4\right)$$
- En el núcleo ($\eta = 0$): $\sigma_z = +310\text{ MPa}$ (tracción hidrostática severa).
- En la superficie ($\eta = 1$): $\sigma_z = -620\text{ MPa}$ (compresión de blindaje).
- Eje neutro ($\sigma_z = 0$): $\eta = (1/3)^{1/4} \approx 0.7598$.

### 2.2 Velocidades de Onda y Límite de Rayleigh
En medios elásticos lineales isotrópicos:
- **Onda Dilatacional (P):** $c_p = \sqrt{\frac{E(1-\nu)}{\rho(1+\nu)(1-2\nu)}} \approx 5,660\text{ m/s}$
- **Onda Transversal (S):** $c_s = \sqrt{\frac{G}{\rho}} \approx 3,435\text{ m/s}$
- **Onda Superficial de Rayleigh:** $c_R \approx \frac{0.862 + 1.14\nu}{1+\nu} c_s \approx 3,130\text{ m/s}$
- **Velocidad Terminal de Grieta (Experimental Chaudhri/Field):** $v_{\text{crack}} \approx 1,650\text{ m/s} \approx 0.53\, c_R$ ($\approx \text{Mach } 4.81$).

### 2.3 Densidad de Energía Elástica Acumulada
$$u_e = \frac{\sigma_{\text{tens}}^2}{2E} = \frac{(310\times 10^6)^2}{2 \times 72 \times 10^9} \approx 6.67 \times 10^5\text{ J/m}^3 = 667\text{ kJ/m}^3$$
Esta colosal densidad de energía almacenada se convierte casi instantáneamente en energía superficial y ondas acústicas expansivas al perturbar la cola.

---

## 3. Estructura del Módulo
```
03 Gota del Principe Ruperto y Fractura Explosiva/
├── src/
│   ├── physics/
│   │   ├── rupert_drop_sim.py            # Motor analítico y numérico
│   │   └── export_excel_benchmark.py     # Generador de libro Excel con fórmulas dinámicas
│   ├── audio/
│   │   └── rupert_audio.py               # Síntesis procedural estéreo 44.1 kHz (Mach boom + chimes)
│   └── visualization/
│       ├── render_rupert_video.py        # Renderizador 9:16 UHD 60 FPS con telemetría TeX
│       └── render_rupert_poster.py       # Póster científico 16:9
├── tests/
│   └── test_rupert_drop.py               # 6 pruebas unitarias físicas (pytest)
├── main.py                               # Pipeline CLI principal
└── README.md
```

---

## 4. Comandos de Ejecución

```bash
# 1. Ejecutar tests unitarios
python -m pytest tests/test_rupert_drop.py

# 2. Resumen físico en consola
python main.py

# 3. Pipeline completo (Excel, póster, audio y videos ES/EN)
python main.py --all
```
