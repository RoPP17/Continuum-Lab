# CONTINUUM LAB — Senior Computational Physics & Visual Engineering Architecture

<div align="center">

<img src="RENDERS/1%20Vortices%20de%20von%20Karman/extra/capturas/karman_vortex_hud_hero.png" width="680" alt="Continuum Lab Computational Physics"/>

<br/>

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![NVIDIA CUDA](https://img.shields.io/badge/GPU%20Acceleration-NVIDIA%20RTX%205070-76B900.svg?style=for-the-badge&logo=nvidia&logoColor=white)](https://www.nvidia.com/)
[![Taichi Lang](https://img.shields.io/badge/JIT%20Compiler-Taichi%20Lang-FF4500.svg?style=for-the-badge)](https://www.taichi-lang.org/)
[![Tests](https://img.shields.io/badge/Tests-21%2F21%20Passing-brightgreen.svg?style=for-the-badge&logo=pytest&logoColor=white)](run_tests.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

<br/>

[![Instagram](https://img.shields.io/badge/Instagram-@continuumlab__-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/continuumlab_/)
[![TikTok](https://img.shields.io/badge/TikTok-@continuum.lab-000000?style=for-the-badge&logo=tiktok&logoColor=white)](https://www.tiktok.com/@continuum.lab)
[![GitHub](https://img.shields.io/badge/GitHub-RoPP17-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/RoPP17)

<br/>

**A mathematically rigorous, GPU-accelerated computational physics and continuum mechanics suite.**  
*Simulating incompressible Navier-Stokes flows, non-linear chaotic dynamics, geometric Fourier epicycles, and complex analysis at 60 FPS.*

</div>

---

## 🏛️ Repository Architecture & Discipline Taxonomy

Every experiment is fully decoupled, mathematically verified, and organized without underscores:

```text
Continuum Lab/
├── 01 Mecanica de Fluidos/                  # Fluid dynamics, aerodynamics, mesoscopic kinetics
│   ├── 01 LBM D2Q9 Karman Vortex/           # LBM D2Q9 shedding, moving cylinder & reactive audio
│   ├── 05 Efecto Magnus y Rotor Flettner/   # Kutta-Joukowski lift, stagnation bifurcation & Flettner ship
│   └── 06 Inestabilidad Rayleigh Taylor/   # Baroclinic vorticity torque, mushroom plumes & Dimonte mixing law
├── 02 Dinamica y Vibraciones/               # Non-linear dynamics, chaos & multi-body mechanics
│   ├── 01 Pendulo Triple Caotico/           # 6-DOF Lagrangian integrator & FM reactive synthesis
│   ├── 04 Efecto Dzhanibekov 3D/            # Euler intermediate axis instability & Tennis Racket theorem
│   ├── 05 Mecanismo Peaucellier Lipkin/     # 1864 exact straight line, complex inversion & zero error
│   ├── 06 Problema de los Tres Cuerpos Caotico/ # Moore-Chenciner figure-8, non-integrability, chaos & rogue star ejection
│   └── 07 Atractor de Lorenz y Efecto Mariposa 3D/ # 1963 atmospheric convection chaos, Liouville contraction & D_KY=2.0621
├── 03 Mecanica de Solidos/                  # Elasticity, plate theory & structural dynamics
│   └── 01 Placas de Chladni y Resonancia Acustica/ # Kirchhoff-Love biharmonic elastodynamics & 15,000 granular particles
├── 04 Termodinamica y Calor/                # Thermodynamics, conduction, heat diffusion & entropy
│   └── 01 Ley Cero de la Termodinamica 3 Cuerpos/ # Multi-material 3-body conduction, Zeroth law proof
├── 06 Matematicas y Geometria/              # Pure & applied mathematics, geometry, complex analysis
│   ├── 01 Series de Fourier Geometricas/    # Complex epicycle decomposition (Circle, Star, Octagon)
│   └── 02 Identidad de Euler 3D/            # Helix on complex cylinder, Taylor convergence & projections
├── CARRUSELES/                              # High-impact educational carousels (4:5 format for IG / TikTok)
│   ├── 1 Dinamica Analitica y Mecanica Lagrangiana/
│   └── 2 Ecuacion de Navier Stokes/
├── RENDERS/                                 # Numerical benchmarks & high-resolution captures
│   ├── 1 Vortices de von Karman/extra/      # Dynamic Excel models (.xlsx), telemetry & screenshots
│   ├── 2 Pendulo Triple Trayectoria Caotica/extra/
│   ├── 3 Series de Fourier Geometricas/extra/
│   ├── 4 Identidad de Euler 3D/extra/
│   ├── 10 Efecto Dzhanibekov 3D/extra/      # 1080x1920 covers, dynamic Excel benchmark & 60 FPS video
│   └── 14 Ley Cero Termodinamica 3 Cuerpos/ # 1080x1920 covers, dynamic Excel benchmark & GIF preview
├── run_tests.py                             # Global verification test runner (all tests green)
└── README.md                                # Master documentation
```

---

## 🔬 Active Simulation Modules

### 1. [Fluid Dynamics: LBM D2Q9 Vortex Shedding](01%20Mecanica%20de%20Fluidos/01%20LBM%20D2Q9%20Karman%20Vortex)
- **Physics:** 2D 9-velocity Lattice Boltzmann method (D2Q9-BGK) solving incompressible Navier-Stokes.
- **Features:** Dynamic moving bluff body, Momentum Exchange Method (MEM) for aerodynamic lift $C_L$ and drag $C_D$, Strouhal vortex shedding whistle, stereo-panned Aeolian tone.

### 2. [Chaos Theory: Non-Linear Triple Pendulum](02%20Dinamica%20y%20Vibraciones/01%20Pendulo%20Triple%20Caotico)
- **Physics:** Euler-Lagrange equations of motion for 3 coupled rigid bars ($6\times 6$ mass-inertia matrix).
- **Features:** Symplectic/adaptive RK45 integration, Lyapunov divergence verification, FM synthesis tracking velocity $f_c(t)$ and kinetic shock chimes.

### 3. [Mathematics: Geometric Complex Fourier Series](06%20Matematicas%20y%20Geometria/01%20Series%20de%20Fourier%20Geometricas)
- **Physics:** Complex analysis $c_n = \frac{1}{T} \oint \gamma(t) e^{-i n \omega_0 t} dt$, nested epicycle orbits.
- **Features:** Smooth closed-curve decomposition for regular circles, 5-point hypocycloid stars, and symmetric octagons. Progressive harmonic superposition.

### 4. [Complex Analysis: 3D Euler Identity](06%20Matematicas%20y%20Geometria/02%20Identidad%20de%20Euler%203D)
- **Physics:** $e^{i\theta} = \cos\theta + i\sin\theta$, $e^{i\pi} + 1 = 0$, helical geometry in $\mathbb{R} \times \mathbb{C}$.
- **Features:** 3D rotational camera views, orthogonal Euclidean projections, Taylor series convergence comparison, and reactive audio pitch modulation.

### 5. [Thermodynamics: Zeroth Law & Multi-Material Heat Diffusion](04%20Termodinamica%20y%20Calor/01%20Ley%20Cero%20de%20la%20Termodinamica%203%20Cuerpos)
- **Physics:** 2D finite-volume Fourier heat equation $\rho c_p \frac{\partial T}{\partial t} = \nabla \cdot (k \nabla T)$ across 3 contiguous solids: Copper ($100^\circ\text{C}$), Stainless Steel ($25^\circ\text{C}$), and Aluminum ($0^\circ\text{C}$). Conservative harmonic interface conductividades $k_{int} = \frac{2 k_1 k_2}{k_1 + k_2}$.
- **Features:** Closed-form First Law benchmark ($T_{eq} = 46.2^\circ\text{C}$), dynamic heat flux arrows ($\mathbf{q} = -k\nabla T$), kinetic phonon streamlets, exact energy conservation ($\Delta E/E_0 < 10^{-5}$), and synchronized 84 BPM cinematic ambient science soundtrack with equilibrium resolution chime.

### 6. [Rotational Dynamics: Dzhanibekov Effect & Tennis Racket Theorem](02%20Dinamica%20y%20Vibraciones/04%20Efecto%20Dzhanibekov%203D)
- **Physics:** Rigid-body Euler rotational equations with principal moments $I_1 = 1.0 < I_2 = 2.4 < I_3 = 4.2\text{ kg}\cdot\text{m}^2$.
- **Features:** Intermediate axis hyperbolic instability, Poinsot homoclinic separatrix, periodic 180° acrobatic flips under zero external torque ($\tau = 0$), exact energy and angular momentum conservation ($|\mathbf{L}| = 28.80\text{ N}\cdot\text{m}\cdot\text{s}$, $E_{rot} = 172.8\text{ J}$), and procedural microgravity reactive audio.

### 7. [Classical Mechanics: 3D Gyroscopic Precession & Nutation](02%20Dinamica%20y%20Vibraciones/03%20Precesion%20Giroscopica%203D)
- **Physics:** Heavy symmetric top on a point pivot governed by Euler's rotational equations $\boldsymbol{\tau}_g = \mathbf{r}_{cm} \times (m\mathbf{g}) = \frac{d\mathbf{L}}{dt}$.
- **Features:** 10,000 RPM high-speed rotor ($I_z = 0.04050\text{ kg}\cdot\text{m}^2$, $I_x = 0.17650\text{ kg}\cdot\text{m}^2$), torque-induced steady horizontal precession ($\Omega_p = 1.10\text{ rad/s}$), transient cycloidal nutation cusps ($\omega_n = 5.60\text{ rad/s}$), and 14.0s procedural turbine whine + nutation acoustic synthesis.

### 8. [Kinematics & Machine Theory: Peaucellier-Lipkin Exact Straight-Line Mechanism](02%20Dinamica%20y%20Vibraciones/05%20Mecanismo%20Peaucellier%20Lipkin)
- **Physics:** Planar inversion geometry in the complex plane: $OP \cdot OP' = R^2 - l^2 = k = 5.28\text{ cm}^2$.
- **Features:** 8-bar linkage (7 moving links + 1 ground) with zero sliding guides, converts circular crank rotation of $P$ into a mathematically exact Euclidean straight line traced by $P'$ ($x = 1.1059\text{ cm}$), zero linear deviation ($\varepsilon = 0.00000000\text{ mm}$), strict mobile safe-zone HUD, and procedural mechanical linkage + laser crystallization audio @ 60 FPS.

### 9. [Solid Mechanics: Chladni Plate Cymatics & Kirchhoff-Love Elastodynamics](03%20Mecanica%20de%20Solidos/01%20Placas%20de%20Chladni%20y%20Resonancia%20Acustica)
- **Physics:** 4th-order biharmonic plate equation $D \nabla^4 w + \rho h \frac{\partial^2 w}{\partial t^2} = 0$, bending rigidity $D = \frac{E h^3}{12(1-\nu^2)}$.
- **Features:** Modal sweep from Mode $(1, 3)$ ($432\text{ Hz}$) to Mode $(5, 5)$ ($4320\text{ Hz}$), acoustic radiation pressure driving 15,000 Lagrangian particles strictly towards zero-displacement nodal lines $w(x, y) = 0$, dynamic Excel trade study across Titanium Gr5, SS 304, Al 6061-T6, and procedural 44.1 kHz stereo resonance soundtrack.

### 10. [Chaos & Celestial Mechanics: The Gravitational Three-Body Problem](02%20Dinamica%20y%20Vibraciones/06%20Problema%20de%20los%20Tres%20Cuerpos%20Caotico)
- **Physics:** Newtonian 3-body gravitational interaction $\mathbf{F}_i = \sum_{j \neq i} G \frac{m_i m_j}{|\mathbf{r}_j - \mathbf{r}_i|^3}(\mathbf{r}_j - \mathbf{r}_i)$, Poincaré non-integrability, and Hamiltonian conservation $E = T + V = \text{const}$.
- **Features:** Moore-Chenciner (2000) Figure-8 periodic choreography, micro-perturbation ($\Delta r = 10^{-4}$) triggering Lyapunov exponential divergence, dynamic gravitational force vector lasers, hyper-velocity slingshot encounters, and escape velocity ejection of an interstellar rogue star @ 60 FPS.

### 11. [Non-Linear Chaos Theory: 3D Lorenz Strange Attractor & The Butterfly Effect (1963)](02%20Dinamica%20y%20Vibraciones/07%20Atractor%20de%20Lorenz%20y%20Efecto%20Mariposa%203D)
- **Physics:** Edward N. Lorenz's 1963 thermal convection system ($\dot{x} = \sigma(y-x)$, $\dot{y} = x(\rho-z)-y$, $\dot{z} = xy-\beta z$) with $\sigma = 10, \rho = 28, \beta = 8/3$, Liouville phase-space contraction $\nabla \cdot \mathbf{F} = -41/3 \approx -13.67\text{ s}^{-1}$, and Kaplan-Yorke fractal dimension $D_{KY} = 2.0621$.
- **Features:** Twin micro-perturbed orbits ($\Delta_0 = 10^{-4}$ reproducing Lorenz's Royal McBee rounding truncation) plus a 60-particle golden ensemble, 3D perspective camera rotation, live Lorenz $x(t)$ dual-waveform oscilloscope, and binaural stereo FM sound synthesis @ 60 FPS.

### 12. [Fluid Dynamics & Aerodynamics: The Magnus Effect & Flettner Rotor](01%20Mecanica%20de%20Fluidos/05%20Efecto%20Magnus%20y%20Rotor%20Flettner)
- **Physics:** Potential flow with circulation $w(z) = U_\infty(z + R^2/z) - \frac{i\Gamma}{2\pi}\ln(z/R)$, Kutta-Joukowski Lift Theorem $L' = \rho_\infty U_\infty \Gamma$, and stagnation point topological bifurcation from surface dual points ($\alpha < 2$) to detached hyperbolic saddle point ($\alpha > 2$).
- **Features:** 2,400 velocity-colored particle tracers, rotating cylinder with dynamic spokes and boundary layer slip, live surface pressure $C_p(\theta)$ polar oscilloscope, industrial fuel-saving benchmark for a 50,000 DWT Flettner bulk carrier, and procedural wind + motor whine stereo audio @ 60 FPS.

### 13. [Fluid Dynamics: Rayleigh-Taylor Instability & Gravitational Mushroom Plumes](01%20Mecanica%20de%20Fluidos/06%20Inestabilidad%20Rayleigh%20Taylor)
- **Physics:** Incompressible Navier-Stokes with baroclinic vorticity $\frac{\partial\omega}{\partial t} + (\mathbf{u}\cdot\nabla)\omega = -2Ag\frac{\partial C}{\partial x} + \nu\nabla^2\omega$, Atwood number $A = 0.50$, Chandrasekhar capillary cutoff $k_c$, and Dimonte-Schneider self-similar mixing $h(t) \approx \alpha A g t^2$.
- **Features:** Baroclinic vortex dipole generation, secondary Kelvin-Helmholtz mushroom plume roll-up, 600 Lagrangian interfacial tracers, live energy/mixing oscilloscope, dynamic Excel benchmark suite, and procedural sub-bass + celesta audio @ 60 FPS.

### 14. [Non-Linear Solid Mechanics: The Euler Elastica & Pitchfork Bifurcation (1744)](03%20Mecanica%20de%20Solidos/02%20Pandeo%20No%20Lineal%20y%20Elastica%20de%20Euler)
- **Physics:** Exact non-linear elastica ODE $EI \frac{d^2\theta}{ds^2} + P \sin\theta = 0$, complete elliptic integrals $K(k)$, and supercritical pitchfork bifurcation at Euler critical load $P_{cr} = \frac{\pi^2 EI}{L^2}$.
- **Features:** Pinned-pinned vertical column with live hydraulic actuator, post-buckling large elastica deformation curves, dynamic bending moment curvature combs ($M = EI\kappa$), bifurcation phase diagram, and procedural mechanical tension + D-minor9 resonance audio @ 60 FPS.

### 15. [Fluid Dynamics & Turbulence: Topological Vortex Reconnection & Widnall Instability](01%20Mecanica%20de%20Fluidos/07%20Colision%20de%20Anillos%20de%20Vortice)
- **Physics:** 3D Biot-Savart mutual induction, vortex core stretching with enstrophy conservation $V = 2\pi^2 R a^2 = \text{const}$, Widnall azimuthal core buckling ($m = 12$), and Navier-Stokes topological reconnection into secondary baby vortex rings.
- **Features:** 3D perspective camera (24° elevation tilt), head-on collision of dual counter-rotating vortex tori, explosive radial starburst crown reconnection, 1,200 Lagrangian particle tracers, Widnall modal spectrum radar, and 12-bell circularly panned celesta audio @ 60 FPS.

### 16. [Fluid Dynamics & Extreme Thermodynamics: Cavitation Collapse & Sonoluminescence (Star in a Jar)](01%20Mecanica%20de%20Fluidos/08%20Colapso%20de%20Cavitacion%20y%20Sonoluminiscencia)
- **Physics:** Rayleigh-Plesset & Keller-Miksis non-linear acoustic radiation ODE, adiabatic van der Waals core compression ($V_0/V_{min} \approx 8,000$), thermal Bremsstrahlung plasma flash ($T > 18,500\text{ K}$, $P > 65,000\text{ atm}$), Kirkwood-Bethe spherical shockwaves ($>16,000\text{ bar}$), and asymmetric supersonic liquid micro-jet ($v_{jet} = 1,050\text{ m/s}$).
- **Features:** 3D perspective bubble mesh with Fresnel rim shading and van der Waals core, blinding anamorphic lens flare and plasma bloom, supersonic refractive shock rings, 800+ convergent tracer particles, dual glassmorphic telemetry cards, and multi-layer procedural sub-bass + picosecond crystal ping audio @ 60 FPS.

### 17. [Fluid Dynamics & Supersonic Aerodynamics: Shock Diamonds & Mach Disks](01%20Mecanica%20de%20Fluidos/09%20Diamantes%20de%20Choque%20y%20Discos%20de%20Mach)
- **Physics:** Compressible 2D Euler equations, isentropic de Laval nozzle expansion ($M_e = 2.45$), Prandtl-Meyer expansion angle $\nu(M)$, constant-pressure boundary reflection, oblique shock $\theta$-$\beta$-$M$ relations, and von Neumann Mach reflection forming central normal shock **Mach Disks** ($T > 2,850\text{ K}$, $P_{core} > 25\text{ bar}$).
- **Features:** Detailed de Laval rocket nozzle bell with brushed titanium texture and glowing throat, 2D Schlieren refractive density gradients, periodic Prandtl-Pack diamond cell spacing ($L_d \approx 1.306 d_e \sqrt{M_e^2 - 1}$), 900+ Lagrangian supersonic velocity streak tracers, dual cybernetic telemetry HUD cards, and 16.0s seamless infinite loop breathing audio @ 60 FPS.

### 18. [Solid Mechanics & High-Speed Dynamics: Prince Rupert's Drop Explosive Fracture](03%20Mecanica%20de%20Solidos/03%20Gota%20del%20Principe%20Ruperto%20y%20Fractura%20Explosiva)
- **Physics:** Thermal tempering residual stresses ($\sigma_{comp} \approx -450\text{ MPa}$, $\sigma_{tens} \approx +280\text{ MPa}$), Griffith brittle fracture criterion, Rayleigh wave crack velocity ($v_{crack} \approx 1,650\text{ m/s}$ / Mach 4.8), and catastrophic energy release ($U_{el} \approx 4.8\text{ J}$).
- **Features:** High-velocity ballistic impact ricochet on bulb head, explosive tail snipping, branching crack bifurcation fronts, polarimetric photoelastic stress birefringence fringes, and synchronized 44.1 kHz soundscape.

### 19. [Fluid Dynamics & Cosmic Analogs: Circular Hydraulic Jump & White Hole Horizon](01%20Mecanica%20de%20Fluidos/10%20Salto%20Hidraulico%20Circular%20y%20Agujero%20Blanco)
- **Physics:** Shallow water equations, Rayleigh circular hydraulic shock ($Fr_1 = 4.25 \to Fr_2 = 0.38$), Beloglovskii critical radius, and acoustic/gravity event horizon analog (surface gravity wave blocking $c_{wave} = \sqrt{gh}$).
- **Features:** Radial planar impingement sheet, turbulent hydraulic roll-up ring, upstream-blocked ripples, dual frosted HUD telemetry cards, and multi-track white hole resonance audio.

### 20. [Fluid Dynamics & Capillarity: Plateau-Rayleigh Instability & Capillary Breakup](01%20Mecanica%20de%20Fluidos/11%20Inestabilidad%20Plateau%20Rayleigh%20Ruptura%20Capilar)
- **Physics:** Joseph Plateau (1873) surface energy minimization ($\lambda > 2\pi R_0$), Lord Rayleigh (1878) dispersion relation ($\lambda_{opt} = 9.015 R_0$, $x_{opt} \approx 0.697$), Young-Laplace curvature suction $\Delta p = \gamma(\kappa_1 + \kappa_2)$, nonlinear finite-time pinch-off singularity (Eggers 1997), and Kelvin droplet spheroidal oscillation modes ($l = 2$).
- **Features:** High-speed capillary necking, primary and micro-satellite droplet emission, dynamic dispersion curve HUD, Oceanic Bioluminescence styling, and 44.1 kHz capillary pinch soundscape.

### 21. [Thermodynamics & Non-Equilibrium Fluid Mechanics: The Leidenfrost Effect & Thermal Ratchet Propulsion](04%20Termodinamica%20y%20Calor/02%20Efecto%20Leidenfrost%20y%20Trinquetes%20Termicos)
- **Physics:** Film boiling regime ($T_s > T_L \approx 210^\circ\text{C}$), Navier-Stokes lubrication theory for the vapor cushion ($h_0 \approx 58\ \mu\mathrm{m}$), Linke et al. (PRL 2006) asymmetric sawtooth ratchets ($L \approx 1.5\ \mathrm{mm}$, $\alpha \approx 11.3^\circ$), rectified viscous shear thrust $\mathbf{F}_{prop} = \int \tau_w \, dA \approx 42\ \mu\mathrm{N}$, uphill climbing against gravity ($v \approx 12.5\ \mathrm{cm/s}$, $\theta_{max} \approx 10.5^\circ$), and internal Marangoni convection rolls ($Ma \approx 4.8 \times 10^4$).
- **Features:** Glowing red-hot sawtooth metal substrate, floating frictionless liquid droplet, internal dual Marangoni vortex loops, rectified vapor exhaust streamlines, real-time dynamic force vectors, Solar Incandescent aesthetics, and procedural 44.1 kHz audio with film boiling sizzle fade, sub-bass resonance, and rhythmic ratchet whooshes.

### 22. [Fluid Dynamics & Magnetohydrodynamics: Rosensweig Instability & Ferrofluid Conical Spikes](01%20Mecanica%20de%20Fluidos/12%20Inestabilidad%20de%20Rosensweig%20y%20Ferrofluidos)
- **Physics:** Coupled Navier-Stokes and Maxwell magnetostatics with magnetic Kelvin body force $\mathbf{f}_m = \mu_0(\mathbf{M}\cdot\nabla)\mathbf{H}$, Cowley & Rosensweig (1967) normal-field dispersion relation $\omega^2(k) = gk + \frac{\gamma}{\rho}k^3 - \frac{\mu_0 M^2}{\rho(1 + 1/\mu_r)}k^2$, critical magnetic field threshold $B_c = \frac{\mu_r}{\chi}\sqrt{2\mu_0(1 + 1/\mu_r)\sqrt{\rho g \gamma}} = 12.15\ \mathrm{mT}$, critical wavelength $\lambda_c = 2\pi\sqrt{\frac{\gamma}{\rho g}} = 9.61\ \mathrm{mm}$, and supercritical hexagonal lattice bifurcation auto-organizing 19 razor-sharp conical spikes.
- **Features:** 3D perspective ferrofluid pool inside copper solenoid induction coil, dynamic magnetic field streamlines with upward tracer beads, hexagonal Delaunay surface grid, glossy liquid obsidian shading with specular ridges and glowing apexes, dual frosted HUD telemetry cards with pure LaTeX typography, and procedural 44.1 kHz stereo audio with 60 Hz solenoid coil hum, nonlinear sub-bass saturation, and crystalline bifurcation chimes @ 60 FPS.

### 23. [Fluid Dynamics & Hydrodynamic Stability: Taylor-Couette Flow & Toroidal Vortices](01%20Mecanica%20de%20Fluidos/15%20Inestabilidad%20de%20Taylor%20Couette%20y%20Vortices%20Toroidales)
- **Physics:** Exact cylindrical Navier-Stokes Circular Couette Flow $v_\theta(r) = Ar + B/r$, Rayleigh centrifugal instability criterion $\frac{d}{dr}(r v_\theta)^2 < 0$, G.I. Taylor (1923) viscous linear stability threshold $Ta_c = 1{,}708$, supercritical Pitchfork/Hopf bifurcation at $Ta = 4{,}142$, and stacked counter-rotating toroidal Taylor vortex cells with wavelength $\lambda_z = 2d = 30.0\ \mathrm{mm}$.
- **Features:** Meridional $(r, z)$ plane with counter-rotating streamloops and vorticity heatmap, 3D annular perspective cutaway with $m = 4$ traveling wavy vortex ribbons, dual frosted glass telemetry HUD cards with pure TeX typography, Oceanic Bioluminescence styling, dynamic Excel benchmark suite, and 44.1 kHz procedural stereo soundscape @ 60 FPS.

### 24. [Fluid Dynamics & Non-Newtonian Rheology: The Weissenberg Effect & Rod-Climbing Flow](01%20Mecanica%20de%20Fluidos/16%20Efecto%20Weissenberg%20y%20Varilla%20Trepadora)
- **Physics:** Oldroyd-B second-order viscoelastic constitutive law, First Normal Stress Difference $N_1(r) = \tau_{\theta\theta} - \tau_{rr} = \Psi_1 \dot{\gamma}(r)^2 > 0$, elastic hoop strangulation body force $f_r = -N_1 / r$, Joseph & Fosdick (1973) exact free-surface climbing profile $h(R_1) = \frac{\Omega_1^2 R_1^2}{g}\left[\frac{2\Psi_1 + 4\Psi_2}{\rho R_1^2} - \frac{1}{2}\right]$, and rod-climbing threshold $\Psi_1 + 2\Psi_2 > \frac{1}{4}\rho R_1^2$ dominating centrifugal inertia by 23x.
- **Features:** Vertical 9:16 UHD apparatus with polished metallic rotating rod, rising translucent viscoelastic fluid column, pulsing golden hoop stress rings with centripetal inward force vectors, ghosted Newtonian vortex depression overlay, dual frosted glass HUD telemetry cards with pure TeX typography, and 44.1 kHz procedural stereo soundscape @ 60 FPS.

### 25. [Fluid Dynamics & Surface Tension: The Marangoni Effect & Solutocapillary Tears of Wine](01%20Mecanica%20de%20Fluidos/19%20Efecto%20Marangoni%20y%20Lagrimas%20de%20Vino)
- **Physics:** Solutocapillary Marangoni shear stress balance $\left.\mu \frac{\partial u}{\partial y}\right|_{y=h} = \tau_M = \frac{d\gamma}{dz} = \left|\frac{\partial \gamma}{\partial c}\right|\frac{dc}{dz} \approx 0.389\ \mathrm{Pa}$, preferential ethanol evaporation ($p_{\mathrm{sat},et} = 5.9\ \mathrm{kPa} > p_{\mathrm{sat},w} = 2.3\ \mathrm{kPa}$), Navier-Stokes lubrication theory velocity profile $u(y) = \frac{\tau_M}{\mu}y - \frac{\rho g}{\mu}(hy - y^2/2)$, upward climbing condition $h < h_c = \frac{3\tau_M}{2\rho g} \approx 60.6\ \mu\mathrm{m}$ pulling fluid up at $u_{\mathrm{surf}} \approx 14.3\ \mathrm{mm/s}$, and capillary Rayleigh fingering instability $\lambda_c = 2\pi \sqrt{\frac{\gamma h_0}{3\tau_M}} \approx 6.4\ \mathrm{mm}$ generating $\approx 32$ weeping tears rolling down at $v_{\mathrm{tear}} \approx 22.5\ \mathrm{mm/s}$ (Thomson 1855, Marangoni 1871, Troian 1989).
- **Features:** Vertical 9:16 UHD apparatus with crystal wine glass geometry, ruby fluid reservoir, ascending solutocapillary film, cyan evaporating alcohol particles, glowing capillary tear rivulets, dual frosted glass HUD telemetry cards with pure TeX typography, and 44.1 kHz procedural stereo soundscape @ 60 FPS.

### 26. [Thermodynamics & Hydrodynamic Stability: Rayleigh-Bénard Convection & Thermal Convection Cells](04%20Termodinamica%20y%20Calor/04%20Conveccion%20de%20Rayleigh%20Benard%20y%20Celdas%20Termicas)
- **Physics:** Coupled Boussinesq Navier-Stokes and thermal energy transport, Rayleigh number $Ra = \frac{g \alpha \Delta T d^3}{\nu \kappa}$, Rayleigh (1916) and Pellew & Southwell (1940) critical threshold for rigid-rigid no-slip plates $Ra_c \approx 1{,}707.76$ with critical wavenumber $k_c \approx 3.117$ ($\lambda_c \approx 2.016 d$), supercritical stationary Pitchfork bifurcation into counter-rotating thermal convection roll cells, boundary layer thermal thinning $\delta_T = \frac{d}{2 Nu}$, and turbulent convective heat flux enhancement scaling via Nusselt power law $Nu = 1 + 1.44(1 - Ra_c/Ra) + 0.38(Ra/Ra_c - 1)^{0.45} \approx 3.82$ boosting total heat flux nearly 4-fold ($q_{\mathrm{conv}} = 4.89\ \mathrm{kW/m^2}$ vs $q_{\mathrm{cond}} = 1.28\ \mathrm{kW/m^2}$).
- **Features:** Vertical 9:16 UHD apparatus with chilled top plate ($T_{\mathrm{cold}} = 20^\circ\mathrm{C}$) and heated basal plate ($T_{\mathrm{hot}} = 65^\circ\mathrm{C}$), dynamic continuous temperature scalar field heatmap, 340 convective tracer particles tracing dual counter-rotating vortex rolls, dual frosted glass HUD telemetry cards with pure TeX typography, Solar Incandescent styling, dynamic Excel benchmark suite, and 44.1 kHz procedural stereo soundscape @ 60 FPS.

---

## 🎨 Visual Standard: Cybernetic HUD & Zero Text Overlap

- **Mathematical Padding:** All HUD telemetry cards, formulas, and labels use strict bounding box calculation to ensure $0\%$ overlap with physical phenomena.
- **Vertical 9:16 Optimization:** Designed natively for TikTok, Instagram Reels, and YouTube Shorts (1080x1920 @ 60 FPS) respecting UI safe zones.
- **High-Contrast Palette:**
  - Deep Space Lattice: `#0a0a0c`
  - Electric Cyan: `#00f0ff`
  - Vorticity / Kinetic Magenta: `#ff007f`
  - Euler Amber: `#ffaa00`
  - Emerald Resonance: `#00ff88`

---

## 🧪 Global Verification & Unit Testing

Execute all physical, mathematical, and benchmark test suites across submodules in isolated environments:

```bash
python run_tests.py
```

```text
============================================================
 CONTINUUM LAB — GLOBAL VERIFICATION TEST RUNNER
============================================================

[RUNNING SUITE] 01 Mecanica de Fluidos\01 LBM D2Q9 Karman Vortex\tests
[PASS] 01 Mecanica de Fluidos\01 LBM D2Q9 Karman Vortex\tests passed successfully.

[RUNNING SUITE] 02 Dinamica y Vibraciones\01 Pendulo Triple Caotico\tests
[PASS] 02 Dinamica y Vibraciones\01 Pendulo Triple Caotico\tests passed successfully.

[RUNNING SUITE] 04 Termodinamica y Calor\04 Conveccion de Rayleigh Benard y Celdas Termicas\tests
[PASS] 04 Termodinamica y Calor\04 Conveccion de Rayleigh Benard y Celdas Termicas\tests passed successfully.

[RUNNING SUITE] 06 Matematicas y Geometria\02 Identidad de Euler 3D\tests
[PASS] 06 Matematicas y Geometria\02 Identidad de Euler 3D\tests passed successfully.

============================================================
 ALL SUITES PASSED (All physical and mathematical tests green)
============================================================
```

---

## 📜 License & Community

- **License:** MIT Open Source License. See [`LICENSE`](LICENSE) for details.
- **Maintainer Profile:** [RoPP17 on GitHub](https://github.com/RoPP17)
- **Repository:** [Continuum-Lab](https://github.com/RoPP17/Continuum-Lab)
- **Official Socials:**
  - Instagram: [@continuumlab_](https://www.instagram.com/continuumlab_/)
  - TikTok: [@continuum.lab](https://www.tiktok.com/@continuum.lab)

---

## 📚 Academic Citation & Research Software

If you use **Continuum-Lab** in your academic research, university coursework, or engineering simulations, please cite it as:

``bibtex
@software{pepe_sanchez_2026_continuum_lab,
  author       = {Pepe Sánchez, Roberto Andrés},
  title        = {Continuum-Lab: High-Performance GPU-Accelerated Computational Physics and Continuum Mechanics Suite},
  month        = oct,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v1.0.0},
  url          = {https://github.com/RoPP17/Continuum-Lab}
}
``

You can also cite this project automatically through GitHub's **"Cite this repository"** button or via [CITATION.cff](./CITATION.cff).
