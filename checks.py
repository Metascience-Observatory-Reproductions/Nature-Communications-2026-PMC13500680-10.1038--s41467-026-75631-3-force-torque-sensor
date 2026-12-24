"""Consistency checks on the Source Data file that do not depend on the recipe in generate.py.

Each numbered observation prints the numbers the README quotes. Needs numpy and scipy.
"""
import csv
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
AXES = ["Fx", "Fy", "Fz", "Mx", "My", "Mz"]
FS = {"Fx": 10, "Fy": 10, "Fz": 10, "Mx": 60, "My": 60, "Mz": 38}   # full scale implied by Fig. S24 (obs. 5)


def rows(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


# ---- Fig. S25/S26 errors and the summaries built on them ---------------------------------------
s25 = rows("figS25_S26_error.csv")
groups = defaultdict(list)
for r in s25:
    groups[(int(r["f (Hz)"]), r["Axis"])].append(float(r["Error(%FS)"]))
e4 = {int(r["Frequency (Hz)"]): {a: float(r[a]) for a in AXES} for r in rows("fig4e_average_amplitude_error.csv")}

print("1. Fig. 4e ('average amplitude error') against the mean absolute 'Error(%FS)' of each S25/S26 group")
eq = sum(round(np.mean(np.abs(v)), 3) == e4[f][a] for (f, a), v in groups.items())
worst = max(abs(np.mean(np.abs(v)) - e4[f][a]) for (f, a), v in groups.items())
print(f"   {eq} of {len(groups)} groups: mean |error| rounded to 3 decimals equals the Fig. 4e value; "
      f"largest unrounded difference {worst:.1e}")

print("2. Figs. S27 and S28 against Fig. 4e")
s27 = rows("figS27_average_amplitude_error.csv")
cols27 = list(s27[0])[1:]
half_up = lambda x: float(Decimal(repr(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
same = sum(half_up(e4[int(r["f (Hz)"])][a]) == float(r[c]) for r in s27 for a, c in zip(AXES, cols27))
print(f"   Fig. S27: {same} of {len(s27) * 6} cells equal the Fig. 4e value rounded half-up to 2 decimals")
s28 = rows("figS28_mean_sd.csv")
for a in AXES:
    v = np.array([e4[f][a] for f in range(1, 41)])
    print(f"   Fig. S28 {a}: published mean {s28[0][a]}, SD {s28[1][a]}; from Fig. 4e mean {v.mean():.3f}, "
          f"SD {v.std(ddof=1):.3f} (n-1)")

print("3. Fig. 4d ('decoupling accuracy') against the number of rows kept per frequency (of 3,000 trials)")
kept = defaultdict(int)
for (f, a), v in groups.items():
    kept[f] += len(v)
acc = {int(r["Frequency (Hz)"]): float(r["Accuracy"]) for r in rows("fig4d_accuracy.csv")}
eqf = [f for f in acc if round(kept[f] / 3000 * 100, 4) == acc[f]]
off = {f: round(acc[f] * 30 - kept[f]) for f in acc if f not in eqf}
print(f"   {len(eqf)} of 40 frequencies: accuracy = rows kept / 3000 exactly; the other {len(off)} differ by "
      f"one trial: {off} (published minus file, in trials)")
force = sum(len(v) for (f, a), v in groups.items() if a in ("Fx", "Fy", "Fz"))
torque = sum(len(v) for (f, a), v in groups.items() if a in ("Mx", "My", "Mz"))
print(f"   rows kept: forces {force:,} of 60,000 = {force / 600:.3f}%; torques {torque:,} of 60,000 = "
      f"{torque / 600:.3f}% (paper: 99.377% and 99.373%)")
sizes = [len(v) for v in groups.values()]
print(f"   group sizes {min(sizes)}-{max(sizes)} rows (Supplementary Table 7: 500 per axis and frequency); "
      f"{sum(sizes):,} rows in all")

print("4. Error values: range within each group")
ratio = [min(np.abs(v)) / max(np.abs(v)) for v in groups.values()]
print(f"   min |error| / max |error| per group: {min(ratio):.3f}-{max(ratio):.3f} (a uniform magnitude on "
      f"[0.5, 1.5) x scale gives 1/3)")
pos = sum(sum(x > 0 for x in v) for v in groups.values())
print(f"   positive errors {pos:,} of {len(s25):,} ({pos / len(s25):.1%}); no error is closer to zero than "
      f"{min(min(np.abs(v)) for v in groups.values())} %FS")

print("5. Fig. S24 'Measured_Load' - 'Applied_Load' against 'Error(%FS)' x full scale / 100")
s24 = rows("figS24_applied_measured.csv")
err = {(int(r["f (Hz)"]), r["Axis"], int(r["Count"])): float(r["Error(%FS)"]) for r in s25}
dev = []
for r in s24:
    e = err[(int(r["f (Hz)"]), r["Axis"], int(r["Count"]))]
    dev.append(float(r["Measured_Load"]) - float(r["Applied_Load"]) - e * FS[r["Axis"]] / 100)
dev = np.abs(dev)
print(f"   {len(s24):,} rows (1, 10, 20, 30, 40 Hz); full scale 10 N (forces), 60 / 60 / 38 mN·m (Mx, My, Mz): "
      f"{np.sum(dev <= 0.001 + 1e-9):,} within 0.001 (both columns are printed to 3 decimals); "
      f"largest deviation {dev.max():.4f}")

# ---- Fig. 5c ------------------------------------------------------------------------------------
c5 = rows("fig5c_source_data.csv")
cols5 = list(c5[0])[2:]
Y = np.array([[float(r[c]) for c in cols5] for r in c5])
n = len(Y)
Z = np.random.RandomState(42).standard_normal(6 * n)
print(f"6. Fig. 5c: correlation of row-to-row changes of each column with changes of seed-42 normal draws "
      f"(44,001-draw stretches k = 0-5, draw = sheet row - 2 + 44,001 k)")
for j, c in enumerate(cols5):
    rr = [np.corrcoef(np.diff(Y[:, j]), np.diff(Z[k * n:(k + 1) * n]))[0, 1] for k in range(6)]
    s = np.polyfit(np.diff(Z[j * n:(j + 1) * n]), np.diff(Y[:, j]), 1)[0]
    print(f"   {c:11s} " + "  ".join(f"k={k}: {x:+.3f}" for k, x in enumerate(rr)) + f"   slope {s:.5f}")

print("7. Fig. 5c: Fx after subtracting 0.00097 x draw (rows 1-9,000, before the first large event)")
fx, z0 = Y[:9000, 0], Z[:9000]
res = fx - 0.00097 * z0
print(f"   SD of row-to-row change: published {np.std(np.diff(fx)) * 1e3:.3f} mN; after subtraction "
      f"{np.std(np.diff(res)) * 1e3:.3f} mN; after subtracting the draw one row later "
      f"{np.std(np.diff(fx[1:] - 0.00097 * z0[:-1])) * 1e3:.3f} mN")
print(f"   residual range {res.min() * 1e3:.2f} to {res.max() * 1e3:.2f} mN; the rounding step is 0.1 mN")

print("8. Fig. 5c moment columns: values repeated at one magnitude")
for j, c in enumerate(cols5[3:], start=3):
    v, cnt = np.unique(np.abs(Y[:, j]), return_counts=True)
    top = v[np.argmax(cnt)]
    print(f"   {c}: {np.sum(Y[:, j] == top):,} cells at +{top}, {np.sum(Y[:, j] == -top):,} at -{top} "
          f"(of {n:,}); next most common magnitude occurs {np.sort(cnt)[-2]} times")

print("9. Supplementary Fig. S42 ('filtered') against a zero-phase Butterworth low-pass of the Fig. 5c Fx column")
s42 = np.array([float(r["Fx (N)"]) for r in rows("figS42_filtered_fx.csv")])
b, a = signal.butter(4, 50 / 500)
fl = signal.filtfilt(b, a, Y[:, 0])
d = np.abs(fl - s42)
print(f"   4th-order, 50 Hz cut-off, filtfilt: RMS difference {np.sqrt(np.mean(d ** 2)):.1e} N, "
      f"{np.mean(d < 1e-5):.1%} of rows within 1e-5 N (the published Fx values are 4-decimal)")

# ---- Fig. 6d ------------------------------------------------------------------------------------
c6 = rows("fig6d_source_data.csv")
cols6 = list(c6[0])[2:]
Y6 = np.array([[float(r[c]) for c in cols6] for r in c6])
m = len(Y6)
Z6 = np.random.RandomState(42).standard_normal(400 * m)
print(f"10. Fig. 6d (stair descent, {m} rows at 100 Hz): the same test with 901-draw seed-42 stretches")
for j, c in enumerate(cols6):
    rr = [np.corrcoef(np.diff(Y6[:, j]), np.diff(Z6[k * m:(k + 1) * m]))[0, 1] for k in range(400)]
    s = np.polyfit(np.diff(Z6[j * m:(j + 1) * m]), np.diff(Y6[:, j]), 1)[0]
    print(f"   {c:11s} stretch k={j}: r = {rr[j]:+.3f} (slope {s:.4f}); largest |r| over the other 399 "
          f"stretches {max(abs(x) for k, x in enumerate(rr) if k != j):.3f}")

print("11. Fig. 5c figure comparison (make_overlays.py)")
fc = HERE / "figure_comparison.csv"
if fc.exists():
    for r in rows("figure_comparison.csv"):
        print("   " + "; ".join(f"{k}: {v}" for k, v in r.items()))
else:
    print("   run make_overlays.py first")
