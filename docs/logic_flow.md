# Logic flow

Status: proposed, waiting for review. Date: 2026-11-24.

## Visual Level

```mermaid
flowchart TD
    A[Start a stage for one failing document] --> B{Is the working tree equal to the frozen commit?}
    B -- no --> X[Refuse to run]
    B -- yes --> C{Is the network blocked?}
    C -- no --> Y[Abort and delete derived output]
    C -- yes --> D[Parse with the named engine]
    D --> E{Did the log name that engine and did parsing finish in time?}
    E -- no --> Y
    E -- yes --> F[Write page Markdown and JSON with provenance]
    F --> G{Does every file map to a source path and page?}
    G -- no --> Z[Quarantine the page and log a failure]
    G -- yes --> H{Do numbers and headers match the page image?}
    H -- no --> Z
    H -- yes --> I[Copy the page into the isolated DigUp folder]

    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class A,B,C,D,E,F,G,H,I new
    class X,Y,Z fail
```

Blue is new. Red is a failure path. The chart shows one document in one stage. The stage script runs it once per engine.

Explainer (level 3): [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html)

## Run order

A **run** is one pass of one stage over the manifest. There are three stages. They run in this order.

1. **baseline.** Ask all ten questions on the original files in DigUp. Record the rank of the expected page. No parser runs.
2. **tesseract.** For each document that failed the baseline, parse with Tesseract. Write page files to `derived/tesseract/`. Connect only that folder to DigUp. Ask all ten questions. Record the rows.
3. **ocria.** Repeat step 2 with OCRia-nano and `derived/ocria/`. Disconnect the Tesseract folder first.

Between stages, a person reviews the ledger and may write the next hypothesis. No run changes a fixture.

## State of one document

```mermaid
stateDiagram-v2
    [*] --> frozen
    frozen --> baseline_pass: expected page in top 3
    frozen --> baseline_fail: expected page not in top 3
    baseline_fail --> parsed: parser finished
    baseline_fail --> parse_failed: timeout or abort
    parsed --> verified: fidelity check passes
    parsed --> quarantined: fidelity or provenance fails
    verified --> compared: all ten questions asked again
    compared --> decided
    baseline_pass --> decided
    parse_failed --> decided
    quarantined --> decided
```

Each state change appends one ledger row. A document in `quarantined` or `parse_failed` never enters DigUp.

## Failure and retry rules

| Event | Action | Retry |
|---|---|---|
| Working tree differs from frozen commit | Refuse to run | No. Commit a new frozen experiment |
| Network is not blocked | Abort, delete derived output | Yes, after the block is fixed |
| Parser log names a different engine | Abort, delete derived output | No. Fix the flag first |
| Parser exceeds the time limit | Log `timeout`, stop this document | No. A retry would hide slow cases |
| A page file has no source path or page | Quarantine, log `provenance` | No |
| A number or header differs from the page image | Quarantine, log `fidelity`. Automatic failure | No |
| Derived folder is over the storage bound | Abort the stage | Yes, after a person raises the bound and records why |

A retry never changes a number already in the ledger. It adds a new row with a new `run_id`.

## Fidelity check

For the experiment, a person opens each parsed page next to the original page image. The person checks:

- every number against the image;
- every table header against its column values;
- the page number against the file name.

One mismatch is an automatic failure. Retrieval rank does not rescue it. A script may help by listing numbers that differ between the Tesseract and OCRia page files. That list is a hint. It is not a pass.

## Cleanup

After the final decision:

1. Disconnect the derived folder in DigUp. Report the exact folders you disconnected.
2. Delete `working-set/experiment-outputs/derived/`.
3. Keep `manifest.jsonl`, `questions.jsonl` and `ledger.jsonl`. They are the evidence.
