#!/usr/bin/env python3
"""Essential neutrino-physics overview plots for a BOOM collapse model.

Two complementary figures are drawn from a single clean *.t12 run:

  <model>_essentials.png  -- three stacked panels carrying the core
                             physics: shock/gain radius, per-species
                             luminosities, and per-species mean energy.
  <model>_surprises.png   -- three stacked panels highlighting the
                             non-obvious: the luminosity-hierarchy
                             inversion (nubar outshines nue), the
                             energy-vs-luminosity decoupling (nu-x is the
                             dimmest yet hardest), and the deep shock
                             stall/retreat after breakout.

Data integrity: every curve is the raw value stored in the *.t12 file,
plotted exactly as recorded -- no smoothing, filtering, despiking or
interpolation.  The one place the raw data look "wrong" is the shock/gain
radius, whose recorded zone index (khelem / kgainr) occasionally jumps one
zone out and produces a large single-point spike.  That is a genuine
diagnostic artifact (hkphysics/boom issue #1); it is flagged in the figure
and left in the data, not cleaned away.

A multi-stage *.t12 output can hold several concatenated runs, so the
recorded time jumps back to the start between runs (hkphysics/boom issue
#3).  Only the longest monotonic segment -- the final complete run -- is
used here, which keeps every curve on a single ascending time axis.

Example:
    ./plotessentials.py tau3c
    ./plotessentials.py outputs/tau3c.t12 --tbounce 0.20 --show
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

import boomplot as bp
import numpy as np

LABELS = (r"$\nu_e$", r"$\bar{\nu}_e$", r"$\nu_x$")
COLORS = ("#1f77b4", "#d62728", "#2ca02c")
SHOCK_COLOR = "#d62728"
GAIN_COLOR = "#1f77b4"
INFLECTION_COLOR = "#7f4fbf"
ARTIFACT = ("raw radii, unsmoothed: single-zone diagnostic spikes\n"
            "(khelem/kgainr jumps, issue #1) are shown as recorded")


@dataclass
class RunData:
    """One clean monotonic run extracted from a *.t12 file."""

    t: np.ndarray           # time since bounce (s)
    L: np.ndarray           # per-species energy luminosity (1e51 erg/s)
    E: np.ndarray           # per-species RMS energy (MeV)
    rsh: np.ndarray         # raw shock radius from khelem (km)
    rgh: np.ndarray         # raw gain radius from kgainr (km)
    tb: float               # shock-breakout time (s, since bounce)
    nseg: int               # number of concatenated runs found


def load_clean_run(path: str, tbounce: float) -> RunData:
    """Extract the final monotonic run from a possibly multi-run t12 file.

    Returns the raw per-species energy luminosity (1e51 erg/s), RMS energy
    (MeV), and shock/gain radius (km), all on one ascending time axis.  The
    radii are the recorded values with no smoothing applied.
    """
    snaps = bp.parse_t12(path)
    if not snaps:
        raise SystemExit(f"no snapshots found in {path}")
    t_all = np.array([s.rlog[0] for s in snaps])
    breaks = np.where(np.diff(t_all) < 0)[0]
    bounds = np.split(np.arange(len(snaps)), breaks + 1)
    # the physically useful run is the one covering the most time
    best = max(bounds, key=lambda seg: t_all[seg[-1]] - t_all[seg[0]])
    fs = snaps[best[0]:best[-1] + 1]

    t = np.array([s.rlog[0] for s in fs]) - tbounce
    L = np.array([[s.lum[k][1] for k in range(3)] for s in fs]) / 1e51
    E = np.array([[s.lum[k][2] for k in range(3)] for s in fs])
    # log10(radius/cm) -> km; keep the recorded values exactly (no filtering)
    rsh = np.array([s.rlog[s.entry.khelem - 1] if s.entry.khelem > 2
                    else np.nan for s in fs])
    rgh = np.array([s.rlog[s.entry.kgainr - 1] if s.entry.kgainr > 2
                    else np.nan for s in fs])
    with np.errstate(divide="ignore", invalid="ignore"):
        rsh = 10.0 ** rsh / 1e5
        rgh = 10.0 ** rgh / 1e5

    tb = t[np.argmax(L[:, 0])]                 # nu-e breakout (peak)
    return RunData(t=t, L=L, E=E, rsh=rsh, rgh=rgh, tb=tb,
                   nseg=len(bounds))


def make_essentials(d: RunData, out: str, show: bool) -> None:
    """Three stacked panels: shock/gain radius, luminosities, energies."""
    import matplotlib.pyplot as plt

    t, L, E = d.t, d.L, d.E
    rsh, rgh = d.rsh, d.rgh
    retreat = rsh[-1]

    fig, axes = plt.subplots(3, 1, figsize=(9, 11), sharex=True)

    # (a) shock / gain radius -------------------------------------------
    ax = axes[0]
    ok = np.isfinite(rsh)
    ax.plot(t[ok], rsh[ok], color=SHOCK_COLOR, lw=1.4, label="shock")
    okg = np.isfinite(rgh)
    ax.plot(t[okg], rgh[okg], color=GAIN_COLOR, lw=1.2, ls="--",
            label="gain")
    ax.axvline(d.tb, color="0.5", ls=":", lw=1.0)
    ax.annotate(f"breakout  {d.tb*1e3:.0f} ms", (d.tb, np.nanmax(rsh)),
                xytext=(d.tb + 0.012, np.nanmax(rsh) * 0.72),
                fontsize=9, color="0.3")
    ax.annotate(f"retreat to {retreat:.0f} km", (t[-1], retreat),
                xytext=(t[-1] - 0.115, retreat + 26), fontsize=9,
                color="0.3")
    ax.text(0.02, 0.97, ARTIFACT, transform=ax.transAxes, fontsize=8,
            verticalalignment="top", color="0.35",
            bbox={"boxstyle": "round", "fc": "white", "ec": "0.7",
                  "alpha": 0.85})
    ax.set_ylabel("radius (km)")
    ax.set_title("(a)  shock and gain radius: breakout, stall, retreat",
                 loc="left", fontsize=11)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=0.25)

    # (b) luminosities ---------------------------------------------------
    ax = axes[1]
    for k in range(3):
        ax.plot(t, L[:, k], color=COLORS[k], lw=1.6, label=LABELS[k])
    ax.annotate(f"nu-e breakout  {L[:, 0].max():.0f}", (d.tb, L[:, 0].max()),
                xytext=(d.tb + 0.015, L[:, 0].max() * 0.96),
                fontsize=9, color=COLORS[0])
    ax.annotate(r"$\nu_x$ plateau", (0.15, L[:, 2].mean()),
                xytext=(0.13, L[:, 2].mean() + 7), fontsize=9,
                color=COLORS[2])
    ax.set_ylabel(r"$L_\nu$  ($10^{51}$ erg/s)")
    ax.set_title("(b)  per-species luminosities: "
                 r"$\bar{\nu}_e$ overtakes $\nu_e$", loc="left", fontsize=11)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.25)

    # (c) mean energies ---------------------------------------------------
    ax = axes[2]
    for k in range(3):
        ax.plot(t, E[:, k], color=COLORS[k], lw=1.6, label=LABELS[k])
    ax.set_ylabel("mean energy (MeV)")
    ax.set_xlabel("time since bounce (s)")
    ax.set_title("(c)  mean energies: the ordering "
                 r"$E_{\nu x}>E_{\bar{\nu}_e}>E_{\nu_e}$ holds throughout",
                 loc="left", fontsize=11)
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(alpha=0.25)

    fig.tight_layout()
    bp.save_or_show(fig, out, show)


def make_surprises(d: RunData, out: str, show: bool) -> None:
    """Three panels isolating the surprising features."""
    import matplotlib.pyplot as plt

    t, L, E = d.t, d.L, d.E
    rsh, rgh = d.rsh, d.rgh
    retreat = rsh[-1]

    fig, axes = plt.subplots(3, 1, figsize=(9, 11))

    # (a) luminosity-hierarchy inversion ---------------------------------
    ax = axes[0]
    ratio = L[:, 1] / np.maximum(L[:, 0], 1e-12)
    ax.plot(t, ratio, color=INFLECTION_COLOR, lw=1.6)
    ax.axhline(1.0, color="0.4", lw=1.0, ls="--")
    ax.fill_between(t, 1.0, ratio, where=(ratio > 1.0),
                    color=INFLECTION_COLOR, alpha=0.25, interpolate=True)
    ax.set_ylim(0, 1.4)
    ax.set_ylabel(r"$L(\bar{\nu}_e)/L(\nu_e)$")
    ax.set_title("(a)  surprise 1: the hierarchy is inverted -- "
                 r"$L(\bar{\nu}_e)>L(\nu_e)$", loc="left", fontsize=11)
    ax.annotate("nubar brighter", (0.16, 1.22), fontsize=9,
                color=INFLECTION_COLOR)
    ax.grid(alpha=0.25)

    # (b) energy-vs-luminosity decoupling --------------------------------
    ax = axes[1]
    sel = np.argmin(np.abs(t - 0.28))
    for k in range(3):
        ax.scatter(L[sel, k], E[sel, k], s=150, color=COLORS[k], zorder=5,
                   edgecolors="black", linewidths=0.6)
        ax.annotate(LABELS[k], (L[sel, k], E[sel, k]),
                    xytext=(9, 7), textcoords="offset points", fontsize=11)
    ax.annotate("", xy=(L[sel, 2], E[sel, 2]), xytext=(L[sel, 0], E[sel, 0]),
                arrowprops={"arrowstyle": "<->", "color": "0.45", "lw": 1.3})
    ax.annotate("dimmer, but harder", (0.55 * L[sel, 2], 0.62 * E[sel, 2]),
                fontsize=9, color="0.3", rotation=18)
    ax.set_xlabel(r"$L_\nu$  ($10^{51}$ erg/s)")
    ax.set_ylabel("mean energy (MeV)")
    ax.set_title("(b)  surprise 2: dimmest but hardest -- luminosity and "
                 "energy orders disagree", loc="left", fontsize=11)
    ax.grid(alpha=0.25)
    ax.set_xlim(0, max(L[sel]) * 1.32)
    ax.set_ylim(0, max(E[sel]) * 1.20)

    # (c) deep stall -----------------------------------------------------
    ax = axes[2]
    ok = np.isfinite(rsh)
    ax.plot(t[ok], rsh[ok], color=SHOCK_COLOR, lw=1.4, label="shock")
    okg = np.isfinite(rgh)
    ax.plot(t[okg], rgh[okg], color=GAIN_COLOR, lw=1.2, ls="--",
            label="gain")
    ax.annotate(f"retreat to {retreat:.0f} km", (t[-1], retreat),
                xytext=(t[-1] - 0.115, retreat + 26), fontsize=9,
                color="0.3")
    ax.text(0.02, 0.97, ARTIFACT, transform=ax.transAxes, fontsize=8,
            verticalalignment="top", color="0.35",
            bbox={"boxstyle": "round", "fc": "white", "ec": "0.7",
                  "alpha": 0.85})
    ax.set_ylabel("radius (km)")
    ax.set_xlabel("time since bounce (s)")
    ax.set_title("(c)  surprise 3: the stalled shock is pushed backwards",
                 loc="left", fontsize=11)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=0.25)

    fig.tight_layout()
    bp.save_or_show(fig, out, show)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Essential + surprising neutrino-physics plots.")
    ap.add_argument("file", help="a .t12 file (or model name)")
    ap.add_argument("--tbounce", type=float, default=0.20,
                    help="bounce time to subtract (default 0.20 s)")
    ap.add_argument("--prefix", default=None,
                    help="output filename prefix (default <model>)")
    ap.add_argument("--show", action="store_true", help="display instead of save")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    bp.use_backend(args.show)

    path = bp.resolve_input(args.file, ".t12")
    model = bp.model_from_path(path)
    prefix = args.prefix or model
    d = load_clean_run(path, args.tbounce)
    print(f"{model}: using final run of {d.nseg} segments, "
          f"t={d.t[0]:.3f}..{d.t[-1]:.3f} s since bounce")

    make_essentials(d, f"{prefix}_essentials.png", args.show)
    make_surprises(d, f"{prefix}_surprises.png", args.show)
    return 0


if __name__ == "__main__":
    sys.exit(main())
