#!/usr/bin/env python3
"""Parity record of merged Harbor adapters, read from the per-adapter
parity_experiment.json files (the source of parity_summary.csv).

Population: every src/<adapter>/parity_experiment.json on harbor-framework/adapters
main @ 1e2b71e (data/raw/adapters_2026-12-02). Unit: one entry = one
adapter x agent x model experiment. Primary metric of an entry = its first metric
whose name does not end in "_stderr" and is not "missing" (coding rule P1).

Writes analysis/out/parity_entries.csv and prints every number used in the paper.
"""
import csv
import importlib.util
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "raw" / "adapters_2026-12-02"
OUT = ROOT / "analysis" / "out"

# Reuse the upstream generator's side detection so our sides match the CSV exactly.
spec = importlib.util.spec_from_file_location("gen", SNAP / "scripts" / "generate_parity_summary.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

# Coding rule C1 (comparison type). Declared `parity_between` is used when present.
# Otherwise the generator infers it; its rule `"terminal" in notes or "tb" in notes`
# fires on substrings. For entries where that rule (and not a tb_adapter key) produced
# the Terminal-Bench label, we read the notes/README and recode:
TB_INFERRED_RECODE = {
    # adapter: (true comparison, evidence)
    "aa-lcr": ("original", "notes: 'Terminus-2 is a terminal-based agent'; source = AA-LCR leaderboard"),
    "contractbench": ("original", "'tb' matched inside 'contractbench'; notes: original harness docker_runner.py"),
    "medagentbench": ("original", "'tb' matched inside 'medagentbench'; source = official MedAgentBench"),
    "scienceagentbench": ("original", "'tb' matched inside '/testbed'; source = SAB original framework"),
    "humanevalfix": ("original", "README: 'parity experiments ... comparing Harbor with the original OpenHands benchmark'"),
    # original benchmark whose native harness is Terminal-Bench (not a Terminal-Bench *adapter*):
    "abc-bench": ("original", "README: 'parity ... against the original Terminal-Bench harness' (ABC-Bench ships in Terminal-Bench layout)"),
    "devopsgym": ("original", "notes: 'original DevOps-Gym benchmark run on the terminal-bench harness'"),
}


def floats(xs):
    out = []
    for x in xs or []:
        try:
            out.append(float(str(x).strip().rstrip("%")))  # some adapters store "58.3%"
        except (TypeError, ValueError):
            pass
    return out


def sem(xs):
    return st.stdev(xs) / math.sqrt(len(xs)) if len(xs) >= 2 else None


def label_source(entry, metric):
    declared = entry.get("parity_between", "")
    label = declared or gen._infer_parity_between(entry)
    keys = set(metric)
    tb_key = any(k.startswith("tb_adapter") for k in keys)
    inferred_tb_by_notes = (not declared) and (not tb_key) and "terminal-bench" in label
    return declared, label, tb_key, inferred_tb_by_notes


def coded_type(adapter, declared, label, tb_key, by_notes):
    l = label.lower()
    if by_notes:
        return TB_INFERRED_RECODE[adapter][0]
    if "harbor-only" in l or "cli variant" in l:
        return "harbor_only"
    if "leaderboard" in l:
        return "leaderboard"
    if tb_key and "harbor" in l:
        return "tb_adapter"          # harbor vs terminal-bench adapter
    if "terminal-bench adapter x" in l:
        return "tb_vs_original"     # pre-Harbor TB adapter vs original (no Harbor side)
    if "terminal-bench" in l:
        return "tb_adapter"
    return "original"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, entries = [], []
    runs = {}  # (adapter, entry) -> (comparison-side runs, Harbor-side runs)
    adapters = sorted(p for p in (SNAP / "src").iterdir() if p.is_dir())
    with_parity = [p for p in adapters if (p / "parity_experiment.json").exists()]
    for p in with_parity:
        data = json.loads((p / "parity_experiment.json").read_text())
        for ei, e in enumerate(data):
            ms = e.get("metrics", [])
            for m in ms:
                rows.append((p.name, ei, m.get("metric", "")))
            prim = next((m for m in ms if not str(m.get("metric", "")).endswith("_stderr")
                         and str(m.get("metric", "")) != "missing"), None)
            if prim is None:
                continue
            s_lab, s_key, t_lab, t_key = gen.detect_sides(prim)
            s_runs = floats(prim.get(gen.find_runs_key(prim, s_lab), []))
            t_runs = floats(prim.get(gen.find_runs_key(prim, t_lab), []))
            declared, label, tb_key, by_notes = label_source(e, prim)
            ctype = coded_type(p.name, declared, label, tb_key, by_notes)
            rec = dict(
                adapter=p.name, entry=ei, metric=prim.get("metric", ""),
                agent=e.get("agent", ""), model=e.get("model", ""),
                csv_label=label, declared=bool(declared), label_inferred_by_notes=by_notes,
                coded_type=ctype,
                n_src=len(s_runs), n_tgt=len(t_runs),
                parity_size=e.get("parity_benchmark_size"), adapted_size=e.get("adapted_benchmark_size"),
                reported_src=prim.get(s_key, ""), reported_tgt=prim.get(t_key, ""),
                notes_terminal="terminal" in (e.get("notes") or "").lower(),
                notes_tb="tb" in (e.get("notes") or "").lower(),
            )
            runs[(p.name, ei)] = (s_runs, t_runs)
            if len(s_runs) >= 2 and len(t_runs) >= 2:
                ms_, mt_ = st.mean(s_runs), st.mean(t_runs)
                ss, stt = sem(s_runs), sem(t_runs)
                pooled = math.hypot(ss, stt)
                rec.update(
                    overlap=max(s_runs) >= min(t_runs) and max(t_runs) >= min(s_runs),
                    gap_se=(abs(mt_ - ms_) / pooled) if pooled > 0 else (0.0 if mt_ == ms_ else math.inf),
                    rep_err_src=gen.parse_std(str(prim.get(s_key, ""))),
                    sem_src=ss, sd_src=st.stdev(s_runs),
                    rep_err_tgt=gen.parse_std(str(prim.get(t_key, ""))),
                    sem_tgt=stt, sd_tgt=st.stdev(t_runs),
                )
            entries.append(rec)

    with (OUT / "parity_entries.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for r in entries for k in r}))
        w.writeheader()
        w.writerows(entries)

    # ---------- numbers for the paper ----------
    csv_rows = list(csv.DictReader((ROOT / "data" / "parity_summary.csv").open()))
    print(f"[pop] adapter dirs={len(adapters)} with parity file={len(with_parity)} "
          f"entries={len(entries)} metric rows={len(rows)} (csv rows={len(csv_rows)})")
    assert len(rows) == len(csv_rows)
    print(f"[pop] Harbor Status values in CSV: {Counter(r['Harbor Status'] for r in csv_rows)}")
    top = Counter(r['Name'] for r in csv_rows).most_common(1)[0]
    print(f"[rows] largest adapter: {top[0]} {top[1]}/{len(csv_rows)} rows = {top[1]/len(csv_rows):.0%}")
    stderr_rows = sum(r['Metric'].endswith('_stderr') or r['Metric'] == 'missing' for r in csv_rows)
    print(f"[rows] *_stderr or 'missing' metric rows: {stderr_rows}")

    n_entries_total = sum(len(json.loads((p / 'parity_experiment.json').read_text())) for p in with_parity)
    print(f"[label] entries total={n_entries_total}, declare parity_between="
          f"{sum(1 for p in with_parity for e in json.loads((p/'parity_experiment.json').read_text()) if e.get('parity_between'))}")
    tb_csv = [e for e in entries if 'terminal-bench' in e['csv_label'].lower() and 'harbor' in e['csv_label'].lower()]
    by_notes = [e for e in entries if e['label_inferred_by_notes']]
    wrong = [e for e in by_notes if e['coded_type'] == 'original']
    print(f"[label] entries labelled harbor x terminal-bench in CSV: {len(tb_csv)}; "
          f"of these labelled by notes substring: {len(by_notes)}; recoded to original: {len(wrong)} "
          f"({sorted({e['adapter'] for e in wrong})})")
    wrong_rows = sum(1 for r in csv_rows if any(r['Name'] == e['adapter'] and r['Agent'] == e['agent'] and r['Model'] == e['model']
                                                   for e in wrong) and 'terminal-bench' in r['Parity between'])
    print(f"[label] CSV rows carrying a wrong TB label: {wrong_rows}")

    print(f"[type] coded: {Counter(e['coded_type'] for e in entries)}")
    cmp_ = [e for e in entries if e['coded_type'] in ('original', 'tb_adapter', 'leaderboard')]
    print(f"[runs] Harbor-side comparisons (original/tb_adapter/leaderboard): {len(cmp_)} entries, "
          f"{len({e['adapter'] for e in cmp_})} adapters")
    elig = [e for e in cmp_ if e['n_src'] >= 2 and e['n_tgt'] >= 2]
    inel = [e for e in cmp_ if not (e['n_src'] >= 2 and e['n_tgt'] >= 2)]
    print(f"[runs] >=2 run values on both sides: {len(elig)}/{len(cmp_)}; fewer on a side: {len(inel)} "
          f"({len({e['adapter'] for e in inel})} adapters); src<2: {sum(e['n_src']<2 for e in cmp_)}, tgt<2: {sum(e['n_tgt']<2 for e in cmp_)}")
    print(f"[runs] run-count dist (src,tgt) among eligible: {Counter((e['n_src'], e['n_tgt']) for e in elig).most_common(6)}")
    by_a = {}
    for e in entries:
        by_a.setdefault(e['adapter'], set()).add(e['coded_type'])
    tb_only = sorted(a for a, t in by_a.items() if 'tb_adapter' in t and not t & {'original', 'leaderboard'})
    print(f"[chain] adapters whose only Harbor-side comparison is against a Terminal-Bench adapter: {len(tb_only)} {tb_only}")
    print(f"[chain] adapters with no Harbor-side comparison: {sorted(a for a, t in by_a.items() if not t & {'original', 'leaderboard', 'tb_adapter'})}")
    a_elig = {e['adapter'] for e in elig}
    print(f"[runs] adapters with >=1 entry meeting >=2 runs/side: {len(a_elig)}/{len({e['adapter'] for e in cmp_})}")
    ov = [e for e in elig if e['overlap']]
    print(f"[overlap] adapters with >=1 passing entry: {len({e['adapter'] for e in ov})}/{len({e['adapter'] for e in cmp_})}")
    print(f"[overlap] range overlap: {len(ov)}/{len(elig)}; non-overlap adapters: "
          f"{sorted({e['adapter'] for e in elig if not e['overlap']})}")
    g = sorted(e['gap_se'] for e in ov)
    print(f"[overlap] among overlapping, gap in pooled-SEM units: median={st.median(g):.2f}, "
          f">=1.5: {sum(x>=1.5 for x in g)}, >=2: {sum(x>=2 for x in g)}, max={max(g):.2f}")
    vita = abs(16.67 - 33.33) / math.hypot(7.26, 8.33)
    print(f"[overlap] VitaBench gap = {vita:.2f} SE; overlapping entries with larger gap: {sum(x>vita for x in g)}/{len(g)}")
    ratio = [e for e in cmp_ if e.get('parity_size') and e.get('adapted_size')]
    full = sum(1 for e in ratio if int(e['parity_size']) >= int(e['adapted_size']))
    fr = sorted(int(e['parity_size']) / int(e['adapted_size']) for e in ratio)
    print(f"[subset] entries with both sizes: {len(ratio)}; full-set parity: {full}; median fraction={st.median(fr):.2f}; "
          f"<=10%: {sum(x<=0.10 for x in fr)}")
    # reported +- vs recomputed SEM/SD (source side; scale-free ratio)
    chk = [e for e in elig if e.get('rep_err_src') not in ('', None) and e['sd_src'] > 0]
    def eq(rep_str, x):
        # equal to reported precision, allowing a fraction-vs-percent scale (x1 or x100)
        dec = len(rep_str.split('.')[1]) if '.' in rep_str else 0
        return any(abs(float(rep_str) - x * k) <= 0.5 * 10 ** -dec + 1e-9 for k in (1, 100))
    rep = [(e['rep_err_src'], e['sem_src'], e['sd_src']) for e in chk]
    print(f"[stats] source-side reported +- vs runs ({len(rep)} entries): = SEM {sum(eq(r,s) for r,s,d in rep)}, "
          f"= SD only {sum(eq(r,d) and not eq(r,s) for r,s,d in rep)}, neither {sum(not eq(r,s) and not eq(r,d) for r,s,d in rep)}")
    chk_t = [e for e in elig if e.get('rep_err_tgt') not in ('', None) and e['sd_tgt'] > 0]
    rep_t = [(e['rep_err_tgt'], e['sem_tgt'], e['sd_tgt']) for e in chk_t]
    print(f"[stats] target-side reported +- vs runs ({len(rep_t)} entries): = SEM {sum(eq(r,s) for r,s,d in rep_t)}, "
          f"= SD only {sum(eq(r,d) and not eq(r,s) for r,s,d in rep_t)}, neither {sum(not eq(r,s) and not eq(r,d) for r,s,d in rep_t)}")
    both = [e for e in elig if e in chk and e in chk_t]
    print(f"[stats] entries with +- on both sides checkable: {len(both)}; both = SEM: "
          f"{sum(eq(e['rep_err_src'], e['sem_src']) and eq(e['rep_err_tgt'], e['sem_tgt']) for e in both)}")

    from collections import Counter as C
    print(f"[runs] ineligible comparison-side run counts: {C(e['n_src'] for e in inel)}")
    print(f"[overlap] passing entries with zero pooled SE (gap set to 0): {sum(1 for e in ov if e['sem_src'] == 0 and e['sem_tgt'] == 0)}")
    # P1 sensitivity: overlap over every non-stderr/missing metric of eligible entries
    allm = fail = 0
    fail_ad = set()
    for p in with_parity:
        for ei, e in enumerate(json.loads((p / "parity_experiment.json").read_text())):
            if not any(x['adapter'] == p.name and x['entry'] == ei for x in elig):
                continue
            for m in e.get("metrics", []):
                if str(m.get("metric", "")).endswith("_stderr") or m.get("metric") == "missing":
                    continue
                sl, _, tl, _ = gen.detect_sides(m)
                a = floats(m.get(gen.find_runs_key(m, sl), [])); b = floats(m.get(gen.find_runs_key(m, tl), []))
                if len(a) >= 2 and len(b) >= 2:
                    allm += 1
                    if not (max(a) >= min(b) and max(b) >= min(a)):
                        fail += 1; fail_ad.add(p.name)
    print(f"[P1-sens] all score metrics of eligible entries: {allm}; non-overlap: {fail} in {sorted(fail_ad)}")
    gap_ad = {e['adapter'] for e in cmp_ if not (e['n_src'] >= 2 and e['n_tgt'] >= 2)} - a_elig
    small = {a for a in a_elig if all(e.get('parity_size') and e.get('adapted_size') and int(e['parity_size']) <= 0.1 * int(e['adapted_size']) for e in elig if e['adapter'] == a)}
    nopass = a_elig - {e['adapter'] for e in ov}
    flagged = set(tb_only) | gap_ad | small | nopass | {a for a, t in by_a.items() if not t & {'original', 'leaderboard', 'tb_adapter'}}
    print(f"[summary] adapters with >=1 of: no Harbor-side comparison, no experiment with >=2 runs/side, TB-only, "
          f"all eligible parity on <=10% tasks, no passing experiment: {len(flagged)}/90; clean: {90-len(flagged)}")

    strong = {e['adapter'] for e in ov if e['coded_type'] in ('original', 'leaderboard')
              and e.get('parity_size') and e.get('adapted_size') and int(e['parity_size']) > 0.1 * int(e['adapted_size'])}
    print(f"[summary] adapters with one experiment that is direct (not via TB adapter), >=2 runs/side, passes, on >10% of tasks: {len(strong)}/90")

    # Which substring fired for the 10 recoded entries (generator: "terminal" in notes or "tb" in notes)
    print(f"[label] recoded entries by trigger: terminal-only {sorted(e['adapter'] for e in wrong if e['notes_terminal'] and not e['notes_tb'])}; "
          f"tb-only {sorted(e['adapter'] for e in wrong if e['notes_tb'] and not e['notes_terminal'])}; "
          f"both {sorted(e['adapter'] for e in wrong if e['notes_tb'] and e['notes_terminal'])}")
    strong_orig = {e['adapter'] for e in ov if e['coded_type'] == 'original'
                   and e.get('parity_size') and e.get('adapted_size') and int(e['parity_size']) > 0.1 * int(e['adapted_size'])}
    print(f"[summary] same, original harness only (no leaderboard): {len(strong_orig)}/90")

    # Gaps of passing/failing entries; USACO
    for e in elig:
        if e['adapter'] == 'usaco':
            print(f"[overlap] usaco gap = {e['gap_se']:.2f} SE (overlap={e['overlap']}); "
                  f"mean gap from runs = {abs(st.mean(runs[('usaco', e['entry'])][0]) - st.mean(runs[('usaco', e['entry'])][1])):.2f}")
    top = max(ov, key=lambda e: e['gap_se'])
    print(f"[overlap] largest passing gap: {top['adapter']} {top['gap_se']:.2f} SE")

    # Observed gaps of 3x3 experiments in units of the pooled run SD (for the Figure 1a rug)
    with (OUT / "gaps_3x3.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["adapter", "entry", "gap_sd", "overlap"])
        k = 0
        for e in elig:
            a, b = runs[(e['adapter'], e['entry'])]
            if len(a) == 3 and len(b) == 3:
                sd = math.sqrt((st.variance(a) + st.variance(b)) / 2)
                if sd > 0:
                    w.writerow([e['adapter'], e['entry'], f"{abs(st.mean(a) - st.mean(b)) / sd:.4f}", e['overlap']]); k += 1
    print(f"[rug] 3x3 eligible entries: {sum(1 for e in elig if e['n_src'] == 3 and e['n_tgt'] == 3)}; with nonzero spread written: {k}")

    # No-difference baseline: exact relabelling of each eligible entry's pooled runs.
    # P(fail) = share of the C(na+nb, na) splits of the pooled runs whose ranges do not overlap (ties count as overlap).
    from itertools import combinations
    pf = []
    for e in elig:
        a, b = runs[(e['adapter'], e['entry'])]
        pool = a + b; na = len(a); f = n = 0
        for idx in combinations(range(len(pool)), na):
            x = [pool[i] for i in idx]; y = [pool[i] for i in range(len(pool)) if i not in idx]
            n += 1; f += not (max(x) >= min(y) and max(y) >= min(x))
        pf.append(f / n)
    dist = [1.0]  # Poisson-binomial distribution of the number of failures
    for q in pf:
        dist = [(dist[k] if k < len(dist) else 0) * (1 - q) + (dist[k - 1] * q if k else 0) for k in range(len(dist) + 1)]
    print(f"[null] exact relabelling: expected failures among {len(elig)} = {sum(pf):.2f}; observed "
          f"{sum(1 for e in elig if not e['overlap'])}; P(<=1) = {dist[0] + dist[1]:.3f}; entries that cannot fail = {sum(q == 0 for q in pf)}")
    share = sum(1 for e in elig if set(runs[(e['adapter'], e['entry'])][0]) & set(runs[(e['adapter'], e['entry'])][1]))
    touch = sum(1 for e in ov if max(runs[(e['adapter'], e['entry'])][0]) == min(runs[(e['adapter'], e['entry'])][1])
                or max(runs[(e['adapter'], e['entry'])][1]) == min(runs[(e['adapter'], e['entry'])][0]))
    print(f"[null] eligible entries sharing an identical run score across sides: {share}; passes touching at one endpoint: {touch}")
    for n in (2, 3):
        print(f"[null] continuous scores, identical sides, n={n}/side: P(fail) = 2/C({2*n},{n}) = {2 / math.comb(2 * n, n):.3f}")

    # Run-level equivalence (TOST) on success-proportion metrics. Rule, fixed before results were seen:
    # include an eligible entry if its primary metric names a share of tasks solved (rate, accuracy, pass,
    # resolved, success, EX, Opt@1) and not a graded score (F1, R2, reward, score, HOTA, points);
    # runs <= 1 are fractions and are scaled to percentage points. Tolerances fixed at 2, 5 and 10 points.
    # Unpaired and run-level: the record has no per-task outcomes. Hand check: analysis/out/equivalence.csv.
    import re
    from scipy import stats as sps
    inc = re.compile(r"rate|accura|pass|resolv|success|\bEX\b|Opt@1", re.I)
    exc = re.compile(r"F1|R2|reward|score|HOTA|points", re.I)
    eq_rows = []
    for e in elig:
        if not inc.search(e['metric']) or exc.search(e['metric']):
            continue
        a, b = runs[(e['adapter'], e['entry'])]
        k = 100 if max(a + b) <= 1 else 1
        a, b = [x * k for x in a], [x * k for x in b]
        d = st.mean(b) - st.mean(a)
        va, vb = st.variance(a) / len(a), st.variance(b) / len(b)
        se = math.sqrt(va + vb)
        if se == 0:
            eq_rows.append(dict(adapter=e['adapter'], entry=e['entry'], metric=e['metric'], n=f"{len(a)}x{len(b)}",
                                diff=round(d, 2), half90=0.0, overlap=e['overlap']))
            continue
        df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
        eq_rows.append(dict(adapter=e['adapter'], entry=e['entry'], metric=e['metric'], n=f"{len(a)}x{len(b)}",
                            diff=round(d, 2), half90=round(sps.t.ppf(0.95, df) * se, 2), overlap=e['overlap']))
    with (OUT / "equivalence.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(eq_rows[0])); w.writeheader(); w.writerows(eq_rows)
    pas = [r for r in eq_rows if r['overlap']]
    deg = [r for r in pas if r['half90'] == 0]
    nd = [r for r in pas if r['half90'] > 0]
    hw = sorted(r['half90'] for r in nd)
    print(f"[equiv] success-proportion entries: {len(eq_rows)} of {len(elig)} eligible; passing: {len(pas)}; "
          f"zero run spread (excluded): {len(deg)}; analysed: {len(nd)} ({sum(r['n'] == '2x2' for r in nd)} at 2x2)")
    print(f"[equiv] 90% CI half-width (points): median {st.median(hw):.1f}, IQR {hw[len(hw)//4]:.1f}-{hw[3*len(hw)//4]:.1f}, max {hw[-1]:.1f}")
    for dl in (2, 5, 10):
        ok = sum(abs(r['diff']) + r['half90'] < dl for r in nd)
        print(f"[equiv] passes whose 90% CI lies within +-{dl} points: {ok}/{len(nd)}")
    nd2 = [r for r in nd if r['adapter'] not in ("scicode", "webgen_bench")]  # partial-credit metrics removed
    print("[equiv] without scicode/webgen_bench: " + ", ".join(f"+-{dl}: {sum(abs(r['diff']) + r['half90'] < dl for r in nd2)}/{len(nd2)}" for dl in (2, 5, 10)))
    u = next(r for r in eq_rows if r['adapter'] == "usaco")
    print(f"[equiv] usaco 90% interval: [{u['diff'] - u['half90']:.2f}, {u['diff'] + u['half90']:.2f}] (overlap={u['overlap']})")


if __name__ == "__main__":
    main()
