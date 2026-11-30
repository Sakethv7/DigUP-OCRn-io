# v2: DigUp code search against a keyword search (2026-11-29)

A separate test from v1. It uses no OCR. The code searched is the public repository [geo-agent-bench](https://github.com/Sakethv7/geo-agent-bench) at commit `5382e9e`. Read `protocol.md` for the frozen rules and `../../docs/v2-code-result.md` for the result and its limits.

Claude, an AI coding assistant, wrote the questions, the expected lines, the keyword search and the scorer. No person checked the expected lines.

## Recount the scores

This needs Python 3.10 or later. It needs no DigUp app, index or network.

```bash
python3 experiments/v2-code/rescore.py
```

## What changed in this public copy

- In the saved DigUp results and any other file that held it, the local folder of the code copy is replaced with `<corpus>`. Nothing else in those files changed.
- `rescore.py` is new. It uses the frozen `score.py`.
- `run_code_stage.py` cannot re-run here. It needs the DigUp app, its saved index and the private repository's history.
- `ledger.jsonl` keeps commit hashes from the private repository, so this copy cannot verify them. Those hashes are also the only proof here of the order of the freeze and the run.
