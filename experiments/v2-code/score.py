"""Frozen scorer for the v2 code search test (ADR-0005)."""
from typing import Optional

MARGIN = 3
TOP_K = 3


def ranks(results: list[dict], expected: list[dict]) -> tuple[Optional[int], Optional[int]]:
    """Return (file_rank, line_rank): the first result that hits the file, and the lines."""
    file_rank = line_rank = None
    for r in results:
        same_file = [e for e in expected if e["path"] == r["path"]]
        if same_file and file_rank is None:
            file_rank = r["rank"]
        if line_rank is None and r["start_line"] is not None and any(
                r["start_line"] <= e["end_line"] and r["end_line"] >= e["start_line"]
                for e in same_file):
            line_rank = r["rank"]
    return file_rank, line_rank


def hits(rows: list[dict], method: str, qids: set[str], field: str, k: int) -> int:
    return sum(r["method"] == method and r["qid"] in qids
               and r[field] is not None and r[field] <= k for r in rows)


def verdict(rows: list[dict], behaviour_qids: set[str]) -> str:
    """The main measure: line hits in the top three on behaviour questions."""
    gap = (hits(rows, "digup", behaviour_qids, "line_rank", TOP_K)
           - hits(rows, "keyword", behaviour_qids, "line_rank", TOP_K))
    if gap >= MARGIN:
        return "DigUp helped on behaviour questions in this repo."
    if gap <= -MARGIN:
        return "Keyword search did better."
    return "No clear difference."


def report(rows: list[dict], questions: list[dict]) -> str:
    lines = []
    for qtype in ("behaviour", "name"):
        qids = {q["qid"] for q in questions if q["type"] == qtype}
        for method in ("digup", "keyword", "digup_nogate"):
            empty = sum(r["method"] == method and r["qid"] in qids and r["n_results"] == 0 for r in rows)
            cells = [f"{field.split('_')[0]} top{k} {hits(rows, method, qids, field, k)}/{len(qids)}"
                     for field in ("line_rank", "file_rank") for k in (1, TOP_K)]
            times = [r["elapsed_s"] for r in rows if r["method"] == method and r["qid"] in qids]
            mean = sum(times) / len(times) if times else 0.0
            lines.append(f"{qtype} {method}: {', '.join(cells)}, empty {empty}, mean {mean:.2f}s")
    behaviour = {q["qid"] for q in questions if q["type"] == "behaviour"}
    lines.append(f"verdict: {verdict(rows, behaviour)}")
    return "\n".join(lines)
