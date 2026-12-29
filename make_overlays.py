"""Compare the Fig. 5c force panel of the article PDF with the Source Data "Fig. 5c" Fx column.

Reads sources/10.1038--s41467-026-75631-3.pdf (page 7, a vector figure), fig5c_source_data.csv and
compare.csv (run replay.py first). The Fx trace is the light-blue path of the upper panel of
Fig. 5c. Axis calibration comes from the panel's own tick marks and tick labels (time 0-40 s,
force 0-6 N). Each path vertex is mapped to the sheet row with t = row time and compared with the
file's Fx value at that row.

Writes
  figure_comparison.csv                 the counts (printed by checks.py)
  overlays/figure_5c_replot.png         committed: the file's values and the plotted vertices,
                                        no published pixels (the article is CC BY-NC-ND 4.0)
  sources/overlays_local/figure_5c_overlay.png   local only: the published panel with the file's
                                        values drawn on top
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-026-75631-3.pdf"
FX_RGB = (0.075, 0.624, 1.0)          # Fx line colour in the force panel (legend "Fx")
PANEL = fitz.Rect(60, 330, 300, 462)  # Fig. 5c plots, page 7 (points)

page = fitz.open(PDF)[6]
words = page.get_text("words")
lines = [it for g in page.get_drawings() for it in g["items"] if it[0] == "l"]

# --- calibration from tick labels and tick marks ---------------------------------------------
# x: labels 0, 10, 20, 30, 40 under the lower panel; tick marks are short vertical lines above them
xt = []
for w in words:
    if w[4] in ("0", "10", "20", "30", "40") and 449 < w[1] < 452 and 80 < w[0] < 280:
        cx = (w[0] + w[2]) / 2
        cand = [l[1].x for l in lines if abs(l[1].x - l[2].x) < 0.01 and 1.5 < abs(l[1].y - l[2].y) < 2.5
                and 440 < l[1].y < 444 and abs(l[1].x - cx) < 3]
        xt.append((float(w[4]), min(cand, key=lambda x: abs(x - cx))))
# y: labels 0, 2, 4, 6 left of the force panel; tick marks are short horizontal lines at x = 87.75
yt = []
for w in words:
    if w[4] in ("0", "2", "4", "6") and 80 < w[0] < 82 and 335 < w[1] < 380:
        cy = (w[1] + w[3]) / 2
        cand = [l[1].y for l in lines if abs(l[1].y - l[2].y) < 0.01 and abs(l[1].x - 87.75) < 0.02
                and 1.5 < abs(l[2].x - l[1].x) < 2.5 and abs(l[1].y - cy) < 3]
        yt.append((float(w[4]), min(cand, key=lambda y: abs(y - cy))))
xt, yt = np.array(sorted(xt)), np.array(sorted(yt))
ax_, bx_ = np.polyfit(xt[:, 1], xt[:, 0], 1)   # seconds per point, offset
ay_, by_ = np.polyfit(yt[:, 1], yt[:, 0], 1)   # newtons per point, offset
print(f"x ticks (s, pt): {xt.tolist()}\ny ticks (N, pt): {yt.tolist()}")
to_t = lambda x: ax_ * x + bx_
to_F = lambda y: ay_ * y + by_
to_x = lambda t: (t - bx_) / ax_
to_y = lambda F: (F - by_) / ay_

# --- plotted Fx vertices -----------------------------------------------------------------------
pts = []
for g in page.get_drawings():
    col = tuple(round(c, 3) for c in (g.get("color") or (0, 0, 0)))
    if col == FX_RGB and g["rect"].y0 > 370 and g["rect"].x1 < 300:
        for it in g["items"]:
            if it[0] == "l":
                pts += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
pts = np.array(pts)
pts = pts[np.r_[True, np.any(np.diff(pts, axis=0) != 0, axis=1)]]   # drop repeated joints
vt, vF = to_t(pts[:, 0]), to_F(pts[:, 1])

# --- the file ----------------------------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "fig5c_source_data.csv", encoding="utf-8")))
t = np.array([float(r["t (s)"]) for r in rows])
fx = np.array([float(r["Fx (N)"]) for r in rows])
cmp_ = [r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")) if r["sheet"] == "Fig. 5c"]
repro = np.zeros(len(rows), bool)
for r in cmp_:
    i = int(r["cell"][1:]) - 2
    repro[i] = round(float(r["generated"]), 4) == float(r["published"])

# The tick marks fix time to about 0.002 pt (0.4 ms) and one row is 0.0045 pt, so each vertex is
# compared with the rows within 1 ms of its tick-calibrated time; the matching row is kept.
TOL = 0.0002                                       # N; 0.0014 pt, the PDF stores coordinates to ~0.001 pt
near = np.round(vt * 1000).astype(int)
cand = np.clip(near[:, None] + np.array([-1, 0, 1]), 0, len(fx) - 1)
d3 = np.abs(fx[cand] - vF[:, None])
pick = np.argmin(d3 + 1e-9 * np.abs(np.array([-1, 0, 1])), axis=1)
row = cand[np.arange(len(vF)), pick]
dF = d3[np.arange(len(vF)), pick]
ok = dF <= TOL
shift_ms = np.median(vt[ok] * 1000 - row[ok])       # where the matched samples sit relative to the ticks
alone = np.sum(np.sum(d3 <= TOL, axis=1) == 1)       # vertices with exactly one matching row of the three
n_rows_plotted = len(np.unique(row))
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["panel", "plotted vertices", "vertices equal to the file value within 1 ms (+-0.0002 N)",
                "of which only one of the three rows matches", "largest |difference| (N)",
                "median offset of the matched row from the tick time (ms)", "sheet rows plotted",
                "of which reproduced by replay.py"])
    w.writerow(["Fig. 5c force panel, Fx", len(vF), int(ok.sum()), int(alone), f"{dF.max():.6f}", f"{shift_ms:.2f}",
                n_rows_plotted, int(repro[np.unique(row)].sum())])
print(f"Fig. 5c Fx: {ok.sum():,} of {len(vF):,} plotted vertices equal the file's Fx within 1 ms "
      f"(largest difference {dF.max():.6f} N; median offset {shift_ms:.2f} ms); {n_rows_plotted:,} rows plotted, "
      f"{repro[np.unique(row)].sum():,} of them reproduced")

# --- committed replot (no published pixels) ------------------------------------------------------
title = (f"Fig. 5c force panel, Fx: {ok.sum():,} of {len(vF):,} plotted vertices equal a Source Data value "
         f"(+-{TOL} N, +-1 ms)")
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.2, 1]})
for k, ax in enumerate(axs):
    ax.plot(t, fx, color="tab:blue", lw=0.5, label="Source Data Fx, all rows")
    ax.plot(t[repro], fx[repro], ".", color="red", ms=1.6 if k else 0.8, label="cells replay.py reproduces")
    ax.plot(vt, vF, "+", color="black", ms=3 if k else 2, mew=0.5, label="vertices of the published Fx path")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("ΔF (N)")
axs[0].set_xlim(0, 44)
axs[0].set_ylim(-1, 6.5)
axs[0].set_title("as in the figure (0-6 N)", fontsize=9)
axs[1].set_xlim(8.7, 9.3)
axs[1].set_ylim(-0.004, 0.004)
axs[1].set_title("same data, 8.7-9.3 s and +-4 mN", fontsize=9)
axs[1].legend(loc="upper right", fontsize=7, markerscale=3)
fig.suptitle(title + " - replotted from the Source Data file", fontsize=10)
fig.tight_layout()
(HERE / "overlays").mkdir(exist_ok=True)
fig.savefig(HERE / "overlays" / "figure_5c_replot.png", dpi=110)
plt.close(fig)

# --- local overlay on the published panel (not committed: CC BY-NC-ND) ------------------------
local = HERE / "sources" / "overlays_local"
local.mkdir(parents=True, exist_ok=True)
zoom = 6
pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=PANEL)
img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
ext = [PANEL.x0, PANEL.x1, PANEL.y1, PANEL.y0]
fig, axs = plt.subplots(1, 2, figsize=(14, 4.4))
for k, ax in enumerate(axs):
    ax.imshow(img, extent=ext)
    ax.set_xlim(PANEL.x0, PANEL.x1)
    ax.set_ylim(PANEL.y1, PANEL.y0)
    ax.axis("off")
axs[0].set_title("Fig. 5c as published", fontsize=9)
axs[1].plot(to_x(t[~repro]), to_y(fx[~repro]), ".", color="tab:blue", ms=0.4, label="file Fx, other rows")
axs[1].plot(to_x(t[repro]), to_y(fx[repro]), ".", color="red", ms=0.4, label="file Fx, reproduced cells")
axs[1].legend(loc="upper right", fontsize=7, markerscale=10)
axs[1].set_title(title, fontsize=8)
fig.tight_layout()
fig.savefig(local / "figure_5c_overlay.png", dpi=110)
plt.close(fig)
