"""Rebuild Figure 3 of the CEA / European Commission report (2022) from the Census Bureau's ABS table AB1800TCB01A.

Usage: python3 code/build_fig3.py <AB1800TCB01A.zip> <out folder> [--use CODES] [--var PCTVAR] [--swap A,B]

The choices are those of log/frozen.txt (primary reading): AI rows T1E03B.., "some AI adoption" = low + moderate + high use,
firms = sum of FIRMPDEMP_PCT, workers = sum of EMP_PCT, United States, data year 2018, 19 two-digit NAICS sectors.
--use, --var and --swap exist only to plant errors in the tests (wrong filter, wrong variable, wrong merge key).
"""
import argparse
import io
import os
import sys
import zipfile

import pandas as pd

AI = "T1E03B"
CATS = {"01": "did not use", "02": "tested", "03": "low", "04": "moderate", "05": "high", "06": "don't know",
        "99": "total use", "A9": "total reporting"}
PRIMARY = ["03", "04", "05"]
# sector of the figure (its label) -> 2-digit NAICS 2017 code in the table
SECTORS = [("Agriculture", "11"), ("Arts and Entertainment", "71"), ("Construction", "23"), ("Other Services", "81"),
           ("Mining", "21"), ("Accom. and Food Services", "72"), ("Wholesale trade", "42"), ("Retail trade", "44-45"),
           ("Transportation", "48-49"), ("Administrative Services", "56"), ("Utilities", "22"),
           ("Educational services", "61"), ("Manufacturing", "31-33"), ("Heath Care", "62"), ("Real Estate", "53"),
           ("Finance", "52"), ("Management", "55"), ("Professional Services", "54"), ("Information", "51")]


def load(zpath):
    if not os.path.exists(zpath):
        sys.exit(f"missing input: {zpath} (download https://www2.census.gov/programs-surveys/abs/data/2018/AB1800TCB01A.zip)")
    with zipfile.ZipFile(zpath) as z:
        raw = z.read("AB1800TCB01A.dat").decode("latin-1")
    d = pd.read_csv(io.StringIO(raw), sep="|", dtype=str)
    d = d.rename(columns={"#GEO_ID": "GEO_ID"})
    d = d[(d.GEO_ID == "0100000US") & (d.YEAR == "2018") & d.TECHUSE.str.startswith(AI)].copy()
    d["cat"] = d.TECHUSE.str[len(AI):]
    for c in ["FIRMPDEMP", "FIRMPDEMP_PCT", "EMP", "EMP_PCT", "PAYANN_PCT"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
        # a cell withheld by the agency is published as 0 with a flag (S, D, or for employee counts a size-range letter a to m):
        # it is missing, not zero (frozen C7)
        flag = d[c + "_F"].fillna("") if c + "_F" in d.columns else pd.Series("", index=d.index)
        d.loc[flag != "", c] = float("nan")
    return d


def cell(d, naics, cat, var):
    r = d[(d.NAICS2017 == naics) & (d["cat"] == cat)]
    if len(r) != 1:
        return float("nan")
    return float(r[var].iloc[0])


def bars(d, use, firm_var="FIRMPDEMP_PCT", work_var="EMP_PCT", swap=None):
    codes = dict(SECTORS)
    if swap:
        a, b = swap
        inv = {v: k for k, v in codes.items()}
        codes[inv[a]], codes[inv[b]] = b, a
    out = []
    for name, _ in SECTORS:
        n = codes[name]
        f = sum(cell(d, n, c, firm_var) for c in use)
        w = sum(cell(d, n, c, work_var) for c in use)
        out.append((name, n, f, w))
    return out


def count_share(d, naics, use, var, den):
    num = sum(cell(d, naics, c, var) for c in use)
    if den == "D1":
        dd = sum(cell(d, naics, c, var) for c in ["01", "02", "03", "04", "05", "06"])
    elif den == "D2":
        dd = sum(cell(d, naics, c, var) for c in ["01", "02", "03", "04", "05"])
    elif den == "D3":
        dd = cell(d, naics, "A9", var)
    else:
        dd = cell(d, naics, "99", var)
    return 100 * num / dd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("out")
    ap.add_argument("--use", default=",".join(PRIMARY))
    ap.add_argument("--var", default="EMP_PCT")
    ap.add_argument("--swap", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d = load(a.zip)
    use = a.use.split(",")
    swap = a.swap.split(",") if a.swap else None
    prim = bars(d, use, work_var=a.var, swap=swap)
    pd.DataFrame(prim, columns=["sector", "naics", "firms", "workers"]).to_csv(
        os.path.join(a.out, "fig3_primary.tsv"), sep="\t", index=False, float_format="%.3f")
    # flags of the cells used (suppression)
    flags = d[d["cat"].isin(use) & d.NAICS2017.isin([n for _, n in SECTORS])][
        ["NAICS2017", "TECHUSE", "FIRMPDEMP_PCT_F", "EMP_PCT_F"]]
    flags.to_csv(os.path.join(a.out, "flags_used.tsv"), sep="\t", index=False)
    # all-sector total (side check S3)
    tot_f = sum(cell(d, "00", c, "FIRMPDEMP_PCT") for c in use)
    tot_w = sum(cell(d, "00", c, a.var) for c in use)
    with open(os.path.join(a.out, "total.tsv"), "w") as f:
        f.write("sector\tnaics\tfirms\tworkers\tR99_firms\tR99_workers\n")
        f.write(f"all sectors\t00\t{tot_f:.3f}\t{tot_w:.3f}\t{cell(d, '00', '99', 'FIRMPDEMP_PCT'):.3f}\t{cell(d, '00', '99', 'EMP_PCT'):.3f}\n")
    # diagnostics: alternative readings named in the frozen note, and R99 (the agency's "Total use" row, added after the first run)
    rows = []
    for name, n in SECTORS:
        r = {"sector": name, "naics": n}
        r["R99_firms"] = cell(d, n, "99", "FIRMPDEMP_PCT")
        r["R99_workers"] = cell(d, n, "99", "EMP_PCT")
        parts_f = sum(cell(d, n, c, "FIRMPDEMP") for c in PRIMARY)
        parts_e = sum(cell(d, n, c, "EMP") for c in PRIMARY)
        r["B99_minus_parts_firms"] = cell(d, n, "99", "FIRMPDEMP") - parts_f
        r["B99_minus_parts_emp"] = cell(d, n, "99", "EMP") - parts_e
        r["B99_firms_count"] = cell(d, n, "99", "FIRMPDEMP")
        # for a sector with one withheld employee count: the gap between 'Total use' and the visible use rows, and the agency's range
        fl = d[(d.NAICS2017 == n) & d["cat"].isin(PRIMARY) & (d.EMP_F.fillna("") != "")].EMP_F.tolist()
        vis = sum(v for v in (cell(d, n, c, "EMP") for c in PRIMARY) if pd.notna(v))
        r["withheld_emp_flag"] = ",".join(fl)
        r["withheld_emp_gap"] = cell(d, n, "99", "EMP") - vis if len(fl) == 1 else float("nan")
        r["pct_check_firms"] = 100 * cell(d, n, "99", "FIRMPDEMP") / cell(d, n, "A9", "FIRMPDEMP") - r["R99_firms"]
        for lab, u in [("A1_tested", ["02", "03", "04", "05"]), ("A2_modhigh", ["04", "05"])]:
            r[f"{lab}_firms"] = sum(cell(d, n, c, "FIRMPDEMP_PCT") for c in u)
            r[f"{lab}_workers"] = sum(cell(d, n, c, "EMP_PCT") for c in u)
        for den in ["D1", "D2", "D3", "D4"]:
            r[f"{den}_firms"] = count_share(d, n, PRIMARY, "FIRMPDEMP", den)
            r[f"{den}_workers"] = count_share(d, n, PRIMARY, "EMP", den)
        rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(a.out, "fig3_diagnostics.tsv"), sep="\t", index=False, float_format="%.3f")


if __name__ == "__main__":
    main()
