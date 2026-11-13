"""
Continuum Lab // 01 Mecánica de Fluidos: Salto Hidráulico Circular y Agujero Blanco
Renderizador Maestro de Video Vertical 9:16 UHD @ 60 FPS (1080x1920)
File: src/visualization/render_hydraulic_video.py

Estándares Cinematográficos Continuum Lab:
  - Tema: THEME_OCEANIC (Abisal Marino, Aguamarina Bioluminiscente, Azul Eléctrico)
  - Cero Guiones Bajos Crudos ('_') - 100% Tipografía Matemática TeX (draw_latex)
  - Zonas Seguras Móviles (TikTok / Reels / Shorts 9:16 @ 60 FPS)
  - Visualización del Chorro Incidente, Lámina Supercrítica y Frente de Choque Ondulado
  - Simulación de Bloqueo de Ondas en el Horizonte de Agujero Blanco
  - Tubería directa de rawvideo a FFmpeg para renderizado de alta velocidad
  - Bucle infinito de 16.0s sin cortes perceptibles
"""

import os
import sys
import time
import math
import subprocess
from pathlib import Path
from typing import Optional, List, Tuple, Dict, Any
import numpy as np
import cv2

current_dir = Path(__file__).resolve().parent
module_dir = current_dir.parent.parent
project_dir = module_dir.parent.parent
skills_dir = project_dir / "Skills e Instrucciones" / "skill_continuum_cinematic_video"

if str(module_dir) not in sys.path:
    sys.path.insert(0, str(module_dir))
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

from src.physics.hydraulic_jump_sim import CircularHydraulicJumpSim
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
)


class MasterHydraulicJumpRenderer:
    """
    Renderizador visual de alta definición para el Salto Hidráulico Circular y Horizonte de Agujero Blanco.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = CircularHydraulicJumpSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Centro físico de la simulación en pantalla (Zona Hero segura Y in [370, 1500])
        self.cx = self.width / 2.0
        self.cy = 880.0

        # Radio nominal en píxeles del salto en pantalla
        self.px_per_mm = 4.2
        self.R_jump_px = self.sim.R_jump * 1e3 * self.px_per_mm  # ~288 px

        # Semilla estocástica de partículas Lagrangianas trazadoras (1,400 partículas)
        rng = np.random.default_rng(2026)
        self.n_particles = 1400
        self.p_radius = rng.uniform(15.0, self.R_jump_px * 1.55, self.n_particles)
        self.p_theta = rng.uniform(0.0, 2.0 * math.pi, self.n_particles)
        self.p_speed_mult = rng.uniform(0.85, 1.15, self.n_particles)
        self.p_size = rng.choice([2, 3, 4], size=self.n_particles, p=[0.55, 0.35, 0.10])
        self.p_alpha = rng.uniform(0.3, 0.85, self.n_particles)

        # Polvo ambiental de fondo
        self.bg_dust = []
        for _ in range(80):
            bx = float(rng.uniform(40, self.width - 40))
            by = float(rng.uniform(60, self.height - 60))
            self.bg_dust.append((bx, by, float(rng.uniform(0.12, 0.35))))

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renderiza un fotograma completo a 1080x1920 para el instante t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Fondo Atmosférico Cinematográfico Oceanic Bioluminescence
        draw_cinematic_background(frame, theme=self.theme)

        # Partículas tenues de polvo ambiental
        for bx, by, alpha in self.bg_dust:
            cv2.circle(frame, (int(bx), int(by)), 2, (180, 210, 200), -1)

        # 2. Obtener estado dinámico del motor físico
        st = self.sim.get_dynamic_state(t, duration=16.0)
        r_j_px = st["r_jump_mm"] * self.px_per_mm

        # 3. Canvas Físico Hero (Y in [370, 1500])
        # A) Estanque exterior subcrítico (r > R_jump)
        cv2.circle(frame, (int(self.cx), int(self.cy)), int(r_j_px * 1.62), (32, 20, 10), -1)

        # B) Ondas gravitatorias convergentes intentando penetrar el horizonte (Fase 2 y 3)
        if st["wave_injection"] > 0.05:
            n_wave_fronts = 8
            for w_idx in range(n_wave_fronts):
                # La onda viaja hacia adentro con velocidad dependiente de la posición
                wave_phase = (t * 1.8 + w_idx * 0.45) % 2.5
                # Convergencia radial desde r_outer hacia R_jump
                r_wave = r_j_px + (r_j_px * 0.65) * (1.0 - wave_phase / 2.5)
                # Al acercarse a R_jump, se comprime y se frena
                compression_factor = math.exp(-max(0.0, r_wave - r_j_px) / 25.0)
                wave_alpha = st["wave_injection"] * (1.0 - (wave_phase / 2.5) * 0.3)

                # Anillo de onda con interferencia y perturbación azimutal
                pts_wave = []
                for deg in range(0, 360, 5):
                    rad = math.radians(deg)
                    r_perturbed = r_wave + 3.5 * math.sin(6.0 * rad + t * 4.0) * compression_factor
                    wx = int(self.cx + r_perturbed * math.cos(rad))
                    wy = int(self.cy + r_perturbed * math.sin(rad))
                    pts_wave.append([wx, wy])

                pts_wave_np = np.array(pts_wave, dtype=np.int32).reshape((-1, 1, 2))
                wave_color = (
                    int(250 * wave_alpha),
                    int(189 * wave_alpha),
                    int(56 * wave_alpha)
                )  # Azure / Electric Blue
                cv2.polylines(frame, [pts_wave_np], isClosed=True, color=wave_color, thickness=2, lineType=cv2.LINE_AA)

        # C) Lámina delgada supercrítica interior (r < R_jump)
        # Gradiente radial interior
        cv2.circle(frame, (int(self.cx), int(self.cy)), int(r_j_px), (45, 30, 14), -1)

        # D) Actualizar y trazar partículas Lagrangianas
        dt_frame = 1.0 / self.fps
        for i in range(self.n_particles):
            # Dinámica de velocidad: en r < R_jump, u ~ V0 * (a / r); en r > R_jump, u_2 desacelerada
            curr_r = self.p_radius[i]
            if curr_r < r_j_px:
                # Flujo supercrítico rápido
                dr = (260.0 / max(curr_r, 18.0) + 75.0) * self.p_speed_mult[i] * dt_frame * 60.0
                curr_r += dr
                color_p = (255, 230, 80) if curr_r < r_j_px * 0.4 else (220, 210, 45)  # Cian y Aguamarina
            else:
                # Flujo subcrítico lento
                dr = (35.0 / max(curr_r, r_j_px)) * self.p_speed_mult[i] * dt_frame * 60.0
                curr_r += dr
                color_p = (210, 160, 35)  # Azul profundo

            if curr_r > r_j_px * 1.55:
                # Reiniciar cerca del chorro
                curr_r = float(np.random.uniform(14.0, 28.0))
                self.p_theta[i] = float(np.random.uniform(0.0, 2.0 * math.pi))

            self.p_radius[i] = curr_r
            px = int(self.cx + curr_r * math.cos(self.p_theta[i]))
            py = int(self.cy + curr_r * math.sin(self.p_theta[i]))

            if 70 <= px <= self.width - 70 and 380 <= py <= 1490:
                cv2.circle(frame, (px, py), int(self.p_size[i]), color_p, -1, lineType=cv2.LINE_AA)

        # E) Anillo de Choque del Salto Hidráulico (Horizonte de Agujero Blanco)
        # Anillo ondulado con inestabilidad azimutal y rodillo turbulento
        n_pts_ring = 180
        angles = np.linspace(0.0, 2.0 * math.pi, n_pts_ring, endpoint=False)
        m_mode = 8  # Número de onda azimutal de inestabilidad
        foam_pts = []

        for ang in angles:
            # Ondulaciones capilares en la cresta
            ripple = (
                4.5 * math.sin(m_mode * ang + t * 3.5) +
                2.2 * math.cos((m_mode * 2) * ang - t * 2.8)
            ) * st["roller_intensity"]
            r_ring = r_j_px + ripple
            rx = int(self.cx + r_ring * math.cos(ang))
            ry = int(self.cy + r_ring * math.sin(ang))
            foam_pts.append([rx, ry])

        foam_np = np.array(foam_pts, dtype=np.int32).reshape((-1, 1, 2))

        # Resplandor exterior (Bloom) del salto
        cv2.polylines(frame, [foam_np], isClosed=True, color=(140, 210, 45), thickness=8, lineType=cv2.LINE_AA)
        cv2.polylines(frame, [foam_np], isClosed=True, color=(191, 212, 45), thickness=4, lineType=cv2.LINE_AA)
        cv2.polylines(frame, [foam_np], isClosed=True, color=(245, 250, 240), thickness=2, lineType=cv2.LINE_AA)

        # Células de espuma y turbulencia en el rodillo
        for ang_idx in range(0, n_pts_ring, 6):
            pt = foam_pts[ang_idx]
            foam_size = int(2 + 2 * math.sin(ang_idx * 0.5 + t * 8.0))
            cv2.circle(frame, (pt[0], pt[1]), foam_size, (250, 255, 250), -1, lineType=cv2.LINE_AA)

        # F) Núcleo del Chorro Central Incidente (Water Tap Jet)
        r_jet_px = 16.0
        # Resplandor radial del impacto
        cv2.circle(frame, (int(self.cx), int(self.cy)), int(r_jet_px * 2.2), (180, 200, 45), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (int(self.cx), int(self.cy)), int(r_jet_px * 1.5), (220, 235, 75), -1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (int(self.cx), int(self.cy)), int(r_jet_px), (255, 255, 255), -1, lineType=cv2.LINE_AA)

        # Salpicaduras radiales de estancamiento
        for sp_deg in range(0, 360, 30):
            sp_rad = math.radians(sp_deg + t * 45.0)
            sx1 = int(self.cx + r_jet_px * 0.8 * math.cos(sp_rad))
            sy1 = int(self.cy + r_jet_px * 0.8 * math.sin(sp_rad))
            sx2 = int(self.cx + (r_jet_px * 1.8 + 4.0 * math.sin(t * 12.0 + sp_deg)) * math.cos(sp_rad))
            sy2 = int(self.cy + (r_jet_px * 1.8 + 4.0 * math.sin(t * 12.0 + sp_deg)) * math.sin(sp_rad))
            cv2.line(frame, (sx1, sy1), (sx2, sy2), (240, 250, 240), 2, lineType=cv2.LINE_AA)

        # G) Perfil Transversal Miniatura en la Base Hero (Corte Longitudinal Y in [1330, 1480])
        self._render_profile_cutaway(frame, st)

        # 4. Telemetría HUD (Y in [190, 360])
        # Tarjeta Izquierda: Lámina Supercrítica
        title_left = "LÁMINA SUPERCRÍTICA" if self.lang == "ES" else "SUPERCRITICAL FILM"
        metrics_left = [
            (r"Fr_1", rf"{st['Fr1']:.2f} > 1\ (\mathrm{{Supercr\acute{{i}}tico}})" if self.lang == "ES" else rf"{st['Fr1']:.2f} > 1\ (\mathrm{{Supersonic}})"),
            (r"u_1", rf"{st['u1_mps']:.2f}\ \mathrm{{m/s}}"),
            (r"h_1", rf"{st['h1_mm']:.2f}\ \mathrm{{mm}}"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=70,
            y=195,
            width=450,
            height=165,
            title=title_left,
            metrics=metrics_left,
            accent_color_hex="#2DD4BF"
        )

        # Tarjeta Derecha: Horizonte de Agujero Blanco
        title_right = "HORIZONTE AGUJERO BLANCO" if self.lang == "ES" else "WHITE HOLE HORIZON"
        metrics_right = [
            (r"R_j", rf"{st['r_jump_mm']:.1f}\ \mathrm{{mm}}"),
            (r"h_2 / h_1", rf"{st['height_ratio']:.2f}\ (\mathrm{{B\acute{{e}}langer}})"),
            (r"u(R_j)", r"c_{\mathrm{onda}}\ (\mathrm{Bloqueo})" if self.lang == "ES" else r"c_{\mathrm{wave}}\ (\mathrm{Horizon})"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=560,
            y=195,
            width=450,
            height=165,
            title=title_right,
            metrics=metrics_right,
            accent_color_hex="#38BDF8"
        )

        # 5. Hero Hook Superior (Y in [75, 175])
        if self.lang == "ES":
            line1 = "¿POR QUÉ EL AGUA DE TU GRIFO"
            line2 = "CREA UN HORIZONTE CÓSMICO?"
        else:
            line1 = "WHY DOES YOUR KITCHEN SINK"
            line2 = "CREATE A COSMIC EVENT HORIZON?"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=line1,
            line2=line2,
            accent_color_hex="#2DD4BF",
            top_y=80
        )

        # 6. Tarjeta de Subtítulos y Explicación Científica (Y in [1520, 1700])
        headline, explanation = self._get_phase_subtitles(st["phase"])
        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=headline,
            explanation=explanation,
            accent_color_hex="#2DD4BF",
            box_y1=1520,
            box_y2=1700
        )

        return frame

    def _render_profile_cutaway(self, frame: np.ndarray, st: Dict[str, Any]):
        """
        Dibuja un corte transversal esquemático en la parte inferior de la zona Hero.
        """
        box_x1, box_x2 = 120, 960
        box_y1, box_y2 = 1330, 1475

        # Tarjeta esmerilada de respaldo
        draw_frosted_card(
            frame,
            x=box_x1,
            y=box_y1,
            width=box_x2 - box_x1,
            height=box_y2 - box_y1,
            corner_radius=12,
            border_color_hex="#38BDF8",
            border_width=1,
            opacity=0.75
        )

        # Eje base del plato horizontal
        baseline_y = box_y2 - 25
        cv2.line(frame, (box_x1 + 30, baseline_y), (box_x2 - 30, baseline_y), (140, 160, 180), 2, lineType=cv2.LINE_AA)

        # Centro del chorro en el corte transversal
        cx_cut = (box_x1 + box_x2) // 2
        r_j_cut = int(st["r_jump_mm"] * 3.8)

        # Puntos del perfil libre
        # Chorro vertical cayendo
        cv2.line(frame, (cx_cut - 8, box_y1 + 15), (cx_cut - 8, baseline_y - 20), (220, 240, 120), 2, lineType=cv2.LINE_AA)
        cv2.line(frame, (cx_cut + 8, box_y1 + 15), (cx_cut + 8, baseline_y - 20), (220, 240, 120), 2, lineType=cv2.LINE_AA)

        # Perfil simétrico: lámina delgada supercrítica -> salto Bélanger -> lámina gruesa subcrítica
        h1_px = int(st["h1_mm"] * 18.0)
        h2_px = int(st["h2_mm"] * 18.0)

        pts_left = [
            [cx_cut - 8, baseline_y - h1_px - 8],
            [cx_cut - r_j_cut + 15, baseline_y - h1_px],
            [cx_cut - r_j_cut, baseline_y - h2_px],
            [box_x1 + 45, baseline_y - h2_px],
            [box_x1 + 45, baseline_y],
            [cx_cut - 8, baseline_y]
        ]
        pts_right = [
            [cx_cut + 8, baseline_y - h1_px - 8],
            [cx_cut + r_j_cut - 15, baseline_y - h1_px],
            [cx_cut + r_j_cut, baseline_y - h2_px],
            [box_x2 - 45, baseline_y - h2_px],
            [box_x2 - 45, baseline_y],
            [cx_cut + 8, baseline_y]
        ]

        # Relleno del fluido
        cv2.fillPoly(frame, [np.array(pts_left, dtype=np.int32)], (70, 45, 18))
        cv2.fillPoly(frame, [np.array(pts_right, dtype=np.int32)], (70, 45, 18))

        # Líneas de superficie libre
        cv2.polylines(frame, [np.array(pts_left[:4], dtype=np.int32)], isClosed=False, color=(240, 210, 45), thickness=2, lineType=cv2.LINE_AA)
        cv2.polylines(frame, [np.array(pts_right[:4], dtype=np.int32)], isClosed=False, color=(240, 210, 45), thickness=2, lineType=cv2.LINE_AA)

        # Rodillo turbulento en el salto (flechas recirculantes)
        cv2.circle(frame, (cx_cut - r_j_cut + 8, baseline_y - h1_px - 14), 7, (250, 255, 250), 1, lineType=cv2.LINE_AA)
        cv2.circle(frame, (cx_cut + r_j_cut - 8, baseline_y - h1_px - 14), 7, (250, 255, 250), 1, lineType=cv2.LINE_AA)

        # Etiquetas TeX en el corte transversal con anclaje seguro en extremos y cero colisión con el chorro
        h1_tex = r"h_1\ \mathrm{(Supercr\acute{\imath}tico)}" if self.lang == "ES" else r"h_1\ \mathrm{(Supercritical)}"
        draw_latex(
            canvas_bgr=frame,
            latex_str=h1_tex,
            x=box_x1 + 40,
            y=box_y1 + 26,
            fontsize=12,
            color="#2DD4BF",
            anchor="mid_left",
            max_width=240
        )
        h2_val = f"{st['h2_mm']:.1f}"
        if self.lang == "ES":
            h2_tex = r"h_2 = " + h2_val + r"\ \mathrm{mm}\ \mathrm{(Subcr\acute{\imath}tico)}"
        else:
            h2_tex = r"h_2 = " + h2_val + r"\ \mathrm{mm}\ \mathrm{(Subcritical)}"

        draw_latex(
            canvas_bgr=frame,
            latex_str=h2_tex,
            x=box_x2 - 40,
            y=box_y1 + 26,
            fontsize=12,
            color="#38BDF8",
            anchor="mid_right",
            max_width=240
        )

    def _get_phase_subtitles(self, phase: str) -> Tuple[str, str]:
        """
        Retorna los textos explicativos para la caja de subtítulos según el idioma.
        """
        if self.lang == "ES":
            if phase == "PHASE_1_STEADY_SUPERCRITICAL":
                return (
                    "LÁMINA RADIAL SUPERCRÍTICA (Fr₁ = 4.25)",
                    "El chorro se expande en una película ultra-delgada. La velocidad del fluido supera la velocidad de onda superficial (c = √(g·h)), alcanzando régimen supercrítico."
                )
            elif phase == "PHASE_2_HORIZON_WAVE_BLOCKING":
                return (
                    "BLOQUEO EN EL HORIZONTE DE AGUJERO BLANCO",
                    "Las ondas superficiales intentan propagarse hacia adentro, pero en el radio crítico la corriente las iguala: su velocidad se anula y quedan reflejadas hacia el exterior."
                )
            elif phase == "PHASE_3_TURBULENT_ROLLER_DISSIPATION":
                return (
                    "DISCONTINUIDAD Y SALTO DE BÉLANGER",
                    "La conservación de momento obliga al fluido a frenar bruscamente en una onda de choque. El espesor aumenta 5.5x y la energía se disipa en un rodillo turbulento."
                )
            else:
                return (
                    "RESONANCIA Y RADIACIÓN ANÁLOGA HAWKING",
                    "La tensión superficial genera ondas capilares estacionarias en el salto, formando un análogo hidrodinámico de horizontes cósmicos en el espacio-tiempo."
                )
        else:
            if phase == "PHASE_1_STEADY_SUPERCRITICAL":
                return (
                    "SUPERCRITICAL THIN FILM (Fr₁ = 4.25)",
                    "The impinging jet shoots outward into a high-speed thin film. Fluid velocity exceeds surface wave speed (c = √(g·h)), reaching supercritical regime."
                )
            elif phase == "PHASE_2_HORIZON_WAVE_BLOCKING":
                return (
                    "HORIZON BLOCKING (WHITE HOLE ANALOGUE)",
                    "Surface gravity waves attempt to propagate inward, but at the horizon radius fluid velocity matches wave speed: ripples are blocked and reflected outward."
                )
            elif phase == "PHASE_3_TURBULENT_ROLLER_DISSIPATION":
                return (
                    "SHOCK DISCONTINUITY & BÉLANGER JUMP",
                    "Conservation of momentum forces a discontinuous hydraulic shock. Film height increases 5.5x, dissipating energy in a turbulent roller vortex."
                )
            else:
                return (
                    "ANALOGUE HAWKING RADIATION & RESONANCE",
                    "Surface tension and gravity create stationary capillary ripples along the jump, forming a tabletop analogue of cosmic event horizons."
                )


def render_hydraulic_jump_video(
    output_mp4: str,
    audio_wav: Optional[str] = None,
    duration: float = 16.0,
    fps: int = 60,
    lang: str = "ES",
    hero_capture_path: Optional[str] = None
):
    """
    Renderiza el video vertical maestro (9:16 UHD 1080x1920 @ 60 FPS) mediante tubería FFmpeg directa.
    """
    width = 1080
    height = 1920
    total_frames = int(duration * fps)

    renderer = MasterHydraulicJumpRenderer(width=width, height=height, fps=fps, lang=lang)
    Path(output_mp4).parent.mkdir(parents=True, exist_ok=True)

    # Exportar captura Hero en t = 5.5s (momento de máximo bloqueo de ondas) y certificar layout
    if hero_capture_path:
        hero_frame = renderer.render_frame(5.5)
        Path(hero_capture_path).parent.mkdir(parents=True, exist_ok=True)
        from core.visual_qa import assert_frame_layout
        cards = [
            (70, 195, 450, 165),
            (560, 195, 450, 165),
            (60, 1520, 960, 180),
            (120, 1330, 840, 145)
        ]
        assert_frame_layout(hero_frame, name=f"hero_{lang.lower()}", cards=cards)
        cv2.imwrite(hero_capture_path, hero_frame)
        print(f"[OK] Captura Hero 9:16 exportada y certificada por Visión Artificial: {hero_capture_path}")

    # Comando FFmpeg con tubería cruda
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "bgr24",
        "-r", str(fps),
        "-i", "-",
    ]

    if audio_wav and os.path.exists(audio_wav):
        cmd.extend(["-i", audio_wav, "-c:a", "aac", "-b:a", "192k"])

    cmd.extend([
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-shortest",
        output_mp4
    ])

    print(f"\n---> Iniciando renderizado de video cinematográfico [{lang}]: {Path(output_mp4).name}")
    start_time = time.time()
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    try:
        for f_idx in range(total_frames):
            t_curr = f_idx / float(fps)
            frame_bgr = renderer.render_frame(t_curr)
            process.stdin.write(frame_bgr.tobytes())

            if f_idx % 120 == 0 or f_idx == total_frames - 1:
                elapsed = time.time() - start_time
                fps_render = (f_idx + 1) / max(0.001, elapsed)
                pct = (f_idx + 1) / total_frames * 100.0
                print(f"     Fotograma {f_idx+1:4d}/{total_frames} ({pct:5.1f}%) | Rend: {fps_render:4.1f} FPS | Elapsed: {elapsed:4.1f}s", flush=True)

        process.stdin.close()
        process.wait()
    except Exception as e:
        process.kill()
        raise e

    elapsed_tot = time.time() - start_time
    print(f"[OK] Video renderizado exitosamente: {output_mp4} ({elapsed_tot:.1f}s)\n")
