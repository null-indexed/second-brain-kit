#!/usr/bin/env python3
"""Copy skills/ into the hidden folders each AI tool looks in. No AI, no network.

skills/ is the master copy you edit. This copies it to:
  .agents/skills  (Codex, Cursor, Gemini CLI or Google Antigravity: check Google's current docs)
  .claude/skills  (Claude Code)
Run after adding or changing a skill:  python tools/sync_skills.py
With --prune, copies of skills you removed from skills/ are moved to 04 Archive/Stale skills/.
Only copies this script made are moved (listed in .synced). A skill you installed yourself is never
overwritten: if it has the same name as one in skills/, it is skipped with a warning; rename one of them.
It never deletes anything, so a file you remove from a skill in skills/ stays in the copies: remove it there too.
"""
import filecmp
import os
import shutil
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, "skills")
if not os.path.isdir(src):
    sys.exit("No skills/ folder found next to tools/.")
prune = "--prune" in sys.argv[1:]


def same_tree(a, b):
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.diff_files or c.funny_files:
        return False
    return all(same_tree(os.path.join(a, d), os.path.join(b, d)) for d in c.common_dirs)



names = sorted(n for n in os.listdir(src) if os.path.isfile(os.path.join(src, n, "SKILL.md")))
for tool in (".agents", ".claude"):
    dest = os.path.join(root, tool, "skills")
    listing = os.path.join(dest, ".synced")
    before = []
    if os.path.isfile(listing):
        with open(listing, encoding="utf-8") as fh:
            before = fh.read().splitlines()
    synced = []
    for name in names:
        here, there = os.path.join(src, name), os.path.join(dest, name)
        if os.path.isdir(there) and name not in before and not same_tree(here, there):
            print(f"Skipped {tool}/skills/{name}: a skill you installed has this name. Rename one of them.")
            continue
        shutil.copytree(here, there, dirs_exist_ok=True)
        synced.append(name)
    stale = [n for n in before if n and n not in names and os.path.isdir(os.path.join(dest, n))]
    if prune:
        for name in stale:
            target = os.path.join(root, "04 Archive", "Stale skills", tool.lstrip("."), name)
            number = 2
            while os.path.exists(target):
                target = os.path.join(root, "04 Archive", "Stale skills", tool.lstrip("."), f"{name} {number}")
                number += 1
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.move(os.path.join(dest, name), target)
            print("Archived old copy:", os.path.relpath(target, root))
        stale = []
    os.makedirs(dest, exist_ok=True)
    with open(listing, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(n + "\n" for n in sorted(set(synced + stale))))
    print("Synced to", os.path.relpath(dest, root))
