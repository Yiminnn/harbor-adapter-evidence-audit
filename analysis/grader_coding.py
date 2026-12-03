#!/usr/bin/env python3
"""Mechanical coding of grader setup for all 90 merged adapters (adapters main @ 1e2b71e).

Rule G1 (separate verifier): some text file under src/<adapter>/ (task template or the
  generator code that writes task.toml) contains `environment_mode = "separate"` or a
  `[verifier.environment]` table (which implies "separate"; otherwise Harbor defaults to
  "shared", i.e. the verifier runs in the agent's environment; Harbor main @ fc5ab8e,
  src/harbor/models/task/config.py, saved as data/raw/harbor_2026-12-02/task_config_fc5ab8e.py).
Rule G2 (LLM access in the verifier): some text file under src/<adapter>/ contains a
  `[verifier.env]` table that sets a key containing API_KEY, or the same table emitted
  from Python as a string. This codes what the task *declares*, not whether every task
  of the adapter calls an LLM at grading time.
Rule G3 (README mention): src/<adapter>/README.md matches
  /llm[- ]as[- ]a[- ]judge|llm judge|judge model|llm-based judge|llm grader/i.
A random sample of 10 adapters (seed 20261202) is printed for hand-checking against the
README; results of the hand-check are recorded in analysis/grader_handcheck.md.
"""
import random
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "data" / "raw" / "adapters_2026-12-02" / "src"
SEP = re.compile(r'environment_mode\s*=\s*\\?"separate\\?"|\[verifier\.environment\]')
VENV = re.compile(r"\[verifier\.env\](.*?)(?:\n\s*\[|\Z)", re.S)


def files(a):
    for p in a.rglob("*"):
        if p.is_file() and p.suffix in {".toml", ".py", ".j2", ".tmpl", ".txt", ""} and p.stat().st_size < 2_000_000:
            try:
                yield p, p.read_text(errors="ignore")
            except OSError:
                pass


def code(a):
    sep = llm = False
    for _, t in files(a):
        sep |= bool(SEP.search(t))
        for m in VENV.finditer(t):
            llm |= "API_KEY" in m.group(1)
    return sep, llm


if __name__ == "__main__":
    adapters = sorted(p for p in SRC.iterdir() if p.is_dir())
    res = {a.name: code(a) for a in adapters}
    print(f"adapters={len(res)} separate_verifier={sum(s for s, _ in res.values())} "
          f"{sorted(k for k, (s, _) in res.items() if s)}")
    print(f"verifier gets an LLM API key={sum(l for _, l in res.values())}")
    print("llm:", sorted(k for k, (_, l) in res.items() if l))
    rd = re.compile(r"llm[- ]as[- ]a[- ]judge|llm judge|judge model|llm-based judge|llm grader", re.I)
    g3 = {a.name for a in adapters if (a / "README.md").exists() and rd.search((a / "README.md").read_text(errors="ignore"))}
    g2 = {k for k, (_, l) in res.items() if l}
    print(f"G3 README mentions LLM judge={len(g3)}; G2 or G3={len(g2 | g3)}; G3 only={sorted(g3 - g2)}; G2 only={sorted(g2 - g3)}")
    sample = random.Random(20261202).sample(sorted(res), 10)
    print("hand-check sample:", sample)
