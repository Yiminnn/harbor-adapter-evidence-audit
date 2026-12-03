#!/usr/bin/env python3
"""Figure 1 (paper/fig_parity.pdf).

(a) Probability that Harbor's range-overlap test passes, vs the true difference between
    the two sides in run-to-run SDs (normal runs, common SD, n runs per side; Monte Carlo, 1e5 draws per point,
    seed 20261202). Corpus fact annotated from analysis/out/parity_numbers.txt.
(b) VitaBench reference coverage per domain (accepted at least once / none), from the
    oracle files at PR #100 @258d118 (analysis/vitabench_oracle.py).
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))


def pass_prob(n, d, draws, rng):
    a = rng.standard_normal((draws, n))
    b = rng.standard_normal((draws, n)) + d
    return np.mean((a.max(1) >= b.min(1)) & (b.max(1) >= a.min(1)))


def coverage():
    raw = ROOT / "data" / "raw"
    tasks = [l.split("\t") for l in (raw / "vitabench_upstream_742e240_task_ids_2026-12-02.tsv").read_text().split("\n") if l]
    orc = {tuple(m.groups()) for p in (raw / "vitabench_pr100_258d118" / "tree.txt").read_text().split()
           if (m := re.match(r"src/vita-bench/oracle/(\w+)/([^/]+)\.json$", p))}
    out = {}
    for s in ("delivery", "instore", "ota", "cross_domain"):
        ids = [i for t, i in tasks if t == s]
        out[s] = (sum((s, i) in orc for i in ids), len(ids))
    return out


def main():
    rng = np.random.default_rng(20261202)
    d = np.linspace(0, 4, 33)
    curves = {n: [pass_prob(n, x, 100_000, rng) for x in d] for n in (2, 3, 6)}
    cov = coverage()
    assert sum(a for a, _ in cov.values()) == 303

    plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix", "axes.linewidth": 0.6,
                         "xtick.major.width": 0.6, "ytick.major.width": 0.6, "pdf.fonttype": 42})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(3.3, 1.45), gridspec_kw={"width_ratios": [1.35, 1]})
    # Okabe-Ito
    col = {2: "#E69F00", 3: "#0072B2", 6: "#009E73"}
    ls = {2: ":", 3: "-", 6: "--"}
    for n in (2, 3, 6):
        ax.plot(d, curves[n], color=col[n], ls=ls[n], lw=1.3)
    # direct labels instead of a legend
    for n, x, dy in ((6, 2.55, 0.06), (3, 1.75, 0.06), (2, 0.25, -0.17)):
        y = curves[n][int(np.argmin(abs(d - x)))]
        ax.text(x, y + dy, f"n={n}", color=col[n], fontsize=7)
    i1 = int(np.argmin(abs(d - 1)))
    ax.plot([1], [curves[3][i1]], "o", ms=3, color=col[3])
    ax.annotate(f"{curves[3][i1]:.2f}", (1, curves[3][i1]), xytext=(4, 2), textcoords="offset points", color=col[3], fontsize=7)
    ax.set_xlabel("true difference (run-to-run SDs)")
    ax.set_ylabel("P(test passes)")
    ax.set_xlim(0, 4); ax.set_ylim(0, 1.02)
    ax.text(0.97, 0.93, "corpus: 92/93 pass", transform=ax.transAxes, ha="right", fontsize=7)
    ax.set_title("(a) overlap test", fontsize=7.5, loc="left")

    names = {"delivery": "delivery", "instore": "in-store", "ota": "travel", "cross_domain": "cross"}
    ys = np.arange(4)[::-1]
    acc = [cov[s][0] for s in names]
    tot = [cov[s][1] for s in names]
    bx.barh(ys, acc, color="#0072B2", height=0.6, label="accepted")
    bx.barh(ys, [t - a for a, t in zip(acc, tot)], left=acc, color="#D55E00", height=0.6, label="none")
    for y, a in zip(ys, acc):
        bx.text(a - 2, y, str(a), va="center", ha="right", color="white", fontsize=7)
    bx.set_yticks(ys, list(names.values()))
    bx.set_xlim(0, 100); bx.set_xticks([0, 50, 100])
    bx.set_title("(b) VitaBench oracle", fontsize=7.5, loc="left")
    for y, a, t in zip(ys, acc, tot):
        bx.text(a + 2, y, str(t - a), va="center", ha="left", color="white", fontsize=7)
    bx.set_xlabel("accepted / no accepted ref.")
    for a in (ax, bx):
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(pad=0.2, w_pad=0.6)
    (ROOT / "paper").mkdir(exist_ok=True)
    fig.savefig(ROOT / "paper" / "fig_parity.pdf")
    for n in (2, 3, 6):
        print(f"n={n}: P(pass) at 1,2,3 SD =", [round(curves[n][int(np.argmin(abs(d - x)))], 2) for x in (1, 2, 3)])
    print("coverage", cov)


if __name__ == "__main__":
    main()
