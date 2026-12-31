#!/usr/bin/env python3
"""Python port of bin/runboom.

Runs the BOOM collapse code through successive stages of a model, exactly
like the original Perl driver:

    ./runboom.py <model> [<start_stage> [<end_stage>]]
    ./runboom.py tau3c 1 5

For each stage it runs

    cd <rootdir> && nice -5 <rootdir>/bin/boom <rootdir>/datainp/<model>.<stage>

with stdout+stderr teed into <rootdir>/outputs/<model>.t06 (the original
relies on /bin/sh=dash tolerating `cd dir extra-args`; this port uses an
explicit `cd && ...` so it is shell-independent).

After each run it checks the last 50 lines of the t06 log:

  - contains "well-end" and no "runtime" message -> advance to the next
    stage (stop when past end_stage)
  - contains "well-end" and a "runtime" message  -> rerun the same stage
  - no "well-end"                                -> stop

It then archives every outputs/<model>.t<NN> file as
<model>.t<NN>.<stage>.<sub>.xz (sub incremented until a free name), the
same naming scheme the Fortran driver produces.

Options:
    --rootdir PATH   repository root (default: parent of this script,
                     or $BOOM_ROOT)
    --maxrun N       maximum number of boom invocations (default 50)
"""

from __future__ import annotations

import argparse
import lzma
import os
import re
import shutil
import subprocess
import sys

MAXRUN_DEFAULT = 50


def find_rootdir() -> str:
    env = os.environ.get("BOOM_ROOT")
    if env:
        return env
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_program(rootdir: str, model: str, suffix: int, verbose: bool = True) -> None:
    """One boom invocation plus archiving of the t-files, as in run_program."""
    bindir = os.path.join(rootdir, "bin")
    datadir = os.path.join(rootdir, "datainp")
    outdir = os.path.join(rootdir, "outputs")
    infile = os.path.join(datadir, model)
    deck = f"{infile}.{suffix}"
    if verbose:
        print(f"{deck}")
    if not os.path.exists(deck):
        print(f"warning: input deck {deck} not found; boom will fail")
    t06 = os.path.join(outdir, f"{model}.t06")
    cmd = (f"cd {rootdir} && nice -5 {bindir}/boom {deck} 2>&1 | tee {t06}")
    subprocess.run(cmd, shell=True, cwd=rootdir)

    # archive every <model>.t<NN> produced by this stage
    pattern = re.compile(rf"^{re.escape(model)}\.t[0-9][0-9]$")
    files = sorted(f for f in os.listdir(outdir) if pattern.match(f))
    for file in files:
        if verbose:
            print(f"Copying {file}")
        stage = 1
        while True:
            file1 = os.path.join(outdir, f"{file}.{suffix}.{stage}")
            filexz = file1 + ".xz"
            if not os.path.exists(filexz):
                break
            stage += 1
        shutil.copyfile(os.path.join(outdir, file), file1)
        try:
            with open(file1, "rb") as fin, lzma.LZMAFile(filexz, "wb") as fout:
                shutil.copyfileobj(fin, fout)
        except (OSError, lzma.LZMAError) as exc:
            raise RuntimeError(f"Failed to compress {file1}") from exc
        os.remove(file1)


def check_well_end(filename: str, model: str, state: dict) -> int:
    """Tail-check the t06 log and advance stages, mirroring the Perl sub.

    Returns 0 to continue the loop, non-zero to stop.
    """
    print(filename)
    try:
        with open(filename, "r", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return 2
    tail = lines[-50:]
    out_of_time = False
    well_end = False
    for line in tail:
        if "well-end" in line:
            well_end = True
            print(f"Well-end: {model}")
        elif "runtime" in line:
            out_of_time = True

    continue_runs = False
    if well_end:
        if not out_of_time:
            state["stage"] += 1
            if state["stage"] > state["end"]:
                state["stage"] = -1
            else:
                continue_runs = True
        else:
            continue_runs = True
    else:
        state["stage"] = -1
    return 0 if continue_runs else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Run BOOM through stages (port of bin/runboom).")
    ap.add_argument("model", help="model name, e.g. tau3c (see datainp/README)")
    ap.add_argument("stages", nargs="*",
                    help="<start_stage> [<end_stage>]; with one stage given it "
                         "is treated as end_stage with start=1")
    ap.add_argument("--rootdir", default=None,
                    help="repository root (default: $BOOM_ROOT or parent of script)")
    ap.add_argument("--maxrun", type=int, default=MAXRUN_DEFAULT,
                    help=f"maximum boom invocations (default {MAXRUN_DEFAULT})")
    args = ap.parse_args(argv)

    rootdir = args.rootdir or find_rootdir()
    if len(args.stages) == 0:
        ap.error("need at least a start/end stage, e.g. runboom.py tau3c 1 5")
    if len(args.stages) == 1:
        start, end = 1, int(args.stages[0])
    else:
        start, end = int(args.stages[0]), int(args.stages[1])

    state = {"stage": start, "end": end}
    for _ in range(args.maxrun):
        run_program(rootdir, args.model, state["stage"])
        t06 = os.path.join(rootdir, "outputs", f"{args.model}.t06")
        if check_well_end(t06, args.model, state):
            break
        if state["stage"] < 0:
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())