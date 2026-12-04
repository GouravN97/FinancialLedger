# Defects (TQ-8)

One row per significant defect. **No GitHub issues have been filed or looked up yet**; open one per row (the title column is ready to use) and add its number.

| ID | Issue title | GitHub issue | Defect | Fix | Regression test |
|---|---|---|---|---|---|
| D-1 | Brain notes link to missing notes and lack front matter | To be filed | `[[idempotency-keys]]` (five FR notes) and `[[inbox]]` resolved to no note; `index.md` and `log.md` had no front matter | `quality/ci` | `tests/test_ci_checks.py::test_this_repository_passes` |
| D-2 | SRS FR-4.5 does not list the hashed entry fields | To be filed | Two implementations could hash different content | ADR 0002 (PR #2) | `tests/test_money_and_hashing.py::test_chain_hash_changes_when_anything_changes` |
