# What Can a Ported Benchmark Score Support? — data and scripts

Data, coding rules and scripts for the AAAI-27 Bridge (Bench2Evidence) short paper
*What Can a Ported Benchmark Score Support? An Evidence Audit of the Harbor Adapters*
(Yimin Liu, The Ohio State University; Chi Zhang, City University of New York).

## Contents

- `data/parity_summary.csv` — parity table of `harbor-framework/adapters` (main @ `1e2b71e`).
- `data/raw/` — dated public snapshots the analysis reads; sources and revisions in `data/raw/MANIFEST.md`.
  Re-fetch with `analysis/fetch_raw.sh` (needs `gh` and `curl`).
- `analysis/parity.py` — corpus audit of 131 parity experiments (population, comparison type, run counts,
  interval overlap, SEM check, task subset). Output: `analysis/out/parity_numbers.txt`, `parity_entries.csv`.
- `analysis/vitabench_oracle.py` — VitaBench oracle coverage and parity. Output: `analysis/out/vitabench_numbers.txt`.
- `analysis/grader_coding.py` — grader coding (separate verifier, judge type) across all adapters; hand check in
  `analysis/grader_handcheck.md`. Output: `analysis/out/grader_numbers.txt`.
- `analysis/fig_overview.py` — Figure 1 (schematic of the four audit questions; numbers quoted from the outputs below). Output: `paper/fig_overview.pdf`.
- `analysis/fig_equivalence.py` — Appendix Figure 3 (run-level 90% intervals, from `analysis/out/equivalence.csv`). Output: `paper/fig_equivalence.pdf`.
- `analysis/figure.py` — Figure 2 (overlap-test pass probability with observed corpus gaps; VitaBench per-task parity) and the pass probabilities quoted in the paper. Run after `parity.py` and `vitabench_oracle.py`. Output: `paper/fig_parity.pdf`, `analysis/out/figure_numbers.txt`.
- `analysis/citation_audit.md` — check of every reference against OpenAlex/CrossRef.
- `analysis/number_trace.md` — every number in the paper mapped to its source line.

## Reproduce

```
# requires python3 with numpy, scipy, matplotlib
python3 analysis/parity.py
python3 analysis/vitabench_oracle.py
python3 analysis/grader_coding.py
python3 analysis/figure.py
python3 analysis/fig_overview.py
python3 analysis/fig_equivalence.py
```

Python 3.9+, standard library only. Outputs regenerate byte-identically from the committed snapshots.

## License

Scripts and notes in `analysis/`: MIT (see `LICENSE`). Upstream material under `data/raw/` keeps its original terms
(`harbor-framework/adapters`, `harbor-framework/harbor`: Apache-2.0; `meituan-longcat/vitabench`: MIT).

Contact: Yimin Liu, yiminliu.career@gmail.com
