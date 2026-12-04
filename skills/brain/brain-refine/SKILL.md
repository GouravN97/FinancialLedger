---
name: brain-refine
description: Tidy the project's second brain — move notes from brain/inbox/ into the right PARA folder, merge duplicates, fix broken [[wikilinks]], update brain/index.md and log the run. Use when asked to "refine the brain", "clean up the inbox" or "file these notes", or when the brain check fails.
---

# brain-refine

Sorts what `brain-ingest` collects (SK-3). It changes only files inside `brain/`.

Background: [[idempotency-keys]], [[double-entry-ledger]] (examples of filed notes).

## Steps
1. **Look before changing.** List `brain/inbox/*.md`, read each note and read `brain/index.md`. Run `python scripts/check_brain.py` to find broken links and missing front matter.
2. **Choose a folder** for each inbox note (PARA):

   | The note is about | Folder |
   |---|---|
   | work with a deadline | `brain/projects/` |
   | an ongoing responsibility: a requirement, review or AI session | `brain/areas/requirements/`, `reviews/` or `ai-sessions/` |
   | reference knowledge (`type: research`) | `brain/resources/research/` |
   | something no longer active | `brain/archive/` |

   If two folders fit equally well, leave the note in the inbox and ask.
3. **Merge duplicates.** Two notes are duplicates when they cover the same topic, not merely share a tag. Keep the name without a `-2` suffix. Combine every distinct fact; union `tags`, `requirements` and `sources`; keep the earliest `created`. If two notes contradict each other, keep both statements, say which source each came from, and tell the user. Delete the merged-away file only after its content is in the kept note.
4. **Move** notes with `git mv`, so history follows the file.
5. **Fix broken links.** Repoint a link to the renamed or merged note. If no suitable note exists, turn the link into plain text and report it. Never invent a note just to satisfy a link. Leave template placeholders alone.
6. **Update `brain/index.md`**: one line per research note under "Research notes", as `- [[note]]: short description (requirement IDs)`; remove lines for notes that no longer exist.
7. **Add one row to `brain/log.md`**:
   `| YYYY-MM-DD | brain-refine | <author> | <moved, merged and fixed> | #<pr> |`
   Write note names in the row as plain text or in backticks, never as `[[links]]`: a link to a note you just removed or renamed would break the brain check again.
8. **Verify and report.** `python scripts/check_brain.py` must pass. List what moved, what merged, which links changed and anything left for a person to decide.

## Rules
- Never delete information; never rewrite a note's meaning.
- No secrets, API keys or personal data in notes (C-6).
- If the inbox is empty and the check passes, change nothing and say so.

## Evaluation
See `evals/evals.md` (SK-8, TQ-7).
