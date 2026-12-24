"""Regenerate the reproduced Source Data values and compare them with the published file.

Runs generate.py (plain NumPy, legacy RandomState seeded with 42) and compares its output with
the transcribed sheets:
  figS25_S26_error.csv   sheet "Fig. S25 and Fig. S26", column "Error(%FS)", every row
  fig5c_source_data.csv  sheet "Fig. 5c", column "Fx (N)", the 40 stretches the screen matched

Writes compare.csv (published, generated, diff = published - generated) and exits non-zero if any
"Error(%FS)" cell differs from round(generated, 4), or if any Fig. 5c cell in the 40 stretches is
further than one unit of the last printed digit (0.0001 N) from the generated value.
"""
import csv
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
g = runpy.run_path(str(HERE / "generate.py"))
errors, fx_values = g["errors"], g["fx_values"]

out = []
# --- Fig. S25 and Fig. S26: Error(%FS), 4 decimals ---------------------------------------------
pub = list(csv.DictReader(open(HERE / "figS25_S26_error.csv", encoding="utf-8")))
assert len(pub) == len(errors), (len(pub), len(errors))
s25_ok = 0
for r, (f, axis, count, gen) in zip(pub, errors):
    assert (int(r["f (Hz)"]), r["Axis"], int(r["Count"])) == (f, axis, count), (r, f, axis, count)
    p = float(r["Error(%FS)"])
    s25_ok += round(gen, 4) == p
    d = p - gen
    out.append({"sheet": "Fig. S25 and Fig. S26", "cell": f"D{r['sheet_row']}", "f (Hz)": f, "Axis": axis,
                "Count": count, "published": r["Error(%FS)"], "generated": repr(gen),
                "diff": "0" if d == 0 else f"{d:.2e}"})

# --- Fig. 5c: Fx (N), 4 decimals ---------------------------------------------------------------
rows = {int(r["sheet_row"]): r for r in csv.DictReader(open(HERE / "fig5c_source_data.csv", encoding="utf-8"))}
fx_ok = fx_near = fx_far = 0
for row, gen in fx_values:
    p = float(rows[row]["Fx (N)"])
    miss = abs(p - gen)
    if round(gen, 4) == p:
        fx_ok += 1
    elif miss <= 0.00015:      # within one unit of the last printed digit
        fx_near += 1
    else:
        fx_far += 1
    d = p - gen
    out.append({"sheet": "Fig. 5c", "cell": f"B{row}", "f (Hz)": "", "Axis": "Fx", "Count": "",
                "published": rows[row]["Fx (N)"], "generated": repr(gen), "diff": "0" if d == 0 else f"{d:.2e}"})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, list(out[0]))
    w.writeheader()
    w.writerows(out)

n25, nfx = len(errors), len(fx_values)
print(f'Fig. S25/S26 "Error(%FS)": {s25_ok:,} of {n25:,} cells reproduced (240 groups, 40 frequencies x 6 axes)')
print(f'Fig. 5c "Fx (N)", 40 stretches: {fx_ok:,} of {nfx:,} cells reproduced; '
      f'{fx_near:,} more within one unit of the last digit; {fx_far} further off')
print(f"{s25_ok + fx_ok:,} of {n25 + fx_ok:,} cells reported as reproduced equal the published value; "
      f"{fx_near:,} Fig. 5c cells within 0.0001 N are not counted.")
sys.exit(0 if (s25_ok == n25 and fx_far == 0) else 1)
