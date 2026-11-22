# 08 Engranaje Planetario y Transmision Epicicloidal (Planetary Gearset)

Voiceover-First 9:16 @ 60 FPS narrated simulation of a $3$-planet involute epicyclic gearset (`Kinetic Editorial` aesthetic).

## Physical & Mathematical Scope
- **Willis Epicyclic Law**: $\omega_S Z_S + \omega_R Z_R = \omega_C (Z_S + Z_R)$ with $Z_S = 24$, $Z_P = 24$, $Z_R = 72$ ($k = 3.0$, $m = 2.5\ \mathrm{mm}$, $\alpha = 20^\circ$).
- **Four Operating Modes & Merritt Efficiency**:
  - Underdrive (Ring fixed, Sun $\to$ Carrier): $i = 4.00\times$, $\eta = 98.91\%$, $\tau_{\mathrm{out}} = 791.3\ \mathrm{N{\cdot}m}$.
  - Overdrive (Sun fixed, Carrier $\to$ Ring): $i = 0.75\times$, $\eta = 99.63\%$, $\omega_R = +4{,}000\ \mathrm{RPM}$.
  - Reverse (Carrier fixed, Sun $\to$ Ring): $i = -3.00\times$, $\eta = 98.55\%$, $\omega_R = -1{,}000\ \mathrm{RPM}$.
  - Hybrid e-CVT Power-Split Nomogram: Zero-clutch launch ($\omega_R = 0$) smoothly sweeping to overdrive ($\omega_R = +2{,}800\ \mathrm{RPM}$).
- **Multi-Planet Load Sharing & Zero Radial Side Load**: $3.00\times$ lower Lewis tooth bending stress ($119.9$ vs $359.7\ \mathrm{MPa}$), $\sqrt{3}\times$ lower AGMA Hertzian contact stress ($618.2$ vs $1{,}070.7\ \mathrm{MPa}$), and $\left\|\sum_{k=1}^3 \vec{F}_{r,k}\right\| = 0.00\ \mathrm{N}$.

## Outputs
- Video: `RENDERS/47 Engranaje Planetario y Transmision Epicicloidal/videos/Planetary Gearset EN.mp4`
- Captures: `RENDERS/47 Engranaje Planetario y Transmision Epicicloidal/extra/capturas/*.png`
- Benchmark Excel: `RENDERS/47 Engranaje Planetario y Transmision Epicicloidal/extra/benchmarks/Planetary_Gearset_Benchmark.xlsx`
