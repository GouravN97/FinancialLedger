# Changelog

## v1.0.0 (not yet released)

### Features
- Ledger core: accounts, wallets, deposits, idempotent transfers, race safety, reversals, history, hash chain and reconciliation (FR-1 to FR-5, service layer): PR #2
- Performance tests for NFR-1 to NFR-4: PR #3 (open)
- Skills: brain-ingest, simulate-transfer (PR #2); local-check, brain-refine (`quality/skills`); brain-query (`api/routes`)
- HTTP API: all release routes, admin authentication, administrator key tool (`python -m app.admin_keys`), server entry point (`python -m app`), OpenAPI at `/docs` (`api/routes`)
- CI with lint, tests, coverage, skill and brain checks and secret scan (`quality/ci`)
- AGENTS.md and pull request template (`quality/repo-setup`)
- End-to-end, security and crash tests through HTTP (`quality/e2e`, `quality/security`, `quality/crash-http`)
- Inspection checklist, traceability matrix, eval records and defect log (`quality/inspection`, `quality/traceability`, `quality/evals-defects`)

### Required before release
- Replace branch names above with pull request numbers and set the release date.
