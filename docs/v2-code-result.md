# v2 result: code search

Run `code-20261129T054903Z`, once, offline, from freeze commit `2bddc0a`. Corpus: `geo-agent-bench` at `5382e9e`. DigUp 0.6.1. 42 ledger rows: 14 questions, 3 methods. The run did not crash and was not retried.

**Frozen verdict: "DigUp helped on behaviour questions in this repo."** The margin is 3, the smallest that counts. One DigUp hit fewer would give "No clear difference".

## Frozen measures

| Questions | Measure | DigUp | Keyword |
|---|---|---|---|
| 9 behaviour | expected lines in top 3 (decides) | 3 | 0 |
| 9 behaviour | expected lines first | 0 | 0 |
| 9 behaviour | expected file in top 3 | 3 | 0 |
| 5 name | expected lines in top 3 | 3 | 1 |
| 5 name | expected lines first | 3 | 1 |
| 5 name | expected file in top 3 | 4 | 3 |

No question returned an empty result. The no-cutoff run gave the same top-1 and top-3 counts, so Amendment 2 did not change anything here. Mean search time was about 0.9 s for DigUp and about 0.01 s for keyword search. These times are not comparable (see the protocol).

## Added after the run (not part of the pass rule)

- **Top 10, behaviour, expected lines:** DigUp 7 of 9. Keyword 1 of 9.
- **Documentation took most top places.** In the behaviour top 3, which is 27 places per method, Markdown and HTML files filled 21 for DigUp and 24 for keyword search. Only source ranges were accepted as answers. A document that explains the right behaviour counts as a miss.
- **One DigUp hit is thin.** For c08, the returned lines 1 to 27 of `identity.py` include the start of the accepted range, lines 20 to 47.
- **Wording.** The report counts the words of each question found in its accepted lines. For most behaviour questions the share is low, which makes keyword search harder. c02 had 4 of 6 and keyword search still missed it in the top 3.

## Limits

- Claude wrote the questions, accepted answers, keyword search and scorer. No person checked any answer.
- The keyword baseline ranks by how many different words appear. It does not limit the search to source folders, as a person in VS Code can. It is weaker than normal editor use. No test limited either method to source files.
- A hit needs one shared line. Accepted answers may be incomplete.
- Nine questions, one repo, one run. This is a case study.
- VS Code integration was not tested.

## Deviations

- Before the freeze, the fingerprint file still named `questions.jsonl`, which by then held the expected lines. The fingerprint matched `questions-before-code.jsonl`. Only the filename in the fingerprint file was corrected, before the commit.
