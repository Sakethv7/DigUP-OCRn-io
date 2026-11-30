"""Frozen keyword search over DigUp's own stretches (ADR-0005, Amendment 1)."""
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Stretch:
    path: str  # relative to the clone
    start_line: int
    end_line: int
    text: str


def query_words(question: str, stopwords: set[str]) -> list[str]:
    words = re.findall(r"[a-z0-9_]+", question.lower())
    return list(dict.fromkeys(w for w in words if w not in stopwords))


def load_stretches(database: Path, clone: Path) -> list[Stretch]:
    """Read DigUp's line stretches (read only). Take their text from the clone."""
    con = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT f.path, s.loc, s.loc_end FROM segments s "
                           "JOIN files f ON f.id = s.file WHERE s.kind = 'lines'").fetchall()
    finally:
        con.close()
    root, cache, out = clone.resolve(), {}, []
    for path, start, end in rows:
        file = Path(path).resolve()
        rel = file.relative_to(root).as_posix()  # raises if outside the clone
        if file not in cache:
            cache[file] = file.read_text(errors="replace").split("\n")
        text = "\n".join(cache[file][int(start) - 1:int(end)])
        out.append(Stretch(rel, int(start), int(end), text))
    return out


def search(question: str, stretches: list[Stretch], stopwords: set[str], limit: int = 10) -> list[dict]:
    """Rank by different words found, then total matches, then path and first line.
    Matching is a case-insensitive substring, like a default Find in Files search."""
    words = query_words(question, stopwords)
    scored = []
    for s in stretches:
        low = s.text.lower()
        counts = [low.count(w) for w in words]
        different = sum(c > 0 for c in counts)
        if different:
            scored.append((-different, -sum(counts), s.path, s.start_line, s.end_line))
    return [{"rank": i, "path": p, "start_line": a, "end_line": b}
            for i, (_, _, p, a, b) in enumerate(sorted(scored)[:limit], 1)]
