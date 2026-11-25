"""Run one stage of the DigUp parse experiment. See docs/api.md and experiments/protocol.md.
Usage: python3 experiments/run_stage.py --stage baseline"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import schema as s

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments"
DIGUP = "/Applications/DigUp.app/Contents/Helpers/digup"
SANDBOX = ["sandbox-exec", "-p", "(version 1)(allow default)(deny network*)"]
FROZEN = ["experiments/manifest.jsonl", "experiments/questions.jsonl", "experiments/protocol.md"]
CORPUS = [ROOT / "working-set/active-project-documents", ROOT / "working-set/diagrams-and-whiteboards"]


def offline() -> bool:
    """True if a sandboxed network call fails. Proves the sandbox blocks the network."""
    r = subprocess.run([*SANDBOX, "curl", "-s", "-m", "3", "-o", "/dev/null", "https://example.com"])
    return r.returncode != 0


def dir_bytes(path: Path) -> int:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


def hit_key(r: dict, by_path: dict) -> tuple[str | None, int | None]:
    """Map a DigUp result to (artifact_id, page). Page is None for non-PDF originals."""
    if r["path"] in by_path:
        return by_path[r["path"]], (r.get("loc") if r["kind"] == "pdf" else None)
    name = Path(r["path"]).name
    if "__p" in name and "/derived/" in r["path"]:
        return name.split("__p")[0], int(name.split("__p")[1][:3])
    return None, None


def search_all(stage: str, run_id: str, commit: str, index: Path, folders: list[Path],
               derived_bytes: int) -> None:
    manifest = [s.ManifestRow(**r) for r in s.read_jsonl(EXP / "manifest.jsonl")]
    by_path = {m.path: m.artifact_id for m in manifest}
    questions = s.read_jsonl(EXP / "questions.jsonl")
    runs = EXP / "runs" / run_id
    runs.mkdir(parents=True, exist_ok=True)
    index.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    subprocess.run([*SANDBOX, DIGUP, "index", *map(str, folders), "--index", str(index)],
                   check=True, capture_output=True, text=True)
    index_s, size = time.time() - t0, dir_bytes(index)

    for q in questions:
        t0 = time.time()
        out = subprocess.run([*SANDBOX, DIGUP, "search", *q["text"].split(), "--json", "-n", "10",
                              "--index", str(index)], check=True, capture_output=True, text=True).stdout
        elapsed = time.time() - t0
        results = json.loads(out)
        (runs / f"{q['qid']}.json").write_text(json.dumps(results, indent=1))
        rank = next((i + 1 for i, r in enumerate(results)
                     if (k := hit_key(r, by_path))[0] == q["expected_artifact_id"]
                     and (k[1] is None or k[1] in q["expected_pages"])), None)
        s.append_row(EXP / "ledger.jsonl", s.LedgerRow(
            run_id, commit, stage, q["expected_artifact_id"], qid=q["qid"], rank=rank,
            elapsed_s=round(elapsed, 3), derived_bytes=derived_bytes, peak_bytes=size,
            network_blocked=True, engine_asserted=stage != "baseline"))
        print(q["qid"], q["expected_artifact_id"], "rank", rank, f"{elapsed:.2f}s")
    print(f"index {index_s:.1f}s, {size} bytes")


def baseline(run_id: str, commit: str) -> None:
    search_all("baseline", run_id, commit, EXP / "scratch-index/baseline", CORPUS, 0)


ENGINE = {"tesseract": "tesseract", "ocria": "ocria-nano"}
LIT = str(EXP / "tools/node_modules/.bin/lit")
TIME_LIMIT_S = 600  # protocol.md


def latest_failures() -> list[str]:
    rows = [r for r in s.read_jsonl(EXP / "ledger.jsonl") if r["stage"] == "baseline"]
    latest = max(r["run_id"] for r in rows)
    return sorted({r["artifact_id"] for r in rows if r["run_id"] == latest and r["rank"] is None})


def lit_parse(path: str, page: int, engine: str, fmt: str) -> str:
    """One page, one format, offline, with an explicit engine. Asserts the log signature."""
    r = subprocess.run([*SANDBOX, LIT, "parse", path, "--format", fmt, "--ocr-backend", engine,
                        "--dpi", "250", "--target-pages", str(page)],
                       capture_output=True, text=True, timeout=TIME_LIMIT_S)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-200:])
    has_table_model = "table model" in r.stderr
    if has_table_model != (engine == "ocria-nano"):
        raise s.ExperimentError(s.EXIT_ENGINE_MISMATCH, f"log signature does not match {engine}")
    return r.stdout


def parse_stage(stage: str, run_id: str, commit: str) -> None:
    engine = ENGINE[stage]
    manifest = {m.artifact_id: m for m in (s.ManifestRow(**r) for r in s.read_jsonl(EXP / "manifest.jsonl"))}
    derived = ROOT / "working-set/experiment-outputs/derived" / engine
    quarantine = ROOT / "working-set/experiment-outputs/quarantine" / engine
    for d in (derived, quarantine):
        subprocess.run(["rm", "-rf", str(d)], check=True)
        d.mkdir(parents=True)
    version = subprocess.run([LIT, "--version"], capture_output=True, text=True).stdout.strip()
    version += " / ocria-nano 1.0.0" if engine == "ocria-nano" else ""
    ledger = EXP / "ledger.jsonl"
    try:
        for aid in latest_failures():
            m = manifest[aid]
            t0 = time.time()
            for page in range(1, m.pages + 1):
                md = lit_parse(m.path, page, engine, "markdown")
                js = lit_parse(m.path, page, engine, "json")
                fields = dict(source_path=m.path, source_sha256=m.sha256, page=page, engine=engine,
                              engine_version=version, engine_asserted=True,
                              parsed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                              run_id=run_id, frozen_commit=commit)
                target = derived / f"{aid}__p{page:03d}.md"
                target.write_text(s.render_front_matter(fields) + md)
                target.with_suffix(".json").write_text(js)
                if not s.page_file_is_valid(target):
                    for f in (target, target.with_suffix(".json")):
                        f.rename(quarantine / f.name)
            s.append_row(ledger, s.LedgerRow(run_id, commit, stage, aid, elapsed_s=round(time.time() - t0, 2),
                         derived_bytes=dir_bytes(derived), network_blocked=True, engine_asserted=True))
            print(aid, m.pages, "pages", f"{time.time() - t0:.1f}s")
    except s.ExperimentError:
        subprocess.run(["rm", "-rf", str(derived)], check=True)
        s.append_row(ledger, s.LedgerRow(run_id, commit, stage, "-", failure_reason="abort_engine",
                     network_blocked=True))
        raise
    search_all(stage, run_id, commit, EXP / f"scratch-index/{stage}", [*CORPUS, derived], dir_bytes(derived))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["baseline", "tesseract", "ocria"])
    stage = ap.parse_args().stage
    try:
        commit = s.frozen_commit(ROOT, FROZEN)
        s.check_manifest_hashes([s.ManifestRow(**r) for r in s.read_jsonl(EXP / "manifest.jsonl")])
        if not offline():
            raise s.ExperimentError(s.EXIT_ONLINE, "sandbox did not block the network")
        run_id = f"{stage}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
        if stage == "baseline":
            baseline(run_id, commit)
        else:
            parse_stage(stage, run_id, commit)
    except s.ExperimentError as e:
        print(f"error {e.code}: {e}")
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
