# Continuum Lab - Directrices de Ingeniería, Animación y Simulación

## 1. Obligatoriedad de Simulaciones y Animaciones de Alto Nivel
En cualquier desarrollo, ejercicio, módulo o entrega dentro de **Continuum-Lab**:
- **Prohibido entregar soluciones puramente estáticas o de texto simple**. Cada fenómeno físico o mecánico analizado debe contar con su correspondiente animación o simulación visual de alto nivel.
- **Manim CE & Formato Vertical 9:16 (`tiktok-vector-video`)**:
  - Animaciones vectoriales matemáticas (1080x1920 @ 60 FPS o 1920x1080) para derivaciones teóricas, campos de velocidades, perfiles de capa límite y trayectorias cinemáticas.
- **VPython 3D (`vpython-physics`)**:
  - Simulaciones espaciales en tiempo real para dinámica de cuerpos rígidos, análisis giroscópico, mecanismos articulados y respuesta a vibraciones forzadas.
- **Simuladores Interactivos en Web (`generative_ui` / Three.js / Canvas)**:
  - Generación de interfaces interactivas donde el usuario pueda variar parámetros (viscosidad $\mu$, densidad $\rho$, rigidez $k$, amortiguamiento $c$) y visualizar gráficos dinámicos o geometrías deformables en tiempo real.

## 2. Rigor Científico y Mecánica de Medios Continuos
- Aplicar obligatoriamente las directrices y soluciones analíticas rigurosas de `intermediate-fluid-mechanics` (Purdue ME 50900) para fluidos viscosos, Navier-Stokes, capa límite y lubricación.
- Para sólidos y dinámica: integración temporal con esquemas numéricos de orden superior (RK4 / Dormand-Prince) y control estricto de conservación de energía y masa.

## 3. Organización y Almacenamiento de Renders
- Los códigos de animación y scripts generadores deben residir en el módulo temático correspondiente:
  - `01 Mecanica de Fluidos/`
  - `02 Dinamica y Vibraciones/`
  - `03 Mecanica de Solidos/`
  - `04 Termodinamica y Calor/`
  - `05 Metodos Numericos y CAE/`
  - `06 Matematicas y Geometria/`
- Los archivos renderizados finales (`.mp4`, `.gif`, `.png`) deben exportarse y guardarse en `RENDERS/` o en la carpeta designada del módulo sin dispersión de archivos.

## 4. Tipografía Matemática TeX y Cero Guiones Bajos (`_`)
- **Prohibición de código crudo en pantalla:** En ninguna animación o tarjeta HUD se deben mostrar nombres de variables con guiones bajos (`T_core`, `p_0`, `M_exit`, `L_d`) ni expresiones en pseudocódigo (`sqrt(...)`, `pe / pa`).
- **Renderizado tipográfico auténtico:** Toda métrica, subíndice o fórmula debe renderizarse con tipografía matemática TeX real ($T_{\mathrm{core}}$, $p_0$, $M_e$, $L_d$, $\theta$, $\beta$, $\nu$) mediante el motor de [`skill_continuum_cinematic_video`](Skills%20e%20Instrucciones/skill_continuum_cinematic_video/SKILL.md) o Manim `MathTex`.

## 5. Estética Cinematográfica y Modos de Producción (9:16 @ 60 FPS)
- **Superación del monocromatismo robótico:** Sustituir el cian neón plano por las 4 Armonías Atmosféricas de Estudio (Solar Incandescent, Oceanic Bioluminescence, Quantum Indigo, Kinetic Editorial), iluminación con viñetas radiales y tarjetas *frosted glass* con sombras suaves.
- **Idioma Único en Videos Narrados (English-Only Voiceover):** La producción de video con narrador se centra **exclusivamente en inglés**. Ya **no** se genera narración ni versiones dobladas al español para video; el inglés es el estándar único de voz, subtítulos dinámicos y HUD explicativo.
- **Dos Modos Oficiales de Video:**
  1. **Modo A — `NARRATED_EXPLAINER` (Estándar Principal, 35–120 s):** Videos explicativos multi-escena con voz humana en inglés (**Chatterbox TTS** local en GPU + alineación palabra por palabra). Flujo *Voiceover-First* (el guion hablado y sus *timestamps* gobiernan la duración y cortes de cada escena). Cambios de plano, zoom o transición visual cada **3 a 6 segundos** (ej. plano general $\to$ corte transversal $\to$ zoom al mecanismo $\to$ transformación de energía). Tono curioso, entretenido y accesible (no paper académico). Sin bucle infinito obligatorio.
  2. **Modo B — `KINETIC_LOOP` (15–20 s sin voz):** Reservado solo para simulaciones hipnóticas puras en bucle continuo $C^1$ ($\mathbf{X}(T)=\mathbf{X}(0)$).
- **Eficiencia de Render:** Modelos analítico-numéricos vectorizados y `ffmpeg` por tubería directa (`rawvideo`) a 60 FPS.

## 6. Encuadre Físico Completo (Toda la Geometría Dentro de Pantalla)
- **Cero cortes de elementos físicos:** En ningún proyecto se debe cortar la tobera, motor, cilindro, péndulo o aparato fuera de los bordes superior o laterales del lienzo.
- **Zona activa y margen de respiro:** Toda la estructura física y sus puntos de anclaje deben quedar completamente dentro de la zona activa ($Y \in [370, 1500]$, $X \in [70, 1010]$), guardando al menos 25-35 px de separación respecto a las tarjetas HUD superiores.

## 7. Diseño Sonoro de 3 Capas + Narración Humana (44.1 kHz Estéreo)
- **Capa 0 — Voz Narradora en Inglés (Chatterbox TTS):** Voz humana expresiva generada localmente en `.venv_tts` (RTX 5070 CUDA), normalizada con presencia limpia y sincronizada por palabra (`timestamps.json`) mediante `core/narrator.py`.
- **Capa 1 — SFX Físicos Reactivos:** Transientes nítidos (ignición, choques, engranajes), subgraves modulados (`np.tanh`), *whooshes* estéreo en cortes de escena y resonancias en picos físicos.
- **Capa 2 — Música y *Sidechain Ducking* Automático:** Los SFX y la música de fondo aplican atenuación automática (*ducking* de -8 a -16 dB) mientras la voz habla, recuperando pegada en las pausas entre escenas.

## 8. Máxima Limpieza Visual e Interlineado Generoso (Prioridad de Aire sobre Saturación)
- **Preferir limpieza y espacio a exceso de información:** Es preferible mostrar **2 o 3 métricas clave** con amplio interlineado y diseño espacioso, antes que 5 líneas apretadas.
- **Interlineado vertical amplio:** Separación generosa entre renglones (mínimo 34 a 42 px entre filas de fórmulas TeX).
- **Cero solapamientos o sensación de amontonamiento:** Las tarjetas deben respirar, con márgenes interiores amplios (padding $\ge 20$ px) y jerarquía clara.

## 9. Protocolo Obligatorio de Visión Artificial e Inspección Visual (`visual_qa` + `read_file`)
- **PROHIBIDO entregar videos o imágenes a ciegas sin inspección visual:** El agente tiene terminantemente prohibido concluir cualquier tarea de renderizado o generación de video sin haber verificado visualmente el resultado con su propia visión multimodal (`read_file` sobre las capturas PNG del render).
- **Ejecución obligatoria del Validador de Visión Artificial (`visual_qa.py`):** Antes de entregar cualquier video, el pipeline debe invocar `assert_frame_layout(frame)` o `VideoLayoutInspector.inspect_frame()` sobre fotogramas clave para certificar que:
  1. Ningún texto o elemento crítico sobrepasa los márgenes seguros móviles ($X \in [60, 1020]$, $Y \in [70, 1850]$).
  2. Ningún texto desborda los límites de sus tarjetas esmeriladas (*zero card overflow*).
  3. Ninguna etiqueta o callout colisiona con la geometría física de la simulación ni con chorros/ondas.
  4. Cero guiones bajos crudos (`_`) o sintaxis de pseudocódigo sin renderizar.
- **Auto-Inspección Multimodal Directa:** El agente DEBE invocar la herramienta `read_file` sobre la captura Hero (`extra/capturas/*.png`) para examinar la composición con sus propios ojos, corroborar legibilidad, balance estético y ausencia total de textos fuera de lugar antes de responder al usuario.

## 10. Protección Algorítmica de Layout (Auto-Wrapping y Auto-Escalado Obligatorio)
- Todo componente de texto HUD (títulos de gancho, telemetría y subtítulos) debe generarse mediante `CinematicHUDManager` con partición automática multilínea (`_wrap_text`) y ajuste dinámico de escala de fuentes en caso de cadenas largas.
- Toda fórmula o etiqueta matemática debe usar `draw_latex(..., max_width=...)` para garantizar matemáticamente que ningún texto desborde su contenedor físico.

---

## 6. Autonomía Contextual, Graphify y Skills Locales
- **Saludo Nominal**: Comienza siempre cada respuesta llamando a **Roberto** por su nombre.
- **Modo Autónomo Directo (Cero Preguntas)**: `Continuum-Lab` opera sin interrupciones ni entrevistas previas; ejecuta de principio a fin tomando las mejores decisiones de física, shader, cámara y renderizado 9:16, salvo que Roberto pida explícitamente preguntas o exista una duda bloqueante sobre los requisitos.
- **Graphify Obligatorio**: Antes de leer múltiples archivos en `01`–`06`, consulta `query_graph` con el `project_path` de este repositorio y actualiza tras editar código con `graphify update`.
- **Estándar Gráfico de Informes**: La paleta cinematográfica oscura de la Sección 5 aplica **solo** a videos 9:16. Cualquier PDF o informe técnico fuera de video usa `LaTeX_Automation_API/core/uta_figure_style.py`.
