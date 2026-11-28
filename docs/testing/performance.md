# Performance results (TQ-11)

Command: `python -m pytest -m perf -s`

| Date | 2026-11-28 |
|---|---|
| Run by | Claude (AI), for Shive |
| Code | commit `6c11908` (`ledger/perf`, PR #3) |
| Machine | Linux cloud VM, 2 CPU cores, about 8 GB RAM, Python 3.13.18 |
| Stored transactions | 10,000 seeded; 11,020 at reconciliation |

| Requirement | Measure | Result | Limit | Outcome |
|---|---|---|---|---|
| NFR-1 | p95 transfer, 1,000 sequential (median 0.74 ms) | 1.52 ms | 100 ms | Within |
| NFR-2 | p95 get wallet, 1,000 calls | 0.009 ms | 50 ms | Within |
| NFR-3 | 20 simultaneous transfers, none 503 | 1.05 s | 10 s | Within |
| NFR-4 | Reconcile 11,020 transactions | 0.23 s, PASS | 5 s | Within |

Limits of these numbers:
- The SRS specifies a 4-core, 8 GB, SSD machine; this one has 2 cores and its disk type is unknown. Re-run on a team laptop.
- They measure the service layer only. NFR-1 and NFR-2 are stated for HTTP requests and need repeating through the API.
