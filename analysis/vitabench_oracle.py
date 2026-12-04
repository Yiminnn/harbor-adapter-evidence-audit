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

    # Paired per-task comparison (Harbor - original), from the HF per-run reward tables.
    import json as _j
    import statistics as _st
    from itertools import combinations as _comb
    from scipy import stats as _ss
    R = RAW / "vitabench_hf_parity_results"
    def _runs(side):
        out = []
        for t in (1, 2, 3):
            rw = _j.loads((R / f"result_{side}_trial{t}.json").read_text())["rewards"]
            out.append({k.split("-")[-1].upper(): v for k, v in rw.items()})  # Harbor ids are lowercased
        return out
    orig, harb = _runs("original"), _runs("harbor")
    tids = sorted(orig[0]); assert all(sorted(r) == tids for r in orig + harb) and len(tids) == 20
    def _paired(hruns, label):
        d = [100 * (_st.mean(r[t] for r in hruns) - _st.mean(r[t] for r in orig)) for t in tids]
        m, se = _st.mean(d), _st.stdev(d) / len(d) ** 0.5
        q = _ss.t.ppf(0.975, len(d) - 1)
        print(f"[paired] {label}: mean diff {m:+.1f} pts, 95% t CI [{m - q*se:+.1f}, {m + q*se:+.1f}]; "
              f"tasks original higher {sum(x < 0 for x in d)}, Harbor higher {sum(x > 0 for x in d)}, equal {sum(x == 0 for x in d)}")
    _paired(harb, "all 3 Harbor runs")
    _paired(harb[1:], "without Harbor run 1 (0/20)")
    scores = [100 * _st.mean(r.values()) for r in orig + harb]
    obs = abs(_st.mean(scores[:3]) - _st.mean(scores[3:]))
    perm = [abs(_st.mean([scores[i] for i in c]) - _st.mean([scores[i] for i in range(6) if i not in c]))
            for c in _comb(range(6), 3)]
    print(f"[paired] run scores {scores}; exact run-label permutation p = {sum(x >= obs - 1e-9 for x in perm)}/{len(perm)} "
          f"= {sum(x >= obs - 1e-9 for x in perm) / len(perm):.2f}")
    # per-task counts for Figure 1b: successes out of 3 per side
    with (RAW.parent.parent / "analysis" / "out" / "vitabench_pertask.csv").open("w") as f:
        f.write("task,original_successes,harbor_successes\n")
        for t in tids:
            f.write(f"{t},{int(sum(r[t] for r in orig))},{int(sum(r[t] for r in harb))}\n")
    # Harbor debugging step 3: tasks resolved (at least once in 3 runs) on one side only
    so = [t for t in tids if any(r[t] for r in orig) and not any(r[t] for r in harb)]
    sh = [t for t in tids if any(r[t] for r in harb) and not any(r[t] for r in orig)]
    print(f"[paired] solved only on original: {len(so)} {so}; only on Harbor: {len(sh)} {sh}")
    sh2 = [t for t in tids if any(r[t] for r in orig) and not any(r[t] for r in harb[1:])]
    print(f"[paired] without Harbor run 1: solved only on original: {len(sh2)}; only on Harbor: "
          f"{sum(1 for t in tids if any(r[t] for r in harb[1:]) and not any(r[t] for r in orig))}")
    # whole-run exchange for the one-side-only split: relabel the six runs 3/3, count tasks solved only on one side
    runs6 = orig + harb
    def _split(a, b):
        return (sum(1 for t in tids if any(r[t] for r in a) and not any(r[t] for r in b)),
                sum(1 for t in tids if any(r[t] for r in b) and not any(r[t] for r in a)))
    splits = [_split([runs6[i] for i in c], [runs6[i] for i in range(6) if i not in c]) for c in _comb(range(6), 3)]
    ext = sum(1 for x, y in splits if max(x, y) - min(x, y) >= 5 and min(x, y) == 0)
    print(f"[paired] whole-run exchanges giving a one-sided split at least 5-0: {ext}/{len(splits)}; all splits {sorted(splits)}")
    # leave-one-run-out sensitivity of the mean gap, and the 90% task half-width (TOST scale)
    loo = [_st.mean(scores[3:][:j] + scores[3:][j+1:] if i >= 3 else scores[3:]) - _st.mean(scores[:3][:i] + scores[:3][i+1:] if i < 3 else scores[:3])
           for i in range(6) for j in [i - 3]]
    print(f"[paired] leave-one-run-out gap (Harbor minus original): {[round(x, 1) for x in loo]}; range [{min(loo):+.1f}, {max(loo):+.1f}]")
    d = [100 * (_st.mean(r[t] for r in harb) - _st.mean(r[t] for r in orig)) for t in tids]
    print(f"[paired] 90% task t half-width: {_ss.t.ppf(0.95, 19) * _st.stdev(d) / 20 ** 0.5:.1f} pts")

