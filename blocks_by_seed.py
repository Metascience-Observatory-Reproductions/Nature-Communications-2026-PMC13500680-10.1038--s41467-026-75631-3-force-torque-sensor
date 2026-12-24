"""Print the README's "Blocks by seed" table from generate.py and compare.csv."""
import csv
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
g = runpy.run_path(str(HERE / "generate.py"))
cmp_ = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
ok = lambda r: round(float(r["generated"]), 4) == float(r["published"])
s25 = [r for r in cmp_ if r["sheet"] != "Fig. 5c"]
fx = [r for r in cmp_ if r["sheet"] == "Fig. 5c"]

words = 0
for f in range(1, 41):
    for k in range(6):
        words += g["GROUPS"][f][k][2] + 3 * g["GROUPS"][f][k][1]
ranges = []
for start, n, a, b in sorted(g["FX_BLOCKS"]):
    if ranges and start <= ranges[-1][1] + 1:
        ranges[-1][1] = max(ranges[-1][1], start + n - 1)
    else:
        ranges.append([start, start + n - 1])
print("| seed | generator | blocks | cells reproduced | draws used (0-based) | where |")
print("|---|---|---|---|---|---|")
print(f"| 42 | NumPy `random_sample` + `choice` | 240 groups | {sum(map(ok, s25)):,} of {len(s25):,} | "
      f"32-bit words 0-{words - 1:,} (draws between groups not identified) | Fig. S25/S26 sheet, `Error(%FS)`, "
      f"{s25[0]['cell']}:{s25[-1]['cell']} |")
print(f"| 42 | NumPy `standard_normal` | {len(g['FX_BLOCKS'])} | {sum(map(ok, fx)):,} of {len(fx):,} | "
      f"{len(ranges)} runs from {ranges[0][0]:,} to {ranges[-1][1]:,} | Fig. 5c sheet, `Fx (N)`, "
      f"B{ranges[0][0] + 2}:B{ranges[-1][1] + 2} (draw = row - 2) |")
print(f"| **total** | | {240 + len(g['FX_BLOCKS'])} | {sum(map(ok, cmp_)):,} of {len(cmp_):,} | | |")
