"""Transcribe the Source Data sheets used here from the journal's Source Data file.

Reads sources/41467_2026_75631_MOESM8_ESM.xlsx (the article's "Source Data" file, downloaded
from the PMC Open Access bucket; not redistributed here) and writes the CSV files in this
repository. Values are written as stored in the workbook (Python repr of the cell value).
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "41467_2026_75631_MOESM8_ESM.xlsx", read_only=True)


def sheet(name, out, header_row=1, columns=None, add_row=True):
    rows = list(wb[name].iter_rows(values_only=True))
    head = [h for h in rows[header_row - 1] if h is not None]
    keep = list(range(len(head))) if columns is None else columns
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow((["sheet_row"] if add_row else []) + [head[i] for i in keep])
        for r_i, r in enumerate(rows[header_row:], start=header_row + 1):
            if all(v is None for v in r[:len(head)]):
                continue
            w.writerow(([r_i] if add_row else []) + ["" if r[i] is None else repr(r[i]) if isinstance(r[i], float) else r[i] for i in keep])
    print(f"{out}: sheet '{name}'")


sheet("Fig. 5c", "fig5c_source_data.csv")
sheet("Fig. S25 and Fig. S26", "figS25_S26_error.csv")
sheet("Fig. 4d", "fig4d_accuracy.csv", add_row=False)
sheet("Fig. 4e", "fig4e_average_amplitude_error.csv", add_row=False)
sheet("Fig. S27", "figS27_average_amplitude_error.csv", add_row=False)
sheet("Fig. S24", "figS24_applied_measured.csv")
sheet("Fig. S42", "figS42_filtered_fx.csv", header_row=2, columns=[0, 1])
sheet("Fig. 6d", "fig6d_source_data.csv")

# Fig. S28: two labelled rows (mean and SD across 1-40 Hz), axis names in row 3
rows = list(wb["Fig. S28"].iter_rows(values_only=True))
with open(HERE / "figS28_mean_sd.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["statistic"] + list(rows[2][1:]))
    for r in rows[:2]:
        w.writerow([r[0]] + [repr(v) for v in r[1:]])
print("figS28_mean_sd.csv: sheet 'Fig. S28'")
