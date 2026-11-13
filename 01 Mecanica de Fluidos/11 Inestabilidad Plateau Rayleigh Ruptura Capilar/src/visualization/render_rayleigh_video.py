"""
Continuum Lab // 01 Mecánica de Fluidos: Inestabilidad de Plateau-Rayleigh
Renderizador Maestro de Video Vertical 9:16 UHD @ 60 FPS (1080x1920)
File: src/visualization/render_rayleigh_video.py

Estándares Cinematográficos Continuum Lab:
  - Tema: THEME_OCEANIC (Abisal Marino, Aguamarina Bioluminiscente, Azul Eléctrico)
  - Cero Guiones Bajos Crudos ('_') - 100% Tipografía TeX (draw_latex con max_width)
  - Zonas Seguras Móviles (TikTok / Reels / Shorts 9:16 @ 60 FPS)
  - Visualización del Chorro Cilíndrico, Crecimiento Modal, Cuellos y Gotas Satélite
  - Tubería directa de rawvideo a FFmpeg para renderizado de alta velocidad (<60s)
  - Validación Automatizada de Visión Artificial (assert_frame_layout)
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

from src.physics.plateau_rayleigh_sim import PlateauRayleighSim
from core import (
    THEME_OCEANIC,
    CinematicHUDManager,
    draw_cinematic_background,
    draw_frosted_card,
    draw_latex,
    hex_to_bgr,
    assert_frame_layout
)


class MasterPlateauRayleighRenderer:
    """
    Renderizador visual de alta definición para la Inestabilidad Capilar de Plateau-Rayleigh.
    """

    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 60, lang: str = "ES"):
        self.width = width
        self.height = height
        self.fps = fps
        self.lang = lang.upper()

        self.sim = PlateauRayleighSim()
        self.theme = THEME_OCEANIC
        self.hud = CinematicHUDManager(width=self.width, height=self.height, theme=self.theme)

        # Centro horizontal del chorro y tobera
        self.cx = self.width / 2.0
        self.nozzle_y = 385.0

        # Escala espacial en pantalla
        self.px_per_mm = 16.0
        self.R0_px = self.sim.R0 * 1e3 * self.px_per_mm        # ~24 px
        self.lambda_px = self.sim.lambda_opt * 1e3 * self.px_per_mm  # ~216 px
        self.R_prim_px = self.sim.R_primary * 1e3 * self.px_per_mm  # ~44 px
        self.R_sat_px = self.sim.R_satellite * 1e3 * self.px_per_mm # ~19 px

        # Polvo ambiental estocástico
        rng = np.random.default_rng(2026)
        self.bg_dust = []
        for _ in range(75):
            bx = float(rng.uniform(40, self.width - 40))
            by = float(rng.uniform(60, self.height - 60))
            self.bg_dust.append((bx, by, float(rng.uniform(0.12, 0.35))))

    def render_frame(self, t: float) -> np.ndarray:
        """
        Renderiza un fotograma a 1080x1920 en el instante t.
        """
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # 1. Fondo Atmosférico Cinematográfico
        draw_cinematic_background(frame, theme=self.theme, center_y_ratio=0.48)

        # Polvo ambiental
        for bx, by, alpha in self.bg_dust:
            cv2.circle(frame, (int(bx), int(by)), 2, (180, 210, 200), -1)

        # 2. Estado Físico
        st = self.sim.get_dynamic_state(t, duration=16.0)

        # 3. Canvas Físico Hero (Y in [370, 1500])
        self._draw_fluid_jet_and_breakup(frame, t, st)

        # 4. Tobera de Vidrio/Acero Superior
        self._draw_nozzle_hardware(frame)

        # 5. Tarjeta de Curvatura y Presión de Young-Laplace en Base Hero (Y in [1340, 1485])
        self._draw_curvature_card(frame, st)

        # 6. Dual Telemetry Cards (Y in [195, 360])
        self._draw_telemetry_cards(frame, st)

        # 7. Hero Hook Superior (Y in [75, 175])
        if self.lang == "ES":
            h1 = "¿POR QUÉ EL AGUA NUNCA CAE"
            h2 = "COMO UN CILINDRO CONTINUO?"
        else:
            h1 = "WHY WATER NEVER FALLS"
            h2 = "AS A CONTINUOUS CYLINDER"

        self.hud.draw_hero_hook(
            canvas_bgr=frame,
            line1=h1,
            line2=h2,
            accent_color_hex="#2DD4BF",
            top_y=80,
            max_w=920
        )

        # 8. Subtitle Card (Y in [1520, 1700])
        headline, explanation = self._get_subtitles(st["phase"])
        self.hud.draw_subtitle_card(
            canvas_bgr=frame,
            headline=headline,
            explanation=explanation,
            accent_color_hex="#2DD4BF",
            box_y1=1520,
            box_y2=1700
        )

        return frame

    def _draw_nozzle_hardware(self, frame: np.ndarray):
        """Renderiza la tobera emisora en la parte superior."""
        cx = int(self.cx)
        ny = int(self.nozzle_y)
        nw = int(self.R0_px * 2.2)

        # Labios de la tobera (vidrio de cuarzo esmerilado con reborde de titanio)
        cv2.rectangle(frame, (cx - nw - 10, ny - 35), (cx - nw, ny), (80, 100, 120), -1)
        cv2.rectangle(frame, (cx + nw, ny - 35), (cx + nw + 10, ny), (80, 100, 120), -1)
        cv2.line(frame, (cx - nw - 10, ny), (cx - nw, ny), (180, 220, 240), 2, cv2.LINE_AA)
        cv2.line(frame, (cx + nw, ny), (cx + nw + 10, ny), (180, 220, 240), 2, cv2.LINE_AA)

        # Anillo capilar
        cv2.ellipse(frame, (cx, ny), (int(self.R0_px * 1.05), 6), 0, 0, 360, (200, 235, 255), 2, cv2.LINE_AA)

    def _draw_fluid_jet_and_breakup(self, frame: np.ndarray, t: float, st: Dict[str, Any]):
        """Renderiza la física completa: chorro continuo, cuellos capilares, gotas primarias y satélites."""
        cx = self.cx
        ny = self.nozzle_y

        # Velocidad de arrastre vertical de las ondas
        v_px_s = 320.0
        wave_shift = (t * v_px_s) % self.lambda_px

        # Trazado continuo del perfil libre del chorro antes de la ruptura
        L_pinch_px = 440.0  # Distancia axial hasta la primera rotura
        y_steps = np.linspace(ny, ny + L_pinch_px, 180)

        left_pts = []
        right_pts = []

        for y in y_steps:
            z_rel = y - ny
            # Crecimiento exponencial de la amplitud Rayleigh según z = v * t
            growth = math.exp(min(2.8, (z_rel / L_pinch_px) * 2.8)) - 1.0
            pert_amp = self.R0_px * 0.08 * growth * st["amp_factor"]

            # Perturbación armónica axial
            phase = 2.0 * math.pi * (y - wave_shift) / self.lambda_px
            r_local = max(3.0, self.R0_px - pert_amp * math.cos(phase))

            # Adelgazamiento asimétrico no lineal cerca del punto de pellizco (Eggers 1997)
            if z_rel > L_pinch_px * 0.70:
                neck_factor = math.sin(phase)
                if neck_factor > 0.4:
                    r_local = max(1.5, r_local * (1.0 - 0.65 * (neck_factor - 0.4)))

            left_pts.append([cx - r_local, y])
            right_pts.append([cx + r_local, y])

        # Polígono cerrado del chorro
        poly_pts = left_pts + right_pts[::-1]
        poly_np = np.array(poly_pts, dtype=np.int32).reshape((-1, 1, 2))

        # Cuerpo del chorro con transparencia bioluminiscente
        jet_overlay = np.zeros_like(frame)
        cv2.fillPoly(jet_overlay, [poly_np], (80, 50, 18))  # Teal profundo
        cv2.polylines(jet_overlay, [np.array(left_pts, dtype=np.int32)], False, (220, 210, 45), 2, cv2.LINE_AA)
        cv2.polylines(jet_overlay, [np.array(right_pts, dtype=np.int32)], False, (220, 210, 45), 2, cv2.LINE_AA)

        # Núcleo brillante central de reflexión
        center_line = [[cx, y] for y in y_steps[::3]]
        cv2.polylines(jet_overlay, [np.array(center_line, dtype=np.int32)], False, (240, 250, 220), 1, cv2.LINE_AA)

        # Fusión alfa
        cv2.add(frame, jet_overlay, dst=frame)

        # Gotas separadas aguas abajo de la rotura (Y in [ny + L_pinch_px, 1330])
        # Tren periódico de gotas que caen a velocidad uniforme
        y_start_drops = ny + L_pinch_px
        n_periods = 4

        for p in range(n_periods):
            # Posición axial del centro de la gota primaria
            y_drop = y_start_drops + p * self.lambda_px + wave_shift
            if y_drop > 1320:
                continue

            # Modo de oscilación Kelvin l=2 (prolado / oblado)
            osc_phase = t * self.sim.omega_kelvin * 0.35 + p * 1.8
            aspect = 1.0 + 0.22 * math.sin(osc_phase) * math.exp(-0.35 * p)
            rx = int(self.R_prim_px / math.sqrt(aspect))
            ry = int(self.R_prim_px * aspect)

            # Gota Primaria: Resplandor (Bloom) y cuerpo líquido
            cv2.ellipse(frame, (int(cx), int(y_drop)), (rx + 8, ry + 8), 0, 0, 360, (120, 80, 25), -1, cv2.LINE_AA)
            cv2.ellipse(frame, (int(cx), int(y_drop)), (rx, ry), 0, 0, 360, (210, 180, 40), -1, cv2.LINE_AA)
            cv2.ellipse(frame, (int(cx), int(y_drop)), (rx, ry), 0, 0, 360, (255, 235, 120), 2, cv2.LINE_AA)
            # Brillo especular
            cv2.ellipse(frame, (int(cx - rx * 0.35), int(y_drop - ry * 0.35)), (int(rx * 0.3), int(ry * 0.2)), -25, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)

            # Gota Satélite Secundaria (Intermedia entre gotas primarias)
            y_sat = y_drop - self.lambda_px * 0.48
            if y_start_drops - 10 <= y_sat <= 1320:
                rs = int(self.R_sat_px)
                cv2.circle(frame, (int(cx), int(y_sat)), rs + 4, (100, 70, 20), -1, cv2.LINE_AA)
                cv2.circle(frame, (int(cx), int(y_sat)), rs, (220, 200, 60), -1, cv2.LINE_AA)
                cv2.circle(frame, (int(cx), int(y_sat)), rs, (255, 245, 180), 1, cv2.LINE_AA)
                cv2.circle(frame, (int(cx - rs * 0.3), int(y_sat - rs * 0.3)), max(1, int(rs * 0.25)), (255, 255, 255), -1, cv2.LINE_AA)

    def _draw_curvature_card(self, frame: np.ndarray, st: Dict[str, Any]):
        """Renderiza una tarjeta técnica esmerilada con el balance de Young-Laplace."""
        box_x1, box_x2 = 120, 960
        box_y1, box_y2 = 1340, 1485
        card_w = box_x2 - box_x1
        card_h = box_y2 - box_y1

        draw_frosted_card(
            frame,
            x=box_x1,
            y=box_y1,
            width=card_w,
            height=card_h,
            corner_radius=12,
            border_color_hex="#38BDF8",
            border_width=1,
            opacity=0.82
        )

        # Fórmulas de balance en la tarjeta inferior Hero
        hdr_tex = r"\mathbf{Condici\acute{o}n\ de\ Ruptura\ Capilar\ (Plateau\ 1873):}\quad \lambda > 2\pi R_0" if self.lang == "ES" else r"\mathbf{Plateau\ Breakup\ Condition\ (1873):}\quad \lambda > 2\pi R_0"
        laplace_tex = r"\Delta p = \gamma \left( \frac{1}{R_1} + \frac{1}{R_2} \right) \to \mathrm{El\ gradiente\ axial\ succiona\ el\ cuello}" if self.lang == "ES" else r"\Delta p = \gamma \left( \frac{1}{R_1} + \frac{1}{R_2} \right) \to \mathrm{Axial\ capillary\ suction\ drains\ the\ neck}"
        
        draw_latex(
            canvas_bgr=frame,
            latex_str=hdr_tex,
            x=box_x1 + 30,
            y=box_y1 + 32,
            fontsize=13,
            color="#2DD4BF",
            anchor="mid_left",
            max_width=card_w - 60
        )
        draw_latex(
            canvas_bgr=frame,
            latex_str=laplace_tex,
            x=box_x1 + 30,
            y=box_y1 + 86,
            fontsize=12,
            color="#FFFFFF",
            anchor="mid_left",
            max_width=card_w - 60
        )

    def _draw_telemetry_cards(self, frame: np.ndarray, st: Dict[str, Any]):
        """Renderiza las dos tarjetas superiores de telemetría con protección de ancho garantizada."""
        # Tarjeta Izquierda: Modo Óptimo de Rayleigh
        title_l = "MODO CAPILAR ÓPTIMO" if self.lang == "ES" else "OPTIMAL CAPILLARY MODE"
        metrics_l = [
            (r"\lambda_{\mathrm{opt}}", rf"9.015\ R_0\ ({st['lambda_opt_mm']:.1f}\ \mathrm{{mm}})"),
            (r"k R_0", r"0.697 < 1\ (\mathrm{Inestable})" if self.lang == "ES" else r"0.697 < 1\ (\mathrm{Unstable})"),
            (r"\omega_{\mathrm{max}}", rf"{st['omega_max_s1']:.1f}\ \mathrm{{s^{{-1}}}}"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=60,
            y=195,
            width=460,
            height=165,
            title=title_l,
            metrics=metrics_l,
            accent_color_hex="#2DD4BF"
        )

        # Tarjeta Derecha: Dinámica de Ruptura y Gotas
        title_r = "DINÁMICA DE RUPTURA" if self.lang == "ES" else "BREAKUP DYNAMICS"
        metrics_r = [
            (r"\mathrm{Oh}", rf"{st['Ohnesorge']:.4f} \ll 1\ (\mathrm{{Inercial}})" if self.lang == "ES" else rf"{st['Ohnesorge']:.4f} \ll 1\ (\mathrm{{Inertial}})"),
            (r"R_{\mathrm{gota}}", rf"1.89\ R_0\ ({st['R_primary_mm']:.1f}\ \mathrm{{mm}})"),
            (r"f_{\mathrm{Kelvin}}", rf"{st['f_kelvin_hz']:.1f}\ \mathrm{{Hz}}\ (l = 2)"),
        ]
        self.hud.draw_telemetry_card(
            canvas_bgr=frame,
            x=560,
            y=195,
            width=460,
            height=165,
            title=title_r,
            metrics=metrics_r,
            accent_color_hex="#38BDF8"
        )

    def _get_subtitles(self, phase: str) -> Tuple[str, str]:
        """Retorna subtítulos pedagógicos de alta precisión según el idioma."""
        if self.lang == "ES":
            if phase == "PHASE_1_CYLINDRICAL_INSTABILITY":
                return (
                    "INESTABILIDAD AXIAL Y PRESIÓN DE LAPLACE",
                    "Un cilindro de fluido tiene más área superficial que esferas de igual volumen. Toda perturbación con longitud mayor a su perímetro dispara una caída de energía libre."
                )
            elif phase == "PHASE_2_CAPILLARY_PINCHOFF":
                return (
                    "SINGULARIDAD DE PELLIZCO Y FORMACIÓN DE CUELLOS",
                    "La tensión superficial genera mayor presión capilar en las crestas que en los valles: el fluido es expulsado aceleradamente, estrangulando el filamento en un punto singular."
                )
            elif phase == "PHASE_3_SATELLITE_DROPLETS":
                return (
                    "EXPULSIÓN DE GOTAS SATÉLITE SECUNDARIAS",
                    "La dinámica no lineal de Navier-Stokes impide que el cuello se cierre en un único punto: el micro-filamento intermedio se fractura en dos extremos, liberando una gota satélite."
                )
            else:
                return (
                    "OSCILACIÓN DE KELVIN Y EQUILIBRIO ESFÉRICO",
                    "Tras la rotura, la inercia hace oscilar a las gotas entre formas proladas y obladas a la frecuencia natural de Kelvin, hasta amortiguarse en esferas perfectas."
                )
        else:
            if phase == "PHASE_1_CYLINDRICAL_INSTABILITY":
                return (
                    "AXIAL INSTABILITY & LAPLACE PRESSURE",
                    "A liquid cylinder has higher surface area than equivalent volume spheres. Wavelengths exceeding the circumference trigger an irreversible free energy drop."
                )
            elif phase == "PHASE_2_CAPILLARY_PINCHOFF":
                return (
                    "CAPILLARY PINCH-OFF & NECKING SINGULARITY",
                    "Young-Laplace pressure builds up in thinning necks, driving fluid away into bulging crests and driving a finite-time curvature singularity."
                )
            elif phase == "PHASE_3_SATELLITE_DROPLETS":
                return (
                    "SECONDARY SATELLITE DROPLET EMISSION",
                    "Nonlinear Navier-Stokes self-similarity forces the liquid thread to snap at two distinct ends, isolating a secondary micro-satellite droplet between main spheres."
                )
            else:
                return (
                    "KELVIN SHAPE OSCILLATION & MINIMUM ENERGY",
                    "Capillary restitution causes droplets to oscillate between prolate and oblate spheroids at Kelvin's fundamental mode, relaxing into minimum-area spheres."
                )


def render_plateau_rayleigh_video(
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

    renderer = MasterPlateauRayleighRenderer(width=width, height=height, fps=fps, lang=lang)
    Path(output_mp4).parent.mkdir(parents=True, exist_ok=True)

    # 1. Exportar captura Hero y certificar layout por Visión Artificial
    if hero_capture_path:
        hero_frame = renderer.render_frame(5.5)
        Path(hero_capture_path).parent.mkdir(parents=True, exist_ok=True)
        cards = [
            (60, 195, 460, 165),
            (560, 195, 460, 165),
            (60, 1520, 960, 180),
            (120, 1340, 840, 145)
        ]
        assert_frame_layout(hero_frame, name=f"hero_rayleigh_{lang.lower()}", cards=cards)
        cv2.imwrite(hero_capture_path, hero_frame)
        print(f"[OK] Captura Hero 9:16 exportada y certificada por Visión Artificial: {hero_capture_path}")

    # 2. Comando FFmpeg con tubería de memoria cruda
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
