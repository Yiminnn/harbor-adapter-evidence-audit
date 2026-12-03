#!/usr/bin/env python3
"""Figure 1 (paper/fig_overview.pdf): what a passing parity record does and does not establish.

Schematic. Every number is quoted from the paper text and traces to analysis/out:
92/93 and 2/90 (parity_numbers.txt, grader_numbers.txt); 303/400, 97, 2 passed by agents,
8/25, -16.7 [-27.4, -5.9] (vitabench_numbers.txt).
"""
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "pdf.fonttype": 42})

W, H = 7.0, 1.86
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")


def box(x, y, w, h, fc, ec, r=0.05, lw=0.7):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))


def arrow(x0, y0, x1, y1, c="0.35"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=7, color=c, lw=0.8))


# top strip: the pipeline the record certifies
ty, th = 1.50, 0.33
steps = [(0.05, 1.35, "Original benchmark", "score on its own harness"),
         (1.80, 1.35, "Harbor adapter", "same tasks, new harness"),
         (3.55, 1.80, "Parity record", r"run ranges overlap: $\mathbf{92}$ of 93 pass"),
         (5.75, 1.20, "Ported score", "used to pick an agent")]
for i, (x, w, t, s) in enumerate(steps):
    ok = t == "Parity record"
    box(x, ty, w, th, "#E8F3EA" if ok else "#F2F2F2", "#3A8A4C" if ok else "0.55")
    ax.text(x + w / 2, ty + th - 0.11, t, ha="center", va="center", fontsize=7.6, weight="bold")
    ax.text(x + w / 2, ty + 0.095, s, ha="center", va="center", fontsize=6.6, color="0.25")
    if i:
        px = steps[i - 1][0] + steps[i - 1][1]
        arrow(px + 0.03, ty + th / 2, x - 0.03, ty + th / 2)

# bracket from the record down to the four cards
bx = 3.55 + 0.90  # centre of the parity box
ax.plot([bx, bx], [ty - 0.02, 1.395], color="#B5462E", lw=0.8)
ax.plot([0.05, W - 0.05], [1.395, 1.395], color="#B5462E", lw=0.8)
ax.text(W / 2, 1.395, "what a pass leaves open: four audit questions, with the corpus or VitaBench answer",
        ha="center", va="center", fontsize=7.0, color="#B5462E", weight="bold",
        bbox=dict(fc="white", ec="none", pad=1.5))

cards = [
    ("Can the agent write\nwhat is graded?", "2 of 90", "adapters declare a separate verifier",
     "VitaBench draft #76: the agent could\nsupply the conversation the judge scores;\n#100 token-gates it, grades separately",
     "before use: audit every path\nthe grader reads", "validity"),
    ("Which tasks have an\naccepted reference?", "303/400", "tasks have one",
     "the other 97 are listed by ID with\nsuspected causes; agents solved 2 of\nthe 5 that were in the parity subset",
     "before use: classify the 97; report\nfull and verified-subset scores", "validity"),
    ("Does the LLM judge repeat,\nand apply the service rule?", "8 of 25", "verdicts changed",
     "when unchanged runs were re-judged;\nan original-harness run that cancelled\nall four of its items still passed",
     "pilot: owner sets the rule; people\nre-adjudicate a sample", "measurement"),
    ("Could parity miss\na real gap?", r"$-$16.7 pts", "Harbor minus original, per task",
     r"parity passes; 95% interval over tasks" "\n" r"[$-$27.4, $-$5.9]; whole-run $p$ = 0.30;" "\n" r"$-$8.3 without Harbor's 0/20 run",
     "pilot: set a tolerance; paired\nper-task equivalence test", "measurement"),
]
hue = {"validity": ("#FBEDE8", "#B5462E"), "measurement": ("#EAF0F8", "#2F5F98")}
cw, gap, cy, ch = 1.6875, 0.07, 0.03, 1.27
for i, (q, big, sub, detail, nxt, kind) in enumerate(cards):
    x = 0.05 + i * (cw + gap)
    fc, ec = hue[kind]
    box(x, cy, cw, ch, "white", ec, lw=0.8)
    box(x, cy + ch - 0.34, cw, 0.34, fc, ec, lw=0.8)
    ax.text(x + 0.07, cy + ch - 0.17, q, fontsize=7.2, weight="bold", va="center", linespacing=1.05)
    ax.text(x + cw - 0.06, cy + ch - 0.06, f"Q{i + 1}", fontsize=6.3, color=ec, ha="right", va="top", weight="bold")
    ax.text(x + 0.07, cy + 0.775, big, fontsize=13, color=ec, weight="bold", va="center")
    ax.text(x + 0.07, cy + 0.625, sub, fontsize=6.7, color=ec, va="center")
    ax.text(x + 0.07, cy + 0.39, detail, fontsize=6.3, va="center", linespacing=1.1, color="0.15")
    ax.plot([x + 0.06, x + cw - 0.06], [cy + 0.195, cy + 0.195], color="0.8", lw=0.5)
    ax.text(x + 0.07, cy + 0.095, nxt, fontsize=6.2, va="center", linespacing=1.05, color="0.3", style="italic")

fig.savefig(ROOT / "paper" / "fig_overview.pdf")
