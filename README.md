# DigUp parse experiment

A frozen, pre-registered test of one question: does local OCR preprocessing (LiteParse with Tesseract or OCRia-nano) help DigUp, a Mac app that searches your own files by meaning, find pages it misses?

## Result (v1, 2026-11-25, corrected 2026-11-27)

DigUp alone ranked the expected page or file in its top three for 9 of 10 questions. Only rank was scored. The frozen rule also required the expected evidence in the result, and that was not checked. The one miss was a dense table in a public paper, and neither engine changed its rank. One AI assistant review of that page found that both outputs broke the table structure. No person reviewed any page. My decision is to reject this preprocessing for PDFs with a text layer and dense tables. One failing document means this is a case study, not a benchmark. Benefit on real scans is untested.

An AI coding assistant (Claude) wrote the questions and scripts, ran the stages and did the one review. The earlier version of this page overstated the checks.

Start with `docs/deviations.md`. Then read `experiments/protocol.md`, `experiments/runs/REVIEW-q02.md` and `docs/plumbing-result.md`. The design docs are `docs/architecture.md`, `docs/adr.md`, `docs/logic_flow.md` and `docs/api.md`. The design docs describe the plan. Where they differ from what ran, `docs/deviations.md` is correct.

A [later check on the one miss](docs/later-checks.md), dated 2026-11-30, found that DigUp's default relevance cutoff hid both derived page 6 files. They ranked outside the top ten with the cutoff lowered, so the v1 result does not change.

## A second test: code search (v2, 2026-11-29)

DigUp put the expected code lines in its top three for 3 of 9 questions about what the code does. A keyword search did so for none. This is the smallest lead that wins under the frozen rule, and no person checked the expected lines. See [experiments/v2-code/](experiments/v2-code/README.md). You can recount these scores from the saved results.

## About this copy

This is a clean public copy of a private working repository. It leaves out:

- four of the ten test artifacts, copied from private projects (`a07` to `a10`). Their paths, hashes, questions and expected evidence are marked `withheld`;
- the raw per-question search results of v1, because they hold excerpts of those private files;
- the draft write-up page that names them.

Ledger rows keep their original commit hashes. Those hashes belong to the private repository, so this copy cannot verify them. It also cannot re-run end to end, because the four private artifacts are missing. To re-run, replace them with four files of your own and rebuild the manifest. The public files (RFC 9293, three arXiv papers, and synthetic scans of an arXiv paper) are not included. The manifest lists their sources.

## Original project notes

Personal, local-first retrieval workspace for finding engineering artifacts by meaning rather than filename. DigUp remains the search interface. This repository owns the retrieval-quality evaluations, optional local preprocessing for documents DigUp cannot read well, and the decisions about privacy, storage and indexing scope. See `AGENTS.md` for the local boundaries.
