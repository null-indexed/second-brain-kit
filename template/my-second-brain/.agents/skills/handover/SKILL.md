---
name: handover
description: Save the state of the current work so a fresh chat or a different AI can continue. Use when the user says "handover", "save where we are", or a chat is getting long.
---
# Handover

1. Write or update `## Handover` in the project note (or `99 System/handover.md` if no project):
   - Status: one line.
   - Done this session: up to 5 bullets.
   - Next step: one concrete action.
   - Easy to forget: decisions, figures, file names, open questions.
   - Files touched: `[[links]]`.
2. Add one log line.
3. Tell the user: "Start a new chat and say: read AGENTS.md, then the handover in <note>, and continue."

Keep it under 200 words. The next chat should not need the old conversation.
