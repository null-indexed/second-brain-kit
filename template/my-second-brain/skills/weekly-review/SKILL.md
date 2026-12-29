---
name: weekly-review
description: Weekly, monthly and quarterly reviews of the Second Brain. Use when the user says "weekly review", "monthly review", "quarterly review" or "what's on my plate".
---
# Reviews

## Weekly (about 15 minutes)
1. Run `health-check` (script, fixes after a yes, rerun) and give before and after counts. No terminal? Skip the script and use its by-hand check.
2. If the inbox has over 10 notes, run `inbox-processing`.
3. List projects with their Status line. Flag any not touched for 3 weeks. Propose closing finished ones (`project-close`); wait for yes.
4. Read only the last 7 days of `99 System/Logs/log.md`; list open Next actions.
5. Give 3 to 5 bullets: what moved, what is stuck, top 3 next actions. Log one line.

## Monthly (first week, add 15 minutes)
- Run the monthly fact check in `health-check`: are goals, areas and projects still true?
- Merge duplicates; archive stale notes with a one-line "where it stands".
- Trim `AGENTS.md` back under 600 words. Copy anything useful from the AI app's own memory into the files; the user may then clear that memory.
- Check the backup exists and is recent.

## Quarterly
- Remove rule and lesson lines no longer needed and move unused skills to `04 Archive/`, then, if the user agrees, run `python tools/sync_skills.py --prune` to archive their old copies.
- Review installed skills and connectors; remove unused ones.
- Test a restore from backup, and test that a second AI can use the folder.
- Re-check each AI app's privacy settings.
