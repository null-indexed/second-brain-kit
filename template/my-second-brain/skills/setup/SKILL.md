---
name: setup
description: First-time setup interview for a new Second Brain. Use when the user says "set up my second brain", "onboard me" or opens this folder for the first time.
---
# Setup interview (20 to 40 minutes, can span 2 sessions)

Rules for you, the AI: ask, do not guess. Ask consent before reading any source. Draft before saving. Store no secrets. Match the user's level. Say what you do not know.

1. **Scope.** Ask which tier they want; recommend the lowest that works:
   - Tier 0, chat app only: we write `AGENTS.md` and they paste it into project or custom instructions.
   - Tier 1, this folder with an AI that can read and write files.
   - Tier 2, Tier 1 plus scheduled jobs and connectors (only if they will maintain it).
2. **Seed cheaply.** Ask if they have a CV, website or notes about themselves, or another AI that already knows them. Mark anything taken from these `(inferred, to confirm)`.
3. **Interview in rounds** of 3 to 6 numbered questions, each with your recommended answer so "yes" accepts it:
   - Round 1: who you are, what this is for, how you like answers.
   - Round 2: current projects with a finish line (check calendar, to-do list, desktop).
   - Round 3: ongoing areas (properties, money, health, family).
   - Round 4: goals for the next 12 months, and what you are saying no to.
   - Round 5: AI rules: what I may do, what to ask first, what never.
4. **Draft and approve.** Show the drafted `AGENTS.md` "About me" section, `99 System/goals.md` and a list of real projects and areas. Save only after yes. Create folders only for things that exist. Then:
   - For each project, create `01 Projects/<name>/<name>.md` from `99 System/Templates/Project.md`, fill its Status line (one line saying where it stands), and add `[[<name>]]` to `01 Projects/_index.md` and `99 System/index.md`.
   - For each area, the same under `02 Areas/`, from the Note template with `type: area`.
   - Replace `YYYY-MM-DD` and `[YYYY-MM-DD HH:MM]` placeholders in `99 System/` and the `_index.md` files with today's date and time.
   Following the Creation SOP? Stop here and go to its Step 5.
5. **First capture.** Ask for 5 to 10 real items (not their whole history) into `00 Inbox/`, then run `inbox-processing`.
6. **Acceptance test.** In a new chat, ask 3 questions the files should answer (expect file citations) and 1 they cannot (expect "I do not have that"). Fix gaps.
7. Agree a weekly review time. Log one line. Done when the test passes.
