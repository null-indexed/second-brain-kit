---
name: health-check
description: Check and repair the Second Brain. Use when the user says "health check", "check my vault", "fix links" or "fact check".
---
# Health check

1. Run the script (no AI tokens): `python tools/vault_health.py . --out "99 System/health-report.md"` (Mac: `python3`, Windows: `py`).
   No Python or terminal? Check by hand: look for notes that no other note links to, and broken `[[links]]`. Or the user can use the Obsidian plugin "Find orphaned files and broken links".
2. Read only `99 System/health-report.md`.
3. Show one table (note, issue, proposed fix) and wait for the user's yes before changing anything. Only adding missing frontmatter can go ahead without asking. Then fix in this order, smallest safe change first:
   - Broken links: correct the spelling or point to the right note. If the target never existed, remove the brackets, keep the words.
   - Possible secrets: ask the user to look. If real, remove it from the note, and they change that password or key: an AI may have seen it, and old copies stay in Dropbox, OneDrive or git history, so changing it is the real fix. Never copy it into chat, the report or the log.
   - Orphans: link from the folder's main note or `_index.md`, or move to `04 Archive/`.
   - Duplicate names: same content, merge into the older note and archive the other; different content, rename one.
   - Stale inbox: run `inbox-processing`.
   - Missing frontmatter: add type, created, status.
   - Empty or near-empty notes: ask the user to fill it, merge it into a related note, or move it to `04 Archive/`.
   - Broken attachment links (images, PDFs): find the file and correct the path, or remove the link and keep the words.
   - Conflicted copy: compare both, propose a merge, then archive the copy.
   - Skill copies out of step: check which version is newer, put it in `skills/`, run `python tools/sync_skills.py` (`--prune` moves left over copies to the archive).
   - Unfilled placeholders: ask for the answer, or remove the line.
   - Index too long: keep main notes only in `99 System/index.md`; list the rest in each section's `_index.md`.
   - Archive findings: same fixes as above, for secrets and broken links only.
   - Long notes: add a summary at the top; split only if it covers several topics.
   - Always-read files too long: move detail into a skill or a linked note.
4. Never delete. Read each note before changing it and read it back after.
5. Run the script again. Done when the issue count is zero or the user accepts what is left.
6. Log one line with before and after issue counts.

## Monthly fact check (uses some AI tokens)
The script checks structure, not truth. Once a month:
1. Read only the last 30 days of `99 System/Logs/log.md` and recent entries in `99 System/decisions.md`.
2. Check the notes they touch, plus `99 System/goals.md`, `02 Areas/Business/` (if used) and project Status lines, for stale or contradictory facts. At most 20 notes; say what was not checked.
3. Show a table: note, old claim, newer evidence (file and date), proposed fix. Unclear which is right? Ask.
4. In the same table, also list (at most 10 findings in all): notes that contradict each other, claims a newer source replaces, ideas mentioned often with no note of their own, related notes not linked, and gaps worth a web search (ask before searching).
5. Change only after a yes: overwrite current facts, keep dated history, never rewrite the user's own words. Never delete; move retired notes to `04 Archive/`.
