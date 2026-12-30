#!/usr/bin/env python3
"""matplotlib port of plot/plotro.f.

Reads a *.t13 file (density snapshots written by hcol/wrtro.srs) and plots
log10(density) versus mass (solar masses): one curve per snapshot inside
the original's fixed frame (x 0-1.5 Msun, y 6-15 in log10 rho).  Every
curve is labelled with its time in msec near the point where the mass
coordinate first passes 0.6 Msun, rotated by ten times the local slope of
the profile there (the mongo original's setangle(zavit) annotation).

The drawing body is shared with plotro2.py in boomplot.plot_rho_profiles;
this script supplies plotro's frame and label settings (bp.PLOTRO).

Example:
    ./plotro.py tau3c
    ./plotro.py ../outputs/tau3c.t13 --show

Notes:
- the originals prompt for a job name and a screen flag; here the model
  name is a command-line argument and the figure is always saved as PNG
  (--show displays it instead).
- the originals read every profile with a fixed np = jmax-1 from the
  header.  On adaptively meshed runs (hcol/adaptlag.srs) the profile
  length changes between snapshots; the port takes each block's length
  from the file and plots the part covered by the (first stage's) mass
  grid.
- the originals redirected their console output into <name>.out by
  opening unit 6; this port prints progress to stdout.
"""

from __future__ import annotations

import argparse
import sys

import boomplot as bp


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Density profiles vs mass, all snapshots (port of plotro).")
    ap.add_argument("name", help="model name (tau3c) or path to a .t13 file")
    ap.add_argument("--xlim", type=float, nargs=2, default=[0.0, 1.5],
                    help="mass range in solar masses (default 0 1.5, as original)")
    ap.add_argument("--ylim", type=float, nargs=2, default=[6.0, 15.0],
                    help="log10(rho) range (default 6 15, as original)")
    ap.add_argument("--out", default=None, help="output PNG (default <model>_ro.png)")
    ap.add_argument("--show", action="store_true", help="display instead of saving")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    return bp.plot_rho_profiles(args.name, style=bp.PLOTRO, xlim=args.xlim,
                                ylim=args.ylim, tag="ro", out=args.out,
                                show=args.show)


if __name__ == "__main__":
    sys.exit(main())
