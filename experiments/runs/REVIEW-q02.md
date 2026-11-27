# Review of LoRA page 6 (q02), by Claude against the rendered page image, 2026-11-25

> **Scope correction, 2026-11-27.** One AI assistant did this review. No person checked it. It compared the two DeBERTa rows and the table structure on page 6 only, so "all numbers present and correct" below means the values in those two rows. In the ocria-nano fine-tuned row, the CoLA and QNLI values are in swapped order. All pages were indexed before this review. See `docs/deviations.md`.

Truth (page image, Table 2): DeBXXL (FT)* 1500.0M 91.8 97.2 92.0 72.0 96.0 92.7 93.9 92.9 91.1. DeBXXL (LoRA) 4.7M 91.9 96.9 92.6 72.4 96.0 92.9 94.9 93.0 91.3.

Tesseract (run at 250 dpi): all numbers present and correct. The FT and LoRA rows merge into one line. The LoRA columns QNLI to Avg. float in a separate block, with no header. The header QQP, RTE, STS-B, Avg. sits in another table. Verdict: FAIL, detached header.

ocria-nano: all numbers present and correct. The header cells run in the order QQP, RTE, Avg., STS-B, which is wrong. One merged cell holds both row labels. The LoRA values sit in one cell with no row label. Verdict: FAIL, detached row label and misordered header.

Retrieval: neither engine put page 6 in the top 10 for q02. Rank null for both. Baseline was also null.

Post-hoc probe (not evidence, query written after seeing results): "DeBXXL LoRA 4.7M GLUE adaptation methods table" ranked the original PDF page 6 first in both indexes. So page 6 was indexed and findable. The miss comes from the wording of q02, not from extraction.
