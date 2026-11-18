# Reproducing data in "Screw analysis and experimental study of spatial noncircular gear compound transmission" with a random number generator

**Summary**

- **7,023 values** in the paper's supplementary spreadsheet (S1 Data) are reproduced to 15 significant digits by one seeded stream, MATLAB's default generator (`rng('default')`, seed 5489): 428 of the 432 cells of Fig 30 ("Maximum and minimum of tooth surface error of each tooth") and 6,595 values in the "experimental" curves of Fig 32 (transmission ratio, 2,199) and Fig 33 (axial displacement, 4,396).
- The recipe is simple. Fig 30 values are uniform draws in a fixed interval (`19 - 3*rand`, `-16 + 3*rand`, and `16 - 3*rand`, `-14 + 3*rand`). Each "experimental" value in Fig 32 and Fig 33 is the published "theoretical" value of the same row times `(a + b*rand)`, for example `0.945 + 0.122*rand`.
- The paper presents these as measurements ("the measured curves are consistent with the theoretical curves") and does not say that any value was generated.
- The four "maximum error" values of Table 9 equal the upper end of the factor range minus one (6.7%, 6.3%, 5.1%, 5.4%); two of the four in Table 8 do too.

## Paper

Yu Y., Lin C. "Screw analysis and experimental study of spatial noncircular gear compound
transmission." *PLOS ONE* 2022; 17(9): e0274575, published 30 September 2022.
[doi:10.1371/journal.pone.0274575](https://doi.org/10.1371/journal.pone.0274575) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC9524653).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The supplementary file S1 Data (`pone.0274575.s001.xlsx`, sheets Fig 4 to Fig 33) holds the data behind the paper's figures. The Data Availability statement says "All relevant data are within the article and its Supporting Information files." Three sheets matter here:

- **Fig 30**, caption "Maximum and minimum of tooth surface error of each tooth.": 8 gears (SCG, HNCG, CNCG, HBNCG with 18 teeth; SCFG, EHCFG, ECCFG, EHBCFG with 36), a Maximum and a Minimum per tooth. The text says "Then the tooth surface errors of all teeth of each gear were analyzed, and the maximum and minimum were obtained, as shown in Fig 30 and Table 6."
- **Fig 32** and **Fig 33**, captions "Comparison between theoretical and experimental transmission ratios." and "Comparison between theoretical and experimental axial displacements.": for each of four gear pairs (SCFGP = type I; EHCFGP, ECCFGP, EHBCFGP = type II), a theoretical column (`it`, `Lt`) and an experimental column. The text says "The input and output speeds were measured by the speed sensor, so that the transmission ratio can be calculated. The axial displacement of the driven gear was measured by a laser displacement sensor."

The values are transcribed into `PMC9524653-fig30.csv`, `-fig32a.csv`, `-fig32b.csv`, `-fig33a.csv`, `-fig33b.csv` (a = type I, b = type II).

## Finding

```matlab
rng('default');                 % Mersenne Twister, seed 5489
u = rand(59727, 1);             % one stream; each block below is a slice of it

% Fig 30, SCFG teeth 1-36: Maximum, then Minimum (the other gears follow, see the table)
mx = 19 - 3*u(929:964);         mn = -16 + 3*u(965:1000);

% Fig 33, SCFGP: "experimental" = theoretical curve times a per-row factor
Le = Lt .* (0.945 + 0.122*u(59099:59727));
```

| Where | stream positions (0-based) | rule |
|---|---|---|
| Fig 30, face gears SCFG, EHCFG, ECCFG, EHBCFG (Maximum, then Minimum, gear after gear) | 928 to 1213 | `19 - 3u`; `-16 + 3u` |
| Fig 30, SCG, HNCG, CNCG, HBNCG | 1214 to 1355 | `16 - 3u`; `-14 + 3u` |
| Fig 32 SCFGP | 16983 to 17611, every 2nd | `it*(0.957 + 0.110u)` |
| Fig 32 EHCFGP, ECCFGP, EHBCFGP | 30182 to 33952 (three blocks of 1257), every 2nd | `it*(0.950 + 0.115u)`, `(0.955 + 0.105u)`, `(0.962 + 0.093u)` |
| Fig 33 EHCFGP, ECCFGP, EHBCFGP | 49037 to 52807 (three blocks of 1257) | `Lt*(0.950 + 0.113u)`, `(0.955 + 0.096u)`, `(0.960 + 0.094u)` |
| Fig 33 SCFGP | 59098 to 59726 | `Lt*(0.945 + 0.122u)` |

- **Ranges.** Fig 30 maxima lie in 16 to 19 (face gears) or 13 to 16, minima in -16 to -13 or -14 to -11. The experimental/theoretical ratios of Fig 32 and Fig 33 fill `[a, a+b]` of their rule.
- **Fig 30 teeth.** For ECCFG and CNCG the draws start at tooth 2 (35 and 17 draws per column). Tooth 1 of those two gears has 1-decimal values (15.4 / -14.7 and 14.2 / -11.2), which the text quotes as the tooth-1# measurement ranges (check 2).
- **Fig 32 and Fig 33 rows.** The theoretical columns are used as published. Fig 32 holds every second row of the Fig 33 curve (same angles, check 6), and its draws sit in blocks as long as the Fig 33 curve (1257 and 629 rows). Rows with theoretical value 0 are not counted.
- **What the paper says.** Nothing in the text, captions or Data Availability statement says that any of these values was generated or simulated.

Run `python replay.py`; it ends with

```
7023 of 7023 claimed values reproduced.
```

`octave --no-gui --quiet replay.m` prints `7023 of 7023 claimed values reproduced in MATLAB/Octave.` A value counts as reproduced when it differs from the generated one by at most 1e-12 times its size; the largest difference is 8.9e-15 times its size.

## Published vs generated values

Shown to the printed 15 digits (Fig 30) or 8 significant digits (Fig 32, 33). All 7,023 rows, with full precision and stream positions, are in `compare.csv`.

**Fig 30** (selected teeth of four gears; "not drawn" = tooth 1 of ECCFG and CNCG, not claimed):

<table>
<tr><th rowspan="2">Gear</th><th rowspan="2">Tooth</th><th colspan="2">Maximum</th><th colspan="2">Minimum</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>SCFG</td><td>1</td><td>17.7269956491229</td><td>17.7269956491229</td><td>-15.0224991137103</td><td>-15.0224991137103</td></tr>
<tr><td>SCFG</td><td>36</td><td>17.4248645057122</td><td>17.4248645057122</td><td>-13.399750309002</td><td>-13.399750309002</td></tr>
<tr><td>ECCFG</td><td>1</td><td>15.4</td><td>not drawn</td><td>-14.7</td><td>not drawn</td></tr>
<tr><td>ECCFG</td><td>2</td><td>16.0350932130601</td><td>16.0350932130601</td><td>-14.8654415888493</td><td>-14.8654415888493</td></tr>
<tr><td>SCG</td><td>1</td><td>13.5665473446991</td><td>13.5665473446991</td><td>-13.8577956139125</td><td>-13.8577956139125</td></tr>
<tr><td>SCG</td><td>18</td><td>14.8029400928963</td><td>14.8029400928963</td><td>-11.5988837229467</td><td>-11.5988837229467</td></tr>
<tr><td>CNCG</td><td>1</td><td>14.2</td><td>not drawn</td><td>-11.2</td><td>not drawn</td></tr>
<tr><td>CNCG</td><td>2</td><td>14.061094127948</td><td>14.061094127948</td><td>-11.5671499032852</td><td>-11.5671499032852</td></tr>
</table>

**Fig 33**, type II (axial displacement; first and last nonzero row; type I is in `compare.csv`):

<table>
<tr><th rowspan="2">θ1 /°</th><th rowspan="2">Lt</th><th colspan="2">EHCFGP</th><th colspan="2">ECCFGP</th><th colspan="2">EHBCFGP</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>0.29595369</td><td>-7.1380894e-05</td><td>-7.1945182e-05</td><td>-7.1945182e-05</td><td>-6.8398509e-05</td><td>-6.8398509e-05</td><td>-7.0709239e-05</td><td>-7.0709239e-05</td></tr>
<tr><td>359.81146</td><td>-2.8970032e-05</td><td>-2.8093866e-05</td><td>-2.8093866e-05</td><td>-2.8942046e-05</td><td>-2.8942046e-05</td><td>-3.0325705e-05</td><td>-3.0325705e-05</td></tr>
</table>

**Fig 32**, type II (transmission ratio; first and last published row):

<table>
<tr><th rowspan="2">θ1 /°</th><th rowspan="2">it</th><th colspan="2">EHCFGP</th><th colspan="2">ECCFGP</th><th colspan="2">EHBCFGP</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>0.59189475</td><td>1.9361227</td><td>1.8431704</td><td>1.8431704</td><td>2.0397193</td><td>2.0397193</td><td>2.0128316</td><td>2.0128316</td></tr>
<tr><td>359.81146</td><td>1.9359741</td><td>1.9976799</td><td>1.9976799</td><td>1.9532858</td><td>1.9532858</td><td>1.9944274</td><td>1.9944274</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Precision.** 428 of the 432 Fig 30 cells have 15 significant digits; the other four are tooth 1 of ECCFG and CNCG.
2. **Tooth-1 values and the text.** The text says "for tooth 1# of ECCFG, the variation ranges of the errors of the left and right tooth surface are –14.7μm~15.4μm and –15.6μm~17.9μm, respectively" and gives –11.2μm~14.2μm for the right surface of CNCG. The sheet's tooth-1 cells of ECCFG (15.4, -14.7) and CNCG (14.2, -11.2) are those numbers, and they are the only cells Fig 30 does not reproduce.
3. **Table 6.** Only 7 of its 16 values equal the extreme (rounded to 0.1 μm) of the corresponding Fig 30 columns. Five lie beyond the limits the generated values cannot pass: maxima 19.2 (ECCFG) and 19.1 (EHBCFG), minima -16.1 (EHCFG), -16.3 (ECCFG) and -16.2 (EHBCFG).
4. **No row-to-row structure.** The theoretical curves are smooth, but the experimental/theoretical factor of adjacent rows is uncorrelated (lag-1 autocorrelation between -0.042 and +0.069 over the eight columns).
5. **Tables 8 and 9.** Eq 54/55 define the error as `|experimental - theoretical| / theoretical x 100%`. Its maximum over Fig 33 is 6.70%, 6.30%, 5.10%, 5.39% for SCFGP, EHCFGP, ECCFGP, EHBCFGP, equal to Table 9 (6.7, 6.3, 5.1, 5.4%) in 4 of 4. Over Fig 32 it is 6.67%, 6.50%, 5.99%, 5.50%, against Table 8 (6.8, 6.5, 5.7, 5.5%): 2 of 4 equal.
6. **Fig 32 and Fig 33 share angles.** All 315 and 628 angles of Fig 32 are rows 0, 2, 4, ... (type I) and 2, 4, 6, ... (type II) of the Fig 33 curve.
7. **Stream layout.** 7,023 distinct positions between 928 and 59726, none used twice.

## Technical notes

- NumPy's `RandomState(5489).random_sample()` returns the same doubles as MATLAB's `rand` after `rng('default')`; each double uses two 32-bit words. `replay.py` draws once and slices; positions are 0-based (MATLAB index = position + 1). Octave starts from the saved state `mt19937_seed5489_state.txt`.
- The detector tests contiguous runs and finds nothing in the Fig 32 ratio columns (`screen/fig32_derived.screen.json`); their every-second-draw pattern came from a correlation search.

## Not explained

- **Stream gaps.** Positions 0 to 927, 1356 to 16982, 17612 to 30181, 33953 to 49036 and 52808 to 59097 (928, 15,627, 12,570, 15,084 and 6,290 draws) match no published column. Arithmetic only: 12,570 = 10 x 1257, 15,084 = 12 x 1257, 6,290 = 10 x 629, the row counts of the Fig 33 curves; this may be coincidence.
- **Table 6, and two cells of Table 8** (6.8% for SCFGP, 5.7% for ECCFGP) are not equal to values recomputed from the sheets (checks 3 and 5).
- **Fig 27** (measured tooth-surface curves, x, y, z, 3 decimals) matched nothing in the original screen, but noise multiplied onto a smooth curve would not show without the underlying curve, so it is not excluded. **Fig 29** has no data in S1 Data.
- Whether the experimental curves contain any measured component is not known.

## Open checks

- An earlier version of the work (thesis, conference paper) by the same authors was not searched for.
- The original instrument output (gear-tester report, sensor records) is not public; comparing with it would settle what was measured.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14). The screen reported the Fig 30 block; Fig 32 and Fig 33 were found afterwards by a targeted search.
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a well-known
seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably
used that language), so you do not need to trust any detection tool: run them and compare the
output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `19 + -3 * np.random.random_sample(964)` | `rng('default')`, then `19 + -3 * rand(964, 1)` | 928–963 | 36 of 36 |
| F1B2 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-16 + 3 * np.random.random_sample(1000)` | `rng('default')`, then `-16 + 3 * rand(1000, 1)` | 964–999 | 36 of 36 |
| F1B3 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `19 + -3 * np.random.random_sample(1036)` | `rng('default')`, then `19 + -3 * rand(1036, 1)` | 1000–1035 | 36 of 36 |
| F1B4 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-16 + 3 * np.random.random_sample(1072)` | `rng('default')`, then `-16 + 3 * rand(1072, 1)` | 1036–1071 | 36 of 36 |
| F1B5 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `19 + -3 * np.random.random_sample(1178)` | `rng('default')`, then `19 + -3 * rand(1178, 1)` | 1142–1177 | 36 of 36 |
| F1B6 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-16 + 3 * np.random.random_sample(1214)` | `rng('default')`, then `-16 + 3 * rand(1214, 1)` | 1178–1213 | 36 of 36 |
| F1B7 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `19 + -3 * np.random.random_sample(1107)` | `rng('default')`, then `19 + -3 * rand(1107, 1)` | 1072–1106 | 35 of 35 |
| F1B8 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-16 + 3 * np.random.random_sample(1142)` | `rng('default')`, then `-16 + 3 * rand(1142, 1)` | 1107–1141 | 35 of 35 |
| F1B9 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `16 + -3 * np.random.random_sample(1232)` | `rng('default')`, then `16 + -3 * rand(1232, 1)` | 1214–1231 | 18 of 18 |
| F1B10 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-14 + 3 * np.random.random_sample(1250)` | `rng('default')`, then `-14 + 3 * rand(1250, 1)` | 1232–1249 | 18 of 18 |
| F1B11 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `16 + -3 * np.random.random_sample(1268)` | `rng('default')`, then `16 + -3 * rand(1268, 1)` | 1250–1267 | 18 of 18 |
| F1B12 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-14 + 3 * np.random.random_sample(1286)` | `rng('default')`, then `-14 + 3 * rand(1286, 1)` | 1268–1285 | 18 of 18 |
| F1B13 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `16 + -3 * np.random.random_sample(1338)` | `rng('default')`, then `16 + -3 * rand(1338, 1)` | 1320–1337 | 18 of 18 |
| F1B14 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-14 + 3 * np.random.random_sample(1356)` | `rng('default')`, then `-14 + 3 * rand(1356, 1)` | 1338–1355 | 18 of 18 |
| F1B15 | pone.0274575.s001.xlsx [Fig 30], column 'Maximum' | `np.random.seed(5489)`, then `16 + -3 * np.random.random_sample(1303)` | `rng('default')`, then `16 + -3 * rand(1303, 1)` | 1286–1302 | 17 of 17 |
| F1B16 | pone.0274575.s001.xlsx [Fig 30], column 'Minimum' | `np.random.seed(5489)`, then `-14 + 3 * np.random.random_sample(1320)` | `rng('default')`, then `-14 + 3 * rand(1320, 1)` | 1303–1319 | 17 of 17 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC9524653-fig30.csv`, `PMC9524653-fig32a.csv`, `-fig32b.csv`, `-fig33a.csv`, `-fig33b.csv` | published values transcribed from S1 Data |
| `replay.py` | NumPy replay of all 7,023 values; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | consistency checks that need no generator |
| `compare.csv` | published, generated and difference for every cell |
| `transcribe.py` | how the CSVs were made from the workbook (needs `openpyxl`, `sources/`) |
| `screen/` | detector output on the Fig 32 ratio columns; the original screen's run metadata |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "National Natural Science Foundation of China (No.51675060). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
