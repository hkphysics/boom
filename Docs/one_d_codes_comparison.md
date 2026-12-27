# 1D Core-Collapse Supernova Codes — Comparison to `boom`

Companion to `boom_analysis.md`. For each major spherically-symmetric (1D)
supernova code: (1) how it handles the supernova physics, and (2) how it differs
from `boom`. Citations were existence-checked; verification status is in §7.

`boom` baseline (from `boom_analysis.md`): implicit **Lagrangian** hydro
(Newtonian, or GR via the Van Riper lapse scheme, `keygr`); **MGFLD** transport
with the Levermore–Pomraning limiter, up to 128 energy groups, **3 neutrino
types** (ν_e, ν̄_e, heavy flavors lumped, `fnufac=4`); **Bruenn-1985** weak rates
(capture/β, νN scattering with weak magnetism, ν–e, coherent νA), NN
bremsstrahlung (Burrows–Thompson 2002), ν_e pair + plasmon, heavy-flavor pair +
ν_eν̄_e→ν_μν̄_μ (Buras 2003); composite **NSE** EOS (Swesty model 4C nuclear +
degenerate e± [Divine 1965; Herz & Hansen 1968] + radiation + trapped-ν gas),
optionally a precomputed interpolation table; **mixing-length convection**
(`joether`: RT mixing, Gehmeyr–Winkler 1992, Wang's updraft/downdraft with
Brunt–Väisälä, asymmetry parameter, **salt-finger** mixing, Ledoux addition,
neutrino + composition advection); **rezoning** (`adaptlag`) that remaps the full
neutrino phase space; composition locked to NSE.

---

## 1. Mayle–Wilson "Livermore" 1D code  — the closest historical relative

**Physics.** Fully **general-relativistic** hydrodynamics with neutrino flow
treated by **flux-limited diffusion**. Three neutrino functions are followed —
ν_e, ν̄_e, and a single lumped μ/τ ("ν_x") — each depending on time, space and
energy; all interactions deemed important for collapse/explosion are included.
The EOS below nuclear density uses photons, e±, n, p, ⁴He and heavy nuclei, with
**Saha** equations fixing abundances; a simple nuclear burn (He, C, O, Ne, Si, Ni)
carries matter up to "iron," after which matter is held in **nuclear statistical
equilibrium**. Convection is switched on by **either the Ledoux or the salt-finger
criteria** and treated in the **mixing-length approximation**.

**References.** Wilson & Mayle 1993, *Phys. Rep.* (Livermore group review,
DOI 10.1016/0370-1573(93)90059-m) ✓; Mayle & Wilson 1991, *"Calculations of
Neutrino Heating Supernovae"* (Springer, DOI 10.1007/978-1-4612-2988-9_47) ✓;
Bowers & Wilson 1982, *ApJS* 50, 115 (DOI 10.1086/190822) ✓; the salt-finger
origin is Stommel, Arons & Blanchard 1956 ("perpetual salt fountain") and Turner
1974 (double-diffusive phenomena), both cited in the Livermore review ✓.

**Difference from `boom`.** These share the same conceptual DNA: MGFLD-style
transport, three lumped neutrino types, an NSE-based EOS, and mixing-length
convection. The distinguishing features run the other way — Mayle–Wilson uses
**full GR** (boom's GR is optional via Van Riper) and a **simple nuclear burn to
iron before NSE** (boom is pure NSE with no burn, which the README flags as its
blocker). Most notably, Mayle–Wilson's convection explicitly triggers on
**Ledoux-or-salt-finger** criteria — the same double-diffusive tradition Wang's
`joether` salt-finger term draws on (Keil et al. 1996, ApJ 473, L111, neutron
fingers; Vartanyan et al. 2019, MNRAS 482, 351). `boom` is Lagrangian with
shock-tracking rezoning; that is its structural signature.

---

## 2. PROMETHEUS–VERTEX (Garching)

**Physics.** Hydrodynamics is the **PROMETHEUS** explicit finite-volume code with
**piecewise-parabolic (PPM)** interpolation and a **Riemann solver** (Eulerian).
Transport is **VERTEX**, a **variable Eddington factor** method: the two-moment
(energy, momentum) equations to **O(v/c)** are closed by a variable Eddington
factor computed from a model Boltzmann equation discretized on tangent rays, and
integrated **time-implicitly**, operator-split from hydro. In multi-D it uses the
**ray-by-ray-plus** approximation. The base version follows ν_e, ν̄_e and a lumped
heavy-lepton "ν_x"; a later upgrade follows **all six flavors** and adds **muon
creation**. Neutrino–nucleon rates include **nucleon recoil, thermal motions,
weak magnetism and nucleon correlations**; pair processes and flavor-changing
reactions are included; gravity uses an **effective relativistic potential**.

**References.** Rampp & Janka 2002, *A&A* 396, 361 (DOI 10.1051/0004-6361:20021398)
✓ (method paper; first results in Rampp & Janka 2000); Buras, Rampp, Janka &
Kifonidis 2006, *A&A* 447, 1049 (DOI 10.1051/0004-6361:20053783) ✓; Buras et al.
2003 (pair processes, cited in `ratemt.srs` as ApJ 587, 320 and by Chan & Müller
2020) ⊙; Bollig et al. 2017, *PRL* 119, 242702 (muons, six flavors) ✓; Marek et
al. 2006 (effective GR potential, cited in Buras 2006) ⊙.

**Difference from `boom`.** VERTEX's variable Eddington factor is markedly more
accurate than boom's MGFLD/LP limiter in the semi-transparent gain region (the
regime where boom's transport is weakest — Messer et al. 1998, astro-ph/9805276,
find MGFLD heating underestimated by up to ~2×). VERTEX is **Eulerian PPM** vs
boom's implicit Lagrangian; it can track **six flavors + muons** vs boom's three
types; it includes nucleon-correlation corrections and a GR potential. boom
answers with rezoning and Wang's 1D salt-finger convection, whereas VERTEX relies
on genuine multi-D convection.

---

## 3. GR1D (O'Connor & Ott)

**Physics.** Fully **general-relativistic**, spherically symmetric, using the
radial-gauge / polar-slicing metric. Hydrodynamics is advanced with a second-order
Runge–Kutta scheme and **third-order PPM** spatial reconstruction. Neutrino
transport is an energy-dependent **M1** scheme evolving the zeroth and first
angular moments, closed by an **analytic closure** that interpolates the Eddington
factor between the optically thick and thin limits; fully velocity-dependent,
operator-split, with spatial/energy-space fluxes explicit and matter interactions
implicit. Modern EOS and weak-rate tables; open source.

**References.** O'Connor & Ott 2010, *Class. Quantum Grav.* 27 (GR1D) ✓;
O'Connor & Ott 2015, *ApJS* 219, 24 (arXiv:1411.7058) ✓; the M1/GR1D description
is summarized in O'Connor et al. 2018, *J. Phys. G* 45, 104001 ✓.

**Difference from `boom`.** GR1D is **fully GR** and **M1** (a two-moment closure
that tracks flux direction), versus boom's optional GR and MGFLD; it uses PPM
hydro instead of an implicit Lagrangian scheme and modern tabular EOS/rates. It is
a clean modern reference point: the same 1D physics problem, solved with current
closures and microphysics.

---

## 4. FLASH-M1 (and FLASH IDSA/ASL)

**Physics.** The FLASH framework with a **GR effective potential** and a
**two-moment, energy-dependent, three-species, velocity-dependent M1** transport
with analytic closure, solved truly multi-dimensionally (no ray-by-ray). The same
framework also implements **IDSA** (Isotropic Diffusion Source Approximation) and
**ASL** (Advanced Spectral Leakage) as alternative transport. Hydrodynamics is
Godunov-type (HLLE fluxes).

**References.** O'Connor & Couch 2018, *ApJ* (DOI 10.3847/1538-4357/aaa893) ✓;
Pan et al. 2019, *J. Phys. G* 46, 014001 (M1 vs IDSA vs ASL in FLASH) ✓.

**Difference from `boom`.** M1/IDSA/ASL closures replace boom's MGFLD; the GR
effective potential replaces the Van Riper scheme; the code is multi-D native with
modern EOS and can carry a nuclear network. Pan et al. 2019 quantify that the
choice of closure shifts luminosities/mean energies by ~10–20% — the kind of
transport systematic boom's single MGFLD limiter cannot assess internally.

---

## 5. Fornax (Burrows group)

**Physics.** Spherical 1D/2D/3D code. Hydrodynamics is a directionally unsplit
**Godunov finite-volume** method with the **HLLC** Riemann solver. Transport is
multi-group, two-moment, velocity-dependent to O(v/c), closed with the **M1 tensor
closure**; the transport operators are handled by an **explicit Godunov
characteristic method** with implicit source terms, and fluxes use HLLE with an
anti-diffusion correction. Three species (ν_e, ν̄_e, lumped ν_μ) are followed; the
scheme is explicit and scales very well.

**References.** Skinner et al. (Fornax code papers, arXiv:1806.07390; 2019 version)
— arXiv ✓, journal not independently pinned; M1 closure from Dubroca & Feugeas
1999 / Vaytet et al. 2011 (cited in the Fornax description) ⊙.

**Difference from `boom`.** Explicit Godunov/M1 vs boom's implicit Lagrangian/
MGFLD; multi-D native; velocity-dependent O(v/c) transport with a tensor closure.
Fornax trades boom's Lagrangian mass coordinate and rezoning for a spherical grid
and an explicit, scalable transport solver.

---

## 6. Aenus–Alcar (Just, Obergaulinger, Janka)

**Physics.** Fully multi-dimensional **two-moment M1** transport with analytic
closure, coupled to multi-D hydro; a ray-by-ray-plus variant is available. Used for
convection-dominated and SASI progenitors.

**References.** Just et al. 2018, *MNRAS* 481, 4786 (arXiv:1805.03953,
DOI 10.1093/mnras/sty2578) ✓ — compares Alcar-M1 against Prometheus–Vertex and
tests pair processes, ν–e scattering, velocity/redshift terms, strangeness and
many-body νN corrections.

**Difference from `boom`.** M1 with analytic closure vs boom's MGFLD; multi-D vs
1D; the Just 2018 study is directly relevant to choosing boom's transport upgrade,
since it isolates which interaction terms matter for the explosion.

---

## 7. CHIMERA — the closest modern cousin

**Physics.** A **Lagrangian-remap** code: PPM Lagrangian hydrodynamics plus a
**remap** step that moves the mesh, with **MGFLD** transport (ray-by-ray in
multi-D) and a coupled **nuclear reaction network** (XNet), which lets composition
leave NSE. An improved MGFLD algorithm was presented by Tejedor.

**References.** Tejedor 2023 (FAU dissertation, improved MGFLD in CHIMERA) ✓;
XNet (github.com/starkiller-astro/xnet, used with FLASH and CHIMERA) ✓.

**Difference from `boom`.** CHIMERA is the nearest relative — Lagrangian + MGFLD,
like boom — but it adds the two things boom lacks: a **remap** (so the mesh moves
rather than being rezoned in place) and a **nuclear network** (so it escapes the
NSE lock that the boom README identifies as its blocker). boom's distinctive
pieces are the in-place rezoning that remaps the full neutrino phase space and
Wang's 1D salt-finger convection.

---

## 8. Cross-cutting comparison and the 1D literature

**Where boom sits.** `boom` belongs to the **MGFLD + Lagrangian + NSE** family
(Bowers & Wilson 1982; Bruenn 1985, ApJS 58, 771; Myra et al. 1987, ApJ 318, 744;
Mayle–Wilson). Its transport accuracy is the known weak point (Messer et al. 1998).

**The 1D code-comparison anchor.** O'Connor et al. 2018, *J. Phys. G* 45, 104001
✓ compares **six** spherical-symmetry codes — **3DnSNe-IDSA, AGILE-BOLTZTRAN,
FLASH, Fornax, GR1D, PROMETHEUS–VERTEX** — on a common 20 M☉ progenitor and finds
**excellent agreement** in shock radius and neutrino heating despite very diverse
transport and hydro methods. That paper is the best single map of the 1D landscape.

**Other codes in that comparison / nearby.** AGILE-BOLTZTRAN (Boltzmann transport,
Mezzacappa–Bruenn lineage) ⊙; 3DnSNe-IDSA (IDSA transport) ⊙; Kuroda, Takiwaki &
Kotake's full-GR multi-energy M1 code (arXiv:1501.06330) — arXiv ✓, journal not
independently pinned.

**Summary of the axes on which the codes differ from boom:**

| Axis | boom | Modern 1D codes |
|---|---|---|
| Transport | MGFLD + Levermore–Pomraning limiter | M1 / variable Eddington factor / Boltzmann / IDSA / ASL |
| Hydro | Implicit Lagrangian + rezoning | PPM/Godunov Eulerian, or Lagrangian-**remap** |
| Flavors | 3 types (heavy flavors lumped ×4) | up to 6 species + muons |
| Composition | NSE locked | nuclear network (CHIMERA/XNet), or NSE+burn |
| Gravity | Newtonian or optional Van Riper GR | full GR or GR effective potential |
| Convection | 1D mixing-length incl. salt-finger | multi-D convection (or 1D "1D+" turbulence models) |
| Microphysics | Bruenn-1985 rates, Swesty-4C NSE EOS | shell-model rates, modern EOS tables (LS220/DD2/SFHo) |

---

## Citation verification status

- **✓ verified this session** (fetched or searched): Rampp & Janka 2002 (A&A 396,
  361); Buras, Rampp, Janka & Kifonidis 2006 (A&A 447, 1049); Bollig et al. 2017
  (PRL 119, 242702); O'Connor et al. 2018 (J. Phys. G 45, 104001); Pan et al. 2019
  (J. Phys. G 46, 014001); O'Connor & Couch 2018 (ApJ, 10.3847/1538-4357/aaa893);
  O'Connor & Ott 2010 (CQGra 27) and 2015 (ApJS 219, 24; arXiv:1411.7058); Wilson
  & Mayle 1993 (Phys. Rep., 10.1016/0370-1573(93)90059-m); Mayle & Wilson 1991
  (Springer, 10.1007/978-1-4612-2988-9_47); Bowers & Wilson 1982 (ApJS 50, 115);
  Stommel et al. 1956 and Turner 1974 (cited in the Livermore review); Just et al.
  2018 (MNRAS 481, 4786); Bruenn 1985 (ApJS 58, 771); Myra et al. 1987 (ApJ 318,
  744); Messer et al. 1998 (astro-ph/9805276); Keil et al. 1996 (ApJ 473, L111);
  Vartanyan et al. 2019 (MNRAS 482, 351); Tejedor 2023 (CHIMERA); XNet; Lattimer &
  Swesty 1991 (Nucl. Phys. A 535, 331); Divine 1965; Herz & Hansen 1968.
- **⊙ code-cited / corroborated but not independently fetched:** Buras et al. 2003
  (ApJ 587, 320 — cited in `ratemt.srs` and by Chan & Müller 2020); Marek et al.
  2006 (GR potential, cited in Buras 2006); Dubroca & Feugeas 1999 / Vaytet 2011
  (M1 closure, cited in the Fornax description); AGILE-BOLTZTRAN and 3DnSNe-IDSA
  (named in O'Connor et al. 2018).
- **arXiv-only, journal not pinned this session:** Skinner et al. (Fornax,
  arXiv:1806.07390); Kuroda, Takiwaki & Kotake (arXiv:1501.06330).
- **Dropped (could not be confirmed to exist):** "Swesty & Lattimer 1994" (no such
  paper surfaced); "Myon" and "SNIP" (no such transport codes surfaced).