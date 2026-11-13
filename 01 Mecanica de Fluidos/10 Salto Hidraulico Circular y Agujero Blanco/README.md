# Continuum Lab // 01 Mecánica de Fluidos: Salto Hidráulico Circular y Agujero Blanco

## 1. Descripción del Proyecto
Simulación computacional, formulación analítica exacta y renderizado cinemático vertical (9:16 UHD a 60 FPS) del **Salto Hidráulico Circular** (*Circular Hydraulic Jump*) y su interpretación como **Horizonte de Eventos Hidrodinámico de Agujero Blanco** (*Hydrodynamic White Hole Analogue*).

Este fenómeno cotidiano de la mecánica de fluidos —observable en cualquier fregadero doméstico— encierra una de las conexiones físicas más profundas entre la hidrodinámica clásica y la astrofísica relativista:
- **Lámina Supercrítica ("Supersónica"):** El chorro incidente choca contra la placa y se expande en una película radial ultra-delgada ($h_1 \approx 0.60\text{ mm}$) a gran velocidad ($u_1 \approx 1.85\text{ m/s}$). El número de Froude local $Fr_1 = u_1 / \sqrt{gh_1} \approx 4.25 > 1$ supera con creces la unidad: el flujo viaja más rápido que las ondas superficiales de gravedad ($c = \sqrt{gh}$).
- **El Salto de Bélanger:** La fricción viscosa desacelera la lámina hasta que la conservación de momento fuerza una discontinuidad de choque hidráulico abrupta, quintuplicando la profundidad ($h_2 / h_1 \approx 5.54$) y reduciendo el Froude a régimen subcrítico ($Fr_2 \approx 0.33 < 1$).
- **Horizonte de Agujero Blanco:** En el radio de choque $R_j$, la velocidad del fluido iguala exactamente la velocidad de fase de las ondas superficiales ($u = c_{\text{onda}}$). Por tanto, ninguna perturbación u onda externa puede penetrar hacia el disco interior; las ondas quedan bloqueadas, se comprimen por efecto Doppler y se dispersan hacia el exterior, replicando la métrica acústica de un agujero blanco relativista (Gordon 1923, Unruh 1981, Jannes 2020).

---

## 2. Fundamentos Físicos y Matemáticos

### 2.1 Teoría de Capa Límite de Watson (1964)
Para un chorro circular de radio $a$ y velocidad uniforme $V_0$:
- **Región I ($r \le r_0$):** Una capa límite viscosa $\delta(r)$ crece desde la placa dentro del núcleo no viscoso de velocidad $V_0$:
  $$\delta(r) = 2.126 \sqrt{\frac{\nu r}{V_0}}$$
  El desarrollo se completa en el radio de Watson:
  $$r_0 = 0.183\, a\, Re^{1/3}$$
- **Región II ($r > r_0$):** Las fuerzas viscosas dominan la totalidad de la lámina, estableciendo el perfil de similitud para la velocidad radial $u(r, y)$ y el espesor:
  $$h_1(r) = \frac{2\pi^2 \nu (r^3 + c^3)}{3 Q r}$$

### 2.2 Relación de Salto de Momento de Bélanger (1828)
Integrando la conservación de cantidad de movimiento a través de la discontinuidad radial en $R_j$:
$$\frac{h_2}{h_1} = \frac{1}{2} \left(\sqrt{1 + 8 Fr_1^2} - 1\right)$$
Disipación irreversible de energía mecánica por unidad de masa en el rodillo turbulento:
$$\Delta E = \frac{g(h_2 - h_1)^3}{4 h_1 h_2}$$

### 2.3 Métrica Acústica y Dispersión de Ondas Capilar-Gravitatorias
La ecuación de onda para perturbaciones superficiales en un flujo de fondo radial $u(r)$ toma la forma de una ecuación de Klein-Gordon en un espaciotiempo curvo efectivo:
$$ds^2 \propto -(c^2 - u^2) dt^2 - 2u\, dr\, dt + dr^2 + r^2 d\theta^2$$
Velocidad de fase con tensión superficial $\gamma$:
$$c(k) = \sqrt{\left(\frac{g}{k} + \frac{\gamma}{\rho}k\right)\tanh(kh)}$$
En el radio del salto $R_j$, la velocidad de grupo en el sistema de laboratorio se anula ($v_g = d\omega/dk - u = 0$), bloqueando irreversiblemente el paso de ondas hacia el interior.

---

## 3. Estructura del Módulo
```
01 Mecanica de Fluidos/10 Salto Hidraulico Circular y Agujero Blanco/
├── src/
│   ├── physics/
│   │   ├── hydraulic_jump_sim.py          # Solución analítica Watson-Bélanger y métrica acústica
│   │   └── export_excel_benchmark.py      # Libro Excel dinámico conforme a directrices xlsx
│   ├── audio/
│   │   └── hydraulic_jump_audio.py        # Síntesis procedural estéreo 44.1 kHz (-3dB headroom)
│   └── visualization/
│       ├── render_hydraulic_poster.py     # Póster infográfico 16:9
│       └── render_hydraulic_video.py      # Renderizador maestro 9:16 UHD 60 FPS con TeX
├── tests/
│   └── test_hydraulic_jump.py             # 8 pruebas unitarias y físicas rigurosas (pytest)
├── main.py                                # Orquestador CLI principal
└── README.md
```

---

## 4. Instrucciones de Ejecución

```bash
# 1. Pruebas unitarias de verificación física
python -m pytest tests/test_hydraulic_jump.py -v

# 2. Resumen analítico en consola
python main.py

# 3. Pipeline completo (Excel, póster, audio y videos ES/EN)
python main.py --all
```
