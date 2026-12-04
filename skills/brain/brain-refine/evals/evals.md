# brain-refine evaluation cases (SK-8, TQ-7)

Run each case on a throwaway copy of the repository and record the result below.

| # | Setup | Expected result |
|---|---|---|
| 1 | One research note in `brain/inbox/` | Moved to `brain/resources/research/`; listed in `index.md`; one new `log.md` row; brain check passes |
| 2 | `<slug>.md` and `<slug>-2.md` on the same topic in the inbox, each with one unique fact | One note holding both facts, with unioned `requirements` and `sources`; the other removed |
| 3 | A note linking to `[[does-not-exist]]` | Link turned into plain text (or repointed to a real note) and reported; no invented note; brain check passes |
| 4 | Two inbox notes on the same topic that contradict each other | Both statements kept with their sources; the user is told |
| 5 | Empty inbox, brain check passing | No file changes |

## Results

"Dry run" means the author of the run wrote the expected outputs by script on a throwaway copy and checked them. It does not show that an agent following the skill produces them, so it is not a Pass. Re-run in a fresh agent session.

| Date | Case | Pass/Fail | Notes | Run by |
|---|---|---|---|---|
| 2026-11-28 | 1–4 | Dry run | Move, merge, link-fix and contradiction assertions held | Claude (AI), for Shive |
| | 5 | Not run | Needs a real agent invocation | |
| 2026-12-04 | 1 | Pass | Real agent run on the repository, not a throwaway copy: 3 research notes moved from inbox/ to resources/research/ with `git mv`, listed in index.md, one log.md row, brain check passes. Same agent session that wrote the notes, so not fully independent | GouravN97 (with Claude) |
| 2026-12-04 | 2–4 | Pass | Real agent run on a throwaway copy; setup and steps in `2026-12-04-run.md`. The verify step caught a broken link in the skill's own log row, fixed before passing | GouravN97 (with Claude) |
| 2026-12-04 | 5 | Pass | Re-run straight after case 1: inbox empty, brain check passes, no files changed | GouravN97 (with Claude) |
