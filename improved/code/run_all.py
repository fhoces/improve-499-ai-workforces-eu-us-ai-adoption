"""Run the whole rebuild of Figure 3 (study 499) and its checks.

Usage: python3 code/run_all.py <inputs folder> [--pdf <the report's PDF>] [--out <folder>]
<inputs folder> must hold AB1800TCB01A.zip from https://www2.census.gov/programs-surveys/abs/data/2018/AB1800TCB01A.zip
--pdf (optional): the report's PDF, to read the bars of Figure 3 again from the drawing (test T4).
"""
import argparse
import os
import subprocess
import sys
import tempfile

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-I"]


def run(args):
    r = subprocess.run(PY + args, capture_output=True, text=True)
    if r.returncode not in (0, 1):
        sys.exit(f"failed: {' '.join(args)}\n{r.stderr}")
    return r


def n_match(out):
    first = open(os.path.join(out, "checks.txt")).readline()
    import re
    return int(re.search(r": (\d+) of 38 bars match", first).group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--pdf")
    ap.add_argument("--out", default=os.path.join(ROOT, "out"))
    a = ap.parse_args()
    z = os.path.join(a.inputs, "AB1800TCB01A.zip")
    if not os.path.exists(z):
        sys.exit(f"missing input {z}: download https://www2.census.gov/programs-surveys/abs/data/2018/AB1800TCB01A.zip")
    build = os.path.join(ROOT, "code", "build_fig3.py")
    check = os.path.join(ROOT, "test", "check_fig3.py")
    run([build, z, a.out])
    r = run([check, a.out])
    print(r.stdout, end="")
    base = n_match(a.out)
    lines = []
    for name, extra in [("T1 wrong filter: 'tested' in place of 'high use'", ["--use", "02,03,04"]),
                        ("T2 wrong variable: payroll percent for workers", ["--var", "PAYANN_PCT"]),
                        ("T3 wrong merge key: Finance and Real Estate codes swapped", ["--swap", "52,53"])]:
        with tempfile.TemporaryDirectory() as t:
            run([build, z, t] + extra)
            run([check, t, "--quiet"])
            k = n_match(t)
        lines.append(f"{name}: {k} bars match against {base} for the correct run: {'caught' if k < base else 'NOT CAUGHT'}")
    if a.pdf:
        with tempfile.TemporaryDirectory() as t:
            run([os.path.join(ROOT, "test", "read_figure.py"), a.pdf, os.path.join(t, "r.tsv")])
            new = pd.read_csv(os.path.join(t, "r.tsv"), sep="\t", comment="#")
            old = pd.read_csv(os.path.join(ROOT, "test", "figure3_read.tsv"), sep="\t", comment="#")
            gap = (new[["firms_read", "workers_read"]] - old[["firms_read", "workers_read"]]).abs().max().max()
        lines.append(f"T4 bars read again from the PDF: largest gap to the frozen readings {gap:.3f}: {'passed' if gap < 0.005 else 'FAILED'}")
    with open(os.path.join(a.out, "checks.txt"), "a") as f:
        f.write("\nPLANTED ERRORS AND READER\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
