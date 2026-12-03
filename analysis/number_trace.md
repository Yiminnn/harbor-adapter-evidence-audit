# Number trace for paper/main.tex (final check 2026-12-03; run-array parser accepts "58.3%" strings)

P = analysis/out/parity_numbers.txt, V = analysis/out/vitabench_numbers.txt, G = analysis/out/grader_numbers.txt,
R = data/raw/vitabench_pr100_258d118/README.md (@258d118), S = data/raw/adapters_2026-12-02/docs/adapters.mdx.

| Paper number | Source |
|---|---|
| 90 adapters, 131 experiments, 309 rows | P [pop] |
| PIXIU 149 of 309 rows; one experiment | P [rows]; src/pixiu/parity_experiment.json (1 entry, 149 metrics) |
| 215 score metrics, 4 fail overlap | P [P1-sens] |
| 11 of 131 declare comparison type | P [label] |
| 10 experiments / 11 rows mislabeled (2 = original in native TB harness: abc-bench, devopsgym); "medagentbench", "/testbed" | P [label]; analysis/parity.py TB_INFERRED_RECODE; scripts/generate_parity_summary.py `_infer_parity_between` |
| 115 (88 adapters), 14 TB-vs-original, 2 Harbor-only | P [type], [runs] |
| 93 (79 adapters) with >=2 runs both sides; 74 at 3x3 | P [runs] |
| 92 pass (78 adapters); USACO fails: runs 39.5/40.5/41.0 vs 45.7/42.1/41.1, gap 2.63 pts (means from runs) | P [overlap] |
| SEM match 86/87, 84/85, 80/82 | P [stats] |
| 22 (14 adapters) <2 comparison-side runs; 16 with none; 14 also <2 Harbor | P [runs] |
| 31 of 109 at <=10%; 66 full | P [subset] |
| 10 adapters TB-only | P [chain] |
| 51 of 90 adapters with direct, >=2 runs, passing, >10% experiment | P [summary] |
| 0.74 / 0.38 / 0.11 | P [power] (MC, 1e5 draws, seed 20261202) |
| 1.22 SE = 1/sqrt(2/3) | arithmetic |
| six runs: 0.96 / 0.71 / 0.29 | P [power] n=6 lines (MC, 1e5 draws, seed 20261202) |
| three passing entries with zero pooled SE count as 0 | P [overlap] "passing entries with zero pooled SE" |
| Figure 1a curves (n=2,3,6), 0.74 marker, "92/93 pass" | analysis/figure.py -> analysis/out/figure_numbers.txt (own MC, 1e5 draws/point; agrees with P [power] to +-0.01); 92/93 from P [overlap] |
| Figure 1b 81/19, 85/15, 80/20, 57/43 | analysis/figure.py coverage() from data/raw tree.txt + upstream task-id tsv; = V coverage lines |
| task 10807014 (cancellation run) | V extract_10807014.json |
| median 0.49, 4 exceed 1.5, max 2.53 (of 92) | P [overlap] |
| 2/90 separate verifier | G; Harbor PR #3712 merged 2026-10-19 ("Default separate verifier for new tasks") |
| 13 / 17 / 20 LLM signals | G |
| 15 positives confirmed, 10 random negatives | analysis/grader_handcheck.md |
| VitaBench 400 tasks, 100 each; up to 66 tools | R lines 9-21; upstream task ids tsv |
| 303 = 81/85/80/57 = 232+68+3; one passed once in 13 attempts | V; R lines 309-329 |
| 97 = 94 + 3; 15 store-absent; 19 gold contradicts rubric or env | V (first-listed category); R table + list |
| 5 uncovered in parity subset; agents passed 2; 10826302 in 4/6 | V |
| 17 rubrics met, four cancellations | V (extract_10807014.json) |
| 8 of 25, 32%, Wilson 17-52% | R line 333; V |
| 33.3+-7.3 vs 16.7+-8.3; runs 20/45/35, 0/25/25; 20 tasks, 5/domain | data/raw/vitabench_pr100_258d118/parity_experiment.json; V (SEM recomputed); HF result tables |
| 1.51 SE, 4 of 92 larger | P [overlap] |
| median 49.5 vs 51 messages; 45/60, 47/61 | R lines 255-262 |
| 16.7 percentage points | 33.33 - 16.67 |
| spec: oracle 100%, exclude unfixable; >=2 runs + range overlap; per-task overlap analysis | S "Broken oracles", Step 3 complete-when, "Matching criterion", debug playbook step 3 |
| #76 channel (no credential, pre-start load, /logs/agent fallback, verifier in agent container: #76 task.toml has no environment_mode -> Harbor default shared) | data/raw/vitabench_pr76_5f2c84c/{environment/runtime-server/server.py:173-189,531-545; tests/evaluate.py:131-145; tests/test.sh} |
| #100 token gate, sidecar-only, separate verifier (task-template/task.toml `environment_mode = "separate"`; tests/evaluate.py reads /var/lib/vita/state.json) | R lines 55-60, 68-85, 288-291, 418-423; PR #100 body |
