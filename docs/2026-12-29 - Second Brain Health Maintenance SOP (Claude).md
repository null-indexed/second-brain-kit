# 2026-12-29 - Second Brain Health Maintenance SOP (Claude)

Keeps the Second Brain accurate, findable and cheap to run. About 15 minutes a week. Say "run the weekly review": the `weekly-review` and `health-check` skills follow this.

## Principles
- **Script first, AI second, you decide.** The script finds problems for free; the AI proposes fixes; you approve.
- **Propose, then approve.** Moves, renames, merges and rule changes are shown as a table first.
- **Never delete.** Archive.
- **Small batches.** A folder or 20 notes at a time. Say what is left.
- **Say how far a check went.** "Projects folder fixed" is not "the whole vault is healthy".

## Who does what
| Job | Script (no tokens) | AI | You |
|---|---|---|---|
| Broken links, orphans, duplicate names, stale inbox, missing frontmatter, long notes, oversized AGENTS.md, likely secrets | finds | proposes fixes | approve |
| Summaries, filing, merges, stale or contradictory facts | | drafts | approve |
| What to keep, deleting, anything sent outside | | | decide |

## Each session (1 minute)
- Update the project's Status and Next step.
- One line in `99 System/Logs/log.md`.
- Unfinished work: run `handover`.

## Weekly (15 minutes)
1. Run `python tools/vault_health.py . --out "99 System/health-report.md"` (Mac: `python3`, Windows: `py`). No terminal? Ask the AI to run the `health-check` skill, or use the Obsidian plugin "Find orphaned files and broken links".
2. AI reads only the report and fixes in this order: broken links, likely secrets, orphans, duplicates, stale inbox, missing frontmatter. Approve the table.
3. `inbox-processing` if more than 10 notes.
4. Projects: close finished ones (`project-close`); flag any untouched for 3 weeks.
5. Read the last 7 days of the log; pick the top 3 next actions.
6. Rerun the script. Log one line with before and after issue counts.
- Done when: the report is HEALTHY, or every remaining item has a reason you accept.

## When the index gets long
The AI reads `99 System/index.md` on every search, so the health check flags it over 150 lines.
- Keep only main notes there; list the rest in each section's or topic's `_index.md` or main note.
- Once a section passes about 20 notes, group it under topic main notes.
- Still hard to find things: use Obsidian search or Bases, or a local search tool such as qmd (github.com/tobi/qmd).

## Monthly (extra 15 minutes, first week)
- Fact check (`health-check` skill, "Monthly fact check"): compare goals, areas, business notes and project Status lines with the last 30 days of the log and recent decisions. The AI lists stale or contradictory facts with a proposed fix; change only what you approve, and never delete.
- Merge duplicates; archive stale notes with a one-line "where it stands".
- Trim `AGENTS.md` back under 600 words. Move detail into a skill or note.
- Copy anything useful from the AI app's built-in memory into your files, then clear that memory if you like.
- Check the backup is recent.

## Quarterly (30 minutes)
- Remove rule and lesson lines you no longer need; move unused skills to `04 Archive/`. Restore one only if the problem comes back.
- Remove unused skills, plugins and connectors (they cost tokens).
- Restore a file from backup. Open the folder in a second AI and ask it a question: both must work.
- Re-check each AI app's privacy settings.

## Fixing each issue
| Issue | Fix |
|---|---|
| Broken link | Correct the spelling or point to the right note. Target never existed: remove the brackets, keep the words. |
| Orphan | Link it from the folder's main note or `_index.md`. For a cluster, link only its main note. Archive only if it is truly dead, not to clear the count. |
| Duplicate names | Same content: merge into the older note, archive the other. Different content: rename one. Then rerun the script. |
| Stale inbox | `inbox-processing`. |
| Missing frontmatter | Add `type`, `created`, `status`. |
| Long note | Add a summary at the top. Split only if it covers several topics. |
| AGENTS.md too long | Move detail into a skill or a linked note. |
| Conflicted copy | Compare both, merge into the original, archive the copy. |
| Skill copies out of step | Run `python tools/sync_skills.py`; add `--prune` to archive left over copies. |
| Index too long | See "When the index gets long". |
| Unfilled placeholder | Fill it in or remove the line. |
| Possible secret | Remove it from the note, then change that password or key: it has been seen by your AI provider. |

## Signs of trouble
- The AI gives answers from old facts: current facts were appended, not overwritten. Fix the note and add a dated line.
- The AI ignores rules: `AGENTS.md` is too long or contradictory. Trim it.
- Plan limits hit quickly: long chats, too many connectors, or reading whole folders. See Manual section 8.
- A scheduled job stopped: check the last log line date.
