#!/usr/bin/env python3
"""matplotlib port of plot/plshockr.srs.

Reads a *.t12 file and plots only the shock and gain radius versus time,
with the radius converted to units of 1e5 cm (the original computes
exp10(rin(khelem))/1e5 but still labels the axis "log-r"; this port labels
it correctly).

Example:
    ./plshockr.py ../outputs/tau3c.t12
    ./plshockr.py tau3c.t12 --show
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import boomplot as bp


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Shock/gain radius vs time (port of plshockr).")
    ap.add_argument("file", help="path to a .t12 file (or model name)")
    ap.add_argument("--tbounce", type=float, default=0.0,
                    help="subtract this time as bounce time (default 0)")
    ap.add_argument("--ylim", type=float, nargs=2, default=None,
                    help="y range, e.g. --ylim 0 300 (the original used 0 300)")
    ap.add_argument("--out", default=None,
                    help="output PNG (default <model>_shockr.png)")
    ap.add_argument("--show", action="store_true", help="display instead of saving")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    bp.use_backend(args.show)
    import matplotlib.pyplot as plt

    path = bp.resolve_input(args.file, ".t12")
    snaps = bp.parse_t12(path)
    if not snaps:
        print(f"no snapshots found in {path}", file=sys.stderr)
        return 1

    tshock, rshock = [], []
    tgain, rgain = [], []
    for s in snaps:
        t = s.rlog[0] - args.tbounce
        if s.entry.khelem > 2:
            r = 10.0 ** s.rlog[s.entry.khelem - 1] / 1e5   # radius in 1e5 cm
            if r > 0:
                tshock.append(t)
                rshock.append(r)
        if s.entry.kgainr > 2:          # plshockr has no upper kgainr bound
            r = 10.0 ** s.rlog[s.entry.kgainr - 1] / 1e5
            if r > 0:
                tgain.append(t)
                rgain.append(r)

    fig, ax = plt.subplots(figsize=(9, 6))
    if tshock:
        ax.plot(tshock, rshock, color="red", linewidth=2.0, label="Shock")
    if tgain:
        ax.plot(tgain, rgain, color="blue", linewidth=2.0, label="Gain")
    ax.set_xlabel("time (seconds)")
    ax.set_ylabel("radius (1e+5 cm)")
    ax.set_title("t vs shock/gain radius")
    if args.ylim:
        ax.set_ylim(*args.ylim)
    ax.legend()
    fig.tight_layout()

    out = args.out or bp.default_out(bp.model_from_path(path), "shockr")
    if args.show:
        plt.show()
    else:
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())