#!/usr/bin/env python3
"""Appendix figure (paper/fig_equivalence.pdf): 90% intervals of the Harbor-minus-comparison difference
for the 65 passing success-proportion experiments with run spread (analysis/out/equivalence.csv, from parity.py)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
rows = [r for r in csv.DictReader((ROOT / "analysis" / "out" / "equivalence.csv").open())
        if r["overlap"] == "True" and float(r["half90"]) > 0]
rows.sort(key=lambda r: abs(float(r["diff"])) + float(r["half90"]))
assert len(rows) == 65

plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "axes.linewidth": 0.6, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(7.0, 2.0))
for t, c in ((10, "#F3F3F3"), (5, "#E2ECF6"), (2, "#C7DAEE")):
    ax.axhspan(-t, t, color=c, lw=0, zorder=0)
    ax.text(len(rows) + 0.3, t, f"$\\pm${t}", fontsize=6.5, va="center", color="0.35")
for i, r in enumerate(rows):
    d, h = float(r["diff"]), float(r["half90"])
    c = "#2F5F98" if abs(d) + h < 5 else "#B5462E"
    ax.plot([i, i], [d - h, d + h], color=c, lw=1.0, solid_capstyle="butt")
    ax.plot([i], [d], "o", ms=2, color=c)
ax.axhline(0, color="0.5", lw=0.5)
ax.set_xlim(-1, len(rows) + 2.5); ax.set_ylim(-22, 22)
ax.set_xticks([]); ax.set_xlabel("65 passing experiments, sorted by the largest difference their interval allows")
ax.set_ylabel("Harbor $-$ comparison\n(points, 90% interval)")
ax.spines[["top", "right", "bottom"]].set_visible(False)
n_out = sum(abs(float(r["diff"])) + float(r["half90"]) > 22 for r in rows)
assert n_out == 1
ax.text(len(rows) - 2, 21, "last interval clipped (half-width 37 points)", ha="right", va="top", fontsize=6.5, color="0.35")
ax.text(1, 19, "blue: interval within $\\pm$5 points (34)", fontsize=6.5, color="#2F5F98", va="top")
ax.text(1, 15, "red: not (31)", fontsize=6.5, color="#B5462E", va="top")
fig.tight_layout(pad=0.2)
fig.savefig(ROOT / "paper" / "fig_equivalence.pdf")
