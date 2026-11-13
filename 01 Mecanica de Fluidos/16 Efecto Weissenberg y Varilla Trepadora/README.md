# Suite 24: El Efecto Weissenberg y la Varilla Trepadora (Rod-Climbing Flow)

**Continuum Lab** // Módulo Temático: `01 Mecánica de Fluidos`  
**Video ID:** `34_WEISSENBERG`  
**Render Output:** `RENDERS/34 Efecto Weissenberg y Varilla Trepadora`  
**Formato de Salida:** Vertical 9:16 UHD (1080x1920 @ 60 FPS) & Póster 16:9 (1920x1080)

---

## 🔬 Fundamento Físico y Reológico

Cuando una varilla cilíndrica vertical de radio $R_1$ gira con velocidad angular $\Omega_1$ en un fluido newtoniano (agua, aire, aceite mineral), la aceleración centrífuga $\rho v_\theta^2 / r$ expulsa el fluido hacia el exterior, creando una depresión parabólica central (vórtice gravitatorio cóncavo):

$$h_{\mathrm{Newton}}(r) = -\frac{\Omega_1^2 R_1^4}{2 g r^2}$$

Sin embargo, en un **fluido viscoelástico** (soluciones poliméricas como poliacrilamida, óxido de polietileno, o soluciones micelares tipo champú), las macromoléculas disueltas se desenrollan y se estiran a lo largo de las líneas de corriente circulares azimutales ($\theta$). Este estiramiento genera una tensión elástica uniaxial en la dirección del flujo conocida como la **Primera Diferencia de Tensiones Normales**:

$$N_1(\dot{\gamma}) \equiv \tau_{\theta\theta} - \tau_{rr} = \Psi_1 \dot{\gamma}^2 > 0$$

Al curvarse las líneas de corriente alrededor del cilindro, esta tensión azimutal actúa como una serie de bandas de goma elásticas bajo tensión, produciendo una fuerza volumétrica radial compresiva hacia el eje central (*estrangulamiento elástico* o *hoop stress*):

$$f_r = -\frac{\tau_{\theta\theta} - \tau_{rr}}{r} = -\frac{N_1(r)}{r} < 0$$

Dado que el fluido es incompresible ($\nabla \cdot \mathbf{v} = 0$), el líquido empujado radialmente hacia el cilindro no tiene otra vía de escape que **trepar verticalmente por la varilla en contra de la gravedad y de la inercia**.

### Solución Exacta de Joseph & Fosdick (1973)

Integrando las ecuaciones de cantidad de movimiento de Cauchy para un fluido de segundo orden (Second-Order Fluid):

$$h(r) = \frac{\Omega_1^2 R_1^4}{\rho g} \left[ \frac{2\Psi_1 + 4\Psi_2}{r^4} - \frac{1}{2 r^2} \right]$$

En la superficie de la varilla $r = R_1$:

$$h(R_1) = \frac{\Omega_1^2 R_1^2}{g} \left[ \frac{2\Psi_1 + 4\Psi_2}{\rho R_1^2} - \frac{1}{2} \right]$$

### Criterio de Trepado

El fluido trepará por la varilla ($h(R_1) > 0$) si y solo si la elasticidad normal domina sobre la inercia centrífuga:

$$\Psi_1 + 2\Psi_2 > \frac{1}{4} \rho R_1^2$$

En nuestro modelo:
- $R_1 = 8.0\ \mathrm{mm}$, $\Omega_1 = 28.0\ \mathrm{rad/s}$ (~267 RPM)
- $\rho = 1045\ \mathrm{kg/m^3}$, $\eta_0 = 1.85\ \mathrm{Pa\cdot s}$, $\lambda_1 = 0.22\ \mathrm{s}$
- $\Psi_1 = 0.48\ \mathrm{Pa\cdot s^2}$, $\Psi_2 = -0.048\ \mathrm{Pa\cdot s^2}$
- Umbral inercial: $\frac{1}{4}\rho R_1^2 = 0.0167\ \mathrm{Pa\cdot s^2}$
- Factor elástico: $\Psi_1 + 2\Psi_2 = 0.384\ \mathrm{Pa\cdot s^2} \approx 23\times$ mayor que el umbral inercial.
- Altura de trepado neta: $h(R_1) \approx +54.2\ \mathrm{mm}$ (mientras que un fluido newtoniano sufriría un hundimiento de $-4.0\ \mathrm{mm}$).

---

## 📁 Arquitectura del Módulo

```text
16 Efecto Weissenberg y Varilla Trepadora/
├── README.md
├── main.py
├── src/
│   ├── physics/
│   │   ├── weissenberg_sim.py
│   │   └── export_excel_benchmark.py
│   ├── audio/
│   │   └── weissenberg_audio.py
│   └── visualization/
│       ├── render_weissenberg_poster.py
│       └── render_weissenberg_video.py
└── tests/
    └── test_weissenberg.py
```
