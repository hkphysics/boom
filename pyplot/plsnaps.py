#!/usr/bin/env python3
"""matplotlib port of plot/plsnaps.srs.

Shows the time evolution of one variable: for each requested time in
[start, end] with step inc (msec), the profile at that snapshot is plotted
as one curve, labelled with its time (the Fortran original writes one
'#proc lineplot' per snapshot into plot.out for mongo).

Examples:
    ./plsnaps.py tau3c --start 200 --end 300 --inc 10 --xvar m --var ro
    ./plsnaps.py tau3c --start 0.2 --end 0.5 --inc 0.05 --xvar logr --var t --show

Note: the original labels each curve with the snapshot time formatted as
f5.3 of the value in *seconds* but suffixes " msec" (e.g. "0.200 msec" for
200 ms).  This port labels curves with the correct millisecond value.
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import boomplot as bp


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Time evolution of one BOOM variable (port of plsnaps).")
    ap.add_argument("name", help="model name (tau3c) or path to a .t15 file")
    ap.add_argument("--start", type=float, required=True, help="start time, msec")
    ap.add_argument("--end", type=float, required=True, help="end time, msec")
    ap.add_argument("--inc", type=float, required=True, help="time step, msec")
    ap.add_argument("--xvar", choices=["m", "r", "r1", "logr"], default="m",
                    help="x axis variable (default m)")
    ap.add_argument("--var", required=True,
                    help="y variable: e ro s snu stot t v ye ynu z r gama "
                         "c p lume1 zones")
    ap.add_argument("--out", default=None, help="output PNG (default <model>_snaps.png)")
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

    r_scale = 1e7 if args.xvar == "r" else 1e8
    timestart, timeend, timeinc = args.start * 1e-3, args.end * 1e-3, args.inc * 1e-3

    fig, ax = plt.subplots(figsize=(8, 6))
    idx = 0
    timep = timestart
    zone_xs = []
    _, xlabel = bp.x_coordinates(snaps[0], args.xvar, 1, r_scale=r_scale)
    while True:
        # advance to the first snapshot at or after timep (read loop of plsnaps)
        while idx < len(snaps) and snaps[idx].entry.time < timep:
            idx += 1
        if idx >= len(snaps):
            break
        snap = snaps[idx]
        if snap.entry.time > timeend:
            break
        print(f" {snap.entry.name} {snap.entry.ntime} {snap.entry.time:.6e} "
              f"{snap.arrays['roa'][1]:.4e}")
        x, _ = bp.x_coordinates(snap, args.xvar, snap.entry.jmax - 1,
                                r_scale=r_scale)
        if args.var == "zones":
            zone_xs.append(x)
        else:
            try:
                y = bp.y_values(snap, args.var, np.arange(1, snap.entry.jmax))
            except ValueError as exc:
                print(str(exc), file=sys.stderr)
                return 1
            ax.plot(x, y, label=f"{timep * 1e3:.1f} ms", linewidth=1.0)
        timep += timeinc
        while timep <= snap.entry.time:  # skip times already passed
            timep += timeinc

    if args.var == "zones" and zone_xs:
        # marker strip at the top of the frame, like the original
        ax.relim()
        ax.autoscale_view()
        y0, y1 = ax.get_ylim()
        for x in zone_xs:
            ax.vlines(x, y1 - 0.02 * (y1 - y0), y1, colors="k",
                      linewidth=0.5, alpha=0.5)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(bp.VAR_LABELS.get(args.var, args.var))
    ax.set_title(f"{snaps[0].entry.name}  {args.var} vs {args.xvar}")
    ax.legend(fontsize=8, loc="best")
    fig.tight_layout()

    out = args.out or bp.default_out(bp.model_from_path(path), "snaps")
    if args.show:
        plt.show()
    else:
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())