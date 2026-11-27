# Deviations from the frozen protocol, v1

Added 2026-11-27, after the runs. The frozen files (`protocol.md`, `questions.jsonl`, `manifest.jsonl`) and the ledger are unchanged. This note corrects what earlier summaries claimed.

An AI coding assistant (Claude) wrote the questions and expected evidence, wrote the scripts, ran the stages and did the page review. The repository owner approved the freeze before any parser ran on the ten artifacts.

| Protocol or design says | What happened | Effect |
| --- | --- | --- |
| A question passes when the expected page is in the top three and the result shows the expected evidence | The script scored rank only. The evidence was not checked for any passing question | "9 of 10 passed" means 9 of 10 ranked in the top three |
| A person checks each parsed page against the page image | No person checked any page. The assistant reviewed only LoRA page 6, one page of 26 per engine | The other 25 pages per engine are unchecked |
| The page review compares all numbers and headers | The review checked the two DeBERTa rows and the table structure. It did not check every other value on page 6 | No claim covers all numbers on the page. In the OCRia-nano output, the fine-tuned row also lists the CoLA and QNLI values in swapped order |
| A page that fails the check is quarantined and never indexed | All parsed pages were indexed before the review. Only the automatic front matter check ran first | The second-round ranks include pages that later failed review |
| Time limit of 600 s per document per engine | The code applied 600 s to each parser call | No run came near it. Parse time was under 10 s per engine |
| Storage bound of 100 MB per engine | The code did not enforce it | Derived output was about 1.1 MB per engine |
| Every parser and search call runs offline | Every parse, index and search call ran under the network sandbox. The version query did not | No document content was involved in the version query |
| Pages go into an isolated folder | Each stage indexed the derived pages together with the originals, in its own index | This was chosen to catch regressions |

## What still stands

- The expected page for q02 did not appear in the top ten in the baseline, Tesseract or OCRia-nano runs. That is a rank result and needs no evidence check.
- The other nine questions kept the same ranks in all three runs.
- The page 6 finding, that both outputs broke the table structure, is one unreviewed assistant review.

Any check done after this date is a later check. It does not change the v1 results.
