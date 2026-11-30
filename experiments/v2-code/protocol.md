# v2 protocol: code search (ADR-0005)

Status: draft. It becomes frozen at the freeze commit.

## Test

- Corpus: github.com/Sakethv7/geo-agent-bench at `5382e9ea81f0eab22bfc5519a99de6d89fd279f1`.
- Questions: Claude wrote 15 from the README only, before opening any source file. The owner chose this on 2026-11-29. `questions-before-code.jsonl` and its SHA-256 file hold the saved wording. The only proof of the order is the session transcript.
- Expected answers: Claude then read the code and set `{path, start_line, end_line}`. **No person checked them.** `owner_confirmed` stays false.
- Dropped: c10, see `dropped.md`. Final counts: 9 behaviour and 5 name questions. The margin stays 3.
- Both methods return at most 10 results over the same DigUp line stretches.

## Methods

| Method | Meaning | Decides the verdict |
|---|---|---|
| `digup` | `search "code: <question>"` with default settings | yes |
| `keyword` | `keyword_search.py` with `stopwords.txt` | yes |
| `digup_nogate` | DigUp with `--zgate -100` | no |

Keyword matching is a case-insensitive substring match, like a default Find in Files search. It does not stem words or use synonyms.

## Measure and pass rule

- Line hit: the result is in an expected file and shares at least one line with an expected range.
- Main measure: line hits in the top 3 on behaviour questions.
- DigUp ahead by 3 or more: "DigUp helped on behaviour questions in this repo."
- Keyword ahead by 3 or more: "Keyword search did better."
- Anything else: "No clear difference."
- Reported beside it: name questions, file hits, top-1 hits, empty results and mean search time.

## Rules and what enforces each one

| Rule | Check |
|---|---|
| Frozen files match the commit | code, exit 2 |
| Question wording matches the saved copy, and each has an expected answer | code, exit 2 |
| Clone is at the pinned commit with no extra files | code, exit 3 |
| The sandbox blocks the network | code, exit 4. Every DigUp call also runs inside the sandbox |
| Every result path is inside the clone | code, exit 7 |
| A failed run adds no ledger rows | code: rows are written after all searches finish |
| The index is built fresh | code |
| Run once. One retry only after a crash, with the reason recorded | manual |
| Questions were saved before any source file was read | manual, session transcript |
| No search on the corpus before the freeze | manual |

## Limits

- A stretch can be about 120 lines long. One shared line counts, so a line hit is a coarse measure.
- Keyword search depends on how DigUp splits files.
- Search times are not like for like. DigUp starts a process for each query. Keyword search runs inside the script.
- One repo and one DigUp version. VS Code integration is not tested.
- Claude wrote the questions, the answers, the keyword search and the scorer. The result cannot show that DigUp helps the owner in daily work.
- The README is in the search index, and the questions came from it.
- c07 asks about spending. The code limits requests and seconds, not money.
- The report shows how many question words appear in each expected range.
