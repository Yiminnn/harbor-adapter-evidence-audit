# Raw snapshots (fetched 2026-12-02 by Yiminnn gh CLI / public HTTPS; read-only)

| Path | Source | Revision |
|---|---|---|
| adapters_2026-12-02/ | github.com/harbor-framework/adapters (shallow clone, .git removed) | main @ 1e2b71eabe9c9edd811835b9e2a821dbf29e6fb6 (2026-11-30T02:30:26-08:00) |
| harbor_2026-12-02/adapters/ | github.com/harbor-framework/harbor, sparse `adapters/` (.git removed) | main @ fc5ab8eb8466df650614aba27e0516d52c20212e (2026-12-02T17:51:09-08:00) |
| vitabench_pr100_258d118/ | Yiminnn/adapters branch vita-bench-adapter (head of harbor-framework/adapters#100): README.md, parity_experiment.json, adapter_metadata.json, oracle/README.md, recursive tree listing (tree.txt) | 258d1186a2c48a661c135af15654b777fe596bfc |
| vitabench_upstream_742e240_task_ids_2026-12-02.tsv | meituan-longcat/vitabench data/vita/domains/*/tasks_en.json, ids only | 742e240855bf8686a0842360749d5ea970ea3987 |
| prs/adapters_100.json, prs/harbor-datasets_334.json | `gh pr view --json` | fetched 2026-12-02 |
| prs/adapters_all_prs_2026-12-02.json | `gh pr list -R harbor-framework/adapters --state all` | fetched 2026-12-02 |

`../parity_summary.csv` is byte-identical to `adapters_2026-12-02/parity_summary.csv`.
| vitabench_pr100_258d118/main.py | same head, src/vita_bench/main.py (PARITY_TASK_IDS) | 258d118 |
| vitabench_pr76_5f2c84c/ | JLzhang0426/adapters, head of closed harbor-framework/adapters#76: sidecar server.py, verifier evaluate.py/test.sh, solve.sh, compose | 5f2c84ccdbb2bfe7ddeb4f5894341cb2b46ea515 |
| vitabench_hf_parity_results/ | huggingface.co/datasets/yiminn/vita-bench-parity-experiments results_collection/ (per-run reward tables) | fbecf95e35ccd007d825b57a4df36a2af0ba3754 |
| vitabench_hf_parity_original/ | same dataset, original_parity/{cross_domain,instore}_deepseek-v4.1-flash_t3 (gitignored, 12 MB; `extract_10807014.json` is committed) | fbecf95 |
| harbor_2026-12-02/task_config_fc5ab8e.py | harbor src/harbor/models/task/config.py | fc5ab8e |

| vitabench_pr100_258d118/task-template/ | #100 head: task.toml, tests/evaluate.py, tests/test.sh | 258d118 |
| vitabench_pr76_5f2c84c/task.toml | #76 head task.toml | 5f2c84c |

Re-fetch: `analysis/fetch_raw.sh`.
