import sys
import tempfile
import unittest
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(V2), str(V2.parent)]
import keyword_search as k
import run_code_stage as run
import schema as s
import score


def result(rank: int, path: str, a: int | None, b: int | None) -> dict:
    return {"rank": rank, "path": path, "start_line": a, "end_line": b}


class KeywordTests(unittest.TestCase):
    def test_words_drop_stop_words_and_repeats(self) -> None:
        self.assertEqual(k.query_words("Where do we retry, retry the verify_sig?", {"where", "do", "we", "the"}),
                         ["retry", "verify_sig"])

    def test_different_words_beat_total_matches(self) -> None:
        stretches = [k.Stretch("a.py", 1, 2, "retry retry retry"), k.Stretch("b.py", 1, 2, "retry Payment")]
        self.assertEqual([r["path"] for r in k.search("retry payment", stretches, set())], ["b.py", "a.py"])

    def test_ties_use_path_then_line_and_no_match_is_dropped(self) -> None:
        stretches = [k.Stretch("b.py", 1, 2, "x1"), k.Stretch("a.py", 9, 12, "x1"),
                     k.Stretch("a.py", 1, 2, "x1"), k.Stretch("c.py", 1, 2, "none")]
        got = [(r["path"], r["start_line"]) for r in k.search("x1", stretches, set())]
        self.assertEqual(got, [("a.py", 1), ("a.py", 9), ("b.py", 1)])


class ScoreTests(unittest.TestCase):
    expected = [{"path": "a.py", "start_line": 10, "end_line": 20}]

    def test_file_hit_without_line_overlap(self) -> None:
        got = score.ranks([result(1, "a.py", 21, 30), result(2, "a.py", 20, 25)], self.expected)
        self.assertEqual(got, (1, 2))

    def test_right_lines_in_wrong_file_miss(self) -> None:
        self.assertEqual(score.ranks([result(1, "b.py", 10, 20)], self.expected), (None, None))

    def test_result_without_lines_counts_for_file_only(self) -> None:
        self.assertEqual(score.ranks([result(1, "a.py", None, None)], self.expected), (1, None))

    def test_verdict_needs_a_gap_of_three(self) -> None:
        qids = {"c01", "c02", "c03"}
        def rows(method: str, n: int) -> list[dict]:
            return [{"method": method, "qid": q, "line_rank": 3 if i < n else 4}
                    for i, q in enumerate(sorted(qids))]
        self.assertTrue(score.verdict(rows("digup", 3) + rows("keyword", 0), qids).startswith("DigUp helped"))
        self.assertEqual(score.verdict(rows("digup", 2) + rows("keyword", 0), qids), "No clear difference.")
        self.assertEqual(score.verdict(rows("digup", 0) + rows("keyword", 3), qids), "Keyword search did better.")


class GuardTests(unittest.TestCase):
    def test_changed_wording_or_missing_answer_is_refused(self) -> None:
        before = [{"qid": "c01", "type": "name", "text": "a"}]
        good = {**before[0], "expected": [{}]}
        run.check_questions([good], before)
        for bad in ({**good, "text": "b"}, {**good, "expected": []}):
            with self.assertRaises(s.ExperimentError):
                run.check_questions([bad], before)

    def test_word_overlap_counts_words_in_expected_lines(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.py").write_text("skip\nretry here\nskip\n")
            q = {"qid": "c01", "type": "name", "text": "retry skip",
                 "expected": [{"path": "a.py", "start_line": 2, "end_line": 2}]}
            self.assertEqual(run.word_overlap(q, Path(d), set()), "c01 name: 1/2")

    def test_result_outside_clone_voids_the_run(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(s.ExperimentError) as caught:
                run.normalise([{"path": "/etc/hosts"}], Path(d))
        self.assertEqual(caught.exception.code, run.EXIT_OUTSIDE_CLONE)


if __name__ == "__main__":
    unittest.main()
