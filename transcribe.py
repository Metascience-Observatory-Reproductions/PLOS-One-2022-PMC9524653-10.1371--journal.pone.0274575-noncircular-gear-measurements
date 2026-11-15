"""Transcribe the published values from the paper's supplementary spreadsheet (S1 Data, sheets
'Fig 30', 'Fig 32', 'Fig 33') into the CSV files in this folder. Optional: the CSVs are already
committed; this only documents how they were made. Needs openpyxl and
sources/pone.0274575.s001.xlsx (S1 Data from the PLOS ONE / PMC Open Access files).

Values are written with repr(float), so the CSVs hold exactly the doubles stored in the xlsx.
"""
import csv
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "pone.0274575.s001.xlsx"
PREFIX = "PMC9524653"

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)


def rows(sheet):
    return [list(r) for r in wb[sheet].iter_rows(values_only=True)]


def num(x):
    return "" if x is None else repr(float(x)) if isinstance(x, float) else str(x)


# ---- Fig 30: 8 gears side by side, each 'Serial number of tooth', 'Maximum', 'Minimum '
v = rows("Fig 30")
with open(HERE / f"{PREFIX}-fig30.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Gear", "sheet_row", "Serial number of tooth", "Maximum", "Minimum"])
    for k in range(8):
        j = 4 * k
        gear = v[2][j]
        for i, r in enumerate(v):
            if i < 5 or r[j] is None:
                continue
            w.writerow([gear, i + 1, num(r[j]), num(r[j + 1]), num(r[j + 2])])

# ---- Fig 32 / Fig 33: panel a = type I (theta2, theory, SCFGP), panel b = type II
#      (theta1, theory, EHCFGP, ECCFGP, EHBCFGP); every experimental column has its own theta column
for sheet, tag, theory in (("Fig 32", "fig32", "it"), ("Fig 33", "fig33", "Lt")):
    v = rows(sheet)
    # panel a: columns 0..4 = theta2, theory, blank, theta2, SCFGP
    with open(HERE / f"{PREFIX}-{tag}a.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sheet_row", "θ2 /°", theory, "SCFGP"])
        for i, r in enumerate(v):
            if i < 3 or r[0] is None or r[4] is None:
                continue
            assert abs(r[0] - r[3]) < 1e-9, (sheet, i)  # the two theta columns agree (a few differ in the last digit)
            w.writerow([i + 1, num(r[0]), num(r[1]), num(r[4])])
    # panel b: columns 6..16 = theta1, theory, blank, theta1, EHCFGP, blank, theta1, ECCFGP, blank, theta1, EHBCFGP
    with open(HERE / f"{PREFIX}-{tag}b.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sheet_row", "θ1 /°", theory, "EHCFGP", "ECCFGP", "EHBCFGP"])
        for i, r in enumerate(v):
            if i < 3 or r[6] is None:
                continue
            assert max(r[6], r[9], r[12], r[15]) - min(r[6], r[9], r[12], r[15]) < 1e-9, (sheet, i)
            w.writerow([i + 1, num(r[6]), num(r[7]), num(r[10]), num(r[13]), num(r[16])])
print("written")
