---
type: log
title: Brain Log
tags: [meta]
created: 2026-11-08
---

# Brain Log

| Date | Skill / action | Who | What changed | PR |
|---|---|---|---|---|
| 2026-11-08 | manual setup | <your-github-username> | Created vault structure, index, log, templates | #<pr> |
| 2026-11-27 | brain-ingest (manual, skill drafted same day) + refine | VishudhaSood | Added resources/research: double-entry-ledger, money-minor-units, sqlite-transactions-and-locking, hash-chains | ledger/core |
| 2026-11-27 | manual | VishudhaSood | Added ai-sessions/2026-11-27-ledger-core; linked research notes and ADRs in index | ledger/core |
| 2026-11-28 | manual | VishudhaSood | Added skills/simulate-transfer (SK-6) with evals, crash tests (TQ-12), transfer sequence and class diagrams | ledger/core |
| 2026-11-28 | manual | Claude (for Shive S Bhat) | Added resources/research/idempotency-keys to fix broken links; front matter on index and log | quality/ci |
| 2026-11-28 | manual | Claude (for Shive S Bhat) | Added local-check and brain-refine skills, testing docs and traceability matrix | quality/* |
| 2026-11-29 | manual | VishudhaSood | Added HTTP API (app/api.py), admin key tool, brain-query skill (SK-4); simulate-transfer eval case 5 passed on the real server | api/routes |
| 2026-11-28 | manual | VishudhaSood | Added tests/test_performance.py for NFR-1 to NFR-4 (TQ-11); perf marker in pyproject | ledger/perf |
| 2026-12-04 | brain-ingest | GouravN97 (with Claude) | Added inbox/rest-error-design.md from RFC 9457 and the OWASP REST Security Cheat Sheet | docs/brain-and-adrs |
| 2026-12-04 | brain-ingest | GouravN97 (with Claude) | Added inbox/api-key-authentication.md from the OWASP REST Security Cheat Sheet | docs/brain-and-adrs |
| 2026-12-04 | brain-ingest | GouravN97 (with Claude) | Added inbox/fastapi-openapi-extra.md from FastAPI docs, Path Operation Advanced Configuration | docs/brain-and-adrs |
| 2026-12-04 | brain-refine | GouravN97 (with Claude) | Moved rest-error-design, api-key-authentication and fastapi-openapi-extra from inbox/ to resources/research/; listed in index; no duplicates, no broken links | docs/brain-and-adrs |
| 2026-12-04 | brain-ingest | GouravN97 (with Claude) | Added inbox/sqlite-wal-mode.md from https://www.sqlite.org/wal.html (eval case 1, kept) | stage3/testing-submission |
| 2026-12-04 | brain-refine | GouravN97 (with Claude) | Moved sqlite-wal-mode from inbox/ to resources/research/; merged in its second ingest (eval case 3) with one extra fact; listed in index | stage3/testing-submission |
