# `boom` — Analysis of a 1990s 1D Lagrangian Iron-Core-Collapse Supernova Code

Analysis of the repository at `/mnt/shared/boom`, based on direct reading of the
source (`hcol/*.srs`, `eos_files/`, `Docs/`, `README*.md`) plus an online
literature check. References were existence-checked; verification status and two
citation corrections are flagged in §6.

---

## 1. What this code is

`boom` is a spherically-symmetric, 1D Lagrangian hydrodynamics + multigroup
neutrino-transport code for iron-core collapse, with two authorship layers:

- **Foundations — Itamar Lichtenstadt (Hebrew University), 1980s–90s**, used in:
  - Lichtenstadt, Sack & Bludman 1980 (ApJ 237) — 1D Lagrangian collapse, thermal
    stiffness, shock heating and mass ejection.
  - Lichtenstadt & Bludman 1984 (ApJ 276, 746) — neutrino transport integrated
    into the 1D collapse hydro code.
  - Myra, Bludman, Hoffman, Mathieu, Lichtenstadt, Sack & Van Riper 1987
    (ApJ 318, 744) — GR core collapse with a soft nuclear EOS and multigroup
    flux-limited diffusion (MGFLD) transport correct to first order in v/c.
- **Joseph Chen-Yu Wang's 1998 UT-Austin dissertation** (advisor Craig Wheeler;
  *"A one-dimensional model of convection in iron core supernovae"*) added the
  hydrodynamic **mixing/convection** code, **muon/tau neutrino** interactions, and
  the **Lagrangian rezoning** scheme (based on ideas of Steve Bruenn). He renamed
  `colapse` → `boom`.
- Maintained since by S. Blinnikov (`sblinnikov/boom`; compiler modernization,
  formatted I/O) and now by Wang (AI-agent experiments on the code).

The authoritative physics description is Wang's thesis, shipped as
`Docs/DissWang9937155.pdf` (208 pp., scanned, no text layer) plus the thin TWiki
pages in `Docs/`.

---

## 2. How it works

**Build/run architecture.** FORTRAN-77 with `common` blocks plus a home-made
preprocessor (`prefort/`) that expands `*comdeck` include files (`hcol/comdecks`:
`dim`, `par`, `const`, `corct`, `keyeos`, `chemp`, …) into every `.srs` source.
Each `.srs` → `.F` → `.o` → `lib/libboom.a` → `bin/boom`. Optional MPI. Runs are
driven by `datainp/*.1` input files (namelist `&cor`) selecting zones (≤512),
energy groups (≤128), neutrino types, EOS, convection, rezoning, etc. `bin/runboom`
and the `plot/` tools (`plotr`, `plsnaps`, `plotenu`, `plshockr`, ploticus-based)
handle output (`t06` log, `t09` snapshots, `t12` profiles, `t77` progress).

**Main loop** (`hcol/colapse.srs` → `input` → `rashi` (779 lines) → `finish`).
Per timestep `rashi` does:

1. `joether` — convective mixing (energy / composition / neutrino / turbulent-pressure fluxes).
2. Hydro step: `timstp` (Newtonian) or `grstep` (GR, `keygr`), an implicit
   predictor–corrector with dt controlled by density change (`dromax`/`dromin`),
   artificial viscosity (`viscosity.srs`), tridiagonal solves (`tridig`), and EOS
   Newton iterations.
3. Weak rates + transport: `elecap`/`ratesp` (pair production), then per neutrino
   type `rates` → `boostr` → `difq3` (MGFLD). Convergence checks (Δye, Δe, flux)
   shrink dt (`epsdye`, `epsdifq`).
4. Ye and internal-energy updates from net weak rates + convective mixing; `state`
   (EOS) re-called for pressure.
5. `krates` flags mark zones where rates must be recomputed (|Δye|≥`delye`,
   |Δe|≥`dele`, or strong viscosity `sgmb/pb > sigmrat`).
6. `transfr` (n→n+1 array transfer), `adaptlag` (rezoning, `kadaptlag`),
   diagnostics (`enrbal` energy budget, `lochelm` He-core mass, `printbal`).

**Data model.** Everything lives in shared arrays in `common /dim/`: Lagrangian
radii `ra/rb`, densities `roa/rob`, energies `ea/eb`, entropy `s`, velocity
`vela/velb`, electron fraction `ye`, trapped-neutrino `ynu`, neutrino occupation
`yb(j,ng,nutype)` (zone × energy group × species), scattering matrices
`cscat(j,ng,ng',nut)`, artificial viscosity `sgma/sgmb`, and a large set of
convection variables (`vplusa/vminusa`, `hplusa/hminusa`, …).

---

## 3. Physics modules and how they couple

| Module | Files | Physics | Key references in code |
|---|---|---|---|
| Hydro | `timstp`, `grstep`, `div`, `viscosity`, `tridig`, `newton*` | Implicit Lagrangian, Newton or GR (Van Riper lapse scheme), artificial viscosity, rezoning | Van Riper (ApJ 1979/1980); Richtmeyer–von Neumann |
| EOS | `state*`, `roteps*`, `barions`, `electra`, `krina`, `eosnu`, `eostab`, `tableeos` | Composite NSE EOS: Swesty **model 4C** nuclear (`eos_m4c.inc`, `Lat_Swes`) + degenerate e± (Divine 1965; Herz & Hansen 1968) + radiation + trapped-ν gas; `keos=7` = precomputed interpolation table (`eostab.6.3`, ρ 2e4–1e15, T 1e6–1e12, Ye 0.035–0.5) | Swesty model 4C (code-embedded); Lattimer & Swesty 1991 family |
| Weak rates | `rates`, `emisabs`, `ratenub`, `ratemt`, `ratehp2/3`, `nuabs`, `nesan`, `ecapt*`, `elecap`, `ecar` | Capture/β on nucleons & nuclei, νN scattering (weak magnetism, sin²θ_W=0.35), ν-e scattering | **Bruenn 1985** (ApJS 58, 771) |
| Scattering | `nuscat`, `cohscat`, `coscat2/3`, `nuescat` | νN, coherent νA (form factor), parameterized legacy opacities | — |
| Production | `ratebrem`, `pairate` | NN bremsstrahlung; νe pair annihilation + plasmon decay (spectrum ∝ E³·f_FG); heavy-flavor pair + νeν̄e→νμν̄μ | Burrows & Thompson 2002 (code-cited); Buras et al. 2003 |
| Transport | `difq3`, `ddnu*`, `filly`, `normy`, `makeenu`, `fgs` | **MGFLD**, geometric groups up to `enumax`, **Levermore–Pomraning limiter** `f=(2+u)/(u(3+u)+6)` (`ddnu5`), down-scattering (`kdnscat`), "schifa" equilibrium approximation (`normy`), implicit per-zone iteration | Myra et al. 1987; Levermore & Pomraning 1981 |
| Convection | `joether` | Mixing-length: RT mixing (keyjoe 7–9); Gehmeyr & Winkler 1992 turbulent convection (10–13); Wang's updraft/downdraft model with Brunt–Väisälä timescale, asymmetry parameter, **salt-finger mixing**, Ledoux addition (20–24); neutrino advection (`keynuad`), composition mixing (`keyyecv`) | Sutherland & Wheeler 1984 (see §6 correction); Gehmeyr & Winkler 1992 |
| Rezoning | `adaptlag`, `relag*`, `zoning*`, `movlev`, `dorelag` | Shock-tracking mesh conserving mass/energy/entropy/ye/ynu **and interpolating the full neutrino phase space** (`y`, `ydot`, `ccapt`, `cscat`) | Bruenn's ideas (Wang) |
| Initial models | `arconf`, `wwconf`, `nmconf`, `wznconf`, `inconf` | Arnett 4 M☉, WZW-style, Nomoto, s15s7b2, isentrope/isothermal, Sedov | — |
| Tests | `selftest`, `ktest0`/`ftest*`, `kdilbru` | Sedov (hydro+mesh), "shutter" (ν pulse at c), Bruenn-1985 diffusion dilution test | — |

**Coupling map.** Weak rates produce `ydot`/`ccapt`/`cscat` (sources + opacities)
that drive the MGFLD solver `difq3`; the resulting occupation `yb` gives neutrino
energy/momentum feedback into hydro (`pneut`, `fip2m` → `aneut` acceleration) and
heating/cooling into the energy equation (`prode`, `heatnue`). Net capture changes
`ye` and trapped-ν `ynu`, which feed the EOS (`state` → p, T, derivatives).
Convection (`joether`) mixes entropy, composition and neutrinos and adds turbulent
pressure/acceleration; rezoning (`adaptlag`) remaps all of it, including the
neutrino distributions, when the shock moves. The whole loop is tied together by
adaptive dt (stability factor `stab`, convergence counters `krr/kuu/kdif`).

**Neutrino species.** Three transport "types": 1 = ν_e, 2 = ν̄_e, 3 = heavy-lepton
flavors lumped (ν_μ, ν_τ and antiparticles, `fnufac(3)=4`). `numax` (1/2/3) selects
how many are evolved; `tau3` = all three.

---

## 4. Known limitations and bugs (documented in the repo)

- **NSE assumption**: the README states the code "is not useful once the shock exits
  the iron core and hits the silicon shell" — composition is locked to nuclear
  statistical equilibrium, so explosive Si/O burning and nucleosynthesis are out of reach.
- `Docs/BoomCodeBugs.html`: spurious "channels" where neutrino numbers drop, tied to
  the NES advection.
- `hcol/TODO`: pair production handled separately for ν/ν̄ but not μ/τ; energy-total
  bookkeeping to check.
- "It doesn't go boom :-(" — the 1D models generally need convection to explode
  (thesis §5.1: `tau3c`, `tau3ca` convective braking, `tau3ctp` turbulent pressure).

---

## 5. Improved ways to handle the physics

**Neutrino transport — the biggest lever.**
- MGFLD is known to be inaccurate exactly where the explosion is decided. Messer,
  Mezzacappa, Bruenn & Guidry 1998 (astro-ph/9805276) found MGFLD net heating above
  the gain radius underestimated by up to ~2× vs. Boltzmann, with luminosities off
  ≤11% and mean energies ≤24%.
- Upgrades in order of cost: (a) **M1 / two-moment closure** — as in GR1D
  (O'Connor & Ott 2010, 2015), which matches Boltzmann transport remarkably well in
  1D, and in O'Connor & Couch 2018 (FLASH, M1 + GR effective potential); (b)
  **ray-by-ray-plus MGFLD with a tuned limiter** — the Bruenn et al. (mid-2000s)
  evolution of this very code lineage (PPM Lagrangian + remap + nuclear network +
  moving grid); (c) **Boltzmann / discrete-ordinates** benchmarks — NuLib and NuT
  (LANL Monte Carlo), Chan & Müller 2020 discrete-ordinate scheme (coupled to
  CoCoNuT), thornado, Fornax (M1 + Godunov), Sedonu (implicit Monte Carlo);
  (d) **IDSA** (Isotropic Diffusion Source Approximation) as a cheap intermediate.
- Treat all **six flavors separately** and add **collective oscillations** (Duan et
  al.) — the current lumped `fnufac=4` heavy-flavor type cannot capture ν_μ–ν_τ
  conversion effects on heating.
- Fix the concentration "channel" bug in the NES advection.

**Weak rates.**
- Replace Bruenn-1985 parameterized capture with **shell-model rates** for pf-shell
  nuclei (Langanke & Martínez-Pinedo 2000; Heger et al. 2001, PRL 86, 1678, showed
  collapse consequences), or full tabular rates.
- Add **nucleon correlations / spin fluctuations** to bremsstrahlung and νN
  scattering (reduces heavy-flavor opacities); modern bremsstrahlung rates beyond
  one-pion exchange are available (Phys. Rev. D 94, 2016). The code's `ratebrem`
  uses the Burrows–Thompson 2002 form.
- Modern ν–A inelastic neutral-current rates instead of the legacy `coscat2/3`
  parameterizations.

**Equation of state.**
- Swesty model 4C (code-embedded, 1992) → **LS220/LS300** (Lattimer & Swesty 1991,
  Nucl. Phys. A 535, 331) or modern RMF tables: **DD2, SFHo/SFHx, TM1** (see Oertel
  et al. 2017, Rev. Mod. Phys. 89, 015007). Keep the table infrastructure
  (`tableeos`) but regenerate from a modern base and improve the interpolation.
- Include light nuclei (d, t, ³He, α) and a consistent trapped-neutrino contribution
  (`eosnu` exists but is crude).

**Composition beyond NSE** (the README's own blocker).
- Couple a **nuclear reaction network** so the shock can burn the Si/O shell.
  Verified, relevant options: **XNet** (used with FLASH and CHIMERA), **WinNet**
  (Reichert et al. 2023, ApJS 268, 66), **net90** (García-Senz et al. 2024), and
  **pynucastro**. The Bruenn et al. ray-by-ray-plus code did exactly this (PPM +
  remap + network).

**Hydrodynamics.**
- The implicit predictor–corrector with density-change dt control is serviceable but
  pre-PPM. Modern options: **PPM/PPM-like** or Riemann-based (HLL/HLLD/HLLC) on a
  moving mesh, or **Lagrangian-remap** (CHIMERA; Bruenn et al.) for shock propagation
  through steep gradients.
- GR: the Van Riper lapse scheme can be replaced by a variable-metric / effective-
  potential formulation (GR1D-style; O'Connor & Couch 2018 show Newtonian gravity is
  not acceptable for the central engine) if `keygr=1` is used seriously.

**Convection.**
- Wang's updraft/downdraft + salt-finger ideas were ahead of their time;
  double-diffusive (Ledoux + fingering) convection is now known to matter (Keil et
  al. 1996, ApJ 473, L111, neutron fingers in protoneutron stars; Vartanyan et al.
  2019, MNRAS 482, 351, where a Ledoux-stable Ye/entropy balance is undermined by
  the more rapid diffusion of energy).
- But 1D spherical Reynolds-decomposition turbulence models have intrinsic limits
  (Müller 2019, arXiv:1902.04270). The practical 1D upgrade is a **global turbulence
  model** ("1D+" — Mabanta & Murphy 2019, arXiv:1901.11234, convection-aided
  explosions); the definitive fix is 2D/3D with multi-D transport.

**Code health.**
- Retire `prefort`/`common` for modern Fortran modules (some `intent(IN)` and
  `ISO_FORTRAN_ENV` migration already exists), add a regression suite around
  `selftest`/sedov/shutter, CI, and HDF5/netCDF output instead of the `t09/t12` files.

**Bottom line:** `boom` is a faithful, well-structured specimen of the
Lichtenstadt–Bludman–Myra MGFLD collapse lineage with Wang's genuinely novel
convection/rezoning/heavy-flavor additions. The highest-value modernizations, in
order, are M1/multi-angle transport with six flavors + oscillations, shell-model
weak rates, a modern EOS table, and a nuclear network to escape the NSE
straitjacket.

---

## 6. References — existence check and corrections

Every reference below was checked for existence. Status: **✓ verified** (fetched or
searched this session) / **⊙ code-cited** (taken from a repo source comment; existence
corroborated in the literature but not independently fetched).

### Verified foundational / physics references
- ✓ Lichtenstadt, Sack & Bludman 1980, ApJ 237 — *"Effects of equation of state on the
  outcome of stellar collapse"* (DOI 10.1086/157938). Companion: Sack, Bludman &
  Lichtenstadt 1980, PRL 44, 832 (*"Thermal Stiffness of Warm Nuclear Matter…"*).
  **Correction:** the repo README titles the ApJ 237 paper "Effects of thermal
  stiffness on stellar collapse"; the actual ApJ 237 title is the EOS one — the README
  conflated it with the PRL 44, 832 paper.
- ⊙ Lichtenstadt & Bludman 1984, ApJ 276, 746 — cited in the repo README and in the
  literature (e.g., a UvA neutrino-transport review).
- ✓ Myra et al. 1987, ApJ 318, 744 (GR collapse, soft EOS, MGFLD to O(v/c)); and
  Myra & Bludman 1989, ApJ 340, 384.
- ✓ Bruenn 1985, ApJS 58, 771 (DOI 10.1086/191056) — weak rates + MGFLD collapse code.
- ✓ Levermore & Pomraning 1981, ApJ 248, 321 — *"A Flux-Limited Diffusion Theory"*;
  limiter `X_R(R) = (2+R)/(6+3R+R²)`, matching the code's `ddnu5` form.
- ✓ Divine 1965, ApJ 142, 1652 (DOI 10.1086/148451) — degenerate electron EOS.
- ✓ Herz & Hansen 1968, ApJ 153, 1011 (DOI 10.1086/149731) — electron/positron EOS
  (ADS title carries a typo, "Election" for "Electron").
- ✓ Lattimer & Swesty 1991, Nucl. Phys. A 535, 331 (DOI 10.1016/0375-9474(91)90452-C)
  — the LS EOS; LS220 = K = 220 MeV.
- ⊙ Swesty "model 4C" — the EOS embedded in the code (`eos_m4c.inc`, `Lat_Swes`, 1992);
  a Lattimer–Swesty-family variant, not a separate paper citation.
- ⊙ Van Riper (ApJ 238, 558, 1979) — cited in `grstep.srs` for the GR hydro scheme;
  van Riper's related core-collapse hydro work (ApJ 1980, *"Adiabatic stellar core
  collapse — Propagation of the shock"*, DOI 10.1086/158272) is verified.
- ✓ Gehmeyr & Winkler 1992, A&A 253, 92 (Part I) and A&A 253, 101 (Part II) — 1D
  time-dependent turbulent convection (compared with Stellingwerf 1982, ApJ 262, 330).
- **Correction:** `joether.srs` cites "Sutherland and Wilson, ApJ 280, 282–297 (1984)".
  The paper at ApJ 280, 282 is **Sutherland & Wheeler 1984**, *"Models for Type I
  Supernovae: Partially Incinerated White Dwarfs"* (DOI 10.1086/161995), which explores
  Rayleigh-Taylor instability. The code comment's second author ("Wilson") is wrong.
- ⊙ Burrows & Thompson 2002 (astro-ph/0211404) — cited in `ratebrem.srs` for NN
  bremsstrahlung rates.
- ⊙ Buras et al. 2003, ApJ 587, 320 — cited in `ratemt.srs` for νeν̄e → heavy-flavor
  pair processes; corroborated (Chan & Müller 2020 cite "Buras et al. 2003" for the
  pair process and neutrino-pair conversion).
- ✓ Messer, Mezzacappa, Bruenn & Guidry 1998, astro-ph/9805276 — MGFLD vs Boltzmann:
  heating underestimated by up to ~2× above the gain radius; luminosities ≤11%, mean
  energies ≤24% off.
- ⊙ Bruenn et al. (mid-2000s) — ray-by-ray-plus MGFLD coupled to PPM Lagrangian-remap
  hydro and a nuclear network (verified via the arXiv abstract; exact journal/volume
  not pinned).
- ✓ Langanke & Martínez-Pinedo 2000, nucl-th/0001018 (Nucl. Phys. A) — shell-model weak rates.
- ✓ Heger et al. 2001, PRL 86, 1678 — collapse with improved weak rates.
- ✓ Oertel et al. 2017, Rev. Mod. Phys. 89, 015007 — *"Equations of state for supernovae
  and compact stars"* (covers LS, DD2, SFHo, TM1, …).
- ✓ GR1D: O'Connor & Ott 2010 (Class. Quantum Grav. 27) and O'Connor & Ott 2015
  (ApJS 219, 24; arXiv:1411.7058) — open-source 1D GR + M1 transport.
- ✓ O'Connor & Couch 2018, ApJ (arXiv/iopscience 10.3847/1538-4357/aaa893) — 2D M1 +
  GR effective potential in FLASH; Newtonian gravity shown unacceptable.
- ✓ Chan & Müller 2020, MNRAS (arXiv:2003.02845) — discrete-ordinate Boltzmann scheme
  coupled to CoCoNuT.
- ✓ NuLib (github.com/evanoconnor/nulib) and NuT (github.com/lanl/NuT, Monte Carlo).
- ✓ Müller 2019, arXiv:1902.04270 — *"A Critical Assessment of Turbulence Models for 1D
  Core-Collapse Supernova Simulations"*.
- ✓ Mabanta & Murphy 2019, arXiv:1901.11234 — *"Convection-aided Explosions in
  One-Dimensional Core-Collapse Supernovae"*.
- ✓ Duan et al. 2010, arXiv:1001.2799 — collective neutrino oscillations.
- ✓ Keil et al. 1996, ApJ 473, L111 — *"Ledoux-convection in protoneutron stars"*
  (doubly diffusive neutron-finger convection).
- ✓ Vartanyan et al. 2019, MNRAS 482, 351 — successful 3D explosion; Ledoux-stable
  Ye/entropy balance undermined by faster energy diffusion (doubly diffusive instability).
- ✓ Just et al. 2018, MNRAS 481, 4786 (arXiv:1805.03953, DOI 10.1093/mnras/sty2578) —
  1D/2D code & approximation comparison (Aenus-Alcar M1 vs RbR+ vs Prometheus-Vertex);
  tested pair processes, ν-e scattering, velocity/redshift terms, strangeness and
  many-body νN corrections. (Note: this paper does **not** discuss Ledoux/doubly
  diffusive convection — that point belongs to Keil 1996 and Vartanyan 2019.)
- ✓ IDSA (Isotropic Diffusion Source Approximation) — multi-D CCSN simulations.
- ✓ CHIMERA / Tejedor 2023 (FAU dissertation) — Lagrangian-remap code with improved
  MGFLD; uses XNet.
- ✓ XNet (github.com/starkiller-astro/xnet) — nuclear network used with FLASH/CHIMERA.
- ✓ WinNet (Reichert et al. 2023, ApJS 268, 66) and net90 (García-Senz et al. 2024,
  A&A; arXiv:2403.03743); pynucastro.

### Names dropped during verification (could not be confirmed to exist)
- **"Myon"** and **"SNIP"** — no such supernova neutrino-transport codes surfaced in
  searches; replaced above with verified codes (GR1D, FLASH-M1, NuLib, NuT, thornado,
  Fornax, Sedonu, Chan–Müller).
- **"NETX / AGLa / FexMAN"** — not confirmed; the real network code is **XNet**, plus
  **WinNet** and **net90**. Replaced accordingly in §5.

### Standard methods cited without a specific paper
- PPM (Piecewise Parabolic Method) and HLL/HLLD/HLLC Riemann solvers — established
  numerical methods, referenced generically.