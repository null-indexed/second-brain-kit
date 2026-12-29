---
name: inbox-processing
description: Sort notes in 00 Inbox into Projects, Areas, Resources or Archive. Use when the user says "process my inbox", "sort my notes" or "tidy the inbox".
---
# Inbox processing

1. List `00 Inbox/` file names. Take up to 20 per run (say how many remain).
2. For each, read the first 30 lines and propose one home:
   - Finish line? `01 Projects/<project>/`
   - Ongoing responsibility? `02 Areas/<area>/`
   - Reference? `03 Resources/<topic>/`
   - Not useful? `04 Archive/`
   Also propose a title (`YYYY-MM-DD - Title.md` if dated) and missing frontmatter.
3. Show one table: note, proposed home, new name, reason. Duplicates: propose merging into the older note.
4. Wait for the user's yes (they may edit rows). Unsure rows stay in the inbox.
5. Move and rename. Add `type`, `created`, `status` frontmatter to every note, including any left in the inbox.
6. New folder? Give it a main note of the same name (frontmatter and one line on what it is), linked from that section's `_index.md` and `99 System/index.md`.
7. Link each moved note from its folder's main note (or the section's `_index.md` if it sits directly there).
8. Run the health check (renames can break links). Log one line.
