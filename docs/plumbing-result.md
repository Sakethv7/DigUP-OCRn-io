# Plumbing test result

Date: 2026-11-24. **Excluded from adoption evidence.** This test checks the pipes, not the engines.

Input: `experiments/plumbing/synthetic_two_page.pdf`, made by `make_fixture.py`. Synthetic, two image-only pages. Page 2 has a four-row table.
Versions: LiteParse 2.21.2, ocria-nano 1.0.0, DigUp 0.6.1.

## What worked

| Check | Result |
|---|---|
| Page mapping (`--target-pages`, `page` in JSON, `__pNNN` file names) | works |
| Engine choice by `--ocr-backend` | works |
| No flag after the model pull | uses ocria-nano (log shows `table model`) |
| `lit parse`, both engines, network denied | works |
| `digup index` and `digup search --json`, network denied | works |
| Separate index per engine with `--index` | works, about 100 KB each |
| Provenance front matter validates | works |

## What we learned

1. The LiteParse log does not name the engine. ADR-0003 asserts on a log signature instead.
2. Tesseract at 150 dpi changed `5.9` to `59` and `5.4` to `54`, and split the table header from its rows. OCRia-nano at 250 dpi read all values correctly and kept the table whole. This is one synthetic page. It proves nothing about the engines. It shows the failure type the fidelity check must catch.
3. DigUp ranked page 2 first with both engines, though one engine had corrupted numbers. Retrieval rank alone would have hidden the error. This supports the automatic-failure rule.
4. DigUp returns only results that pass its z-gate. Rank null means not returned.
5. The dpi and layout-model confound is real. Tesseract used 150 dpi. OCRia-nano used 250 dpi plus a table model.

## Not done

- No real artifacts, no manifest rows, no questions. Those come next.
- The stage script `run_stage.py` is not written.
