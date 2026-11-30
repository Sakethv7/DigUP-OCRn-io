# Dropped questions

| qid | Text | Reason |
|---|---|---|
| c10 | Where do we make sure published result tables do not contain visitor addresses? | No code enforces this. `strangers.py` builds a spoof table that holds IP addresses, and `.gitignore` excludes `runs/`. The README states a rule that I could not match to a check in the source files I searched. |
