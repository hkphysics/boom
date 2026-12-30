
0;276;0c# datainp — BOOM input decks

This directory holds the BOOM input decks: ~130 model families × up to 6 run
stages (634 files, e.g. `tau3c.1` … `tau3c.6`). Each stage is a complete
input deck consumed by `hcol/colapse.srs` → `hcol/input.srs`. The parameter
dictionary is defined in the `corac`/`coric` comdecks (`hcol/comdecks`) with
defaults and explanatory comments in `hcol/input.srs` (lines 44–370).

Driver: `bin/runboom.py` (Python; it replaced the Perl `bin/runboom`) feeds the
stage decks to `bin/boom` in order until the log shows `well-end`.

## Deck file format

Fixed preamble, then a `&cor` namelist:

| Line | Content | Read by |
|---|---|---|
| 1 | model name (e.g. `tau3c`) | `colapse.srs:55` (format 801) |
| 2 | `imax ngmax numax` — zones (jmax=imax+1), neutrino energy groups, species count (1=ν, 2=ν+ν̄, 3=all) | `colapse.srs:59` |
| 3 | `job,ntime` — job override + run mode: **0 = fresh run**, **-1 = restart from the `.t09` unformatted dump**, **≤ -10 = read a non-standard initial profile from line 4** | `input.srs:392`, `restrt.srs` |
| 4 | output directory (`'outputs'`) | `input.srs:396` |
| 5 | EOS table path (`'eos_files/eostab.6.3'`) | `input.srs:407` |
| then | `&cor ... /` namelist with all physics parameters | `input.srs` reads namelist `/cor/` |

Stage semantics: `.1` is the fresh run (`ntime=0`, typically 180 zones);
`.2`–`.6` are restarts (`ntime=-1`, later stages often rezone to 250).
`runboom` walks these stages until `well-end` appears in the log.

## Parameter groups in `&cor`

### 1. Initial model configuration

- `inprof` — 2 digits: tens = initial-configuration generator, units =
  `keyets0` EOS setup mode (1–3). `92` → Woosley s15s7b2 profile
  (`wznconf`); `93` same with `keyets0=3`; `102` used by Sedov/dust tests.
- `smass` — initial core mass (M☉).
- `ah0=56`, `zh0=26`, `yein=26/56` — iron composition.
- `dyein`, `edel` — dilute initial Ye / energy by small fractions.
- `jmaxinp`, `ntapin` — input profile tap settings.
- `keyzons`, `fmass1`, `fmass2`, `frnz1`, `frnz2` — mass zoning: fine zones
  inside `fmass1`·M and near the shock between `frnz1`/`frnz2`.

### 2. Neutrino transport

- `keynue` — transport switch (3 = difq3; 0 = off, used by dust/Sedov).
- `keynup`, `keyrate` (3 = Bruenn weak rates), `keyscat` (3 = corrected
  Bruenn scattering), `kdnscat` (downscattering), `keynuad`, `kfluxlm`,
  `keypp` (pair production), `kbrem` (bremsstrahlung).
- `enu1`, `enumax` — energy-grid bounds; `epsdifq`, `epsdye` (Ye-diffusion
  limiter).
- `roatum`, `roecapt`, `roequil` — density thresholds for atom capture /
  electron capture / equilibration.
- `fneuscat`, `fneuemis`, `fneuabs` — rate boost factors; `knunumt`
  (e⁻e⁺→νμν̄μ channel).
- `confefac`, `kdilbru` — artificial dilution for the Bruenn-1985
  neutrino-diffusion test.

### 3. Convection

- `keyjoe` — scheme selector (see `hcol/joether.srs`): 0 off; 7–9
  Sutherland-Wilson mixing-length variants; 10–13 Gemehyr-Winkler; 20–24
  "Joe's" formulation, 22 = Brunt-Väisälä acceleration form, 24 adds
  kinetic-energy transport.
- `zvisbase` — velocity floor / base viscosity; `zjoecons`, `zsalt` —
  mixing parameters.
- `fconml`, `fconmr`, `fconrye`, `fconas`, … — Joe-scheme coefficients
  (`tau3fc` raises `fconml=5.0` to strengthen mixing).
- `keychkcon`; Gemehyr constants `zalmlt`, `zalc`, `zalt`, `zalnu`,
  `zallam`, `zcd`.

### 4. Hydrodynamics & adaptive mesh

- `kadaptlag` — master switch (0 in `test3nr`).
- `adnearshock`, `admminsplit`, `admminmerge` — shock-mass gating.
- `adrmax1a..3c` — rmax equations.
- `admergeplim`, `admergevlim`, `admaxmass`, `adshlim`, `adsplityelim`,
  `adsplitrholim`, `adsplitrlim` — merge/split criteria.
- `kadntime`, `kadnearshock` — adaptation cadence.
- `stab` — CFL number (0.3–0.5); `dtmax`, `dtmin`, `dtck`, `dtprof`,
  `dtplot`, `dtflux`; `stepm`, `stepr`; `rstop`; `velnot`.
- `keyplt` (-2 = plot at `rnumeas`); `keycomp` (compression check in
  difq3).

### 5. Gravity

- `keygr` — 0 Newtonian, 1 general relativistic (`tau3gr`).
- `knograv` — 1 disables gravity (Sedov/shutter verification tests).

### 6. EOS

- `keos` — 7 = Swesty table (`eostab.6.3`); 0 = dust, no pressure (`dust`).
- `jmxeos1`/`jmxeq1` — max heavy-element zones; `keype`.

### 7. Run control & output cadence

- `ntimax`, `timax` — max steps / max time.
- `runtime` — CPU-seconds cap (the string `runboom` greps for).
- `dmping` — `.t09` dump interval.
- `nwtprof`, `nwtflux`, `nwtconv`, `nuprnt` — profile-write intervals.
- `mprnt`, `nprnt`, `nuprnt`, `nprntbal` — print intervals.
- `iprntin`, `keydump`, `tplot`, `tprnt`.
- `rnumeas` — radius where ν luminosities are measured (written to `.t12`).
- `pexter` — external pressure; negative = auto-set from outermost zone.

### 8. Test / experiment switches

- `ftest0..ftest9` — space-dependent scattering/rate modifiers (`shutter`).
- `sedove`, `sedovm` — Sedov blast energy and its mass location.
- `confro`, `confye`, `conft`, `confgam`, `confro1`, `conft1`, `confrb0`,
  `confrb1` — constant-density cores and two-region Bruenn-diffusion setups.
- `krotate`, `inrotin`, `frotin` — rotation (`test3rot`, `myra12r`).
- `kdorelag`, `nrelag` — Lagrangian rescaling (`relag` model).
- `kprobug` — proton bug switch.

## Model families

| Family | Purpose |
|---|---|
| `test3`/`anti3`/`tau3` (+a,b,d,e,g,h; c; nd; nr; det; gr; npp; rate2; sc; has; t; nonb; nore; rot) | baseline collapse suite: ν-only / ν+ν̄ / all-ν (`numax` 1/2/3); `c` = convection (`keyjoe=22`, `zvisbase=1e7`), `nd` = no downscattering, `nr` = no adaptive mesh (`kadaptlag=0`), `gr` = GR gravity, `npp` = no pair production, `rate2` = alternative rates, `rot` = rotation |
| `tau4`/`tau5`/`test5`/`anti5` (+c, ca, cn…) | different initial zoning (250 zones, `fmass1=0.5`/`frnz1=0.15`) — these tend to break near the shock |
| `myra8`/`myra12`/`myra16` (+a,b,c,kr,r variants) | Myra-style comparisons at 0.8/1.2/1.6 M☉ cores; older absolute output paths (`/data/tao5/joe`); `kr` = Kramida/rotation variants |
| `adbruenn`/`taubruenn`/`antibruenn`/`bruenn`/`brutest` | Bruenn-capture comparisons: long runs (`runtime=36000`, `timax=0.205–0.22`) |
| `sedov`/`sedov1..5`, `shutter`/`shuttero` | verification: Sedov blast waves (`sedove` 10⁵¹–10⁵³ erg at `sedovm` M☉, `knograv=1`, constant-density `confro=1e5` core) and shuttered-rate tests (`ftest*`) |
| `dust`/`dust1`, `nt`/`ntest`/`ntc`/`tec` | dust-EOS hydro test (`keos=0`, no ν); neutrino-transport tests with fine energy grids (`ngmax=25`, `enumax=300`) |
| `relag`, `joe2kr3`, `convtest1`, `convt`, `t1` | Lagrangian rescaling; 2.0 M☉ KR-rate variant; convection-scheme tests |

## Data-quality findings

A scan of all 634 decks against the declared `corac`/`corict` namelist found
90 distinct parameters in use and exactly 5 unknown ones. Fortran namelist
reads silently ignore unknown assignments, so these files run on defaults
instead of the intended values:

- `shutter.1`, `shuttero.1`, `shuttero.2`: `ktest0=1` (the `input.srs`
  test-code comment refers to a `ktest` switch that does not exist as a
  namelist variable)
- `myra8b.2`: `nuprnt1=5` (likely meant `nuprnt`)
- `tau3has.2`: `admergelim=0.05` (likely meant `admergeplim` or
  `admergevlim`)
