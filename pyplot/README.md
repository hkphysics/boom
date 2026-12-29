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

`boomplot.py` is the shared module: it parses the `*.t15` (full zone
profiles, written by `hcol/wrtprof.srs`) and `*.t12` (flow-line summaries,
written by `hcol/rashi.srs`) files in the exact formats the original Fortran
readers (`plot/plcommon.srs`, since removed) expected, and holds the physical constants from
`hcol/comdecks` (`solmas`, `rgas`, `tmev`, `szero`, ...).

Not ported: `plot/plrates.srs` (calls the Fortran EOS library directly) and
the legacy `plot/plotro.f` / `plotro2.f` (superseded by `plotr`, not built
by the Makefile).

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