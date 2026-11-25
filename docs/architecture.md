# Architecture: local parse experiment for DigUp

Status: proposed, waiting for review. Date: 2026-11-24.
Scope: this change and the parts of DigUp it touches. This is not a retro-documentation of DigUp.

## Visual Level

```mermaid
flowchart TD
    A[Pick ten artifacts and ten questions] --> B[Freeze them in a git commit]
    B --> C[Ask the ten questions on the originals in DigUp]
    C --> D{Is the expected page in the top three?}
    D -- yes --> E[Log a pass and stop for that question]
    D -- no --> F[Parse the failing document with Tesseract, then with OCRia-nano]
    F --> G{Offline, engine named in log, finished in time?}
    G -- no --> H[Abort the run and delete derived output]
    G -- yes --> I[Write one Markdown file per page with provenance]
    I --> J{Do source, page, numbers and headers match the page image?}
    J -- no --> K[Quarantine the page and log an automatic failure]
    J -- yes --> L[Copy pages into an isolated DigUp folder and ask all ten questions again]
    L --> M[Decide: adopt narrowly or reject]

    classDef today fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class C,D,E today
    class A,B,F,G,I,J,L,M new
    class H,K fail
```

Grey steps exist today (DigUp search). Blue steps are new. Red steps are failure paths. Only documents that fail the baseline are parsed. All ten questions run again at the end, so a regression on a passing question shows up.

Explainer (level 3): [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html)

## Complexity tier

**Single-process tool.** One script that a person runs by hand. It reads a manifest, calls a parser, writes files, and appends rows to a ledger. It has no server, no queue, no background worker and no second index.

A bigger tier is not justified. The experiment runs on about ten documents, on one machine, for one user. A smaller tier is not possible. A "single script" would mix parsing, verification and measurement. We split those into stages so that each stage writes its own ledger rows.

## Why the design looks like this

An **experiment** here means a measurement we can repeat. It is not a demo. Two ideas make the measurement trustworthy.

**Pre-registration.** We write the questions, the expected evidence and the pass thresholds before any parser runs. We commit them to git. Every ledger row stores that commit hash. If someone changes a question later, the hash no longer matches and the row is invalid. This stops us from tuning the test until OCRia looks good.

**Provenance.** Provenance means a record of where a piece of data came from. A derived Markdown file is a copy made by a program. It can contain errors. So each derived file carries the original path, a hash of the original, the page number, the engine and the engine version. DigUp results then point back to the real page, and a person can check the claim.

The pipeline writes **one Markdown file per page**, not one per document. A retrieval hit then names a page. A reviewer opens that page image and checks it. This costs more files in the index. See ADR-0002.

## Components

| Component | Job | Exists today |
|---|---|---|
| DigUp | Local semantic search over connected folders | yes |
| `manifest.jsonl` | Lists the ten artifacts, with hashes and page counts | no |
| `questions.jsonl` | Ten frozen questions with expected evidence | no |
| Stage script | Runs one stage: baseline, tesseract or ocria | no |
| LiteParse | Local parser. Calls Tesseract or OCRia-nano | no |
| Derived folder | Page Markdown and JSON, one subfolder per engine | no |
| `ledger.jsonl` | Append-only result rows | no |

## Data flow and boundaries

Originals are read-only. The stage script never writes beside an original. It writes only under `working-set/experiment-outputs/derived/<engine>/`. DigUp connects to one engine folder at a time. This is the isolation that lets us compare engines.

Document contents never leave the machine. AGENTS.md sets this rule. The one allowed network use is a one-time model download at install. That download carries no document content. A parse run must prove it is offline (see `logic_flow.md`).

Deployment shape: none. The script runs from a terminal. Rollback is deleting the derived folder and disconnecting it in DigUp.

## Tradeoffs

| Choice | Benefit | Cost |
|---|---|---|
| Parse only baseline failures | Less work, clear question | The Tesseract vs OCRia comparison may have only 3 or 4 documents |
| One file per page | Page-level audit | More files, and tables that cross pages split in two |
| Separate folder per engine | Clean comparison | Two re-index passes in DigUp |
| Manual page-image check | Catches silent number errors | Slow, and it does not scale past the experiment |

With n of 3 or 4, the result is a case study. It is not a benchmark. The reports must say so.

## Open questions

1. **Backend selection. Answered 2026-11-24 from the LiteParse README.** The flag is `lit parse --ocr-backend tesseract|ocria-nano`. Danger: after `lit models pull ocria-nano`, ocria-nano becomes the default. A run with no flag then uses OCRia. Every run must pass the flag. Plumbing result 2026-11-24: LiteParse 2.21.2 does not name the engine in its log. The log differs, though. An ocria-nano run prints `table model` and `table renders` lines. A Tesseract run does not. ADR-0003 now asserts on that signature.
2. **Default OCR. Answered.** The default before the pull is Tesseract. `evaluation-plan.md` step 2 "without optional OCR models" means the same thing. Not the same as `--no-ocr`.
3. **Confound found.** With ocria-nano, pages render at 250 dpi and LayoutNet (a table and layout model) runs. With Tesseract, pages render at 150 dpi. A Tesseract vs OCRia result then mixes engine, dpi and layout model. Decide: pass the same `--dpi` to both, or report the difference as part of "OCRia-nano as shipped". Pick one before the freeze.
3a. **Regression check.** `docs/evaluation-plan.md` requires "regresses on none". A failures-only run cannot show regression. This design asks all ten questions again at the end for that reason. Confirm you accept the extra step.
4. **Reading rank from DigUp. Answered.** DigUp 0.6.1 ships a CLI at `/Applications/DigUp.app/Contents/Helpers/digup`. `digup search <words> --json -n 10` returns ranked results. `--index DIR` uses a separate index folder. `digup estimate` and `digup status` report storage. So no hand-typed ranks, and no need to connect or remove folders in the app. Each engine gets its own `--index` folder. Plumbing result: `search --json` returns a list. Rank is the list position. Each item has `path`, `score`, `cosine`, `keyword_rank`, `z` and `excerpt`. The `path` holds the artifact id and page. A result that fails DigUp's z-gate is not returned, so "not found" means rank null. Still open: what `digup eval <queries.json>` expects.
5. **Proving offline. Answered by test.** `sandbox-exec -p '(version 1)(allow default)(deny network*)' <cmd>` blocked a request that succeeded without it (curl returned 000 and exit 6, versus 200). Wrap `lit parse` in it. Plumbing result: `lit parse` (both engines), `digup index` and `digup search` all ran under the network-denied sandbox. Put `--index` after the subcommand: `digup index <folder> --index DIR`. `sandbox-exec` is deprecated by Apple but works on this machine.
5a. **Model license. Read 2026-11-24, not legal advice.** The ocria-nano model is under a modified OpenRAIL-M license, not Apache. Evaluating and benchmarking, including publishing results, counts as Research Purposes. Personal use is allowed. Commercial use is restricted if you or your employer made over $2M revenue or raised over $2M. Any use in a "Competing Service" (document parsing or OCR, including an API) is restricted outside research. Decide before any adoption into a product that DigUp stays personal. The pull installed 75.3 MB into `~/.cache/liteparse/models/ocria-nano`.
6. **Source of the ten artifacts.** If any artifact holds private data, the public write-up must remove it. Decide which artifacts are public or synthetic before the freeze.
7. **Blind expected evidence.** Decide who writes the expected evidence. It must be written before anyone sees parser output.
8. **Model claims.** The research note cites a release blog for OCRia-nano. Verify at install that it exists, its license, its size, and that it runs on CPU.
9. **Teach-back. Replaced 2026-11-24.** At your request, the teach-back questions are removed. Instead, Claude explains the two topics and you take a short multiple-choice quiz. Code still waits for your design-doc approval.
