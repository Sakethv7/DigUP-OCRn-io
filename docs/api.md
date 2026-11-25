# Interface contracts

Status: proposed, waiting for review. Date: 2026-11-24.

All names here are proposals. Nothing exists yet.

## Visual Level

```mermaid
flowchart TD
    A[manifest.jsonl and questions.jsonl] --> B[Stage script]
    B --> C{Do inputs and tree match the frozen commit?}
    C -- no --> D[Exit with an error code and write no rows]
    C -- yes --> E[Page Markdown and JSON with provenance]
    E --> F[DigUp isolated folder]
    B --> G[ledger.jsonl rows]

    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class A,B,C,E,F,G new
    class D fail
```

Blue is new. Red is failure. The chart shows what goes into the stage script and what comes out.

Explainer (level 3): [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html)

## Review class

AGENTS.md says a CLI contract is review-required. This script is a disposable experiment tool that one person runs by hand. It is not a public interface. If anyone wires it to a watcher, a schedule or automatic ingestion, stop and ask for review first.

## `manifest.jsonl`

One JSON object per line. One line per artifact.

| Field | Type | Meaning |
|---|---|---|
| `artifact_id` | string | Short stable id, for example `a03` |
| `path` | string | Absolute path of the original. Never rewritten |
| `sha256` | string | Hash of the original at freeze time |
| `pages` | integer | Page count. 1 for a non-paged file |
| `doc_class` | enum | `text_pdf`, `scanned_pdf`, `table_pdf`, `diagram`, `markdown` |
| `sensitivity` | enum | `public`, `synthetic`, `private` |
| `origin` | string | Source URL, or original path of the copied file |

Invariant: the `sha256` must match the file when a run starts. If not, the run exits with code 3.

## `questions.jsonl`

| Field | Type | Meaning |
|---|---|---|
| `qid` | string | For example `q07` |
| `text` | string | The question, as typed into DigUp |
| `expected_artifact_id` | string | Must exist in the manifest |
| `expected_pages` | integer[] | Pages that hold the evidence |
| `expected_evidence` | string | The exact value or phrase a correct answer needs |
| `written_before_parse` | boolean | Must be true |

## Derived page file

Path: `working-set/experiment-outputs/derived/<engine>/<artifact_id>__p<NNN>.md`. A JSON sidecar has the same name and a `.json` suffix. The JSON holds the parser's page-scoped output for verification.

The Markdown starts with this front matter:

```yaml
source_path: /abs/path/to/original.pdf
source_sha256: <hash>
page: 12
engine: tesseract        # or ocria-nano
engine_version: <string from the parser>
engine_asserted: true
parsed_at: 2026-11-24T14:03:00Z
run_id: r-0003
frozen_commit: <git hash>
```

Invariants:

1. `source_path` and `page` are present and match the file name.
2. The body is derived text only. No hand edits.
3. The original file is never changed.

A file that breaks an invariant is quarantined and never copied into the DigUp folder.

## `ledger.jsonl`

Append-only. One row per question per stage per document state change.

| Field | Type | Meaning |
|---|---|---|
| `run_id` | string | One per stage run |
| `frozen_commit` | string | Hash of the frozen experiment |
| `stage` | enum | `baseline`, `tesseract`, `ocria` |
| `qid` | string | Question id, or `null` for a document-level row |
| `artifact_id` | string | Document id |
| `rank` | integer or null | Rank of the expected page. Null if not found |
| `answer_correct` | boolean or null | Matches `expected_evidence` |
| `fidelity` | enum | `pass`, `fail`, `not_checked` |
| `failure_reason` | enum or null | `timeout`, `provenance`, `fidelity`, `abort_online`, `abort_engine`, `abort_storage` |
| `elapsed_s` | number | Wall time for the stage on this document |
| `derived_bytes` | integer | Size of the derived output for this document |
| `peak_bytes` | integer | Peak extra storage seen during the stage |
| `network_blocked` | boolean | Result of the offline check |
| `engine_asserted` | boolean | The log named the requested engine |

A row with `fidelity: fail` counts as a failed answer, whatever `rank` says.

## Stage script

Proposed call:

```bash
python experiments/run_stage.py --stage tesseract --manifest experiments/manifest.jsonl --questions experiments/questions.jsonl
```

`--stage` is `baseline`, `tesseract` or `ocria`. The script takes no other option that changes behavior. The engine follows from the stage. This keeps ADR-0003 simple.

Exit codes:

| Code | Meaning |
|---|---|
| 0 | Stage finished. Rows written |
| 2 | Working tree differs from the frozen commit |
| 3 | An original's hash differs from the manifest |
| 4 | Network not blocked |
| 5 | Parser log did not name the requested engine |
| 6 | Storage bound exceeded |

On any non-zero exit, the script writes a ledger row only for codes 4, 5 and 6, deletes the derived output of the current stage, and prints one line in plain text. It prints no Markdown.

## DigUp contract

DigUp is an existing tool. Verified 2026-11-24 on DigUp 0.6.1: it ships a CLI at `/Applications/DigUp.app/Contents/Helpers/digup`. The stage script uses only these commands:

```bash
digup --index <scratch-dir> index <derived-engine-folder>
digup --index <scratch-dir> search <question words> --json -n 10
digup --index <scratch-dir> status
```

`--index <scratch-dir>` keeps the experiment out of the app's own index. The script never uses the app's default index, and never connects, removes or re-indexes a folder in the app. This follows AGENTS.md.

Not verified yet: the JSON field names of `search --json`, and whether these commands run under `sandbox-exec` with the network denied. Check both on the plumbing run.

## LiteParse contract

Verified from the LiteParse README (v2.14.x):

```bash
lit parse <file> --format json     --ocr-backend tesseract|ocria-nano --dpi <n> --target-pages <list>
lit parse <file> --format markdown --ocr-backend tesseract|ocria-nano --dpi <n> --target-pages <list>
lit models list
```

Every call passes `--ocr-backend`. Never rely on the default, because the default changes after `lit models pull ocria-nano`.
