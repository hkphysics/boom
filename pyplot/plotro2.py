#!/usr/bin/env python3
"""matplotlib port of plot/plotro2.f.

Reads a *.t13 file (density snapshots written by hcol/wrtro.srs) and plots
log10(density) versus mass (solar masses) in the zoomed frame of the
original (x 1.1-1.3 Msun, y 6-9 in log10 rho): one curve per snapshot,
each labelled with its time in msec near the point where the mass
coordinate first passes 1.16 Msun.  Unlike plotro (plot/plotro.f), the
labels stay horizontal and each curve is drawn 0.2 heavier than the
previous one (the mongo setlweight ramp of the original).

Example:
    ./plotro2.py tau3c
    ./plotro2.py ../outputs/tau3c.t13 --show

Notes:
- the originals prompt for a job name and a screen flag; here the model
  name is a command-line argument and the figure is always saved as PNG
  (--show displays it instead).
- the originals read every profile with a fixed np = jmax-1 from the
  header.  On adaptively meshed runs (hcol/adaptlag.srs) the profile
  length changes between snapshots; the port takes each block's length
  from the file and plots the part covered by the (first stage's) mass
  grid.
- the mongo line-weight ramp is mapped to matplotlib line widths and
  capped at 3 so that long runs do not draw absurdly heavy curves.
- the originals redirected their console output into <name>.out by
  opening unit 6; this port prints progress to stdout.
"""

from __future__ import annotations

import argparse
import getpass
import sys

import numpy as np

import boomplot as bp


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Zoomed density profiles vs mass (port of plotro2).")
    ap.add_argument("name", help="model name (tau3c) or path to a .t13 file")
    ap.add_argument("--xlim", type=float, nargs=2, default=[1.1, 1.3],
                    help="mass range in solar masses (default 1.1 1.3, as original)")
    ap.add_argument("--ylim", type=float, nargs=2, default=[6.0, 9.0],
                    help="log10(rho) range (default 6 9, as original)")
    ap.add_argument("--out", default=None, help="output PNG (default <model>_ro2.png)")
    ap.add_argument("--show", action="store_true", help="display instead of saving")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    bp.use_backend(args.show)
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator

    path = bp.resolve_input(args.name, ".t13")
    header, fmass, snaps = bp.parse_t13(path)
    if not snaps:
        print(f"no density snapshots found in {path}", file=sys.stderr)
        return 1
    header = header or {}
    job = header.get("job", "").strip()
    # the right-hand label uses the header date field; some runs leave it
    # blank and carry the date in the version field instead
    datex = header.get("date", "").strip() or header.get("version", "").strip()
    print(f" job={job}  date={datex}  jmax={header.get('jmax')}  "
          f"np={fmass.size}  nt={len(snaps)}")

    x = fmass / bp.SOLMAS
    npz = x.size

    fig, ax = plt.subplots(figsize=(8, 6))
    weight = 0.0
    for nt, s in enumerate(snaps, 1):
        n = min(npz, s.ro.size)          # mass grid covers the first mesh only
        ro = s.ro[:n]
        y = np.full(n, np.nan)
        pos = ro > 0
        y[pos] = np.log10(ro[pos])
        weight += 0.2                    # mongo setlweight ramp (plotro2.f)
        ax.plot(x[:n], y, linewidth=min(weight, 3.0))
        print(f"  nt={nt}  time={s.time}")
        # label where the mass coordinate first passes 1.16 Msun (plotro2.f);
        # the original keeps these labels horizontal (setangle commented out)
        above = np.nonzero(x[:n] > 1.16)[0]
        if above.size == 0:
            continue
        j = int(above[0])
        if j < 2 or j >= n or not np.isfinite(y[j]):
            continue                     # central difference needs j-2 .. j
        alfa = (y[j] - y[j - 2]) / (x[j] - x[j - 2])
        print(f"  j={j}  alfa={alfa}  zavit={10 * alfa}")
        ax.text(x[j], y[j] + 0.05, f"t={s.time * 1e3:.1f}",
                fontsize=7, ha="center")

    ax.set_xlim(*args.xlim)
    ax.set_ylim(*args.ylim)
    ax.set_xlabel("mass")
    ax.set_ylabel("ro")
    ax.set_title(job)
    ax.grid(True)
    ax.xaxis.set_major_locator(MultipleLocator(0.01))
    # right-hand label: the run date (mongo rlabel)
    if datex:
        ax.text(1.01, 0.5, datex, transform=ax.transAxes, rotation=90,
                va="center", ha="left", fontsize=9)
    # user name above the top-right corner, rotated (mongo label at -90 deg)
    ax.text(args.xlim[1] + 0.0125, args.ylim[1] + 0.3, getpass.getuser(),
            rotation=-90, fontsize=12, clip_on=False)
    fig.tight_layout()

    out = args.out or bp.default_out(bp.model_from_path(path), "ro2")
    if args.show:
        plt.show()
    else:
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
