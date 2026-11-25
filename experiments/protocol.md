# Frozen protocol, experiment v1

Status: FROZEN 2026-11-25 on user approval. The two values marked (PROPOSED) were accepted as written. Never edit this file or the questions after the freeze. A change means a new experiment version with a new commit.

## Rules

- OCR dpi: both engines run with `--dpi 250` (decided 2026-11-24). The table model still runs with ocria-nano. Report that as part of the engine.
- Every `lit parse` call passes `--ocr-backend`.
- Every `lit parse` and `digup` call runs under `sandbox-exec` with the network denied.
- Pass for a question: the expected page is in the top 3 results of `digup search --json -n 10` AND the result shows the expected evidence.
- Automatic failure: any corrupted number, detached table header, or missing source and page. Rank does not rescue it.
- Only documents with a baseline failure are parsed. All ten questions run again at the end.
- Adoption threshold (from `docs/evaluation-plan.md`): better on at least 3 questions and worse on none.
- Time limit per document per engine: 600 s (PROPOSED).
- Storage bound for derived output per engine: 100 MB (PROPOSED).
- A person checks each parsed page against the page image.
- A result with n failing documents under 5 is reported as a case study, not a benchmark.
- Cloud parsing is out of scope for v1.
