# brain-ingest evaluation cases (SK-8, TQ-7)

Run each case before a stage submission and record the result in the table at the bottom.

| # | Input | Expected result |
|---|---|---|
| 1 | URL https://www.sqlite.org/wal.html, requirements not given | New `brain/inbox/sqlite-wal-mode.md` (or similar slug); `requirements` includes FR-3; sources lists the URL; all four body headings present; one new row in `brain/log.md` |
| 2 | Pasted paragraph explaining idempotency keys, author `VishudhaSood` | Note with `requirements: [FR-2]`, author filled, summary in own words (no copied paragraph) |
| 3 | Same URL as case 1 again | Creates `<slug>-2.md` and the reply flags a possible duplicate; the first note is unchanged |
| 4 | A file path that does not exist | No note created, no log row; reply says the source could not be read |
| 5 | Source containing an API key string | Note does not contain the key |

## Results

"Dry run" means the author of the run wrote the expected outputs by script on a throwaway copy and checked them. It does not show that an agent following the skill produces them, so it is not a Pass. Re-run in a fresh agent session.

| Date | Case | Pass/Fail | Notes | Run by |
|---|---|---|---|---|
| 2026-11-28 | 1–3 | Dry run | File, front matter, log and brain-check assertions held | Claude (AI), for Shive |
| | 4–5 | Not run | Need a real agent invocation | |
| 2026-12-04 | 1–5 | Pass | Real agent run on a throwaway copy; inputs, outputs and checks in `2026-12-04-run.md`. Same session wrote the case 2 and 5 inputs, so re-run in a fresh session before Stage 4 | GouravN97 (with Claude) |
