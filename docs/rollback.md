# Rollback procedure

Applies to the DigUp parse experiment. Date: 2026-11-24.

Originals are never changed, so rollback never touches them.

## Undo one stage

1. Delete `working-set/experiment-outputs/derived/<engine>/`.
2. Delete `experiments/scratch-index/<engine>/`.
3. Keep `experiments/ledger.jsonl`. Add no row by hand. A later run adds a row with a new `run_id`.

## Undo the whole experiment

1. Delete `working-set/experiment-outputs/derived/`.
2. Delete `experiments/scratch-index/`.
3. If you installed OCRia-nano, run `lit models list`, then `lit models rm ocria-nano`.
4. Keep `manifest.jsonl`, `questions.jsonl` and `ledger.jsonl`. They are the evidence.

## What is never touched

- The DigUp app's own index. The experiment uses `digup --index experiments/scratch-index/<engine>` only.
- Any folder connected in the DigUp app.
