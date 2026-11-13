# Inestabilidad de Taylor-Couette y Vórtices Toroidales (Taylor-Couette Flow & Toroidal Vortices)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Verified-success.svg)](main.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../../LICENSE)

> **Módulo 15 — Mecánica de Fluidos & Estabilidad Hidrodinámica**  
> Simulación analítica y numérica de la bifurcación centrífuga de Taylor (1923), el criterio de inestabilidad de Rayleigh (1916) y la formación de celdas toroidales contrarrotantes apiladas a 60 FPS en resolución vertical 9:16 UHD.

---

## 🔬 Fundamentos Físicos y Derivación Matemática

### 1. Flujo Base de Couette Circular (CCF)
En coordenadas cilíndricas $(r, \theta, z)$, el flujo estacionario incompresible entre dos cilindros coaxiales de radios $R_1$ y $R_2$ con brecha $d = R_2 - R_1$ y razón de radios $\eta = R_1 / R_2$ posee un perfil de velocidad puramente azimutal gobernado por la ecuación de Navier-Stokes:

$$\frac{d^2 v_{\theta}}{dr^2} + \frac{1}{r} \frac{d v_\theta}{dr} - \frac{v_\theta}{r^2} = 0 \implies v_{\theta,0}(r) = A r + \frac{B}{r}$$

Con condiciones de no deslizamiento en las paredes:
$$v_\theta(R_1) = \Omega_1 R_1, \qquad v_\theta(R_2) = 0$$

Las constantes de integración analíticas resultan:
$$A = -\Omega_1 \frac{\eta^2}{1 - \eta^2}, \qquad B = \Omega_1 \frac{R_1^2}{1 - \eta^2}$$

El gradiente radial de presión equilibra la aceleración centrífuga:
$$\frac{\partial p}{\partial r} = \rho \frac{v_{\theta,0}^2(r)}{r}$$

### 2. Criterio de Inestabilidad Centrífuga de Rayleigh (1916)
Lord Rayleigh demostró que para un fluido no viscoso, la rotación diferencial es estable frente a perturbaciones axisimétricas si y sólo si el cuadrado del momento angular específico (circulación) no decrece hacia el exterior:

$$\Phi(r) = \frac{1}{r^3} \frac{d}{dr}\left[(r v_\theta)^2\right] \ge 0$$

Evaluando para el flujo de Couette con el cilindro exterior estacionario:
$$\Phi(r) = \frac{4 A}{r^2}\left(A r^2 + B\right)$$

Dado que $A < 0$ y $A r^2 + B = r v_\theta > 0$, tenemos que:
$$\Phi(r) < 0 \quad \forall\ r \in [R_1, R_2]$$

El fluido en capas interiores posee mayor momento angular que el de capas exteriores; al ser desplazado radialmente hacia afuera, su fuerza centrífuga excede el gradiente radial de presión circundante, acelerando la perturbación e induciendo una inestabilidad centrífuga intrínseca.

### 3. Número de Taylor y Bifurcación Supercrítica (G.I. Taylor 1923)
La viscosidad cinemática $\nu$ estabiliza las perturbaciones hasta que las fuerzas de inercia centrífuga superan un umbral adimensional gobernado por el **Número de Taylor**:

$$Ta = \frac{\Omega_1^2 R_1 d^3}{\nu^2}$$

Para una brecha estrecha ($\eta \to 1$), el valor crítico de bifurcación es:
$$Ta_c \approx 1{,}708$$

En nuestras condiciones de operación ($R_1 = 85.0\ \mathrm{mm}$, $d = 15.0\ \mathrm{mm}$, $\Omega_1 = 38.0\ \mathrm{rad/s}$, $\nu = 10.5\ \mathrm{cSt}$):
$$Ta = 4{,}142 > Ta_c = 1{,}708 \implies \epsilon = \frac{Ta - Ta_c}{Ta_c} \approx 1.425$$

El sistema experimenta una bifurcación de Pitchfork/Hopf supercrítica que rompe la simetría traslacional axial continua en una estructura periódica discreta de vórtices toroidales apilados.

### 4. Estructura de los Vórtices de Taylor (TVF) y Flujo Ondulado (WVF)
La función de corriente meridional de segundo orden es:
$$\psi(r, z) = \psi_0 \sqrt{\epsilon} \sin\left(\frac{\pi(r - R_1)}{d}\right) \cos\left(k_z z_{\mathrm{eff}}\right)$$

con longitud de onda axial $\lambda_z = 2 d = 30.0\ \mathrm{mm}$ y número de onda $k_z = \pi / d$.

Las componentes de velocidad satisfacen estrictamente la continuidad incompresible ($\nabla \cdot \mathbf{u} = 0$):
$$u_r = \frac{k_z}{r} \psi_0 \sqrt{\epsilon} \sin\left(\frac{\pi(r - R_1)}{d}\right) \sin\left(k_z z_{\mathrm{eff}}\right)$$
$$u_z = \frac{\pi}{r d} \psi_0 \sqrt{\epsilon} \cos\left(\frac{\pi(r - R_1)}{d}\right) \cos\left(k_z z_{\mathrm{eff}}\right)$$

Al aumentar la velocidad, el flujo transiciona a *Wavy Vortex Flow* (WVF) con $m = 4$ ondas azimutales moduladas:
$$z_{\mathrm{eff}} = z - A_w \cos(m \theta - \omega_w t)$$

---

## 📁 Arquitectura del Módulo

```text
15 Inestabilidad de Taylor Couette y Vortices Toroidales/
├── src/
│   ├── physics/
│   │   ├── taylor_couette_sim.py        # Modelo físico exacto de Navier-Stokes
│   │   └── export_excel_benchmark.py    # Modelo dinámico en Excel (xlsx certified)
│   ├── audio/
│   │   └── taylor_couette_audio.py      # Síntesis procedural 44.1 kHz estéreo
│   └── visualization/
│       ├── render_taylor_couette_video.py  # Renderizador cinemático 9:16 UHD @ 60 FPS
│       └── render_taylor_couette_poster.py # Póster científico 16:9 UHD
├── tests/
│   └── test_taylor_couette.py          # Suite de verificación unitaria (8/8 verde)
├── main.py                             # Pipeline maestro de ejecución
└── README.md                           # Documentación técnica
```

---

## 🚀 Ejecución del Pipeline

```bash
# Ejecutar suite de pruebas unitarias
pytest tests/ -v

# Renderizar pipeline completo (Excel, Audio, Póster y Videos ES/EN)
python main.py --all
```
