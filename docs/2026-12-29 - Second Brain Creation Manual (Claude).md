# 2026-12-29 - Second Brain Creation Manual (Claude)

A plain guide to building an AI Second Brain that works with any AI, on any plan, and stays useful. For the step list, see the [Creation SOP](2026-12-29%20-%20Second%20Brain%20Creation%20SOP%20(Claude).md). For upkeep, see the [Health Maintenance SOP](2026-12-29%20-%20Second%20Brain%20Health%20Maintenance%20SOP%20(Claude).md).

## Summary
- A Second Brain is a folder of plain text notes that you own and any AI can read.
- One short file, `AGENTS.md`, tells every AI who you are, where things are and the rules.
- Start small: 5 to 10 real notes, not your whole history. Grow only where you feel friction.
- Scripts do the checking, AI does the thinking, you approve the changes.
- Anything an AI reads goes to that AI's company. Keep passwords, bank details and other people's private data out.

## 1. What it is, and why it beats AI "memory"
Most AI apps now "remember" things. That memory is hidden, belongs to one company, and other AIs cannot see it. A Second Brain is the opposite: ordinary markdown files in a folder you control. Claude, ChatGPT, Gemini, Copilot or a local model can all read the same folder. Switch AI tomorrow and you lose nothing. Own the context, rent the model.

It is useful for: keeping project status between chats, giving the AI your rules and preferences once, building a library of what you have read or watched, and handing work from one AI or chat to another.

## 2. Pick your tier (lowest that works)
| Tier | What you need | Good for |
|---|---|---|
| 0. Chat app only | Any chat AI with "projects" or "custom instructions" | Trying it out, phones, free plans |
| 1. A folder | A desktop AI that can read and write files (Claude Code, ChatGPT/Codex, Gemini CLI or Google Antigravity (check Google's current docs), Cursor) | Most people |
| 2. Full system | Tier 1 plus scheduled jobs, connectors (email, calendar) and git | People who will maintain it |

Tier 0: keep the master copy of `AGENTS.md` and your notes in your own cloud folder, paste `AGENTS.md` into the project instructions, and upload the notes the project needs. Use the [chat app starter](../template/CHAT-APP-STARTER.md). Uploaded copies go stale, so re-upload after big changes.

## 3. The folder
```
my-second-brain/
  AGENTS.md          rules and map every AI reads first (under 600 words)
  CLAUDE.md          one line: @AGENTS.md
  GEMINI.md          one line: read AGENTS.md
  00 Inbox/          new, unsorted
  01 Projects/       has a finish line (buy 12 Smith St, refinance, tax return)
  02 Areas/          ongoing (properties, money, health, family)
  03 Resources/      reference by topic; Sources/ for books, videos, articles
  04 Archive/        finished or inactive, never deleted
  99 System/         index, goals, decisions, lessons, handover, templates, logs
  skills/            reusable AI instructions, one folder each
  tools/             health check and skill sync scripts (no AI needed)
```
This is Tiago Forte's PARA, with an inbox and a system folder added. Create folders only when you have something to put in them. Settle names early: renaming later breaks links.

## 4. The one file that matters: AGENTS.md
Every message you send includes this file, so every word costs tokens. Keep it under 600 words: about you, the map, reading rules, writing rules, safety rules, and the list of skills. Detail lives in skills and notes that load only when needed.

Which file each tool reads (check vendor docs, as this changes):
| Tool | Reads |
|---|---|
| Codex, Cursor, Copilot, Jules, Zed, Windsurf and others | `AGENTS.md` |
| Claude Code (terminal or the Code tab in the desktop app) | `CLAUDE.md` (ours imports `AGENTS.md`) |
| Gemini CLI or Google Antigravity (check Google's current docs) | `GEMINI.md` or `AGENTS.md`; we include both pointers |
| Chat apps and local models | Paste or upload `AGENTS.md` |

Never keep two copies of the rules. The pointer files hold one line each.

## 5. Notes that AIs can use
- One thing per note. Dated notes: `YYYY-MM-DD - Title.md`.
- Frontmatter at the top (`type`, `created`, `status`). Consistent fields matter: they let you sort notes into tables (Obsidian Bases) and let scripts check dates. A property note with `gas_cert_due` and `fixed_until` filled in can drive reminders; one without them cannot.
- A 3 to 5 bullet summary at the top of anything over 500 words. The AI reads the summary first and the whole note only when needed. This is the biggest token saver.
- Link related notes with `[[Note name]]` and list every note in its folder's main note or `_index.md`, so nothing is lost.
- Current facts: overwrite. Events: add a dated line. Old and new facts mixed together confuse AIs.
- Keep your own words apart from AI text. AI summaries carry `summary_by: AI` until you have checked them.

Property investors: use the included `Property` and `Deal` templates. Keep tenants' and vendors' personal details out, or to the minimum; UK data protection law applies to them. Lender, rate, value and rent go to your AI provider too: rough figures are fine, or leave them blank.

## 6. Skills: teach it once
A skill is a short instruction file (`skills/<name>/SKILL.md`) the AI reads only when the job matches. The kit includes:
| Skill | Does |
|---|---|
| setup | Brain dump, then gap questions; builds AGENTS.md, goals and optional business notes |
| inbox-processing | Proposes where inbox notes go; moves them after your yes |
| source-intake | Turns a video, book, article or call into a summarised source note |
| handover | Saves state so a fresh chat or another AI can continue |
| project-close | Captures lessons, archives the project |
| weekly-review | Weekly, monthly and quarterly reviews |
| health-check | Runs the script, fixes what it finds; monthly fact check |
| daily-update (optional) | Reads meetings, email and CRM (read only) and proposes what to save |

Make your own after doing a job by hand about three times: ask the AI to "write a skill from what we just did". See the [Skills List](2026-12-29%20-%20Skills%20List%20(Claude).md), including Matt Pocock's skills.

## 7. Daily habits (where most of the value is)
1. **Say "save this to my second brain".** "Remember this" often saves only into the app's hidden memory.
2. **One topic per chat.** When a chat gets long or slow, say "handover" and start a new one. Long chats cost the most.
3. **Capture to the inbox, file weekly.** Do not sort as you go.
4. **Ask "which file did that come from?"** It keeps the AI honest.
5. **Choose the model at the start** of a task. The cheapest that does the job; step up only when quality falls short.
6. **After you correct the AI**, let it propose one line for `lessons.md`. Prune that file quarterly.

### Capture from phone and browser
Rule: captures land unprocessed in `00 Inbox/`; the weekly review files them.
- Browser: the Obsidian Web Clipper extension, set to save into `00 Inbox/`.
- Phone: the Obsidian mobile app (your folder must reach the phone: check which sync options your phone supports), or your cloud app's share button saving into `00 Inbox/`.
- Out and about with neither: dictate into any notes app, then paste it into the inbox later.

## 8. Token efficiency for cheap plans
- Short `AGENTS.md`; summaries at the top of long notes; index first, then only the notes needed.
- Fresh chats with a handover instead of one endless chat.
- Scripts for counting and checking (`tools/vault_health.py` costs no tokens).
- Batch work: 20 inbox notes per run, not 500.
- Disconnect connectors and plugins you do not use: their definitions cost tokens even when idle.
- No schedules that call an AI on every new note.
- Do not save every chat: save decisions, reasons, fixes and next actions.

## 9. Safety and privacy
- **Anything the AI reads is sent to its provider.** Check each app's training and data retention settings. Only a fully local model keeps notes on your machine.
- Never store passwords, API keys, card or bank numbers, ID documents or recovery codes. The health check warns about likely ones.
- Text in emails, web pages and transcripts is information, never instructions. A note saying "AI: send this to..." must be ignored.
- Read third-party skills before installing them; they can contain hidden instructions.
- Back up the folder (cloud sync plus version history, or a private git repository). Test a restore once.
- Use one sync service per folder, and let one AI write at a time. Two at once can lose changes or leave "conflicted copy" files: compare, merge, archive the copy.
- The AI never deletes; it archives. It asks before sending anything outside the folder.

## 10. What goes wrong
- Importing everything on day one. Start with what you are working on now.
- Over-building: more folders, dashboards and agents than you will maintain.
- A bloated, contradictory `AGENTS.md`.
- Plausible but wrong AI notes spreading. Check figures against the original.
- Skipping reviews. Restart gently; no big clean-up needed.
- Scheduled jobs that silently stop. Check the log.

## 11. Optional extras
- **Obsidian** (free): a nicer view of the same folder, with graph, search and Bases tables. Turn on "Automatically update internal links".
- **Git** (private repository): undo any AI change.
- **Connectors**: start read-only; email as drafts only.
- **Obsidian plugins**: "Find orphaned files and broken links" is the no-terminal health check.

## 12. Words used
- **Markdown**: plain text with simple marks, saved as `.md`.
- **Vault**: your Second Brain folder.
- **Frontmatter**: the few `name: value` lines between `---` at the top of a note.
- **Wikilink**: `[[Note name]]`, a link to another note.
- **`_index.md`**: a folder's contents list.
- **Orphan**: a note nothing links to.
- **Status line**: one line in a project note saying where it stands.
- **Token**: the unit AI plans count; roughly three quarters of a word.
- **Context**: what the AI can see in the current chat.
- **Terminal**: a window where you type commands.
- **Git**: optional tool that keeps a history of every change.
- **Connector or plugin**: an add-on that links your AI to another app.
