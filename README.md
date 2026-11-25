# DigUp parse experiment

A frozen, pre-registered test of one question: does local OCR preprocessing (LiteParse with Tesseract or OCRia-nano) help DigUp, a Mac app that searches your own files by meaning, find pages it misses?

## Result (v1, 2026-11-25)

DigUp alone found the right page for 9 of 10 questions. The one miss was a dense table in a public paper. Both engines kept every number on that page and both broke the table structure. Neither fixed the miss. The decision is to reject this preprocessing for PDFs with a text layer and dense tables. One failing document means this is a case study, not a benchmark. Benefit on real scans is untested.

Start with `docs/plumbing-result.md`, `experiments/protocol.md` and `experiments/runs/REVIEW-q02.md`. The design docs are `docs/architecture.md`, `docs/adr.md`, `docs/logic_flow.md` and `docs/api.md`.

## About this copy

This is a clean public copy of a private working repository. It leaves out:

- four of the ten test artifacts, copied from private projects (`a07` to `a10`). Their paths, hashes, questions and expected evidence are marked `withheld`;
- the raw per-question search results, because they hold excerpts of those private files;
- the draft write-up page that names them.

Ledger rows keep their original commit hashes. Those hashes belong to the private repository, so this copy cannot verify them. It also cannot re-run end to end, because the four private artifacts are missing. To re-run, replace them with four files of your own and rebuild the manifest. The public files (RFC 9293, three arXiv papers, and synthetic scans of an arXiv paper) are not included. The manifest lists their sources.

## Original project notes

Personal, local-first retrieval workspace for finding engineering artifacts by meaning rather than filename. DigUp remains the search interface. This repository owns the retrieval-quality evaluations, optional local preprocessing for documents DigUp cannot read well, and the decisions about privacy, storage and indexing scope. See `AGENTS.md` for the local boundaries.
