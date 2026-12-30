#!/usr/bin/env python3
"""matplotlib port of plot/plotro2.f.

Reads a *.t13 file (density snapshots written by hcol/wrtro.srs) and plots
log10(density) versus mass (solar masses) in the zoomed frame of the
original (x 1.1-1.3 Msun, y 6-9 in log10 rho): one curve per snapshot,
each labelled with its time in msec near the point where the mass
coordinate first passes 1.16 Msun.  Unlike plotro (plot/plotro.f), the
labels stay horizontal and each curve is drawn 0.2 heavier than the
previous one (the mongo setlweight ramp of the original).

The drawing body is shared with plotro.py in boomplot.plot_rho_profiles;
this script supplies plotro2's frame and label settings (bp.PLOTRO2).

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
import sys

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
    return bp.plot_rho_profiles(args.name, style=bp.PLOTRO2, xlim=args.xlim,
                                ylim=args.ylim, tag="ro2", out=args.out,
                                show=args.show)


if __name__ == "__main__":
    sys.exit(main())
