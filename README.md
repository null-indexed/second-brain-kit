# Second Brain Kit

A free, plain English kit for building an AI Second Brain: a folder of notes you own that any AI (Claude, ChatGPT, Gemini, Copilot, Cursor, local models) can read and keep up to date. Written to be cheap to run on basic plans. Examples lean towards UK property investors, but it works for anyone.

## What's inside
| Path | What |
|---|---|
| `docs/... Creation Manual` | Why and how, in plain words. Read first (15 minutes). |
| `docs/... Creation SOP` | Step by step setup with done tests. Paste it to your AI. |
| `docs/... Health Maintenance SOP` | Weekly, monthly and quarterly upkeep. |
| `docs/... Skills List` | Kit skills, Matt Pocock's skills, writing your own. |
| `docs/... Sources and Credits` | Where the ideas came from. |
| `template/my-second-brain/` | The starter folder: AGENTS.md, folders, templates, 8 skills (setup, inbox-processing, source-intake, handover, project-close, weekly-review, health-check, optional daily-update), tools. |
| `template/CHAT-APP-STARTER.md` | For phone or chat-only users. |
| `tools/vault_health.py` | Health check: no AI, no installs, never changes your notes (it only writes the report file you name). |

## Quick start (Tier 1)
1. Download the kit: on this GitHub page choose "Code", then "Download ZIP", and unzip it.
2. Copy the whole `template/my-second-brain/` folder into a synced folder (Dropbox, OneDrive, iCloud, Google Drive). It holds hidden folders (`.claude`, `.agents`, `.gemini`) that your AI needs: copy the folder itself, not its visible contents. To see them: Mac Finder, press Cmd+Shift+. ; Windows File Explorer, View, Show, Hidden items. The health check reports it if they are missing.
3. Open it with an AI that can read and write files.
4. Say: "Read AGENTS.md, then run the setup skill."
5. Weekly: "Run the weekly review."

## Health check
No terminal: ask your AI to "run the health-check skill", or use the Obsidian plugin "Find orphaned files and broken links".

Optional, to run the script yourself: install Python from python.org, open a terminal in your `my-second-brain` folder (Windows: right-click the folder, Open in Terminal. Mac: right-click the folder, Services, New Terminal at Folder), then type one of these.

Windows:
```
py tools/vault_health.py .
py tools/vault_health.py . --out "99 System/health-report.md"
```
Mac:
```
python3 tools/vault_health.py .
python3 tools/vault_health.py . --out "99 System/health-report.md"
```
On Windows, typing `python` without the python.org installer opens the Microsoft Store instead; use `py`.
Checks broken links, orphans, duplicate names, stale inbox notes, missing frontmatter, very long notes, oversized AGENTS.md or index, sync conflict copies, out of step skill copies, unfilled placeholders and some common patterns of passwords, keys, PINs, card and bank details. The secret check is rough, not a guarantee: it will miss things.

Tests: `python -m unittest discover tests`

## Principles
- Own the context, rent the model.
- One short `AGENTS.md`; detail loads only when needed.
- Script first, AI second, you approve.
- Never delete; archive.
- Anything an AI reads goes to its provider: keep secrets and other people's private data out.

## Licence
MIT. See `LICENSE`.
