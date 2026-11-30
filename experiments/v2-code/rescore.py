"""Recount the v2 line hits from the saved results. Needs no DigUp app, index or network.
Usage: python3 experiments/v2-code/rescore.py"""
import json
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parent
sys.path.insert(0, str(V2))
import score

PREFIX = "<corpus>/"


def normalise(results: list[dict]) -> list[dict]:
    """Saved DigUp results are raw. Saved keyword results already have this shape."""
    if results and "start_line" in results[0]:
        return results
    return [{"rank": i, "path": r["path"].removeprefix(PREFIX),
             "start_line": r.get("loc") if r.get("segment") == "lines" else None,
             "end_line": r.get("loc_end")} for i, r in enumerate(results, 1)]


def main() -> None:
    questions = [json.loads(line) for line in (V2 / "questions.jsonl").read_text().splitlines()]
    run = next((V2 / "runs").iterdir())
    for kind in ("behaviour", "name"):
        for method in ("digup", "keyword", "digup_nogate"):
            ranks = []
            for q in (q for q in questions if q["type"] == kind):
                saved = json.loads((run / f"{q['qid']}-{method}.json").read_text())
                ranks.append(score.ranks(normalise(saved), q["expected"])[1])
            counts = " ".join(f"top{k} {sum(r is not None and r <= k for r in ranks)}/{len(ranks)}" for k in (1, 3, 10))
            print(f"{kind:9} {method:12} line hits: {counts}")


if __name__ == "__main__":
    main()
