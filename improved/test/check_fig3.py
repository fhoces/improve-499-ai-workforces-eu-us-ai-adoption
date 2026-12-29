"""Compare the rebuilt Figure 3 with the bars read from the drawing (test/figure3_read.tsv), by the frozen match rule.

Usage: python3 test/check_fig3.py <out folder> [--quiet]
A bar matches when |ours - read| <= max(0.04 * read, 0.10). The figure matches when all 38 bars match.
Writes <out>/checks.txt and <out>/fig3_compare.tsv; exit code 0 when the primary reading matches all 38 bars, 1 otherwise.
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
READ_ERR = 0.10
REL = 0.04


def band(v):
    return max(REL * v, READ_ERR)


def compare(read, ours, label):
    lines, ok, miss, nc = [], 0, 0, 0
    for _, r in read.iterrows():
        for kind in ["firms", "workers"]:
            t = r[f"{kind}_read"]
            o = ours.loc[r.sector, kind]
            if pd.isna(o):
                nc += 1
                lines.append(f"{label}\t{r.sector}\t{kind}\t{t:.2f}\t\tnot computable (suppressed cell)")
                continue
            good = abs(o - t) <= band(t)
            ok += good
            miss += not good
            lines.append(f"{label}\t{r.sector}\t{kind}\t{t:.2f}\t{o:.3f}\t{'passed' if good else 'FAILED'} (band {band(t):.3f})")
    return lines, ok, miss, nc


def main(out, quiet=False):
    read = pd.read_csv(os.path.join(HERE, "figure3_read.tsv"), sep="\t", comment="#").set_index("sector", drop=False)
    prim = pd.read_csv(os.path.join(out, "fig3_primary.tsv"), sep="\t").set_index("sector")
    diag = pd.read_csv(os.path.join(out, "fig3_diagnostics.tsv"), sep="\t").set_index("sector")
    tot = pd.read_csv(os.path.join(out, "total.tsv"), sep="\t")
    rep = ["reading\tsector\tbar\tread_from_figure\tours\tresult"]
    summ = []
    l, ok, miss, nc = compare(read, prim, "primary")
    rep += l
    summ.append(f"PRIMARY (frozen: low+moderate+high, sum of published percents): {ok} of 38 bars match, {miss} miss, {nc} not computable")
    variants = {"R99 (agency row 'Total use', found after the first run)": ("R99_firms", "R99_workers"),
                "A1 add 'tested'": ("A1_tested_firms", "A1_tested_workers"),
                "A2 moderate+high only": ("A2_modhigh_firms", "A2_modhigh_workers"),
                "D1 counts over six answers": ("D1_firms", "D1_workers"),
                "D2 counts over answers less don't know": ("D2_firms", "D2_workers")}
    for lab, (cf, cw) in variants.items():
        v = diag[[cf, cw]].rename(columns={cf: "firms", cw: "workers"})
        l, ok2, miss2, nc2 = compare(read, v, lab.split()[0])
        rep += l
        summ.append(f"diagnostic {lab}: {ok2} of 38 match, {miss2} miss, {nc2} not computable")
    # identity: B99 equals the sum of the three use rows where none is suppressed
    idf = diag["B99_minus_parts_firms"].dropna().abs()
    ide = diag["B99_minus_parts_emp"].dropna().abs()
    summ.append(f"identity 'Total use' = low+moderate+high, {len(idf)} sectors without suppression: largest gap {idf.max():.0f} firms, "
                f"{ide.max():.0f} employees: {'passed' if idf.max() <= 3 and ide.max() <= 3 else 'FAILED'}")
    ranges = {"a": (0, 19), "b": (20, 99), "c": (100, 249), "e": (250, 499), "f": (500, 999), "g": (1000, 2499),
              "h": (2500, 4999), "i": (5000, 9999), "j": (10000, 24999), "k": (25000, 49999), "l": (50000, 99999),
              "m": (100000, 10**9)}
    wd = diag[diag["withheld_emp_flag"].fillna("") != ""]
    inr = [ranges[f][0] <= g <= ranges[f][1] for f, g in zip(wd["withheld_emp_flag"], wd["withheld_emp_gap"])]
    summ.append(f"withheld employee counts: 'Total use' less the visible use rows falls in the agency's size range in {sum(inr)} of "
                f"{len(inr)} sectors: {'passed' if all(inr) else 'FAILED'}")
    pc = diag["pct_check_firms"].abs().max()
    summ.append(f"published percent = count / 'Total Reporting', largest gap {pc:.3f} point: {'passed' if pc <= 0.05 else 'FAILED'}")
    # side checks
    for lab, col_f, col_w, tf, tw in [("primary", prim["firms"], prim["workers"], tot.firms[0], tot.workers[0]),
                                      ("R99", diag["R99_firms"], diag["R99_workers"], tot.R99_firms[0], tot.R99_workers[0])]:
        f = col_f.reindex(read.sector)
        fs = f.dropna()
        s1 = all(fs.iloc[i + 1] >= fs.iloc[i] - READ_ERR for i in range(len(fs) - 1))
        top4 = set(f.dropna().sort_values().index[-4:])
        s2 = top4 == {"Information", "Professional Services", "Management", "Finance"}
        w = col_w.reindex(read.sector)
        s3 = all(w[s] > tw for s in ["Retail trade", "Transportation", "Utilities"] if pd.notna(w[s]))
        summ.append(f"side S1 order of firm bars ({lab}): {'passed' if s1 else 'FAILED'}")
        summ.append(f"side S2 four highest firm shares are Information, Professional, Management, Finance ({lab}): "
                    f"{'passed' if s2 else 'FAILED'} (ours: {', '.join(sorted(top4))})")
        summ.append(f"side S3 retail, transportation, utilities above the all-sector worker share {tw:.1f} ({lab}): "
                    f"{'passed' if s3 else 'FAILED'}")
    with open(os.path.join(out, "checks.txt"), "w") as fh:
        fh.write("\n".join(summ) + "\n\n" + "\n".join(rep) + "\n")
    if not quiet:
        print("\n".join(summ))
    return summ[0]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    first = main(sys.argv[1], "--quiet" in sys.argv)
    sys.exit(0 if " 38 of 38 bars match" in first else 1)
