#!/usr/bin/env python3
"""matplotlib port of plot/plframe.srs.

Plots a set of variables versus mass / radius / log-radius for one snapshot
of time (the Fortran original prompts for a name, a time in msec, an x
variable and then y variables until you type stop).

Examples:
    ./plframe.py tau3c --time 200 --xvar m --vars e ro s t v ye
    ./plframe.py ../outputs/tau3.t15 --time 300 --xvar logr --vars ro p
    ./plframe.py tau3c --time 200 --vars all --show

The original normalises y by (y-ymin)/dy for the mongo renderer; here the
scaled physical quantities are plotted directly with matplotlib autoscaling.
The 'zones' variable draws the original's marker strip of zone edges at the
top of the frame.
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import boomplot as bp


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Snapshot plot of BOOM variables (port of plframe).")
    ap.add_argument("name", help="model name (tau3c) or path to a .t15 file")
    ap.add_argument("--time", type=float, default=None,
                    help="time in msec to plot (default: first snapshot)")
    ap.add_argument("--xvar", choices=["m", "r", "logr"], default="m",
                    help="x axis variable (default m)")
    ap.add_argument("--vars", nargs="+", required=True,
                    help="y variables: e ro s snu stot t v ye ynu z r gama "
                         "c p zones, or 'all'")
    ap.add_argument("--out", default=None, help="output PNG (default <model>_frame.png)")
    ap.add_argument("--show", action="store_true", help="display instead of saving")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    bp.use_backend(args.show)
    import matplotlib.pyplot as plt

    path = bp.resolve_input(args.name, ".t15")
    header, snaps = bp.parse_t15(path)
    if not snaps:
        print(f"no profiles found in {path}", file=sys.stderr)
        return 1
    if header:
        print(f"{header.get('job')} {header.get('date')} "
              f"jmax={header.get('jmax')} version={header.get('version')}")

    target = snaps[0].entry.time if args.time is None else args.time * 1e-3
    snap = bp.snapshot_at_or_after(snaps, target)
    if snap is None:
        print(f"time {args.time} ms is past the last snapshot "
              f"({snaps[-1].entry.time * 1e3:.1f} ms)", file=sys.stderr)
        return 1
    print(f" {snap.entry.name} {snap.entry.ntime} {snap.entry.time:.6e} "
          f"{snap.arrays['roa'][1]:.4e}")

    npz = snap.entry.jmax - 1
    x, xlabel = bp.x_coordinates(snap, args.xvar, npz, r_scale=1e8)

    vars: list[str] = []
    for v in args.vars:
        if v == "all":
            vars += [name for name in bp.VAR_LABELS if name != "lume1"]
        else:
            vars.append(v)

    fig, ax = plt.subplots(figsize=(8, 6))
    for var in vars:
        if var == "zones":
            continue
        try:
            y = bp.y_values(snap, var, np.arange(1, npz + 1))
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        ax.plot(x, y, label=bp.VAR_LABELS.get(var, var), linewidth=1.0)
    if "zones" in vars:
        # original: short vertical marks at every zone edge, at top of frame
        ax.relim()
        ax.autoscale_view()
        y0, y1 = ax.get_ylim()
        if y1 == y0:  # only 'zones' requested: fabricate a range
            y0, y1 = 0.0, 1.0
            ax.set_ylim(y0, y1)
        ax.vlines(x, y1 - 0.02 * (y1 - y0), y1, colors="k", linewidth=0.5)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("variable (see legend)")
    ax.set_title(f"{snap.entry.name}  t = {snap.entry.time * 1e3:.3f} msec")
    ax.legend()
    fig.tight_layout()

    out = args.out or bp.default_out(bp.model_from_path(path), "frame")
    if args.show:
        plt.show()
    else:
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())