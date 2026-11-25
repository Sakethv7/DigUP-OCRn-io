import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import schema as s


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


class SchemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())

    def test_ledger_is_append_only(self) -> None:
        p = self.tmp / "ledger.jsonl"
        s.append_row(p, s.LedgerRow("r1", "abc", "baseline", "a01", qid="q01", rank=2))
        s.append_row(p, s.LedgerRow("r1", "abc", "baseline", "a01", qid="q02", rank=None))
        rows = s.read_jsonl(p)
        self.assertEqual([r["qid"] for r in rows], ["q01", "q02"])
        self.assertIsNone(rows[1]["rank"])

    def test_hash_mismatch_exits_3(self) -> None:
        f = self.tmp / "doc.txt"
        f.write_text("one")
        row = s.ManifestRow("a01", str(f), s.sha256_file(f), 1, "markdown", "synthetic")
        s.check_manifest_hashes([row])
        f.write_text("two")
        with self.assertRaises(s.ExperimentError) as ctx:
            s.check_manifest_hashes([row])
        self.assertEqual(ctx.exception.code, s.EXIT_HASH_MISMATCH)

    def test_dirty_frozen_file_exits_2(self) -> None:
        git(self.tmp, "init", "-q")
        git(self.tmp, "config", "user.email", "t@t")
        git(self.tmp, "config", "user.name", "t")
        q = self.tmp / "questions.jsonl"
        q.write_text("{}\n")
        git(self.tmp, "add", ".")
        git(self.tmp, "commit", "-q", "-m", "freeze")
        self.assertEqual(len(s.frozen_commit(self.tmp, ["questions.jsonl"])), 40)
        q.write_text('{"edited": true}\n')
        with self.assertRaises(s.ExperimentError) as ctx:
            s.frozen_commit(self.tmp, ["questions.jsonl"])
        self.assertEqual(ctx.exception.code, s.EXIT_DIRTY_TREE)

    def _fields(self, page: int = 3) -> dict:
        return dict(source_path="/x/a.pdf", source_sha256="h", page=page, engine="tesseract",
                    engine_version="1", engine_asserted=True, parsed_at="t", run_id="r1",
                    frozen_commit="c")

    def test_front_matter_round_trip_and_validation(self) -> None:
        page = self.tmp / "a01__p003.md"
        page.write_text(s.render_front_matter(self._fields()) + "body")
        self.assertTrue(s.page_file_is_valid(page))
        wrong = self.tmp / "a01__p004.md"
        wrong.write_text(page.read_text())
        self.assertFalse(s.page_file_is_valid(wrong))
        bare = self.tmp / "a01__p003b.md"
        bare.write_text("no front matter")
        self.assertFalse(s.page_file_is_valid(bare))

    def test_unknown_engine_is_refused(self) -> None:
        bad = self._fields()
        bad["engine"] = "paddle"
        with self.assertRaises(s.ExperimentError):
            s.render_front_matter(bad)


if __name__ == "__main__":
    unittest.main()
