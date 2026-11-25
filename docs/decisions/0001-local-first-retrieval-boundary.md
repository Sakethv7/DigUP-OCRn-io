# ADR-0001: Keep DigUp primary and evaluate local parsing separately

- Status: proposed
- Date: 2026-11-24
- Understanding check: replaced 2026-11-24. The teach-back questions are removed. Claude explains the topics and the user takes a short multiple-choice quiz before any CLI or automated ingestion interface is built.

## Context

DigUp already performs local semantic retrieval over selected code, documents, screenshots, and images. Its code-folder estimator showed that FactoryMind contributes only 24 eligible files and roughly 630 KB of index, while ignored data, environments, and generated content do not enter the code index.

OCRia-1.5 is a LlamaParse cloud model for preserving structure in complex tables, charts, forms, and visual grounding. It does not navigate codebases and does not provide DigUp's working-set controls.

LiteParse with OCRia-nano is a smaller local CPU parser that can produce Markdown from PDFs, Office documents, and images. It may improve retrieval when a source is scanned or structurally complex.

## Decision

Use DigUp as the only search index for the initial project. Evaluate LiteParse/OCRia-nano only as an optional, local preprocessing stage for difficult documents. Do not add LlamaCloud Index v2 or OCRia-1.5 during the scaffold.

## Invariants

1. Original files remain authoritative and unchanged.
2. Every derived document records its source path, parser, parser version, and processing time.
3. No cloud upload occurs without explicit file-and-destination approval.
4. Derived files stay in a bounded cache and can be regenerated.
5. A parser is adopted only if it improves retrieval on a fixed evaluation set.

## Failure modes

- OCR changes a number or detaches a table header from its values.
- Derived Markdown outranks the original but contains an extraction error.
- A folder rule ingests private or irrelevant material.
- Duplicate originals and derivatives produce noisy search results.
- A cache grows without a storage bound.
- Cloud parsing crosses the intended privacy boundary.

## Rejected alternatives

- **Index every project and photo:** rejected because it increases noise and background cost without a retrieval-quality hypothesis.
- **Adopt OCRia-1.5 immediately:** rejected because it is cloud parsing and solves document structure, not cross-codebase navigation.
- **Add LlamaCloud Index v2 now:** rejected because it duplicates DigUp's index, adds another retrieval surface, and requires a paid cloud boundary.
- **Build a custom vector database:** rejected because there is no measured retrieval gap requiring one.

## Rollback

Parser experiments must write only inside a disposable derived-output directory. Rollback is removal of that derived directory and its DigUp folder connection; original artifacts are untouched.

