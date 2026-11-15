"""Regenerate values published in S1 Data of "Screw analysis and experimental study of spatial
noncircular gear compound transmission" (PLOS ONE 2022, 10.1371/journal.pone.0274575) from one
seeded uniform stream, and compare them cell by cell with the published values.

One program: MATLAB's default generator (Mersenne Twister, seed 5489), i.e. NumPy's
RandomState(5489).random_sample(). The stream is drawn once and every block below is a slice of it.

  Fig 30  Maximum / Minimum of tooth surface error per tooth:  value = a + b*u
  Fig 32  'experimental' transmission ratio  = it * (a + b*u)   (it = published theoretical curve)
  Fig 33  'experimental' axial displacement  = Lt * (a + b*u)   (Lt = published theoretical curve)

Writes compare.csv (published, generated, diff) and exits non-zero unless every claimed value is
reproduced to a relative difference of 1e-12 (the published numbers carry 15 significant digits).
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PREFIX = "PMC9524653"
SEED = 5489
N_STREAM = 59727  # last position used is 59726
REL_TOL = 1e-12

rs = np.random.RandomState(SEED)
u = rs.random_sample(N_STREAM)  # np.random.rand / MATLAB: rng('default'); rand(N_STREAM, 1)

rows_out = []  # compare.csv rows
summary = {}   # block label -> [reproduced, claimed, max relative diff]


def check(block, figure, series, sheet_row, where, theory, pos, published, generated):
    generated = float(generated)
    d = published - generated
    tol = REL_TOL * abs(published)
    ok = abs(d) <= tol
    s = summary.setdefault(block, [0, 0, 0.0])
    s[0] += int(ok)
    s[1] += 1
    if published != 0:
        s[2] = max(s[2], abs(d) / abs(published))
    rows_out.append([figure, series, sheet_row, where, "" if theory is None else repr(theory), pos,
                     repr(published), repr(generated), "0" if d == 0 else f"{d:.2e}"])


def read(name):
    with open(HERE / f"{PREFIX}-{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- Fig 30
# gear: (draw of 'Maximum' starts at, 'Minimum' starts at, first tooth drawn, teeth drawn, a/b max, a/b min)
# Face gears (36 teeth): max = 19 - 3u, min = -16 + 3u.  Cylindrical/noncircular gears (18 teeth):
# max = 16 - 3u, min = -14 + 3u.  For ECCFG and CNCG tooth 1 was not drawn (35 and 17 draws).
FIG30 = {
    "SCFG":   (928,  964,  1, 36, (19, -3), (-16, 3)),
    "EHCFG":  (1000, 1036, 1, 36, (19, -3), (-16, 3)),
    "ECCFG":  (1072, 1107, 2, 35, (19, -3), (-16, 3)),
    "EHBCFG": (1142, 1178, 1, 36, (19, -3), (-16, 3)),
    "SCG":    (1214, 1232, 1, 18, (16, -3), (-14, 3)),
    "HNCG":   (1250, 1268, 1, 18, (16, -3), (-14, 3)),
    "CNCG":   (1286, 1303, 2, 17, (16, -3), (-14, 3)),
    "HBNCG":  (1320, 1338, 1, 18, (16, -3), (-14, 3)),
}
fig30 = read("fig30")
for gear, (p_max, p_min, first, n, (a1, b1), (a2, b2)) in FIG30.items():
    teeth = [r for r in fig30 if r["Gear"] == gear]
    teeth = [r for r in teeth if int(r["Serial number of tooth"]) >= first]
    assert len(teeth) == n, (gear, len(teeth), n)
    for i, r in enumerate(teeth):
        tooth = int(r["Serial number of tooth"])
        check(f"Fig 30 {gear} Maximum", "Fig 30", f"{gear} Maximum", int(r["sheet_row"]), tooth, None,
              p_max + i, float(r["Maximum"]), a1 + b1 * u[p_max + i])
        check(f"Fig 30 {gear} Minimum", "Fig 30", f"{gear} Minimum", int(r["sheet_row"]), tooth, None,
              p_min + i, float(r["Minimum"]), a2 + b2 * u[p_min + i])

# ---------------------------------------------------------------- Fig 32 and Fig 33
# column: (stream position of the curve's row 0, step between published rows, a, b)
# Fig 32 publishes every second row of the curve (type I: rows 0, 2, 4 ...; type II: rows 2, 4, 6 ...);
# Fig 33 publishes every row (row 0 has a theoretical value of 0, so it carries no information).
FIG32A = {"SCFGP": (16983, 2, 0.957, 0.110)}
FIG32B = {"EHCFGP": (30182, 2, 0.950, 0.115),
          "ECCFGP": (31439, 2, 0.955, 0.105),
          "EHBCFGP": (32696, 2, 0.962, 0.093)}
FIG33A = {"SCFGP": (59098, 1, 0.945, 0.122)}
FIG33B = {"EHCFGP": (49037, 1, 0.950, 0.113),
          "ECCFGP": (50294, 1, 0.955, 0.096),
          "EHBCFGP": (51551, 1, 0.960, 0.094)}

for fig, tag, theory_col, panel, spec, row0 in (
        ("Fig 32", "fig32a", "it", "θ2 /°", FIG32A, 0),
        ("Fig 32", "fig32b", "it", "θ1 /°", FIG32B, 2),
        ("Fig 33", "fig33a", "Lt", "θ2 /°", FIG33A, 0),
        ("Fig 33", "fig33b", "Lt", "θ1 /°", FIG33B, 0)):
    data = read(tag)
    for col, (start, step, a, b) in spec.items():
        for j, r in enumerate(data):
            theory = float(r[theory_col])
            if theory == 0:
                continue  # Fig 33, theta = 0: theory 0, experimental 0, uninformative
            k = row0 + step * j  # row of the underlying curve (0-based)
            pos = start + k
            check(f"{fig} {col}", fig, col, int(r["sheet_row"]), float(r[panel]), theory, pos,
                  float(r[col]), theory * (a + b * u[pos]))

# ---------------------------------------------------------------- report
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["figure", "series", "sheet_row", "tooth_or_theta", "theoretical", "stream_position",
                "published", "generated", "diff"])
    w.writerows(rows_out)

tot_ok = tot_n = 0
for label, (ok, n, mx) in summary.items():
    print(f"{label}: {ok} of {n} reproduced (max relative difference {mx:.1e})")
    tot_ok += ok
    tot_n += n
print(f"\n{tot_ok} of {tot_n} claimed values reproduced.")
sys.exit(0 if tot_ok == tot_n else 1)
