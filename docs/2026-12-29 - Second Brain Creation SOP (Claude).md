# 2026-12-29 - Second Brain Creation SOP (Claude)

Step by step setup. You can paste this whole file to your AI and say "follow this SOP with me". Each step ends with a done test. Background and reasons: [Creation Manual](2026-12-29%20-%20Second%20Brain%20Creation%20Manual%20(Claude).md).

Time: 60 to 90 minutes over one or two sittings. Uses little of your plan: no bulk imports.

## Step 0. Decide what never goes in (5 min)
- Read Manual section 9. Write down anything you will keep out (passwords, bank details, tenants' data, health records).
- Check your AI app's data settings (training, retention).
- Done when: you know your "never" list and your app's settings.

## Step 1. Choose your tier and AI (5 min)
- Tier 0 chat app, Tier 1 folder, Tier 2 full system. Pick the lowest that works (Manual section 2).
- Tier 0: follow the [chat app starter](../template/CHAT-APP-STARTER.md) and stop there. It has its own test. The steps below need an AI that can edit files.
- Done when: you have one AI that can read and write files (Tier 1+) or a chat project (Tier 0).

## Step 2. Get the kit and create the folder (10 min)
- On the kit's GitHub page choose "Code", then "Download ZIP", and unzip it.
- Python is optional (it runs the health check without using AI). Get it from python.org; the command is `py` on Windows and `python3` on Mac. Without it, ask your AI to run the health-check skill.
- Copy the whole `template/my-second-brain/` folder (not file by file: it has hidden folders) to a synced, backed-up place (Dropbox, OneDrive, iCloud, Google Drive).
- Rename it if you like. Do not rename the folders inside.
- Done when: the folder sits in your synced location and opens in your AI tool.

## Step 3. Connect your AI (5 min)
- Claude Code (terminal or the Code tab in the desktop app): open the folder. It reads `CLAUDE.md`, which imports `AGENTS.md`.
- Codex, Cursor, Copilot: open the folder; they read `AGENTS.md`.
- Gemini CLI or Google Antigravity (check Google's current docs): open the folder. `GEMINI.md` and `.gemini/settings.json` point to `AGENTS.md`.
- Skills are already in place. Only after adding or changing one, ask your AI to run `tools/sync_skills.py`.
- Done when: you ask "what is in AGENTS.md?" and it answers from the file.

## Step 4. Run the setup interview (20 to 40 min)
- Say: "Run the setup skill."
- First, tip everything out: type or dictate freely, paste documents, share links.
- It then asks only for what is missing, one question at a time, each with a suggested answer. Reply "yes", or correct it. Matt Pocock's `grilling` skill is an optional extra for this ([Skills List](2026-12-29%20-%20Skills%20List%20(Claude).md)); setup works without it.
- Optional business round: short notes on your offer, customers, brand voice and strategy in `02 Areas/Business/`.
- It drafts the "About me" part of `AGENTS.md`, `99 System/goals.md` and one folder per current project, each with a project note of the same name. Approve before it saves. It stops there.
- Done when: `AGENTS.md` has your details and is still under 600 words; each real project has a folder and project note with a Status line, listed in `99 System/index.md`.

## Step 5. Capture 5 to 10 real items (10 min)
- Paste or drop into `00 Inbox/`: current deals or projects, a recent call note, your main checklists, one video or article you rely on.
- Not your whole history. Old material can sit in `04 Archive/` untouched; search still finds it.
- For a video, article or book: "Run source-intake on this."
- Done when: 5 to 10 notes are in the inbox or Sources.

## Step 6. Process the inbox once (10 min)
- Say: "Process my inbox." Check the proposed table; reply yes or edit rows.
- Done when: the inbox is empty or holds only notes you chose to leave.

## Step 7. Health check (2 min)
- Ask the AI to run the health-check skill. Or, in a terminal in your folder: `python tools/vault_health.py .` (Mac: `python3`, Windows: `py`). No script possible: use the Obsidian plugin "Find orphaned files and broken links".
- Done when: the report says HEALTHY, or you understand each remaining item.

## Step 8. Acceptance test (5 min)
- Start a **new chat**. Ask three questions your notes should answer ("What is the status of project X?") and one they cannot.
- Expect answers that name the file used, and "I do not have that" for the fourth.
- Also run the health check again: it should show no unfilled placeholders.
- Done when: all four behave. If not, fix the map in `AGENTS.md` or the note's summary and retest.

## Step 9. Back up and schedule (5 min)
- Confirm the folder syncs and has version history (Dropbox and OneDrive history is enough).
- Restore one file from history to prove it works.
- Put a 15 minute weekly review in your calendar.
- Done when: a restore worked and the review is booked.

## Setup complete
Add one log line. From now on follow the [Health Maintenance SOP](2026-12-29%20-%20Second%20Brain%20Health%20Maintenance%20SOP%20(Claude).md).

## Adopting an existing notes folder
Back up the folder first. Do not restructure it. Copy in `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `skills/`, `tools/`, `99 System/` and the hidden folders `.agents/`, `.claude/` and `.gemini/` (to see them: Windows File Explorer, View, Show, Hidden items; Mac Finder, Cmd+Shift+.).

**Never overwrite a file or folder you already have.** If `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` or a settings file exists, keep it and merge ours into it (ask your AI to propose the merged version and approve it). A merged `CLAUDE.md` needs the line `@AGENTS.md`.

Then edit the map in `AGENTS.md` to match your folders, run the health check, and fix the worst items first, a folder at a time.
