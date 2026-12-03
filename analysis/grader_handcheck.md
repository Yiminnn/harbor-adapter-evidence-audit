# Hand-check of grader_coding.py (2026-12-02)

**Positives, G1 (separate verifier), 2/2 confirmed:** contractbench and programbench task templates set
`environment_mode = "separate"` (programbench also has `[verifier.environment]`).

**Positives, G2 (LLM API key in `[verifier.env]`), 13/13 consistent with an LLM in grading:**
aa-lcr, bixbench, financeagent, omnimath, simpleqa (key + `MODEL_NAME`); clbench, gaia2, hle (key + `JUDGE_MODEL`);
agentpersonabench (key + `ADHERENCE_JUDGE_MODEL`); scienceagentbench (key + `VISUAL_JUDGE_MODEL`, emitted from Python);
webgen_bench (`VLM_API_KEY` + `VLM_MODEL`); seal0 (key; `tests/test_outputs.py` references the API);
kramabench (key; `tests/evaluate.py` has an `llm_paraphrase` score type).

**Negatives, random sample (random.Random(20261202).sample of the 90 sorted names, n=10):** crustbench,
swebench_multilingual, gso, abc-bench, codepde, refav, scicode, gpqa-diamond, qcircuitbench: task.toml template
has neither `environment_mode` nor an API key; evoeval has no task.toml template (API keys appear only in its
run config `evoeval.yaml`). README grep for judge wording: none. No missed positive.

G3 (README wording) positives were not hand-checked; G3-only adapters (ace-bench, crmarena, deepsynth, ineqmath,
strongreject, theagentcompany, widesearch) are reported as a README signal, not as verified judge use.
