---
type: review
title: Stage 2 review (design)
tags:
  - review
stage: 2
author: GouravN97 (with Claude); to be edited by the whole team
created: 2026-12-04
---

Stage 2 deliverables: design doc with UML and ER diagrams, ADRs citing brain notes, the brain-refine and brain-query skills, the first local-check, and a refined brain. Facts below come from the repository history; [[log]] records every skill run.

## What worked
- **Writing the service contract before the routes.** `docs/design/ledger-core.md` (27 Nov) fixed the service API and error codes, so the Quality owner could write the HTTP tests against a stand-in server before any route existed. When the real API arrived, the same tests passed against it with no changes.
- **ADRs that cite research notes.** Every ADR cites at least one note, for example [[money-minor-units]] in ADR 0001 and [[sqlite-transactions-and-locking]] in ADR 0004, so the reasoning behind a decision can be traced back to its source.
- **Diagrams as Mermaid in Markdown.** They render on GitHub, sit next to the code they describe and change in the same pull request.
- **Tests that keep documents honest.** One test fails if any module outside the repository runs SQL (NFR-16); another fails if an OpenAPI example and the real response have different fields (NFR-21). Documents that are checked this way cannot quietly go out of date.
- **Real skill runs.** brain-refine filed three inbox notes, brain-query answered all five eval cases with citations, and local-check passed against the real server.

## What did not work
- **Work waited on branches instead of in pull requests.** The ten quality branches and the API branch were ready by 29 Nov, but no pull request was opened until 4 Dec. CI therefore never ran on GitHub, and nobody reviewed anything, for a week.
- **Gate 2 (18 Nov) was missed.** `main` held only the vault and README until 28 Nov, so design, API and quality work all landed in the last days.
- **Stacked branches made merging slow.** Each branch built on the one before it, so the same `brain/log.md` conflict had to be resolved in several pull requests.
- **AI-written commits were not credited to the person who made them.** The quality commits were authored as "Claude", so a team member's work did not show in the contributor list. Fixing this meant rewriting commit authors before merging.
- **The submission checklist was compared with the repository late.** On the day of submission we found the brain skills at `skills/brain-refine/` instead of `skills/brain/brain-refine/`, no ER diagram, no brain-query eval results and no review note.
- **The brain is smaller than planned.** It has 8 research notes against the 10 planned for Stage 1.

## What we will change next stage
- **Open a draft pull request as soon as a branch has its first commit** (team rule 4), so CI runs and reviews start early.
- **Turn on branch protection and CI first**, before any feature work.
- **Set `git config user.name` and `user.email` on every machine**, and make sure each person's email is verified on their GitHub account. Credit AI help with a `Co-Authored-By` line, not as the commit author.
- **Check the stage's submission checklist against the repository** at the start of each stage and again two days before the deadline.
- **Merge small pull requests one at a time** rather than stacking branches.
- **Write this review note on the last day of the stage**, not after it.

## Contributors
- **Vishudha Sood (Ledger owner):** ledger core, schema and migration, ADRs 0001 and 0002, `ledger-core.md` with the component, sequence and class diagrams, the HTTP routes, the admin key tool, the brain-query skill, and performance tests.
- **Shive S Bhat (Quality owner):** CI workflow, skill and brain checks, AGENTS.md, end-to-end, security and crash tests, the local-check and brain-refine skills, the inspection checklist, the traceability matrix, and the defect log.
- **Gourav Nayak (API owner):** vault setup, the NFR-16 and NFR-21 API fixes, ADRs 0003 to 0005, `architecture.md` with the ER and reversal sequence diagrams, three research notes, the brain-refine and brain-query runs, merging and the release.
