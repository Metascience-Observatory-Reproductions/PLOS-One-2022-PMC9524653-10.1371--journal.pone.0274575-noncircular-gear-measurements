"""Consistency checks on the published values that need no random-number generator
(except check 7, which reads the stream positions that replay.py wrote to compare.csv).
Run after replay.py:  python checks.py
"""

import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P = "PMC9524653"


def read(name):
    with open(HERE / f"{P}-{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0


# values typed from the article (Tables 6, 8, 9 and the Tooth surface measurement section)
TABLE6_MAX = {"SCG": 15.9, "SCFG": 18.9, "HNCG": 15.7, "EHCFG": 19.0, "CNCG": 15.8, "ECCFG": 19.2,
              "HBNCG": 15.6, "EHBCFG": 19.1}
TABLE6_MIN = {"SCG": -13.8, "SCFG": -15.9, "HNCG": -13.9, "EHCFG": -16.1, "CNCG": -13.6, "ECCFG": -16.3,
              "HBNCG": -13.8, "EHBCFG": -16.2}
TABLE8 = {"SCFGP": 6.8, "EHCFGP": 6.5, "ECCFGP": 5.7, "EHBCFGP": 5.5}
TABLE9 = {"SCFGP": 6.7, "EHCFGP": 6.3, "ECCFGP": 5.1, "EHBCFGP": 5.4}

fig30 = read("fig30")
gears = list(dict.fromkeys(r["Gear"] for r in fig30))

# ------------------------------------------------------------------ 1
print("1. Fig 30: precision of the 432 published cells (8 gears x 2 columns x 18 or 36 teeth)")
short = [(r["Gear"], r["Serial number of tooth"], c, r[c]) for r in fig30 for c in ("Maximum", "Minimum")
         if decimals(r[c]) <= 3]
print(f"   cells with 15 significant digits: {432 - len(short)}; cells with 1 decimal: {len(short)}")
for g, t, c, v in short:
    print(f"   {g} tooth {t} {c} = {v}")

# ------------------------------------------------------------------ 2
print("2. The 1-decimal cells against the paper's text (section 'Tooth surface measurement'):")
print("   text: 'for tooth 1# of ECCFG ... the left and right tooth surface are -14.7um~15.4um and -15.6um~17.9um'")
print("   text: 'for tooth 1# of CNCG ... -10.9um~11.9um and -11.2um~14.2um'")
vals = {(g, c): v for g, t, c, v in short}
print(f"   sheet ECCFG tooth 1: Maximum {vals[('ECCFG', 'Maximum')]}, Minimum {vals[('ECCFG', 'Minimum')]}"
      f"  (text, left surface: 15.4 and -14.7)")
print(f"   sheet CNCG  tooth 1: Maximum {vals[('CNCG', 'Maximum')]}, Minimum {vals[('CNCG', 'Minimum')]}"
      f"  (text, right surface: 14.2 and -11.2)")

# ------------------------------------------------------------------ 3
print("3. Fig 30 ranges per gear (Maximum, Minimum) and Table 6")
print("   gear     n  max range            min range              Table 6 max / min   sheet max / min (1 dp)")
n_eq = 0
for g in gears:
    rr = [r for r in fig30 if r["Gear"] == g and decimals(r["Maximum"]) > 3]
    mx = [float(r["Maximum"]) for r in rr]
    mn = [float(r["Minimum"]) for r in rr]
    smax, smin = round(max(mx), 1), round(min(mn), 1)
    n_eq += (smax == TABLE6_MAX[g]) + (smin == TABLE6_MIN[g])
    print(f"   {g:7s} {len(rr):2d}  {min(mx):7.3f}..{max(mx):7.3f}   {min(mn):8.3f}..{max(mn):8.3f}"
          f"     {TABLE6_MAX[g]:5.1f} / {TABLE6_MIN[g]:6.1f}      {smax:5.1f} / {smin:6.1f}")
print(f"   Table 6 cells equal to the sheet's extreme (rounded to 0.1 um): {n_eq} of 16")
print("   Table 6 values beyond the limits the generated values of that gear cannot pass:")
reach = {"SCFG": (19, -16), "EHCFG": (19, -16), "ECCFG": (19, -16), "EHBCFG": (19, -16),
         "SCG": (16, -14), "HNCG": (16, -14), "CNCG": (16, -14), "HBNCG": (16, -14)}
for g in gears:
    hi, lo = reach[g]
    if TABLE6_MAX[g] > hi:
        print(f"   {g}: Table 6 maximum {TABLE6_MAX[g]} > {hi}")
    if TABLE6_MIN[g] < lo:
        print(f"   {g}: Table 6 minimum {TABLE6_MIN[g]} < {lo}")

# ------------------------------------------------------------------ 4
print("4. Fig 32 and Fig 33: experimental / theoretical per row (nonzero theoretical rows)")
cols = [("fig32a", "it", ["SCFGP"]), ("fig32b", "it", ["EHCFGP", "ECCFGP", "EHBCFGP"]),
        ("fig33a", "Lt", ["SCFGP"]), ("fig33b", "Lt", ["EHCFGP", "ECCFGP", "EHBCFGP"])]
ratio = {}
for tag, th, names in cols:
    data = read(tag)
    t = np.array([float(r[th]) for r in data])
    for nm in names:
        e = np.array([float(r[nm]) for r in data])
        m = t != 0
        ratio[(tag[:5], nm)] = e[m] / t[m]
for (fig, nm), q in ratio.items():
    r1 = np.corrcoef(q[:-1], q[1:])[0, 1]
    print(f"   {fig} {nm:8s} n={len(q):4d}  ratio min {q.min():.4f} max {q.max():.4f} mean {q.mean():.4f}"
          f"  lag-1 autocorrelation {r1:+.3f}")

# ------------------------------------------------------------------ 5
print("5. Relative errors as defined by the paper (Eq 54/55: |experimental - theoretical| / theoretical x 100%)")
print("   column     Fig 32 max error  Table 8   Fig 33 max error  Table 9")
for nm in ("SCFGP", "EHCFGP", "ECCFGP", "EHBCFGP"):
    e32 = 100 * np.abs(ratio[("fig32", nm)] - 1).max()
    e33 = 100 * np.abs(ratio[("fig33", nm)] - 1).max()
    print(f"   {nm:8s}   {e32:6.2f}%         {TABLE8[nm]:.1f}%     {e33:6.2f}%          {TABLE9[nm]:.1f}%"
          f"   (rounded: {e32:.1f}% / {e33:.1f}%)")
ok8 = sum(round(100 * np.abs(ratio[('fig32', n)] - 1).max(), 1) == TABLE8[n] for n in TABLE8)
ok9 = sum(round(100 * np.abs(ratio[('fig33', n)] - 1).max(), 1) == TABLE9[n] for n in TABLE9)
print(f"   Table 8 cells equal to the maximum recomputed from Fig 32: {ok8} of 4; Table 9 from Fig 33: {ok9} of 4")

# ------------------------------------------------------------------ 6
print("6. Fig 32 holds every second row of the Fig 33 curve (same theta values)")
for a, b, c32, c33, off in (("fig32a", "fig33a", "θ2 /°", "θ2 /°", 0), ("fig32b", "fig33b", "θ1 /°", "θ1 /°", 2)):
    t32 = np.array([float(r[c32]) for r in read(a)])
    t33 = np.array([float(r[c33]) for r in read(b)])
    sel = t33[off::2][: len(t32)]
    print(f"   {a} vs {b}: {len(t32)} rows, {len(t33)} rows; theta equal (1e-9) in "
          f"{int(np.sum(np.abs(t32 - sel) < 1e-9))} of {len(t32)} rows (Fig 33 rows {off}, {off + 2}, ...)")

# ------------------------------------------------------------------ 7
print("7. Stream positions used by replay.py (read from compare.csv; 0-based)")
pos = {}
with open(HERE / "compare.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        pos.setdefault((r["figure"], r["series"].split(" ")[0]), []).append(int(r["stream_position"]))
allpos = sorted(set(p for v in pos.values() for p in v))
print(f"   {len(allpos)} distinct positions between {allpos[0]} and {allpos[-1]}; no position used twice: "
      f"{len(allpos) == sum(len(v) for v in pos.values())}")
# draw ranges of each block (Fig 32 uses every second draw of its blocks)
blocks = []
for (fig, nm), v in pos.items():
    blocks.append((min(v), max(v), fig, nm, len(v)))
blocks.sort()
for lo, hi, fig, nm, n in blocks:
    print(f"   {fig:6s} {nm:8s} positions {lo:5d}..{hi:5d}  ({n} values)")
# gaps between the used ranges, counting a Fig 32 block as its full contiguous curve
curve = [(928, 1355), (16983, 16983 + 628), (30182, 30182 + 1256), (31439, 31439 + 1256), (32696, 32696 + 1256),
         (49037, 49037 + 1256), (50294, 50294 + 1256), (51551, 51551 + 1256), (59098, 59098 + 628)]
print("   gaps of the stream not accounted for (curve blocks taken as complete):")
prev = -1
for lo, hi in curve:
    if lo - prev - 1 > 0:
        g = lo - prev - 1
        print(f"     {prev + 1}..{lo - 1}: {g} draws" + (f" = {g // 1257} x 1257" if g % 1257 == 0 else "")
              + (f" = {g // 629} x 629" if g % 629 == 0 else ""))
    prev = hi
print(f"   last position used: {prev}")
