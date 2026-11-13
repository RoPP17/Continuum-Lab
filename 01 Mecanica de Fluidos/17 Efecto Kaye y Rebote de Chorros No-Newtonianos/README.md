# Suite 25: El Efecto Kaye y el Chorro Saltarín No-Newtoniano (The Kaye Effect)

**Continuum Lab** // Módulo Temático: `01 Mecánica de Fluidos`  
**Video ID:** `35_KAYE_EFFECT`  
**Render Output:** `RENDERS/35 Efecto Kaye y Rebote de Chorros No-Newtonianos`  
**Formato de Salida:** Vertical 9:16 UHD (1080x1920 @ 60 FPS) & Póster 16:9 (1920x1080)

---

## 🔬 Fundamento Físico y Reológico

Descubierto por Alan Kaye en 1963 (*Nature* 197, 1001) y desentrañado experimentalmente mediante microcinematografía de alta velocidad por Michel Versluis et al. en la Universidad de Twente (*Nature* 441, 792, 2006: *"The leaping shampoo trick"*), el **Efecto Kaye** describe el fenómeno por el cual un chorro fino de fluido que cae sobre un charco del mismo líquido no se funde inmediatamente, sino que **rebota y dispara un chorro ascendente en el aire**.

### 1. Reología Pseudoplástica (Ley de Potencia de Ostwald-de Waele)

El fluido (champú, soluciones de surfactantes micelares o poliacrilamida) exhibe un marcado comportamiento adelgazante por cizalla (*shear-thinning*):

$$\tau = K \dot{\gamma}^n, \qquad \eta(\dot{\gamma}) = K \dot{\gamma}^{n-1}$$

con $n = 0.38 < 1$. Mientras que en reposo la viscosidad es muy alta ($\eta_0 \approx 4.50\ \mathrm{Pa\cdot s}$), en la zona de impacto la velocidad $v_{\mathrm{impact}} = \sqrt{v_0^2 + 2gH} \approx 2.18\ \mathrm{m/s}$ genera tasas de deformación colosales en una capa milimétrica:

$$\dot{\gamma}_{\mathrm{slip}} = \frac{v_{\mathrm{impact}}}{\delta_{\mathrm{slip}}} \approx \frac{2.18}{45 \times 10^{-6}\ \mathrm{m}} \approx 48{,}350\ \mathrm{s^{-1}}$$

A esta tasa de cizalla, la viscosidad aparente se desploma a $\eta_{\mathrm{slip}} \approx 0.038\ \mathrm{Pa\cdot s}$, sufriendo un **desplome de más de 100 veces**.

### 2. Micro-Película de Aire de Lubricación ($\delta_{\mathrm{air}} \approx 1.4\ \mu\mathrm{m}$)

El chorro descendente arrastra mecánicamente una delgada capa límite de aire ambiente hacia el hoyuelo de impacto. Esta película de aire impide el contacto molecular directo y la coalescencia inmediata con el líquido estancado.

### 3. La Catapulta Hidrodinámica sin Fricción

El cráter o depresión cóncava actúa como una rampa de salto de esquí: la combinación del colchón de aire lubricante y la baja viscosidad por cizalla reduce drásticamente la resistencia tangencial. La inercia del chorro descendente es desviada suavemente a lo largo del perfil cóncavo del hoyuelo y lanzada hacia arriba con ángulo $\theta_{\mathrm{leap}} \approx 54^\circ$ y velocidad $v_{\mathrm{leap}} \approx 1.91\ \mathrm{m/s}$.

### 4. Cohesión Elástica y Balística

$$\begin{aligned}
x(t) &= v_{\mathrm{leap}} \cos(\theta) t \\
y(t) &= v_{\mathrm{leap}} \sin(\theta) t - \frac{1}{2} g t^2 \\
h_{\mathrm{max}} &= \frac{v_{\mathrm{leap}}^2 \sin^2(\theta)}{2g} \approx 122\ \mathrm{mm} \\
R &= \frac{v_{\mathrm{leap}}^2 \sin(2\theta)}{g} \approx 355\ \mathrm{mm}
\end{aligned}$$

El alto número de Deborah ($\mathrm{De} = \lambda \dot{\epsilon} \approx 177 \gg 1$) y la viscosidad elongacional mantienen el chorro cohesionado, impidiendo la fragmentación capilar en gotas de Plateau-Rayleigh.

---

## 📁 Arquitectura del Módulo

```text
17 Efecto Kaye y Rebote de Chorros No-Newtonianos/
├── README.md
├── main.py
├── src/
│   ├── physics/
│   │   ├── kaye_sim.py
│   │   └── export_excel_benchmark.py
│   ├── audio/
│   │   └── kaye_audio.py
│   └── visualization/
│       ├── render_kaye_video.py
│       └── render_kaye_poster.py
└── tests/
    └── test_kaye_effect.py
```

---

## 🚀 Comandos de Ejecución

### 1. Ejecutar Suite Completa:
```bash
python main.py --all
```

### 2. Ejecutar Pruebas Unitarias Automatizadas:
```bash
pytest tests/ -v
```
