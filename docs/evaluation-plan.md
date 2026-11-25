# Retrieval and parser evaluation

## Question

Does local document preprocessing make DigUp materially better at recovering engineering evidence?

## Baseline

Use DigUp directly on a small set containing:

- two normal text PDFs;
- two scanned PDFs;
- two PDFs with tables or charts;
- two architecture diagrams;
- two project Markdown documents.

Write ten questions before parsing. Each question must name the expected source artifact and the evidence needed from it.

## Measures

| Measure | Adoption threshold |
|---|---|
| Expected artifact in top three | Improves over baseline on at least 3 queries and regresses on none |
| Numeric/table fidelity | No material value/header association errors |
| Provenance | Every result maps back to source file and page |
| Locality | No network transfer of document contents |
| Added storage | Reported and bounded before adoption |
| Operational cost | No always-on worker or second permanent vector index |

## Experiment order

1. Record the DigUp-only baseline.
2. Try LiteParse without optional OCR models.
3. Test OCRia-nano only on documents that failed the baseline.
4. Put derived Markdown in an isolated DigUp folder.
5. Repeat the same ten questions.
6. Adopt, reject, or narrow the parser based on measured retrieval changes.

Do not test OCRia-1.5 cloud parsing until a document defeats the local path and the user approves the exact upload.

