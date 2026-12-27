#!/usr/bin/env python3
"""matplotlib port of plot/plotenu.srs.

Reads a *.t12 file and plots neutrino quantities versus time:

  chart 1 (--chart 1): mean energy per species (nu-e, nu-bar, nu-x) in MeV
  chart 2 (--chart 2, default): luminosity per species, |Lnu| in 1e51 erg/s

The original also dumps the data table to stdout in mongo '#proc getdata'
form; this port prints a plain table with the same columns.

Example:
    ./plotenu.py ../outputs/tau3c.t12 --chart 2
    ./plotenu.py tau3c.t12 --chart 1 --show
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import boomplot as bp

LABELS = ["nu-e", "nu-bar", "nu-x"]


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Neutrino energy/luminosity vs time (port of plotenu).")
    ap.add_argument("file", help="path to a .t12 file (or model name)")
    ap.add_argument("--chart", type=int, choices=[1, 2], default=2,
                    help="1: mean energy (MeV), 2: luminosity (1e51 erg/s)")
    ap.add_argument("--tbounce", type=float, default=0.0,
                    help="subtract this time as bounce time (default 0)")
    ap.add_argument("--out", default=None, help="output PNG (default <model>_enu.png)")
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

    nspecies = min(3, max(len(s.lum) for s in snaps))
    times = np.array([s.rlog[0] - args.tbounce for s in snaps])
    fenu = np.full((nspecies, len(snaps)), np.nan)
    xlume = np.full((nspecies, len(snaps)), np.nan)
    for n, s in enumerate(snaps):
        for k, (flumnout, flumeout, feavg, kgrn) in enumerate(s.lum[:nspecies]):
            # original quirk: fenu is zeroed when xlume < 1e40
            fenu[k, n] = 0.0 if flumeout < 1e40 else feavg
            xlume[k, n] = flumeout

    # data table, like the original '#proc getdata' dump
    print("#proc getdata")
    print("data:", "  ".join(f"{times[0]:.6e}"))
    for n in range(len(snaps)):
        cols = [f"{times[n]:.6e}"]
        if args.chart == 1:
            cols += [f"{fenu[k, n]:.6e}" for k in range(nspecies)]
        else:
            cols += [f"{abs(xlume[k, n]) / 1e51:.6e}" for k in range(nspecies)]
        print("      " + "  ".join(cols))

    fig, ax = plt.subplots(figsize=(9, 6))
    if args.chart == 1:
        for k in range(nspecies):
            ax.plot(times, fenu[k], label=LABELS[k], linewidth=1.5)
        ax.set_ylabel("Enu MeV")
    else:
        for k in range(nspecies):
            ax.plot(times, np.abs(xlume[k]) / 1e51, label=LABELS[k],
                    linewidth=1.5)
        ax.set_ylabel("Lnu 10^51 erg/s")
    ax.set_xlabel("time (seconds)")
    title = "Enu vs time" if args.chart == 1 else "Lnu vs time"
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()

    out = args.out or bp.default_out(bp.model_from_path(path), "enu")
    if args.show:
        plt.show()
    else:
        fig.savefig(out, dpi=150)
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())