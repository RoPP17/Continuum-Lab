# 05 Motor de Combustión Interna 4 Tiempos (Voiceover-First 9:16 Explainer)

Simulación termodinámica y cinemática exacta de un motor Inline-4 (ciclo Otto de 4 tiempos + mecanismo biela-manivela) producida bajo el nuevo estándar **English-Only Narrated Explainer** de Continuum Lab.

## Arquitectura
- `src/physics/engine_cycle_sim.py`: Modelo termodinámico de 4 tiempos (admisión, compresión isentrópica, combustión tipo Wiebe y escape) + cinemática exacta biela-manivela.
- `src/physics/export_excel_benchmark.py`: Benchmark dinámico en Excel con fórmulas vivas (`openpyxl`).
- `src/audio/engine_audio.py`: Síntesis de SFX mecánicos/combustión y cama armónica reactiva a los *cues* de la narración.
- `src/visualization/render_engine_video.py`: Renderizado multi-escena 1080×1920 @ 60 FPS sincronizado mediante `core/narrator.py` (Chatterbox TTS + `stable-ts` en `.venv_tts`).
- `tests/test_engine_cycle.py`: Validación física, cinemática y de fórmulas de Excel.

## Ejecución
```bash
python main.py
```
