#!/usr/bin/env python3
"""VitaBench oracle coverage and the README's per-task list of uncovered tasks.

Sources (data/raw):
  vitabench_upstream_742e240_task_ids_2026-12-02.tsv  upstream task ids (400)
  vitabench_pr100_258d118/tree.txt                    oracle/<set>/<id>.json files at PR head
  vitabench_pr100_258d118/README.md                   per-task list (lines between the
                                                      "Upstream data problems" and "Malformed gold" bullets)
"""
import re
from collections import Counter, defaultdict
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
PR = RAW / "vitabench_pr100_258d118"

tasks = [l.split("\t") for l in (RAW / "vitabench_upstream_742e240_task_ids_2026-12-02.tsv").read_text().split("\n") if l]
all_ids = {(s, i) for s, i in tasks}
oracle = set()
for p in (PR / "tree.txt").read_text().split():
    m = re.match(r"src/vita-bench/oracle/(\w+)/([^/]+)\.json$", p)
    if m:
        oracle.add((m.group(1), m.group(2)))
uncovered = all_ids - oracle

readme = (PR / "README.md").read_text()
start = readme.index("Upstream data problems found while building the oracle")
end = readme.index("**Malformed gold the synthesizer works around**")
listing = readme[start:end]
# Split into top-level bullets; record each id with its category (bullet lead, bold text).
bullets = re.split(r"\n- ", listing)[1:]
id_re = re.compile(r"\b([A-K]?\d{7,8}|[A-K]\d{7})\b")
cats = defaultdict(set)
for b in filter(None, bullets):
    # a bullet may hold several bold-led categories ("... **Env weather contradicts the rubric:** ...")
    parts = re.split(r"\*\*(.+?)\*\*", b, flags=re.S)[1:]
    for cat, text in zip(parts[::2], parts[1::2]):
        cat = cat.rstrip(":")
        for m in id_re.finditer(text):
            cats[cat].add(m.group(1))
listed = set().union(*cats.values())
unc_ids = {i for _, i in uncovered}

if __name__ == "__main__":
    print("tasks", len(all_ids), "oracle", len(oracle), "uncovered", len(uncovered))
    print("per set oracle:", dict(Counter(s for s, _ in oracle)))
    print("listed ids:", len(listed))
    print("uncovered not listed:", sorted(unc_ids - listed))
    print("listed but covered:", sorted(listed - unc_ids))
    for c, ids in cats.items():
        print(f"  {len(ids & unc_ids):3d} uncovered | {c}")
    # first category each uncovered task appears in (README order)
    first = {}
    for c, ids in cats.items():
        for i in ids & unc_ids:
            first.setdefault(i, c)
    print("first-category counts:", Counter(first.values()))
    assert len(all_ids) == 400 and len(oracle) == 303

    # Parity subset (main.py PARITY_TASK_IDS) vs uncovered, and agent outcomes on those tasks
    import json
    assert len({i for _, i in all_ids}) == 400, "bare ids must be unique across sets"
    setmap = {"delivery": "delivery", "instore": "instore", "ota": "ota", "cross": "cross_domain"}
    canon = {i.lower(): i for _, i in all_ids}
    par = re.findall(r'"vita-(\w+)-(\w+)"', (PR / "main.py").read_text())
    P = {(setmap[s], canon[i]) for s, i in par}
    pu = sorted(P & uncovered)
    print("parity tasks", len(P), "of which uncovered", len(pu), pu)
    HF = RAW / "vitabench_hf_parity_results"
    wins = Counter()
    for side in ("original", "harbor"):
        for t in (1, 2, 3):
            r = json.loads((HF / f"result_{side}_trial{t}.json").read_text())["rewards"]
            for k, v in r.items():
                i = canon[k.split("-")[-1].lower()]
                if v and v > 0 and (i in {x for _, x in uncovered}):
                    wins[(side, t, i)] += 1
    print("agent passes on uncovered parity tasks (side, run, id):", sorted(wins))

    # The original-side passing run on cross 10807014 (README: "Inventory or env data make a
    # rubric impossible"): termination, final orders' status, and judge verdicts.
    orig = RAW / "vitabench_hf_parity_original" / "cross_domain_t3.json"
    ext = RAW / "vitabench_hf_parity_original" / "extract_10807014.json"
    if orig.exists():
        d = json.loads(orig.read_text())
        keep = []
        for s in d["simulations"]:
            if s["task_id"] == "10807014":
                ri = s["reward_info"]
                cancels = [m for m in s["messages"] if m.get("role") == "tool" and "cancel" in str(m.get("content", "")).lower()]
                keep.append(dict(trial=s["trial"], termination=s["termination_reason"], reward=ri.get("reward"),
                                 n_tool_msgs_mentioning_cancel=len(cancels),
                                 rubrics=[(r["nl_rubric"], r["met"], r["justification"]) for r in (ri.get("nl_rubrics") or [])]))
        ext.write_text(json.dumps(keep, indent=1, ensure_ascii=False))
    for k in json.loads(ext.read_text()):
        print(f"10807014 original trial {k['trial']}: {k['termination']} reward={k['reward']} "
              f"rubrics met {sum(r[1] for r in k['rubrics'])}/{len(k['rubrics'])} cancel-tool-msgs={k['n_tool_msgs_mentioning_cancel']}")

    # Judge re-judge disagreement (README: 8 of 25 identical cross-domain trajectories): Wilson 95% CI
    k, n, z = 8, 25, 1.959964
    ph = k / n
    c = (ph + z * z / (2 * n)) / (1 + z * z / n)
    h = z * ((ph * (1 - ph) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)
    print(f"re-judge disagreement {k}/{n}={ph:.0%}, Wilson 95% CI [{c-h:.0%}, {c+h:.0%}]")
    print("303 = 232 first run + 68 later revisions + 3 repeatedly judged:", 232 + 68 + 3 == 303)
    print("parity SEM check: original", round(__import__('statistics').stdev([20, 45, 35]) / 3 ** .5, 2),
          "harbor", round(__import__('statistics').stdev([0, 25, 25]) / 3 ** .5, 2))
