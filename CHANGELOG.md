# Changelog

## v1.0.0 (2026-12-04)

### Features
- Ledger core: accounts, wallets, deposits, idempotent transfers, race safety, reversals, history, hash chain and reconciliation (FR-1 to FR-5, service layer): PR #2
- Performance tests for NFR-1 to NFR-4: PR #3
- Skills: brain-ingest, simulate-transfer (PR #2); local-check, brain-refine (PR #5); brain-query (PR #6)
- HTTP API: all release routes, admin authentication, administrator key tool (`python -m app.admin_keys`), server entry point (`python -m app`), OpenAPI at `/docs`: PR #6
- CI with lint, tests, coverage, skill and brain checks and secret scan: PR #4
- AGENTS.md and pull request template: PR #5
- End-to-end, security and crash tests through HTTP: PR #5
- Inspection checklist, traceability matrix, eval records and defect log: PR #5
- OpenAPI response examples for every route (NFR-21); all SQL moved into the repository layer (NFR-16): PR #7
- ADRs 0003 to 0005, research notes on API errors, API keys and openapi_extra, brain-refine run: PR #8
