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

| Date | Case | Pass/Fail | Notes | Run by |
|---|---|---|---|---|
