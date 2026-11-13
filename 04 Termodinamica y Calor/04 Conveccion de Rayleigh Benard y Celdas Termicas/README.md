# 04 Convección de Rayleigh-Bénard y Celdas Térmicas Hexagonales

**Continuum Lab // 04 Termodinámica y Calor**  
*Módulo de Simulación Numérica, Inestabilidad Hidrodinámica y Producción Cinematográfica 9:16 UHD @ 60 FPS*

---

## 🔬 Fenómeno Físico y Fundamentos Teóricos

La **convección de Rayleigh-Bénard** es el paradigma clásico de auto-organización espaciotemporal y ruptura espontánea de simetría en la mecánica de fluidos y la termodinámica fuera del equilibrio (Lord Rayleigh 1916, Henri Bénard 1900, Subrahmanyan Chandrasekhar 1961).

Cuando una capa horizontal de fluido de espesor $d$ se calienta uniformemente desde abajo ($T_{\mathrm{hot}}$) y se enfría desde arriba ($T_{\mathrm{cold}}$), se genera un gradiente térmico vertical adverso:

$$\frac{dT}{dz} = -\frac{\Delta T}{d}$$

### 1. Ecuaciones Gobernantes (Aproximación de Boussinesq)
Bajo la aproximación de Boussinesq, las variaciones de densidad solo son relevantes en el término de empuje gravitatorio:

$$\rho_0 \left( \frac{\partial \mathbf{u}}{\partial t} + (\mathbf{u}\cdot\nabla)\mathbf{u} \right) = -\nabla p' + \mu \nabla^2 \mathbf{u} + \rho_0 g \beta (T - T_0)\hat{\mathbf{k}}$$

$$\frac{\partial T}{\partial t} + (\mathbf{u}\cdot\nabla)T = \alpha \nabla^2 T$$

$$\nabla \cdot \mathbf{u} = 0$$

### 2. Número Adimensional de Rayleigh ($Ra$)
El parámetro de control adimensional fundamental relaciona las fuerzas de flotabilidad desestabilizadoras con la disipación viscosa y la difusión térmica molecular estabilizadoras:

$$Ra = \frac{g \beta \Delta T d^3}{\nu \alpha}$$

Para placas rígidas no deslizantes (condiciones de contorno adherentes $u=w=0$ en $z=0, d$), el valor analítico crítico de inestabilidad es:

$$Ra_c \approx 1{,}707.76, \quad k_c \approx \frac{3.117}{d}, \quad \lambda_c = \frac{2\pi d}{k_c} \approx 2.016 d$$

- **$Ra < Ra_c$**: Régimen de conducción pura. La velocidad es idénticamente nula ($\mathbf{u} = 0$) y el calor se transporta únicamente por difusión térmica molecular ($Nu = 1$).
- **$Ra > Ra_c$**: Bifurcación supercrítica tipo *pitchfork*. Se rompe la simetría traslacional horizontal y emergen rodillos bidimensionales contrarrotantes y plumas térmicas boyantes ascendentes y descendentes.

### 3. Número de Nusselt ($Nu$) y Capa Límite Térmica
El transporte térmico global se cuantifica mediante el número de Nusselt:

$$Nu = \frac{q_{\mathrm{conv}}}{q_{\mathrm{cond}}} = 1 + 1.44\left(1 - \frac{Ra_c}{Ra}\right) + 0.38\left(\frac{Ra}{Ra_c}-1\right)^{0.45}$$

El espesor de las capas límites térmicas en las paredes caliente y fría satisface:

$$\delta_T = \frac{d}{2 Nu}$$

---

## 📊 Parámetros del Ensayo Computacional

| Parámetro | Símbolo | Valor | Unidad |
| :--- | :--- | :--- | :--- |
| Espesor de la capa fluida | $d$ | 12.0 | mm |
| Ancho del dominio | $W$ | 24.19 | mm |
| Relación de aspecto | $\Gamma = W/d$ | 2.016 | — |
| Temperatura inferior (caliente) | $T_{\mathrm{hot}}$ | 45.0 | °C |
| Temperatura superior (fría) | $T_{\mathrm{cold}}$ | 20.0 | °C |
| Salto térmico motriz | $\Delta T$ | 25.0 | K |
| Número de Prandtl | $Pr = \nu / \alpha$ | 8.28 | — |
| Número de Rayleigh crítico | $Ra_c$ | 1,707.76 | — |
| Número de Rayleigh operativo | $Ra$ | 35,000 | — |
| Razón supercrítica | $Ra / Ra_c$ | 20.5 | — |
| Número de Nusselt máximo | $Nu$ | 3.82 | — |
| Espesor de capa límite térmica | $\delta_T$ | 1.57 | mm |
| Velocidad convectiva máxima | $U_{\max}$ | 14.8 | mm/s |
| Flujo de conducción pura | $q_{\mathrm{cond}}$ | 1.28 | $\mathrm{kW/m^2}$ |
| Flujo convectivo total | $q_{\mathrm{conv}}$ | 4.89 | $\mathrm{kW/m^2}$ |

---

## 🎬 Estructura del Módulo

```text
04 Conveccion de Rayleigh Benard y Celdas Termicas/
├── main.py                          # Pipeline maestro de ejecución
├── README.md                        # Documentación teórica y técnica
├── src/
│   ├── physics/
│   │   ├── rayleigh_benard_sim.py   # Motor analítico-numérico Boussinesq
│   │   └── export_excel_benchmark.py# Generador del libro Excel interactivo
│   ├── audio/
│   │   └── rayleigh_benard_audio.py # Síntesis de audio procedural 44.1 kHz
│   └── visualization/
│       ├── render_rayleigh_benard_video.py  # Renderizador vertical 9:16 UHD
│       └── render_rayleigh_benard_poster.py # Renderizador póster 16:9 UHD
└── tests/
    └── test_rayleigh_benard.py      # Suite de verificación y pruebas unitarias
```
