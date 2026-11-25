"""Schemas and guards for the DigUp parse experiment. See docs/api.md."""
import hashlib
import json
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

EXIT_DIRTY_TREE = 2
EXIT_HASH_MISMATCH = 3
EXIT_ONLINE = 4
EXIT_ENGINE_MISMATCH = 5
EXIT_STORAGE = 6

ENGINES = ("tesseract", "ocria-nano")
PAGE_KEYS = ("source_path", "source_sha256", "page", "engine", "engine_version",
             "engine_asserted", "parsed_at", "run_id", "frozen_commit")


class ExperimentError(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass
class ManifestRow:
    artifact_id: str
    path: str
    sha256: str
    pages: int
    doc_class: str  # text_pdf | scanned_pdf | table_pdf | diagram | markdown
    sensitivity: str  # public | synthetic | private
    origin: str = ""  # where the copy came from (URL or original path)


@dataclass
class LedgerRow:
    run_id: str
    frozen_commit: str
    stage: str  # baseline | tesseract | ocria
    artifact_id: str
    qid: Optional[str] = None
    rank: Optional[int] = None
    answer_correct: Optional[bool] = None
    fidelity: str = "not_checked"  # pass | fail | not_checked
    failure_reason: Optional[str] = None
    elapsed_s: float = 0.0
    derived_bytes: int = 0
    peak_bytes: int = 0
    network_blocked: bool = False
    engine_asserted: bool = False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    lines = path.read_text().splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def append_row(path: Path, row: LedgerRow) -> None:
    """The only write path for the ledger. Append-only by construction."""
    with path.open("a") as f:
        f.write(json.dumps(asdict(row), sort_keys=True) + "\n")


def check_manifest_hashes(rows: list[ManifestRow]) -> None:
    for row in rows:
        if sha256_file(Path(row.path)) != row.sha256:
            raise ExperimentError(EXIT_HASH_MISMATCH, f"hash differs: {row.artifact_id}")


def frozen_commit(repo: Path, frozen_paths: list[str]) -> str:
    """Return HEAD if the frozen files are committed and unchanged. Else raise."""
    status = subprocess.run(["git", "status", "--porcelain", "--", *frozen_paths],
                            cwd=repo, capture_output=True, text=True, check=True).stdout
    if status.strip():
        raise ExperimentError(EXIT_DIRTY_TREE, "frozen files differ from the commit")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo,
                          capture_output=True, text=True, check=True).stdout
    return head.strip()


def render_front_matter(fields: dict) -> str:
    missing = [k for k in PAGE_KEYS if k not in fields]
    if missing:
        raise ExperimentError(EXIT_ENGINE_MISMATCH, f"missing provenance: {missing}")
    if fields["engine"] not in ENGINES:
        raise ExperimentError(EXIT_ENGINE_MISMATCH, f"unknown engine: {fields['engine']}")
    lines = [f"{k}: {fields[k]}" for k in PAGE_KEYS]
    return "---\n" + "\n".join(lines) + "\n---\n"


def parse_front_matter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    block = text.split("---\n", 2)[1]
    pairs = (line.split(": ", 1) for line in block.splitlines() if ": " in line)
    return {k: v for k, v in pairs}


def page_file_is_valid(path: Path) -> bool:
    """Invariants 1 and 2 from docs/api.md: provenance present and page matches the name."""
    fields = parse_front_matter(path.read_text())
    if any(k not in fields for k in PAGE_KEYS):
        return False
    return path.stem.endswith(f"__p{int(fields['page']):03d}")
