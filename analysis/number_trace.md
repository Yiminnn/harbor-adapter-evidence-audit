# Number trace for paper/main.tex (2026-12-03; run-array parser accepts "58.3%" strings)

F = analysis/out/figure_numbers.txt, P = analysis/out/parity_numbers.txt, V = analysis/out/vitabench_numbers.txt, G = analysis/out/grader_numbers.txt,
R = data/raw/vitabench_pr100_258d118/README.md (@258d118), S = data/raw/adapters_2026-12-02/docs/adapters.mdx.

| Paper number | Source |
|---|---|
| 90 adapters, 131 experiments, 309 rows | P [pop] |
| PIXIU 149 of 309 rows; one experiment | P [rows]; src/pixiu/parity_experiment.json (1 entry, 149 metrics) |
| 215 score metrics, 4 fail overlap | P [P1-sens] |
| 11 of 131 declare comparison type | P [label] |
| 10 experiments / 11 rows mislabeled (4 experiments in 2 adapters = original in native TB harness: abc-bench x1, devopsgym x3); "medagentbench", "/testbed" | P [label]; analysis/parity.py TB_INFERRED_RECODE; scripts/generate_parity_summary.py `_infer_parity_between` |
| 115 (88 adapters), 14 TB-vs-original, 2 Harbor-only | P [type], [runs] |
| 93 (79 adapters) with >=2 runs both sides; 74 at 3x3 | P [runs] |
| 92 pass (78 adapters); USACO fails: runs 39.5/40.5/41.0 vs 45.7/42.1/41.1, gap 2.63 pts (means from runs) | P [overlap] |
| SEM match 86/87, 84/85, 80/82 | P [stats] |
| 22 (14 adapters) <2 comparison-side runs; 16 with none; 14 also <2 Harbor | P [runs] |
| 31 of 109 at <=10%; 66 full | P [subset] |
| 10 adapters TB-only | P [chain] |
| 51 of 90 adapters with direct, >=2 runs, passing, >10% experiment | P [summary] |
| 1.22 SE = 1/sqrt(2/3) | arithmetic |
| three passing entries with zero pooled SE count as 0 | P [overlap] "passing entries with zero pooled SE" |
| task 10807014 (cancellation run) | V extract_10807014.json |
| median 0.49, 4 exceed 1.5, max 2.53 (of 92) | P [overlap] |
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
| 2/90 separate verifier; "task scaffolding now defaults to one" | G; data/raw/harbor_2026-12-02/CHANGELOG.md:71 (`harbor tasks init` defaults to separate verification; existing tasks unchanged) |
| "terminal" or "tb"; 3 of the 10 recoded fire on "tb" only, 6 on "terminal" only, 1 both | P [label] recoded entries by trigger; generator line 150 |
| identical sides fail 0.10 (n=3), 0.33 (n=2) = 2/C(2n,n) | P [null]; F (quadrature, asserted equal) |
| 0.74 / 0.38 / 0.11 (n=3); 0.96 / 0.71 / 0.29 (n=6); Fig 1a curves, 0.90 and 0.74 markers | F (numerical integration, deterministic) |
| t3 runs 0.59; SD ratio 2 0.71 (n=3, 1 SD) | F robustness lines (MC, 2e5 draws, seed 20261202) |
| agentpersonabench 2.53 SE pass; USACO 1.80 SE fail; 0.1 pts between endpoints | P [overlap] largest passing gap / usaco gap |
| expected failures under exchange 6.5; P(<=1)=0.008; 37 cannot fail; 55 share a score | P [null] |
| 51 adapters direct (original harness only), >=2 runs, pass, >10% | P [summary] "original harness only" |
| Fig 1a rug: 71 three-run experiments with nonzero spread; VitaBench 1.23 SD | analysis/out/gaps_3x3.csv; F rug line |
| paired -16.7 [-27.4, -5.9], 8/0/12; without Harbor run 1 -8.3 [-20.9, +4.2], 7/3/10; exchange p=0.30 | V [paired]; analysis/out/vitabench_pertask.csv (Fig 1b) |
| Harbor run 1 0/20 | data/raw/vitabench_hf_parity_results/result_harbor_trial1.json |
| cancellation run on original harness, four items (orders and bookings) | V 10807014 trial 1 (= original run 2); extract_10807014.json judge text |
| 25 re-judged tasks, selection unspecified | R (no selection rule stated) |
| remaining gaps documented as sampling noise; step 3 lopsided split = systematic | S "Step complete when"; S debugging table step 3 |
| 7 more adapters describe a judge in README (17 - overlap with 13 = 20 - 13) | G |
| solved on one side only 5 (original) vs 0 (Harbor), also 5-0 without Harbor run 1; "half the gap" = -8.3 vs -16.7 | V [paired] |
| 9 of 20 VitaBench parity tasks never solved on either side; p=0.30 two-sided | analysis/out/vitabench_pertask.csv (rows 0,0); V [paired] permutation (|diff|) |

## Added 2026-12-03 (overview figure, equivalence, appendix)
| Paper number | Source |
|---|---|
| 65 passing share-of-tasks experiments with run spread; 67 of 93 included (66 passes); CompileBench excluded (zero spread); 7 at 2x2 | P [equiv]; analysis/out/equivalence.csv |
| 90% interval within +-5: 34/65; +-2: 6/65; +-10: 57/65 (8 cannot exclude 10); median half-width 3.6 points; max 37.2 | P [equiv] |
| Null-baseline mean 6.45 | P [null] |
| 97 by first cause 19/15/10/6/5/4/3/2/1 + 32 (23+9) second pass | V first-category counts |
| Per-task table (Appendix Table 3) | analysis/out/vitabench_pertask.csv |
| Figure 1 cards: 2/90, 303/400, 97, 2, 8/25, -16.7 [-27.4,-5.9], -8.3, 5 vs 0, 92/93 | G, V, P (see rows above) |
| Without scicode/webgen_bench: 6/63, 32/63, 55/63 | P [equiv] without scicode/webgen_bench |
| USACO 90% interval [-1.2, +6.5] | P [equiv] usaco |
| README LLM judge 17, of which 10 also pass a key (G2 or G3 = 20, G3-only 7) | G |
| Whole-run permutation p = 0.30 | V [paired] |
| 109 = Harbor-side comparisons (of 115) reporting both sizes | P [subset] |
| r6: whole-run exchanges give a 5-0 one-sided split in 2 of 20 ("1 of 10 relabelings" in abstract) | V [paired] whole-run exchanges giving a one-sided split at least 5-0 |
| r6: 4-0 without task 10807014 | V [paired] solved only on original list (10807014 is one of the 5) |
| r6: whole-run permutation floor 0.10 = 2/C(6,3) | arithmetic |
| r6: VitaBench task interval about +-11 points wide | (-5.9 - -27.4)/2 = 10.75 from V [paired] |
| r6: Harbor too_many_errors 12 vs 7 | data/raw/vitabench_pr100_258d118/README.md:268-270 |
| r6: one accepted in-store reference passed once in 13 attempts (task 10826134) | data/raw/vitabench_pr100_258d118/README.md:317-318 |
| r7: leave-one-run-out gaps −23.3 to −8.3 | V [paired] leave-one-run-out gap line |
| r7: 90% task half-width 8.9 | V [paired] 90% task t half-width line |
| r7: 16 of Harbor run-1 trials completed normally | adapter README parity notes (lines 262–267) |
| r7: 89 of 93 pass on every score metric (4 failing metrics, 4 distinct experiments) | P parity_numbers.txt metric-level failures |
| r7: 2/20 = observed 5–0 + mirror 0–5 (minimum attainable) | V [paired] whole-run exchanges line, all splits list |
