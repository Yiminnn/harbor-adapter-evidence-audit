#!/bin/bash
# Re-fetch the raw snapshots listed in data/raw/MANIFEST.md (public sources; gh CLI as Yiminnn).
set -euo pipefail
cd "$(dirname "$0")/../data/raw"
git clone -q https://github.com/harbor-framework/adapters.git adapters_2026-12-02 && git -C adapters_2026-12-02 checkout -q 1e2b71eabe9c9edd811835b9e2a821dbf29e6fb6
git clone -q --filter=blob:none --sparse https://github.com/harbor-framework/harbor.git harbor_2026-12-02 && git -C harbor_2026-12-02 sparse-checkout set adapters && git -C harbor_2026-12-02 checkout -q fc5ab8eb8466df650614aba27e0516d52c20212e
SHA=258d1186a2c48a661c135af15654b777fe596bfc
for f in README.md parity_experiment.json adapter_metadata.json oracle/README.md; do
  mkdir -p "vitabench_pr100_258d118/$(dirname "$f")"
  gh api "repos/Yiminnn/adapters/contents/src/vita-bench/$f?ref=$SHA" -H "Accept: application/vnd.github.raw" > "vitabench_pr100_258d118/$f"
done
gh api "repos/Yiminnn/adapters/contents/src/vita-bench/src/vita_bench/main.py?ref=$SHA" -H "Accept: application/vnd.github.raw" > vitabench_pr100_258d118/main.py
gh api "repos/Yiminnn/adapters/git/trees/$SHA?recursive=1" -q '.tree[].path|select(startswith("src/vita-bench/"))' > vitabench_pr100_258d118/tree.txt
SHA76=5f2c84ccdbb2bfe7ddeb4f5894341cb2b46ea515; B=src/vita-bench/src/vita_bench/task-template
for f in environment/runtime-server/server.py tests/evaluate.py tests/test.sh solution/solve.sh environment/docker-compose.yaml; do
  mkdir -p "vitabench_pr76_5f2c84c/$(dirname "$f")"
  gh api "repos/JLzhang0426/adapters/contents/$B/$f?ref=$SHA76" -H "Accept: application/vnd.github.raw" > "vitabench_pr76_5f2c84c/$f"
done
for d in cross_domain delivery instore ota; do
  curl -sL "https://raw.githubusercontent.com/meituan-longcat/vitabench/742e240855bf8686a0842360749d5ea970ea3987/data/vita/domains/$d/tasks_en.json" \
  | python3 -c "import json,sys; [print('$d\t'+str(t['id'])) for t in json.load(sys.stdin)]"
done > vitabench_upstream_742e240_task_ids_2026-12-02.tsv
HF=https://huggingface.co/datasets/yiminn/vita-bench-parity-experiments/resolve/fbecf95e35ccd007d825b57a4df36a2af0ba3754/adapters/vita-bench
for s in harbor original; do for t in 1 2 3; do curl -sL -o vitabench_hf_parity_results/result_${s}_trial$t.json "$HF/results_collection/result_${s}_trial$t.json"; done; done
for d in cross_domain instore; do curl -sL -o vitabench_hf_parity_original/${d}_t3.json "$HF/original_parity/${d}_deepseek-v4.1-flash_t3"; done
gh pr view 100 -R harbor-framework/adapters --json number,title,state,author,createdAt,updatedAt,mergedAt,body,files,comments,reviews,headRefName,headRefOid > prs/adapters_100.json
gh pr view 334 -R harbor-framework/harbor-datasets --json number,title,state,author,createdAt,updatedAt,mergedAt,body,files,comments,reviews,headRefName,headRefOid > prs/harbor-datasets_334.json
