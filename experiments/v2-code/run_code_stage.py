"""Run the v2 code search test once. See docs/api.md and experiments/v2-code/protocol.md.
Usage: python3 experiments/v2-code/run_code_stage.py"""
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

V2 = Path(__file__).resolve().parent
sys.path[:0] = [str(V2), str(V2.parent)]
import keyword_search
import schema as s
import score
from run_stage import DIGUP, ROOT, SANDBOX, offline

CORPUS = ROOT / "experiments/corpus/geo-agent-bench"
CORPUS_COMMIT = "5382e9ea81f0eab22bfc5519a99de6d89fd279f1"
INDEX = ROOT / "experiments/scratch-index/code-v2"
FROZEN = [f"experiments/v2-code/{n}" for n in (
    "questions.jsonl", "questions-before-code.jsonl", "dropped.md", "protocol.md", "stopwords.txt", "keyword_search.py", "score.py",
    "run_code_stage.py")] + ["experiments/run_stage.py", "experiments/schema.py"]
EXIT_OUTSIDE_CLONE = 7
METHOD_FLAGS = {"digup": [], "digup_nogate": ["--zgate", "-100"]}


def check_corpus(clone: Path, commit: str) -> None:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=clone, capture_output=True, text=True,
                              check=True).stdout.strip()
    if git("rev-parse", "HEAD") != commit or git("status", "--porcelain", "--ignored"):
        raise s.ExperimentError(s.EXIT_HASH_MISMATCH, "clone differs from the pinned commit")


def check_questions(questions: list[dict], before: list[dict]) -> None:
    """Wording must match the copy saved before any source file was read."""
    original = {q["qid"]: (q["type"], q["text"]) for q in before}
    if not all(q["expected"] and original.get(q["qid"]) == (q["type"], q["text"]) for q in questions):
        raise s.ExperimentError(s.EXIT_DIRTY_TREE, "a question changed or has no expected answer")


def word_overlap(question: dict, clone: Path, stopwords: set[str]) -> str:
    """How many question words appear in the expected lines. Shows wording bias."""
    text = "\n".join(
        "\n".join((clone / e["path"]).read_text().split("\n")[e["start_line"] - 1:e["end_line"]])
        for e in question["expected"]).lower()
    words = keyword_search.query_words(question["text"], stopwords)
    return f"{question['qid']} {question['type']}: {sum(w in text for w in words)}/{len(words)}"


def normalise(raw: list[dict], clone: Path) -> list[dict]:
    root, out = clone.resolve(), []
    for rank, r in enumerate(raw, 1):
        path = Path(r["path"]).resolve()
        if not path.is_relative_to(root):
            raise s.ExperimentError(EXIT_OUTSIDE_CLONE, "a result is outside the clone")
        start, end = r.get("loc"), r.get("loc_end")
        has_lines = r.get("segment") == "lines" and start is not None and end is not None
        out.append({"rank": rank, "path": path.relative_to(root).as_posix(),
                    "start_line": int(start) if has_lines else None,
                    "end_line": int(end) if has_lines else None})
    return out


def digup(args: list[str]) -> str:
    return subprocess.run([*SANDBOX, DIGUP, *args], check=True, capture_output=True, text=True).stdout


def collect(clone: Path, index: Path, questions: list[dict], stopwords: set[str],
            runs: Path) -> list[dict]:
    """Build a fresh index, search with every method, and return unsaved ledger rows."""
    shutil.rmtree(index, ignore_errors=True)
    index.mkdir(parents=True)
    runs.mkdir(parents=True)
    digup(["index", str(clone), "--code", "--index", str(index)])
    stretches = keyword_search.load_stretches(index / "code.sqlite", clone)
    rows = []
    for q in questions:
        for method in ("digup", "keyword", "digup_nogate"):
            t0 = time.time()
            if method == "keyword":
                results = raw = keyword_search.search(q["text"], stretches, stopwords)
            else:
                raw = json.loads(digup(["search", f"code: {q['text']}", "--json", "-n", "10",
                                        *METHOD_FLAGS[method], "--index", str(index)]))
                results = None
            elapsed = round(time.time() - t0, 3)
            (runs / f"{q['qid']}-{method}.json").write_text(json.dumps(raw, indent=1))
            results = normalise(raw, clone) if results is None else results
            file_rank, line_rank = score.ranks(results, q["expected"])
            rows.append({"method": method, "qid": q["qid"], "file_rank": file_rank,
                         "line_rank": line_rank, "n_results": len(results), "elapsed_s": elapsed})
    return rows


def main() -> int:
    try:
        commit = s.frozen_commit(ROOT, FROZEN)
        questions = s.read_jsonl(V2 / "questions.jsonl")
        check_questions(questions, s.read_jsonl(V2 / "questions-before-code.jsonl"))
        check_corpus(CORPUS, CORPUS_COMMIT)
        if not offline():
            raise s.ExperimentError(s.EXIT_ONLINE, "sandbox did not block the network")
        run_id = f"code-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
        stopwords = set((V2 / "stopwords.txt").read_text().split())
        rows = collect(CORPUS, INDEX, questions, stopwords, V2 / "runs" / run_id)
    except s.ExperimentError as e:
        print(f"error {e.code}: {e}")
        return e.code
    stamp = {"run_id": run_id, "frozen_commit": commit, "corpus_commit": CORPUS_COMMIT,
             "network_blocked": True}
    with (V2 / "ledger.jsonl").open("a") as f:
        for row in rows:
            f.write(json.dumps({**stamp, **row}, sort_keys=True) + "\n")
    print(score.report(rows, questions))
    print("question words found in the expected lines:")
    print("\n".join(word_overlap(q, CORPUS, stopwords) for q in questions))
    return 0


if __name__ == "__main__":
    sys.exit(main())
