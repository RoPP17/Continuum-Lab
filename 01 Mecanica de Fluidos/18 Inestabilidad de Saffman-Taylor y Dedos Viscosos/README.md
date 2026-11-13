# Continuum Lab // 01 Mecánica de Fluidos
## 18 Inestabilidad de Saffman-Taylor y Dedos Viscosos en Celda de Hele-Shaw

**Título Audiovisual:** *¿Por qué el agua dentro de aceite crea ÁRBOLES FRACTALES en lugar de un círculo?*  
*(Why Does Water Injected Into Oil Grow FRACTAL TREES Instead of a Circle?)*

---

### 🔬 1. Fundamento Teórico y Físico (Purdue ME 50900 / Paterson 1981)

En una celda de Hele-Shaw formada por dos placas paralelas separadas por una brecha capilar estrecha $b \ll L$, el flujo de Stokes tridimensional se promedia a través del espesor ($z \in [-b/2, b/2]$), colapsando en un flujo potencial bidimensional gobernado por la **Ley de Darcy**:

$$\vec{u} = -\frac{b^2}{12\mu} \nabla p = -\frac{k}{\mu} \nabla p$$

donde $k = b^2/12$ es la permeabilidad intrínseca del medio confinado.

Debido a la incompresibilidad del fluido ($\nabla \cdot \vec{u} = 0$), el campo de presiones satisface la **Ecuación de Laplace**:

$$\nabla^2 p = 0$$

#### La Inestabilidad de Saffman-Taylor (1958)
Cuando un fluido de baja viscosidad ($\mu_1$, e.g. agua teñida $\mu_1 = 1.0\ \mathrm{mPa\cdot s}$) desplaza radialmente a un fluido de alta viscosidad ($\mu_2$, e.g. aceite de silicona $\mu_2 = 1.25\ \mathrm{Pa\cdot s}$), el contraste viscoso colosal $M = \mu_2 / \mu_1 = 1{,}250 \gg 1$ vuelve linealmente inestable a la interfase circular.

Cualquier perturbación azimutal $\delta r(\theta) \propto \cos(m\theta)$ experimenta un gradiente de presión mucho más empinado en la fase viscosa exterior, acelerando la protuberancia hacia adelante. La tensión superficial interfacial $\gamma$ actúa como mecanismo estabilizante amortiguando las curvaturas agudas (salto capilar de Young-Laplace $\Delta p = \gamma \kappa$).

La relación de dispersión analítica de Paterson (1981) predice la tasa de crecimiento $\sigma(m)$:

$$\sigma(m) = \frac{U}{R}(m-1)\frac{\mu_2 - \mu_1}{\mu_1 + \mu_2} - \frac{b^2 \gamma}{12(\mu_1+\mu_2)R^3} m(m^2-1)$$

* **Modo Crítico de Corte:** $m_c = \sqrt{1 + \frac{12(\mu_2-\mu_1)UR^2}{b^2 \gamma}}$
* **Modo Dominante de Máximo Crecimiento:** $m^* \approx \frac{m_c}{\sqrt{3}}$ (Inicia los primeros 8 dedos primarios).
* **Bifurcación de Puntas (Tip-Splitting):** Cuando el ancho de un dedo supera $\lambda_c = 2\pi b \sqrt{\frac{\gamma}{12\mu_2 U_{\mathrm{tip}}}}$, la punta plana se bifurca en dos ramas hijas.
* **Dimensión Fractal:** El árbol dendrítico resultante pertenece a la clase de universalidad de Agregación Limitada por Difusión (DLA), con dimensión fractal de Hausdorff $D_f \approx 1.71 \pm 0.04$.

---

### 📂 2. Estructura del Módulo

```text
18 Inestabilidad de Saffman-Taylor y Dedos Viscosos/
├── src/
│   ├── physics/
│   │   ├── saffman_taylor_sim.py       # Solucionador analítico de Hele-Shaw, Darcy y DLA
│   │   └── export_excel_benchmark.py   # Generador del libro Excel Benchmark (.xlsx)
│   ├── audio/
│   │   └── saffman_taylor_audio.py     # Diseño sonoro procedural 44.1 kHz estéreo
│   └── visualization/
│       ├── render_saffman_taylor_video.py  # Renderizador vertical 9:16 UHD @ 60 FPS
│       └── render_saffman_taylor_poster.py # Póster horizontal 16:9 de alta resolución
├── tests/
│   └── test_saffman_taylor.py          # Suite de pruebas unitarias y Visual QA
├── main.py                             # Master pipeline CLI
└── README.md                           # Documentación técnica
```

---

### 🚀 3. Instrucciones de Ejecución

```bash
# Ejecutar la suite completa (benchmark excel, audio, póster y videos ES/EN)
python main.py --all

# Renderizar únicamente los videos verticales 9:16 UHD @ 60 FPS
python main.py --video --lang ALL

# Ejecutar las pruebas unitarias
pytest tests/
```
