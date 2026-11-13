# Continuum Lab // 01 Mecánica de Fluidos
## 19 Efecto Marangoni y Lágrimas de Vino en Paredes de Cristal

**Título Audiovisual:** *¿Por qué el vino 'llora' en la copa? | El Efecto Marangoni y Tensión Solutocapilar*  
*(Why Does Wine 'Weep' on Glass Walls? | The Marangoni Effect & Solutocapillary Tension)*

---

### 🔬 1. Fundamento Teórico y Físico (Purdue ME 50900 / Thomson 1855 / Marangoni 1871 / Troian 1989)

El fenómeno de las *"lágrimas de vino"* o *"piernas del vino"* (descubierto por James Thomson en 1855, hermano de Lord Kelvin, y formalizado por Carlo Marangoni en 1871) es un ejemplo canónico de **convección solutocapilar de Marangoni** acoplada a la teoría de lubricación en películas delgadas.

#### El Motor Termodinámico: Evaporación Diferencial
El vino es una disolución binaria compuesta principalmente por agua ($\sim 86\%$ vol) y etanol ($\sim 14\%$ vol). A $20\ ^\circ\mathrm{C}$, las propiedades de tensión superficial son drásticamente distintas:
* Agua pura: $\gamma_{\mathrm{water}} = 72.8\ \mathrm{mN/m}$
* Etanol puro: $\gamma_{\mathrm{ethanol}} = 22.3\ \mathrm{mN/m}$
* Vino bulk ($14\%$ ABV): $\gamma_{\mathrm{bulk}} \approx 50.5\ \mathrm{mN/m}$
* Sensibilidad solutal: $\frac{\partial \gamma}{\partial c} \approx -85.0\ \mathrm{mN/m}$ por unidad de fracción másica.

Al agitar o mover el vino en una copa de cristal, se establece una película microscópica adherida al menisco ($h_0 \sim 20\text{--}30\ \mu\mathrm{m}$). Debido a que la presión de vapor del etanol ($5.9\ \mathrm{kPa}$) es casi el triple que la del agua ($2.3\ \mathrm{kPa}$), el alcohol se evapora preferencialmente con rapidez en la película delgada.

Esta pérdida de alcohol incrementa la proporción de agua y, por ende, **aumenta la tensión superficial en la parte alta de la pared** ($\Delta \gamma \approx 7.0\ \mathrm{mN/m}$), generando un esfuerzo cortante tangencial de Marangoni:

$$\tau_M = \nabla_s \gamma = \left|\frac{\partial \gamma}{\partial c}\right| \frac{dc}{dz} \approx 0.389\ \mathrm{Pa}$$

#### Teoría de Lubricación y Ascenso contra la Gravedad
El balance de cantidad de movimiento tangencial en la aproximación de lubricación ($h \ll L$):

$$\mu \frac{\partial^2 u}{\partial y^2} - \rho g = 0$$

con condiciones de frontera:
1. En la pared de cristal ($y = 0$): No deslizamiento, $u(0) = 0$.
2. En la superficie libre ($y = h$): Balance de esfuerzo cortante Marangoni, $\left.\mu \frac{\partial u}{\partial y}\right|_{y=h} = \tau_M$.

Integrando dos veces se obtiene el **perfil analítico de velocidad**:

$$u(y) = \frac{\tau_M}{\mu} y - \frac{\rho g}{\mu}\left(h y - \frac{y^2}{2}\right)$$

El caudal volumétrico trepador neto por unidad de ancho es:

$$q(h) = \int_0^h u(y)\,dy = \frac{\tau_M h^2}{2\mu} - \frac{\rho g h^3}{3\mu}$$

#### Condición Crítica de Ascenso
Para que el fluido trepe hacia arriba contra la gravedad ($q > 0$):

$$\frac{\tau_M h^2}{2\mu} > \frac{\rho g h^3}{3\mu} \iff h < h_c = \frac{3\tau_M}{2\rho g} \approx 60.6\ \mu\mathrm{m}$$

Como la película inicial tiene $h_0 \approx 25\ \mu\mathrm{m} < h_c$, la tracción superficial de Marangoni aplasta a la gravedad por un factor de 3x a 5x, arrastrando fluido hacia arriba a velocidades de $u_{\mathrm{surf}} \approx 14.3\ \mathrm{mm/s}$.

#### Acumulación en Cresta e Inestabilidad Capilar (Troian et al. 1989)
En la línea de contacto superior, el líquido trepador se acumula formando una cresta gruesa ($h_{\mathrm{ridge}} \sim 180\ \mu\mathrm{m} > h_c$). Aquí la gravedad se vuelve dominante. La línea de contacto sufre una **inestabilidad capilar tipo Rayleigh**, cuya longitud de onda más inestable es:

$$\lambda_c = 2\pi \sqrt{\frac{\gamma h_0}{3\tau_M}} \approx 6.4\ \mathrm{mm}$$

En una copa estándar con perímetro $C \approx 204\ \mathrm{mm}$, esto genera:

$$N_{\mathrm{tears}} = \frac{\pi D}{\lambda_c} \approx 32\ \text{lágrimas alrededor de la copa}$$

Cada lóbulo estrangula una gota ($R_{\mathrm{drop}} \approx 0.95\ \mathrm{mm}$) que rueda hacia abajo al cáliz a velocidad terminal $v_{\mathrm{tear}} = \frac{\rho g R_{\mathrm{drop}}^2}{8\mu} \approx 22.5\ \mathrm{mm/s}$, cerrando un ciclo termodinámico continuo.

---

### 📂 2. Estructura del Módulo

```text
19 Efecto Marangoni y Lagrimas de Vino/
├── src/
│   ├── physics/
│   │   ├── marangoni_sim.py            # Solucionador analítico de lubricación y tensión
│   │   └── export_excel_benchmark.py   # Generador del libro Excel Benchmark (.xlsx)
│   ├── audio/
│   │   └── marangoni_audio.py          # Diseño sonoro procedural 44.1 kHz estéreo
│   └── visualization/
│       ├── render_marangoni_video.py   # Renderizador vertical 9:16 UHD @ 60 FPS
│       └── render_marangoni_poster.py  # Póster horizontal 16:9 de alta resolución
├── tests/
│   └── test_marangoni.py               # Suite de pruebas unitarias y Visual QA
├── main.py                             # Master pipeline CLI
└── README.md                           # Documentación técnica
```

---

### 🚀 3. Instrucciones de Ejecución

```bash
# Ejecutar todo el pipeline (Excel, audio, póster y videos 9:16)
python main.py --all

# Ejecutar únicamente la suite de pruebas unitarias
pytest tests/ -v
```
