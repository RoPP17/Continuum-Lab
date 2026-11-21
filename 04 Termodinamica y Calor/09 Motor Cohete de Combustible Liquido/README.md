# 09 Motor Cohete de Combustible Liquido (Regenerative Cooling & de Laval Nozzle)

Voiceover-First 9:16 @ 60 FPS narrated simulation of a $2.30\ \mathrm{MN}$ staged-combustion liquid rocket engine (`Solar Incandescent` aesthetic).

## Physical & Mathematical Scope
- **1D Compressible de Laval Nozzle**: Exact isentropic area-Mach solver across $x \in [0, 1.62\ \mathrm{m}]$ from $p_0 = 200\ \mathrm{bar}$, $T_0 = 3{,}580\ \mathrm{K}$ chamber through sonic choking ($M_t = 1.000$) down a Rao parabolic bell ($\varepsilon = 35.5$) to $M_e = 4.21$ ($v_e = 3{,}337\ \mathrm{m/s}$, $F_{\mathrm{vac}} = 2{,}295\ \mathrm{kN}$, $I_{\mathrm{sp,vac}} = 351\ \mathrm{s}$).
- **Conjugate Bartz Regenerative Cooling**: Counter-flow cryogenic fuel ($T_{c,\mathrm{in}} = 112\ \mathrm{K}$, $v_c = 45\ \mathrm{m/s}$) through 180 milled $\mathrm{CuCrZr}$ copper micro-channels absorbs $q''_{\max} = 81.5\ \mathrm{MW/m^2}$ at the sonic throat, keeping the hot copper skin at $1{,}012\ \mathrm{K}$ well below its $1{,}358\ \mathrm{K}$ melting point.
- **36,000 RPM Staged Turbopump**: Delivers $\dot{m} = 667\ \mathrm{kg/s}$ ($\mathrm{O/F} = 3.55$) at $510\ \mathrm{bar}$ discharge pressure with $53.8\ \mathrm{MW}$ shaft power.

## Outputs
- Video: `RENDERS/46 Motor Cohete de Combustible Liquido/videos/Liquid Rocket Engine EN.mp4`
- Captures: `RENDERS/46 Motor Cohete de Combustible Liquido/extra/capturas/*.png`
- Benchmark Excel: `RENDERS/46 Motor Cohete de Combustible Liquido/extra/benchmarks/Liquid_Rocket_Engine_Benchmark.xlsx`
