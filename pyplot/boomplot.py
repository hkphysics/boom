"""Shared helpers for the Python ports of the BOOM post-processing tools.

The Fortran originals (plcommon.srs, plframe.srs, plsnaps.srs, plotr.srs,
plotenu.srs, plshockr.srs) emitted "mongo"/supermongo plot directives into
plot.out / *.datsm; they have been removed from plot/.  These replacements
read the same BOOM output files and draw figures with matplotlib instead.

BOOM output file formats (written by hcol/wrthead.srs, hcol/wrtprof.srs,
hcol/rashi.srs and hcol/wrtro.srs; the removed plot/plcommon.srs and
plot/plotro*.f readers parsed them as documented below):

  *.t15  one block per snapshot (unit 15, wrtprof):
         zzzzzzzzzz...
         entry line:  name ntime time dtlast dta jmax ngmax numax khelem kgainr
         38 zone-profile lines, each with jmax values (see T15_ARRAYS)
         per neutrino species (numax blocks of 6 lines):
             nnnnnnnnnn...
             flumn, flume, emise1, abse1, fnete1   (jmax values each)
         The file may begin with a single 10xa10 header line (written once by
         hcol/input.srs); later stages are appended to the same file without
         another header.

  *.t12  one block per snapshot (unit 12, rashi.srs):
         zzzzzzzzzz...
         entry line (same 10 fields)
         per species that has an interpolation bracket:
             nnnnnnnnnn...
             flumnout flumeout feavg kgainrn
         rrrrrrrrrr...
         rlog line:   rlog[0] = time, rlog[1:] = log10(radius / cm)
         fmass line:  jmax values in grams

  *.t13  density snapshots (unit 13, wrtro.srs), read by the removed
         plot/plotro.f and plot/plotro2.f:
         one 10xa10 header line (built by hcol/input.srs), then the mass
         grid fmass(2..jmax) of the first stage, then repeated blocks of
         a time value and the density profile roa(2..jmax), written with
         format (' ',1p5e12.2).  With adaptive meshing (hcol/adaptlag.srs)
         the profile length changes between snapshots, so it is taken from
         the file, not from the header; fmass only covers the first mesh.

Constants mirror hcol/comdecks.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field

import numpy as np

# --- physical constants (hcol/comdecks) ------------------------------------
AVO = 6.022045e23        # Avogadro's number
BOLTZ = 1.380662e-16     # erg/K
EMEV = 1.6021892e-6      # erg/MeV
SOLMAS = 1.99e33         # solar mass, g
TMEV = EMEV / BOLTZ      # kelvin per MeV  (~1.16e10)
RGAS = AVO * BOLTZ       # gas constant, erg/K
SZERO = RGAS             # entropy zero point (input.srs: szero=rgas)

# zone-profile arrays written by hcol/wrtprof.srs, in file order
T15_ARRAYS = (
    "ahv", "ea", "fmass", "fmue", "fmuhat", "fmunu", "gama", "pa", "ra",
    "roa", "s", "ta", "vela", "xhv", "xn", "xp", "ye", "yedot", "ynu",
    "z", "snu1", "eturba", "znut", "fluxturb", "fluxye", "tconv", "roconv",
    "econv", "vplusa", "pconv", "hplusa", "hminusa", "roplusa", "roplusb",
    "yeplusa", "yeplusb", "asyma", "asymb",
)

# y-variable labels, identical to the Fortran plot programs
VAR_LABELS = {
    "e": "e/1e19", "ro": "log rho", "s": "s", "snu": "snu", "stot": "stot",
    "t": "T(MeV)", "v": "v/1e9", "ye": "ye", "ynu": "ynu", "z": "z",
    "r": "log r", "gama": "Gama", "c": "hSound/1e9", "p": "p",
    "lume1": "Lnu/1e52",
}


@dataclass
class Entry:
    """One snapshot header line (wrthead format 926)."""
    name: str
    ntime: int
    time: float
    dtlast: float
    dta: float
    jmax: int
    ngmax: int
    numax: int
    khelem: int
    kgainr: int


@dataclass
class Profile15:
    """One t15 snapshot: full zone profiles plus per-species fluxes."""
    entry: Entry
    arrays: dict = field(default_factory=dict)   # name -> np.ndarray(jmax)
    flumn: list = field(default_factory=list)    # per species np.ndarray(jmax)
    flume: list = field(default_factory=list)


@dataclass
class Flow12:
    """One t12 snapshot: species luminosities, log-radius and mass tracks."""
    entry: Entry
    lum: list = field(default_factory=list)      # per species (flumnout, flumeout, feavg, kgrn)
    rlog: np.ndarray = field(default_factory=lambda: np.array([]))
    fmass: np.ndarray = field(default_factory=lambda: np.array([]))


@dataclass
class Rho13:
    """One t13 snapshot: time (s) and density profile roa(2..jmax).

    The profile length (jmax-1) changes between snapshots on adaptively
    meshed runs, so each snapshot carries its own array.
    """
    time: float
    ro: np.ndarray


def _clean(line: str) -> str:
    return line.replace("\x00", "").strip()


def parse_entry(line: str) -> Entry:
    p = line.split()
    if len(p) < 10:
        raise ValueError(f"short entry line: {line[:60]!r}")
    return Entry(name=p[0], ntime=int(p[1]), time=float(p[2]),
                 dtlast=float(p[3]), dta=float(p[4]), jmax=int(p[5]),
                 ngmax=int(p[6]), numax=int(p[7]), khelem=int(p[8]),
                 kgainr=int(p[9]))


def _floats(line: str) -> np.ndarray:
    return np.array(line.split(), dtype=float)


def _read_array(it, n: int) -> np.ndarray:
    """Read exactly n floats from the line iterator, spanning lines.

    Mirrors a Fortran free-format read of an array: values continue on the
    next record when a line holds fewer than n.  A file that ends mid-array
    raises StopIteration, which the caller's loop turns into a clean stop.
    """
    vals: list[float] = []
    while len(vals) < n:
        vals.extend(_floats(next(it)))
    return np.array(vals[:n])


def parse_t12(path: str) -> list[Flow12]:
    """Read all snapshots of a *.t12 flow-line file."""
    snaps: list[Flow12] = []
    try:
        with open(path, errors="replace") as fh:
            it = iter(_clean(ln) for ln in fh)
            it = (ln for ln in it if ln)
            while True:
                try:
                    marker = next(it)
                    if not marker.startswith("zzzz"):
                        break  # truncated tail or unexpected content
                    entry = parse_entry(next(it))
                    lum = []
                    while True:
                        marker = next(it)
                        if marker.startswith("rrrr"):
                            break
                        if marker.startswith("nnnn"):
                            v = next(it).split()
                            lum.append((float(v[0]), float(v[1]),
                                        float(v[2]), int(v[3])))
                    # rin and fmassin are written 3 values per line (free
                    # format), so gather exactly jmax values across lines.
                    rlog = _read_array(it, entry.jmax)
                    fmass = _read_array(it, entry.jmax)
                    snaps.append(Flow12(entry, lum, rlog, fmass))
                except StopIteration:
                    break
                except ValueError:
                    print(f"warning: {path}: non-numeric record inside a "
                          f"snapshot - stopping")
                    break
    except OSError as exc:
        print(f"warning: cannot open {path}: {exc}", file=sys.stderr)
    return snaps


def parse_t13(path: str) -> tuple[dict | None, np.ndarray, list[Rho13]]:
    """Read a *.t13 density-snapshot file (written by hcol/wrtro.srs).

    Returns (header_info or None, fmass, snapshots).  Layout: one 10xa10
    header line, then the mass grid fmass(2..jmax) of the first stage,
    then repeated blocks of a time value followed by a density profile
    roa(2..jmax).

    Records use format (' ',1p5e12.2): five values per record, the last
    record of an array holding the 1-4 leftover values, and a time value
    in a record of its own.  The mesh is adaptive (hcol/adaptlag.srs), so
    the profile length varies between snapshots and is read from the file
    rather than from the header; fmass covers only the first stage's mesh.

    Record boundaries decide the block structure: after five-value
    records, a 1-4 value record is the profile's ragged tail; a lone
    one-value record followed by another one-value record is that tail
    (the next record is the following block's time), while a one-value
    record followed by a five-value record is a time value (the profile
    length was divisible by five).
    """
    header = None
    snaps: list[Rho13] = []
    fmass = np.array([])
    try:
        with open(path, errors="replace") as fh:
            # the header keeps its raw 10a10 column layout: _parse_header15
            # strips the NUL padding itself, so do not pre-clean the line
            first = fh.readline()
            if not first.strip():
                return None, fmass, snaps
            header = _parse_header15(first)
            recs = [r for r in (_clean(ln).split() for ln in fh) if r]
    except OSError as exc:
        print(f"warning: cannot open {path}: {exc}", file=sys.stderr)
        return None, fmass, snaps

    # mass grid of the first stage: jmax-1 values, five per record
    npz = (header.get("jmax") or 0) - 1
    vals: list[float] = []
    i = 0
    try:
        while i < len(recs) and len(vals) < npz:
            vals.extend(map(float, recs[i]))
            i += 1
        fmass = np.array(vals[:npz])

        while i < len(recs):
            if len(recs[i]) != 1:
                print(f"warning: {path}: record with {len(recs[i])} values "
                      f"where a time was expected - stopping")
                break
            t = float(recs[i][0])
            i += 1
            vals = []
            while i < len(recs):
                c = len(recs[i])
                if c == 5:
                    vals.extend(map(float, recs[i]))
                    i += 1
                elif 2 <= c <= 4:
                    vals.extend(map(float, recs[i]))   # ragged tail record
                    i += 1
                    break
                elif c == 1:
                    if i + 1 < len(recs) and len(recs[i + 1]) == 1:
                        vals.extend(map(float, recs[i]))   # tail of one value
                        i += 1
                        break
                    break                               # next block's time
                else:
                    break
            if len(vals) >= 5:
                snaps.append(Rho13(t, np.array(vals)))
            # a ragged block truncated by the end of the file is dropped
    except ValueError:
        print(f"warning: {path}: non-numeric record inside a snapshot - "
              f"stopping")
    return header, fmass, snaps


def parse_t15(path: str) -> tuple[dict | None, list[Profile15]]:
    """Read all snapshots of a *.t15 profile file.

    Returns (header_info or None, snapshots).  The optional leading 10xa10
    header line is parsed into a small dict; jmax/ngmax are also available
    from every entry line, so the header is informational only.
    """
    header = None
    snaps: list[Profile15] = []
    try:
        with open(path, errors="replace") as fh:
            first = fh.readline()
            if first and not _clean(first).startswith("zzzz"):
                header = _parse_header15(first)
            it = iter(_clean(ln) for ln in fh)
            it = (ln for ln in it if ln)
            while True:
                try:
                    marker = next(it)
                    if not marker.startswith("zzzz"):
                        break
                    entry = parse_entry(next(it))
                    # Profile and flux arrays are written list-directed; the
                    # record length decides how many values share a line, so
                    # gather exactly jmax values across lines.
                    arrays: dict[str, np.ndarray] = {}
                    for name in T15_ARRAYS:
                        arrays[name] = _read_array(it, entry.jmax)
                    flumn: list[np.ndarray] = []
                    flume: list[np.ndarray] = []
                    for _ in range(entry.numax):
                        next(it)  # nnn marker
                        flumn.append(_read_array(it, entry.jmax))
                        flume.append(_read_array(it, entry.jmax))
                        for _ in range(3):  # emise1, abse1, fnete1
                            _read_array(it, entry.jmax)
                    snaps.append(Profile15(entry, arrays, flumn, flume))
                except StopIteration:
                    break
                except ValueError:
                    print(f"warning: {path}: non-numeric record inside a "
                          f"snapshot - stopping")
                    break
    except OSError as exc:
        print(f"warning: cannot open {path}: {exc}", file=sys.stderr)
    return header, snaps


def _parse_header15(raw: str) -> dict:
    """Parse the 10xa10 header line exactly as the original plcommon readheader did."""
    fields = [raw[i * 10:(i + 1) * 10].replace("\x00", "").strip()
              for i in range(10)]

    def toi(s):
        try:
            return int(s.split()[0])
        except (ValueError, IndexError):
            return None

    return {"job": fields[0], "date": fields[1], "clock": fields[2],
            "version": fields[3], "jmax": toi(fields[4]),
            "ngmax": toi(fields[5]), "keygr": toi(fields[6]),
            "keyeos": toi(fields[7]), "jmxeq1": toi(fields[8]),
            "raw": _clean(raw)}


def snapshot_at_or_after(snaps, time_s):
    """First snapshot with entry.time >= time_s (plframe/plsnaps read loop)."""
    for s in snaps:
        if s.entry.time >= time_s:
            return s
    return None


def rootdir() -> str:
    """Repository root: $BOOM_ROOT, else parent of the pyplot/ directory."""
    env = os.environ.get("BOOM_ROOT")
    if env:
        return env
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_input(name: str, suffix: str) -> str:
    """Resolve a model name or path to a BOOM output file.

    Tries, in order: the given path, <root>/outputs/<name>, and
    <root>/outputs/<name><suffix> (suffix e.g. '.t15' or '.t12').
    """
    if os.path.exists(name):
        return name
    outdir = os.path.join(rootdir(), "outputs")
    for cand in (os.path.join(outdir, name), outdir + "/" + name + suffix):
        if os.path.exists(cand):
            return cand
    raise FileNotFoundError(
        f"cannot find BOOM output for {name!r} (looked in {outdir} "
        f"for {name} and {name}{suffix})")


def x_coordinates(snap, xvar: str, npz: int, r_scale: float):
    """x-axis values for profiles, replicating plframe/plsnaps indexing.

    Fortran loops i=1..np with j=i+1 (cell 1 is the dummy centre cell),
    np = jmax-1.  Note the original quirk: for xvar='logr' the x axis uses
    ra(i) rather than ra(j); it is kept here for fidelity.
    """
    jj = np.arange(1, npz + 1)          # j indices, 0-based numpy
    fmass = snap.arrays["fmass"]
    ra = snap.arrays["ra"]
    if xvar == "m":
        return fmass[jj] / SOLMAS, "mass (solar mass)"
    if xvar in ("r", "r1"):
        return ra[jj] / r_scale, f"radius (1e{int(np.log10(r_scale))} cm)"
    if xvar == "logr":
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.log10(ra[jj - 1])    # original uses ra(i), not ra(j)
        return x, "log radius (log cm)"
    raise ValueError(f"unknown xvar {xvar!r}")


def y_values(snap, var: str, jj: np.ndarray) -> np.ndarray:
    """Scaled y values for a profile variable, as in plframe/plsnaps."""
    a = snap.arrays
    if var == "e":
        return a["ea"][jj] / 1e19
    if var == "ro":
        return _log10_pos(a["roa"][jj])
    if var == "s":
        return a["s"][jj] / RGAS
    if var == "snu":
        return a["snu1"][jj] / SZERO
    if var == "stot":
        return (a["s"][jj] + a["snu1"][jj]) / SZERO
    if var == "t":
        return a["ta"][jj] / TMEV
    if var == "v":
        return a["vela"][jj] / 1e9
    if var == "ye":
        return a["ye"][jj]
    if var == "ynu":
        return a["ynu"][jj]
    if var == "z":
        return a["z"][jj]
    if var == "r":
        return _log10_pos(a["ra"][jj])
    if var == "gama":
        return a["gama"][jj]
    if var == "c":
        return np.sqrt(np.abs(a["gama"][jj] * a["pa"][jj] / a["roa"][jj])) / 1e9
    if var == "p":
        return _log10_pos(a["pa"][jj])
    if var == "lume1":
        return np.abs(snap.flume[0][jj]) / 1e52
    raise ValueError(f"unknown yvar {var!r}")


def _log10_pos(y: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(y > 0, np.log10(np.maximum(y, 1e-300)), np.nan)


def use_backend(show: bool):
    """Select an interactive or file-only matplotlib backend."""
    import matplotlib
    if not show:
        matplotlib.use("Agg")


def default_out(model: str, tag: str) -> str:
    return f"{model}_{tag}.png"


def model_from_path(path: str) -> str:
    """'../outputs/tau3.t12' -> 'tau3'."""
    base = os.path.basename(path)
    for suf in (".t06", ".t09", ".t12", ".t13", ".t15", ".t25",
                ".t35", ".t45", ".t55", ".t77"):
        if base.endswith(suf):
            return base[: -len(suf)]
    return os.path.splitext(base)[0]
