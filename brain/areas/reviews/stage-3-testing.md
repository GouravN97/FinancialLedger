---
type: review
title: Stage 3 review (testing)
tags:
  - review
stage: 3
author: GouravN97 (with Claude); to be edited by the whole team
created: 2026-12-04
---

Stage 3 deliverables: the automated test suite, the testing plan and results, the simulate-transfer skill with its results, the defect log and the traceability matrix. Facts come from the repository and from `docs/testing.md`; [[stage-2-design]] is the previous review.

## What worked
- **Tests written against a stand-in before the API existed.** The HTTP tests were written against a temporary stand-in API while the routes were still missing. When the real routes arrived, they passed without any change to the tests (206 passed, 0 skipped on Gourav's laptop).
- **A fresh SQLite file for every test.** No test depends on another, so the suite does not flake, and the 20-way concurrency test passes on every run. It needs a real file rather than `:memory:`, as [[sqlite-transactions-and-locking]] explains.
- **Fault injection and tamper tests.** Making each write step fail in turn, and editing rows directly in the database, gave real evidence for rollback (FR-3.2) and reconciliation (FR-5, [[hash-chains]]) rather than happy-path tests only.
- **Skill evals found a real defect.** Running brain-refine for real (case 3) found that its own log row could put back a link it had just removed (D-5), and the skill was fixed.
- **Regression tests that guard documents too.** D-3 and D-4 are covered by tests that fail if SQL leaves the repository layer, or if the OpenAPI examples stop matching real responses.
- **Performance is far inside the limits** at the service layer: p95 transfer 0.82 ms against 100 ms, and reconciling 11,020 transactions in 0.22 s against 5 s.

## What did not work
- **A green suite hid a gap.** For a week, 70 HTTP tests were *skipped* because the API was not merged, and the suite still reported success. A skip looks like a pass unless someone reads `-rs`.
- **CI did not run on GitHub until 4 Dec**, because no pull requests were open, so "CI passes" was only true locally until then.
- **Skill evals were dry runs until the submission day.** The agent-run evals were then done in the same session that prepared some of their inputs, so they are not fully independent.
- **Defects were not filed as GitHub issues** when they were found, so the defect log has no issue numbers and the traceability matrix still says "Not recorded".
- **Performance was measured only at the service layer, on a 2-core VM.** NFR-1 and NFR-2 are stated for HTTP requests on a 4-core machine.
- **Inspection rows were left pending.** Five inspection rows still wait for a re-check now that the API exists.
- **`docs/testing.md` and `docs/defects.md` were missing at the paths the submission asks for** until the day of submission.

## What we will change next stage
- **Make CI fail when an expected test is skipped.** For example, a `conftest.py` hook that fails the run if any test is skipped for a missing API.
- **File a GitHub issue the moment a defect is found**, and put its number in `docs/defects.md` and in the fixing pull request.
- **Re-run the three brain-skill evals in a fresh agent session** before the Stage 4 demo, and record the result.
- **Run NFR-1 and NFR-2 through the API** on a 4-core laptop, and add the numbers to `docs/testing/performance.md`.
- **The Quality owner re-checks the pending inspection rows.** Code authors do not inspect their own work.
- **Each member checks their SQLite version** against the WAL-reset bug range in [[sqlite-wal-mode]].

## Contributors
- **Shive S Bhat (Quality owner):** end-to-end, security and HTTP crash tests, the local-check test harness with its stand-in servers, the defect log and traceability matrix, the inspection checklist, and CI.
- **Vishudha Sood (Ledger owner):** service, schema, concurrency, rollback, durability, reconciliation and tamper tests; performance tests; the simulate-transfer skill, its test harness, and case 5 on the real server.
- **Gourav Nayak (API owner):** the OpenAPI and repository-layer tests (D-3, D-4), the skill-checker test (D-6), local-check on the real server, the eval runs for the three brain skills, `docs/testing.md`, the defect log update and the traceability refresh.
