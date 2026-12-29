---
name: health-check
description: Check and repair the Second Brain. Use when the user says "health check", "check my vault" or "fix links".
---
# Health check

1. Run the script (no AI tokens): `python tools/vault_health.py . --out "99 System/health-report.md"` (Mac: `python3`, Windows: `py`).
   No Python or terminal? Check by hand: look for notes that no other note links to, and broken `[[links]]`. Or the user can use the Obsidian plugin "Find orphaned files and broken links".
2. Read only `99 System/health-report.md`.
3. Fix in this order, smallest safe change first:
   - Broken links: correct the spelling or point to the right note. If the target never existed, remove the brackets, keep the words.
   - Possible secrets: ask the user to look. If real, remove it from the note, and they change that password or key (an AI may have seen it). Never copy it into chat, the report or the log.
   - Orphans: link from the folder's main note or `_index.md`, or move to `04 Archive/`.
   - Duplicate names: same content, merge into the older note and archive the other; different content, rename one.
   - Stale inbox: run `inbox-processing`.
   - Missing frontmatter: add type, created, status.
   - Long notes: add a summary at the top; split only if it covers several topics.
   - Always-read files too long: move detail into a skill or a linked note.
4. Never delete. Read each note before changing it and read it back after.
5. Run the script again. Done when the issue count is zero or the user accepts what is left.
6. Log one line with before and after issue counts.
