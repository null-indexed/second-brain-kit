#!/usr/bin/env python3
"""Copy skills/ into the hidden folders each AI tool looks in. No AI, no network.

skills/ is the master copy you edit. This copies it to:
  .agents/skills  (Codex, Cursor, Gemini CLI or Google Antigravity: check Google's current docs)
  .claude/skills  (Claude Code)
Run after adding or changing a skill:  python tools/sync_skills.py
It only copies skill folders; it never deletes anything.
"""
import os
import shutil
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, "skills")
if not os.path.isdir(src):
    sys.exit("No skills/ folder found next to tools/.")
for dest in (os.path.join(root, ".agents", "skills"), os.path.join(root, ".claude", "skills")):
    for name in sorted(os.listdir(src)):
        s = os.path.join(src, name)
        if os.path.isfile(os.path.join(s, "SKILL.md")):
            shutil.copytree(s, os.path.join(dest, name), dirs_exist_ok=True)
    print("Synced to", os.path.relpath(dest, root))
