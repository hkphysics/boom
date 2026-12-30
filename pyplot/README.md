# Python ports of `runboom` and the plot tools

Python replacements for the Fortran/Perl post-processing tools, producing
matplotlib figures instead of `mongo`/supermongo directives.

| Original | Python port | Output |
|---|---|---|
| `bin/runboom` (Perl, removed) | `bin/runboom.py` | runs `bin/boom` per stage, archives `outputs/<model>.t<NN>.<stage>.<sub>.bz2` |
| `plot/plframe.srs` | `plframe.py` | snapshot of several variables at one time (`<model>_frame.png`) |
| `plot/plsnaps.srs` | `plsnaps.py` | time evolution of one variable (`<model>_snaps.png`) |
| `plot/plotr.srs` | `plotr.py` | log-r mass-shell trajectories + shock/gain radius vs time (`<model>_traj.png`) |
| `plot/plotenu.srs` | `plotenu.py` | neutrino mean energy or luminosity vs time (`<model>_enu.png`) |
| `plot/plshockr.srs` | `plshockr.py` | shock/gain radius vs time only (`<model>_shockr.png`) |
| `plot/plotro.f` | `plotro.py` | log-density profiles vs mass, all snapshots (`<model>_ro.png`) |
| `plot/plotro2.f` | `plotro2.py` | zoomed density profiles, growing line weight (`<model>_ro2.png`) |

`boomplot.py` is the shared module: it parses the `*.t15` (full zone
profiles, written by `hcol/wrtprof.srs`), `*.t12` (flow-line summaries,
written by `hcol/rashi.srs`) and `*.t13` (density snapshots, written by
`hcol/wrtro.srs`) files in the exact formats the original Fortran readers
(`plot/plcommon.srs`, `plot/plotro.f`, `plotro2.f`, all since removed) expected,
and holds the physical constants from
`hcol/comdecks` (`solmas`, `rgas`, `tmev`, `szero`, ...).
It also holds the figure helpers shared by all the ports
(`use_backend`, `report_header`, `save_or_show`) and the density-profile
drawing body (`plot_rho_profiles` with the `PLOTRO`/`PLOTRO2` frame
settings) used by `plotro.py` and `plotro2.py`.

Not ported: `plot/plrates.srs` (calls the Fortran EOS library directly).

## Dependencies

```sh
python3 -m pip install --user --break-system-packages numpy matplotlib
# or: python3 -m venv .venv && .venv/bin/pip install numpy matplotlib
```

## Usage

```sh
# run a model through stages 1..5 (same semantics as bin/runboom)
./bin/runboom.py tau3c 1 5
./bin/runboom.py tau3c 1 5 --rootdir /mnt/shared/boom --maxrun 50

# snapshot plot at t=200 ms vs mass
./pyplot/plframe.py tau3c --time 200 --xvar m --vars e ro s t v ye
./pyplot/plframe.py tau3c --time 200 --xvar logr --vars all zones --show

# time evolution of log rho between 200 and 300 ms, step 10 ms
./pyplot/plsnaps.py tau3c --start 200 --end 300 --inc 10 --xvar m --var ro

# trajectories from a t12 file (every 10th mass shell, like plotr's default)
./pyplot/plotr.py outputs/tau3c.t12 --dilul 10
./pyplot/plotr.py outputs/tau3c.t12 --ylim 5 9          # original's range

# neutrino luminosities (chart 2, default) or mean energies (chart 1)
./pyplot/plotenu.py outputs/tau3c.t12 --chart 2
./pyplot/plotenu.py outputs/tau3c.t12 --chart 1

# shock/gain radius only, in units of 1e5 cm
./pyplot/plshockr.py outputs/tau3c.t12

# density profiles vs mass: full range (plotro) or zoom 1.1-1.3 (plotro2)
./pyplot/plotro.py tau3c
./pyplot/plotro2.py tau3c --xlim 1.0 1.4 --ylim 6 10
```

Model names resolve against `outputs/` (e.g. `tau3c` → `outputs/tau3c.t15`);
full paths also work. `--show` displays interactively, otherwise figures are
saved as PNG in the current directory.

## Deviations from the originals (all deliberate)

- `runboom.py` uses an explicit `cd <rootdir> && ...`; the Perl original
  relies on `/bin/sh` (dash) silently ignoring `cd`'s extra arguments and
  fails outright under bash.
- Figures replace the mongo `#proc` directives and `*.datsm` files; the data
  extraction (interpolation, shock/gain rules, `tbounce=0`) is unchanged.
- `plsnaps` originally labels each curve with the snapshot time in *seconds*
  formatted `f5.3` but suffixed `" msec"` (0.2 s prints as "0.200 msec").
  The port labels curves with the correct millisecond value.
- `plframe` keeps the original quirk that the `logr` x-axis uses `ra(i)`
  instead of `ra(j)` (one-cell offset); noted in `boomplot.x_coordinates`.
- `plotenu` keeps the original quirk that `fenu` is zeroed when
  `xlume < 1e40`.
- Mongo's `(y-ymin)/dy` normalization is replaced by matplotlib autoscaling;
  `plotr`/`plshockr` accept `--ylim` to reproduce the original fixed ranges.
- `--tbounce` (default 0, as the originals hardcode) lets you plot time
  relative to bounce.
- `plotro`/`plotro2` read the mass grid and every profile with the fixed
  `np = jmax-1` of the header, like the Fortran originals.  On adaptively
  meshed runs the profile length changes between snapshots
  (`hcol/adaptlag.srs`), so the port takes each block's length from the
  file and plots only the part covered by the first stage's mass grid;
  the originals would misread such files.
- the `plotro` originals redirect their console output into `<name>.out`
  by opening unit 6; the ports print progress to stdout.
- the right-hand date label of `plotro`/`plotro2` uses the header date
  field, falling back to the version field when the date field is blank
  (as some runs write it).
- `plotro2`'s mongo line-weight ramp (`setlweight`, +0.2 per snapshot) is
  mapped to matplotlib line widths, capped at 3 so long runs do not draw
  absurdly heavy curves.