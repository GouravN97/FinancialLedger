---
name: brain-query
description: Answer a question or draft a document section (SRS, ADR, design doc, test notes) using only the project's second brain, citing every note used as a [[wikilink]]. Use when asked "what does the brain say about…", "draft the ADR section on…", or "why did we decide…" for the Financial Ledger project.
---

# brain-query

Answers from the brain and nothing else (SK-4). It never edits notes; filing is `brain-ingest` and `brain-refine`'s job.

Background notes this skill draws on most: [[double-entry-ledger]], [[idempotency-keys]], [[sqlite-transactions-and-locking]], [[hash-chains]].

## Steps
1. **Find candidate notes.** Read `brain/index.md`, then search `brain/` (all PARA folders and `inbox/`) for the question's key terms and any requirement IDs it mentions (FR-n, NFR-n, SK-n, TQ-n). Include requirement notes in `brain/areas/requirements/` and AI-session notes.
2. **Read every candidate fully.** Use a note only for what it actually says. Prefer notes in `resources/` and `areas/` over unrefined ones in `inbox/`, and say when an answer rests on an inbox note.
3. **Answer or draft.**
   - A question: answer in 2–6 sentences, then the citations.
   - A document section: write it in the target document's style, with the requirement IDs the notes give.
   - Put a `[[note-name]]` right after every claim it supports.
4. **Say what is missing.** If the brain does not cover part of the question, say so plainly and suggest a source to run through `brain-ingest`. Never fill the gap from general knowledge or invent a note.
5. **List sources** at the end: `Sources: [[note-a]], [[note-b]]`, every note used and only those.

## Rules
- Only information found in `brain/` notes. No web search, no memory, no guessing.
- Quote at most one short sentence per note; otherwise paraphrase.
- If two notes disagree, show both with their citations and say they disagree.
- Read-only: do not create, edit, move or delete any file.

## Evaluation
See `evals/evals.md` (SK-8, TQ-7).
