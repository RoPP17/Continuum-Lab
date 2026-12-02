"""
Continuum Lab - Global Test Suite Runner
Executes all physical and mathematical test suites across submodules with full process isolation.
"""
import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

TEST_SUITES = [
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "01 LBM D2Q9 Karman Vortex" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "02 Singularidad Navier Stokes Blowup" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "03 Desprendimiento Capa Limite y Stall Aerodinamico" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "04 Inestabilidad Kelvin Helmholtz" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "05 Efecto Magnus y Rotor Flettner" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "06 Inestabilidad Rayleigh Taylor" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "07 Colision de Anillos de Vortice" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "08 Colapso de Cavitacion y Sonoluminiscencia" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "09 Diamantes de Choque y Discos de Mach" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "10 Salto Hidraulico Circular y Agujero Blanco" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "11 Inestabilidad Plateau Rayleigh Ruptura Capilar" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "12 Inestabilidad de Rosensweig y Ferrofluidos" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "13 Gotas Caminantes y Ondas Piloto de Couder" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "14 Efecto Coanda y Adherencia de Flujo Curvo" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "15 Inestabilidad de Taylor Couette y Vortices Toroidales" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "16 Efecto Weissenberg y Varilla Trepadora" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "17 Efecto Kaye y Rebote de Chorros No-Newtonianos" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "18 Inestabilidad de Saffman-Taylor y Dedos Viscosos" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "19 Efecto Marangoni y Lagrimas de Vino" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "20 Paradoja de Einstein y Flujo Secundario de Ekman" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "21 Valvula de Tesla Diodo Fluidico" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "22 Convertidor de Par Hidraulico" / "tests",
    PROJECT_ROOT / "01 Mecanica de Fluidos" / "23 Estampido Sonico y Cono de Mach" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "01 Pendulo Triple Caotico" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "02 Mecanismo Coriolis Collarin" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "03 Enjambre Doble Pendulo Caotico" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "03 Pendulo Invertido Kapitza" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "03 Precesion Giroscopica 3D" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "04 Efecto Dzhanibekov 3D" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "04 Flutter Aeroelastico Tacoma Narrows" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "05 Mecanismo Peaucellier Lipkin" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "06 Problema de los Tres Cuerpos Caotico" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "07 Atractor de Lorenz y Efecto Mariposa 3D" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "08 Engranaje Planetario y Transmision Epicicloidal" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "09 Diferencial Automotriz y Deslizamiento" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "10 Sistema de Frenos ABS y Deslizamiento" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "11 Amortiguador Hidraulico y Suspension" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "12 Transmision Manual y Sincronizador" / "tests",
    PROJECT_ROOT / "02 Dinamica y Vibraciones" / "13 Agujero Negro y Lente Gravitacional" / "tests",
    PROJECT_ROOT / "03 Mecanica de Solidos" / "01 Placas de Chladni y Resonancia Acustica" / "tests",
    PROJECT_ROOT / "03 Mecanica de Solidos" / "02 Pandeo No Lineal y Elastica de Euler" / "tests",
    PROJECT_ROOT / "03 Mecanica de Solidos" / "03 Gota del Principe Ruperto y Fractura Explosiva" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "01 Ley Cero de la Termodinamica 3 Cuerpos" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "02 Efecto Leidenfrost y Trinquetes Termicos" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "03 Tubo de Vortice Ranque Hilsch Separacion Termica" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "04 Conveccion de Rayleigh Benard y Celdas Termicas" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "05 Motor Combustion Interna 4 Tiempos" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "06 Turbocompresor e Induccion Forzada" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "07 Turbina de Jet Ciclo Brayton" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "08 Motor Rotativo Wankel" / "tests",
    PROJECT_ROOT / "04 Termodinamica y Calor" / "09 Motor Cohete de Combustible Liquido" / "tests",
    PROJECT_ROOT / "05 Metodos Numericos y CAE" / "01 Ecuacion de Schrodinger y Doble Rendija Cuantica" / "tests",
    PROJECT_ROOT / "06 Matematicas y Geometria" / "01 Series de Fourier Geometricas" / "tests",
    PROJECT_ROOT / "06 Matematicas y Geometria" / "02 Identidad de Euler 3D" / "tests",
    PROJECT_ROOT / "06 Matematicas y Geometria" / "03 Curva Braquistocrona" / "tests",
    PROJECT_ROOT / "06 Matematicas y Geometria" / "04 Patrones de Turing y Morfogenesis" / "tests",
    PROJECT_ROOT / "Skills e Instrucciones" / "skill_continuum_cinematic_video" / "tests",
]

def main() -> int:
    print("=" * 60)
    print(" CONTINUUM LAB — GLOBAL VERIFICATION TEST RUNNER")
    print("=" * 60)
    total_failed = 0

    for suite in TEST_SUITES:
        rel_path = suite.relative_to(PROJECT_ROOT)
        print(f"\n[RUNNING SUITE] {rel_path}")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests", "-v"],
            cwd=str(suite.parent)
        )
        if result.returncode != 0:
            print(f"[FAIL] {rel_path} encountered errors.")
            total_failed += 1
        else:
            print(f"[PASS] {rel_path} passed successfully.")

    print("\n" + "=" * 60)
    if total_failed == 0:
        print(" ALL SUITES PASSED (All physical and mathematical tests green)")
        print("=" * 60)
        return 0
    else:
        print(f" {total_failed} SUITE(S) FAILED")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())
