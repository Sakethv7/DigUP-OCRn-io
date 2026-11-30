# Later check on q02: the relevance cutoff, 2026-11-30

Claude, an AI coding assistant, ran this check after the v1 results. It helps explain the one miss. It changes no v1 score.

## Result

DigUp's default relevance cutoff hid the derived page 6 text file in both parser runs. With the cutoff lowered, that file ranked 12th with Tesseract and 11th with OCRia-nano. Both ranks are outside the top ten, and a pass needed the top three. The miss stands.

The original page 6 was not listed in any run. With DigUp alone, page 6 stayed unlisted with the cutoff lowered.

## Setup

The check used the frozen q02 text, copies of the three saved v1 indexes, and a sandbox that blocked the network. `--zgate` sets how far a meaning match must stand out (default 2.0).

```text
digup search <q02 words> --json -n 60 [--zgate -100] --index <copy of a v1 index>
```

| Setting or measure | DigUp alone | Tesseract | OCRia-nano |
| --- | --- | --- | --- |
| `-n 10`, default: results | 5 | 10 | 10 |
| `-n 10` list matches the v1 run (files and pages) | yes | yes | yes |
| `-n 60`, default: results | 5 | 12 | 12 |
| `-n 60 --zgate -100`: results | 10 | 38 | 36 |
| Original paper at default: rank, listed page | 1, p20 | 1, p7 | 1, p7 |
| Original paper at -100: rank, listed page | 1, p20 | 1, p20 | 1, p20 |
| Derived page 6 file at default | n/a | not listed | not listed |
| Derived page 6 file rank at -100 | n/a | 12 | 11 |

A first attempt passed `--zgate -100` as one shell argument, and DigUp did not apply it. That attempt showed no change. A control run at the same result limit exposed the error. The table shows the corrected run.

## One entry per file

In the 40 saved result lists from the v1 parsing test, no list names a file twice. I infer that DigUp shows each file once. I did not confirm this from its documentation or source. The listed page for the original paper changed with the cutoff, so I do not know how DigUp picks it.

## Limits

- One question, checked after the results.
- No person checked this run.
- This copy does not include the saved indexes or the raw result lists, so you cannot rerun the check or the count from it.

## Code search: one result per file

This check concerns the v2 code test, in `experiments/v2-code/`. No saved DigUp list names a file twice, but the frozen keyword lists often did. Claude kept only the best stretch of code per file for the keyword search and scored it again.

| Behaviour questions (9), expected lines found | DigUp | Keyword as frozen | Keyword, one per file |
| --- | --- | --- | --- |
| in the top 3 | 3 | 0 | 0 |
| in the top 10 | 7 | 1 | 4 |

On the 5 naming questions, the keyword top three stayed at 1 and its top ten rose from 4 to 5. The frozen verdict does not change. The "one per file" column needs the saved code index, which is not in this copy.

## Effect on an earlier statement

`experiments/runs/REVIEW-q02.md` says that neither engine put page 6 in the top 10. This check agrees. It also says the miss comes from the wording of q02. That cause is still a guess and is not tested.
