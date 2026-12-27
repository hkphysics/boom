#!/usr/bin/env python3
"""matplotlib port of plot/plotr.srs.

Reads a *.t12 file and plots, versus time:

  - the log-radius (log10 of radius in cm) trajectories of mass shells
    (every --dilul-th shell, mass coordinates fixed to the first snapshot),
  - the shock radius  (log10 r at zone khelem),
  - the gain radius  (log10 r at zone kgainr, when 2 < kgainr < khelem-1).

The Fortran original emits mongo/supermongo directives (and a *.datsm file);
here the same content is drawn with matplotlib.

Example:
    ./plotr.py ../outputs/tau3c.t12 --dilul 10
    ./plotr.py tau3c.t12 --dilul 20 --tbounce 0.05 --show
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import boomplot as bp


def interp_at_mass(fmassin: np.ndarray, rin: np.ndarray,
                   targets: np.ndarray) -> np.ndarray:
    """Log-radius of fixed mass targets in one snapshot (plotr interpolation).

    Mirrors the Fortran double loop: for target m find the first bracket
    (fmass[j] <= m <= fmass[j+1], j starting at the second zone) and
    interpolate rin linearly; unbracketed targets get NaN (Fortran leaves 0
    and the plot skips those points).
    """
    xp = fmassin[1:]          # drop dummy centre cell (Fortran j starts at 2)
    fp = rin[1:]
    out = np.full(targets.shape, np.nan)
    if xp.size < 2:
        return out
    idx = np.searchsorted(xp, targets, side="right") - 1
    idx1 = np.minimum(idx + 1, xp.size - 1)   # safe for out-of-range targets
    ok = (idx >= 0) & (idx < xp.size - 1) & (targets <= xp[idx1])
    denom = xp[idx1] - xp[idx]
    with np.errstate(divide="ignore", invalid="ignore"):
        out[ok] = (fp[idx[ok]]
                   + (targets[ok] - xp[idx[ok]]) / denom[ok]
                   * (fp[idx[ok] + 1] - fp[idx[ok]]))
    return out


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Shock/gain and log-r trajectories vs time (port of plotr).")
    ap.add_argument("file", help="path to a .t12 file (or model name)")
    ap.add_argument("--dilul", type=int, default=10,
                    help="plot every dilul-th mass shell (default 10)")
    ap.add_argument("--tbounce", type=float, default=0.0,
                    help="subtract this time as bounce time (default 0, as original)")
    ap.add_argument("--ylim", type=float, nargs=2, default=None,
                    help="y range, e.g. --ylim 5 9 (the original used 5 9)")
    ap.add_argument("--out", default=None, help="output PNG (default <model>_traj.png)")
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
    model = bp.model_from_path(path)
    print(f"// block #1  number of t points= {len(snaps)}")

    times = np.array([s.rlog[0] - args.tbounce for s in snaps])
    fmass1 = snaps[0].fmass                     # mass grid fixed to first snapshot
    nw0 = snaps[0].entry.jmax
    targets = fmass1[1:]                        # Fortran i=2..imass1len

    # log-r trajectories r(i, n): rows = shells, cols = snapshots
    logr = np.full((targets.size, len(snaps)), np.nan)
    for n, s in enumerate(snaps):
        logr[:, n] = interp_at_mass(s.fmass, s.rlog, targets)

    # shock and gain radius tracks
    tshock, rshock = [], []
    tgain, rgain = [], []
    for s in snaps:
        if s.entry.khelem > 2:
            tshock.append(s.rlog[0] - args.tbounce)
            rshock.append(s.rlog[s.entry.khelem - 1])   # rin(khelem), log10 r
        if s.entry.kgainr > 2 and s.entry.kgainr < s.entry.khelem - 1:
            tgain.append(s.rlog[0] - args.tbounce)
            rgain.append(s.rlog[s.entry.kgainr - 1])

    fig, ax = plt.subplots(figsize=(9, 6))
    # mass-shell trajectories, coloured from low to high mass.
    # Fortran: ipl(nlines)=jmax, ipl(i)=ipl(i+1)-kdilul; shells are 1-based
    # and r(1,n) is the dummy centre cell (plotted as time-vs-time there).
    nlines = nw0 // args.dilul
    if nlines == nw0:
        nlines -= 1
    ipl = [nw0]
    for _ in range(1, nlines):
        ipl.append(ipl[-1] - args.dilul)
    cmap = plt.get_cmap("viridis")
    for k, j in enumerate(ipl):
        if j < 2 or j > nw0:   # skip the dummy centre cell
            continue
        # logr rows are Fortran shells 2..nw0  ->  row j-2
        ax.plot(times, logr[j - 2], color=cmap(k / max(nlines - 1, 1)),
                linewidth=0.6, alpha=0.8)
    if tshock:
        ax.plot(tshock, rshock, color="red", linewidth=2.0, label="Shock")
    if tgain:
        ax.plot(tgain, rgain, color="blue", linewidth=2.0, label="Gain")

    ax.set_xlabel("time (seconds)")
    ax.set_ylabel("log-r")
    ax.set_title("t vs log-r")
    if args.ylim:
        ax.set_ylim(*args.ylim)
    ax.legend()
    fig.tight_layout()

    out = args.out or bp.default_out(model, "traj")
    if args.show:
        plt.show()
    else:
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())