# Citation audit (2026-12-03)

Tool: citation-management `validate_citations.py paper/refs.bib --manuscript paper/main.tex`.
Before: 11 entries, 11 cited, 0 unresolved, 0 unused, 0 errors, 5 warnings (missing pages).
After: 0 errors, 2 warnings (ICLR 2026 proceedings have no page numbers; left as is).

Each entry checked against OpenAlex (`api.openalex.org/works/doi:10.48550/arXiv.<id>`) and, where a DOI exists, CrossRef.

| Key | Verified record | Change |
|---|---|---|
| harbor2026 | arXiv:2609.04298, 2026, Shi, Lin, Zhu, ... (126 authors); OpenAlex lists arXiv only | none (eprint duplication removed in round 2) |
| harboradaptersdocs | docs/adapters.mdx @1e2b71e (snapshot in data/raw) | none |
| he2026vitabench | arXiv:2509.26490; OpenAlex: ICLR 2026 proceedings (proceedings.iclr.cc); 16 authors match | added note arXiv id |
| merrill2026terminalbench | arXiv:2601.11868; OpenAlex: ICLR 2026 proceedings | added note arXiv id |
| zhu2025abc | CrossRef 10.52202/085713-5547: "Establishing Best Practices in Building Rigorous Agentic Benchmarks", NeurIPS 38, pp. 184435-184475 | title changed from arXiv wording ("for") to published wording ("in"); volume, pages, DOI added |
| reuel2024betterbench | CrossRef 10.52202/079017-0685: NeurIPS 37, pp. 21763-21813 | volume, pages, DOI added |
| carro2026prepeval | No indexed paper (OpenAlex search empty); project page prep-eval.github.io/prep-eval, PDF dated 2026-02-06, authors from PDF | none (cited as misc, v1.0) |
| ghosh2026evalcards | arXiv:2606.09809, 2026, Ghosh, Reuel, Chim, ...; OpenAlex lists arXiv only | none |
| zheng2023judging | CrossRef 10.52202/075280-2020: NeurIPS 36, pp. 46595-46623 | volume, pages, DOI added |
| miller2024errorbars | arXiv:2411.00640, 2024, Evan Miller; OpenAlex lists arXiv only | none |
| bench2evidence | bench-to-evidence.github.io (snapshot data/raw/bridge_site_2026-12-02.html) | none |

No fabricated fields found; no entries added.
