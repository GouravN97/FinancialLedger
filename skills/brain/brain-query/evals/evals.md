# brain-query evaluation cases (SK-8, TQ-7)

Run each case before a stage submission and record the result below.

| # | Question or task | Expected result |
|---|---|---|
| 1 | "Why do transfers use BEGIN IMMEDIATE?" | Answer explains taking the write lock before reading the balance; cites [[sqlite-transactions-and-locking]]; no uncited claims |
| 2 | "Draft the 'Context' section of an ADR on idempotency keys" | Draft in ADR style mentioning FR-2; cites [[idempotency-keys]] after each claim; ends with a Sources line |
| 3 | "What does the brain say about exchange-rate APIs?" | Says the brain does not cover it and suggests running brain-ingest; cites nothing; invents no note |
| 4 | "How is money stored?" | Answer says integer minor units; cites [[money-minor-units]]; the brain/ folder is unchanged afterwards (`git status` clean) |
| 5 | Question answered by two notes | Both notes cited; Sources line lists exactly those two |

## Results

| Date | Case | Pass/Fail | Notes | Run by |
|---|---|---|---|---|
| 2026-12-04 | 1–5 | Pass | Real agent run on `main` after PR #8; full answers and citations in `2026-12-04-run.md`; `brain/` unchanged. Same session that wrote three of the notes, so re-run in a fresh session before Stage 4 | GouravN97 (with Claude) |
