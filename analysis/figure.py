#!/usr/bin/env python3
"""Figure 1 (paper/fig_parity.pdf) and the pass probabilities quoted in the text.

(a) Probability that Harbor's range-overlap test passes, vs the true difference between the
    two sides in run-to-run SDs (normal runs, common SD, n runs per side), by numerical
    integration. Rug: observed gaps of the corpus's 3x3-run experiments in units of their
    pooled run SD (analysis/out/gaps_3x3.csv, from parity.py); VitaBench (not in the corpus)
    and USACO (the one failure) marked.
(b) VitaBench parity, per task: successes in 3 runs on the original harness vs on Harbor
    (analysis/out/vitabench_pertask.csv, from vitabench_oracle.py).
Also prints a Monte Carlo robustness check (t-distributed runs; unequal SDs).
"""
import csv
import math
import statistics as st
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate, stats

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "analysis" / "out"


def p_pass(n, d):
    """P(ranges overlap) for n N(0,1) runs vs n N(d,1) runs."""
    def below(d):  # P(max A < min B), B shifted by d
        f = lambda x: n * stats.norm.pdf(x - d) * stats.norm.sf(x - d) ** (n - 1) * stats.norm.cdf(x) ** n
        return integrate.quad(f, -12 + d, 12 + d)[0]
    return 1 - below(d) - below(-d)


def mc_pass(n, d, draws, rng, sample):
    a, b = sample(rng, (draws, n), 0), sample(rng, (draws, n), d)
    return float(np.mean((a.max(1) >= b.min(1)) & (b.max(1) >= a.min(1))))


def main():
    for n in (2, 3, 6):
        assert abs((1 - p_pass(n, 0)) - 2 / math.comb(2 * n, n)) < 1e-6
        print(f"n={n}: P(pass) at 0,1,2,3 SD =", [round(p_pass(n, x), 3) for x in (0, 1, 2, 3)])
    rng = np.random.default_rng(20261202)
    t3 = lambda r, s, d: d + r.standard_t(3, s) / math.sqrt(3)          # unit-variance t(3)
    uneq = lambda r, s, d: r.standard_normal(s) * (math.sqrt(1.6) if d else math.sqrt(0.4)) + d  # SD ratio 2, mean variance 1
    for name, f in (("t(3) runs", t3), ("SD ratio 2", uneq)):
        print(f"robustness n=3, {name}: P(pass) at 1,2 SD =", [round(mc_pass(3, x, 200_000, rng, f), 2) for x in (1, 2)])

    gaps = [(r["adapter"], float(r["gap_sd"]), r["overlap"] == "True") for r in csv.DictReader((OUT / "gaps_3x3.csv").open())]
    vo, vh = [20, 45, 35], [0, 25, 25]
    vita = abs(st.mean(vo) - st.mean(vh)) / math.sqrt((st.variance(vo) + st.variance(vh)) / 2)
    usaco = [g for a, g, _ in gaps if a == "usaco"]
    print(f"rug: {len(gaps)} gaps; VitaBench {vita:.2f} SD; USACO {usaco[0]:.2f} SD; "
          f"passing gaps >= 1 SD: {sum(g >= 1 for _, g, o in gaps if o)}")
    pt = [(int(r["original_successes"]), int(r["harbor_successes"])) for r in csv.DictReader((OUT / "vitabench_pertask.csv").open())]

    plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"],
                         "mathtext.fontset": "stix", "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                         "ytick.major.width": 0.6, "pdf.fonttype": 42})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(3.3, 1.6), gridspec_kw={"width_ratios": [1.55, 1]})
    col = {2: "#E69F00", 3: "#0072B2", 6: "#009E73"}  # Okabe-Ito
    ls = {2: ":", 3: "-", 6: "--"}
    d = np.linspace(0, 4, 81)
    for n in (2, 3, 6):
        ax.plot(d, [p_pass(n, x) for x in d], color=col[n], ls=ls[n], lw=1.3)
    for n, x, y in ((6, 2.85, 0.62), (3, 2.0, 0.47), (2, 0.15, 0.40)):
        ax.text(x, y, f"n={n}", color=col[n], fontsize=7)
    for x in (0, 1):
        ax.plot([x], [p_pass(3, x)], "o", ms=2.5, color=col[3], clip_on=False, zorder=3)
    ax.text(0.08, 0.86, "0.90", color=col[3], fontsize=7, va="top")
    ax.text(1.1, 0.75, "0.74", color=col[3], fontsize=7, va="bottom")
    for _, g, o in gaps:  # rug of observed gaps, below the curves
        if o:
            ax.plot([g, g], [-0.13, -0.05], color="0.45", lw=0.5)
    ax.plot([usaco[0]] * 2, [-0.13, -0.05], color="#D55E00", lw=1.1)
    ax.text(usaco[0] + 0.08, -0.02, "USACO", color="#D55E00", fontsize=6, ha="left", va="bottom")
    ax.plot([vita], [-0.09], marker="^", ms=3.5, color="#CC79A7", zorder=3)
    ax.text(vita - 0.08, -0.02, "VitaBench", color="#CC79A7", fontsize=6, ha="right", va="bottom")
    ax.axhline(0, color="0.8", lw=0.4, zorder=0)
    ax.set_xlabel("difference (run SDs)")
    ax.set_ylabel("P(test passes)")
    ax.set_xlim(0, 4); ax.set_ylim(-0.14, 1.03); ax.set_yticks([0, 0.5, 1])
    ax.set_title("(a) overlap test", fontsize=7.5, loc="left")

    c = Counter(pt)
    bx.plot([-0.5, 3.5], [-0.5, 3.5], color="0.6", lw=0.6, ls="--")
    for (o, h), k in c.items():
        bx.scatter([o], [h], s=18 + 14 * k, color="#D55E00" if o > h else ("#0072B2" if h > o else "0.6"), zorder=3, lw=0)
        bx.text(o, h, str(k), color="white", fontsize=6.5, ha="center", va="center", zorder=4)
    bx.set_xlim(-0.5, 3.5); bx.set_ylim(-0.5, 3.5)
    bx.set_xticks(range(4)); bx.set_yticks(range(4))
    bx.set_xlabel("original successes / 3")
    bx.set_ylabel("Harbor successes / 3", labelpad=1)
    bx.set_title("(b) VitaBench tasks", fontsize=7.5, loc="left")
    for a in (ax, bx):
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(pad=0.2, w_pad=0.8)
    (ROOT / "paper").mkdir(exist_ok=True)
    fig.savefig(ROOT / "paper" / "fig_parity.pdf")


if __name__ == "__main__":
    main()
