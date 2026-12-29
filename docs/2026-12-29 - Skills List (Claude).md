# 2026-12-29 - Skills List (Claude)

Skills are short instruction files an AI reads only when the job matches. They use the open Agent Skills format (a folder with `SKILL.md`, see agentskills.io), which Claude, Codex, Cursor and others support (checked December 2026). Google's Gemini CLI and Antigravity change often: check Google's current docs for where they look for skills. Fewer, better skills beat big packs: each installed skill's description costs a few tokens every session.

## 1. Skills in this kit
| Skill | Use when you say | Does |
|---|---|---|
| setup | "set up my second brain" | Brain dump, gap questions one at a time, optional business notes, acceptance test |
| inbox-processing | "process my inbox" | Proposes homes for up to 20 notes; moves after your yes |
| source-intake | "add this video / article / book" | Saves full text, writes a summary note with timestamps |
| handover | "handover", "save where we are" | Status, next step and easy-to-forget details for a fresh chat |
| project-close | "this project is done" | Lessons, reusable pieces, archive |
| weekly-review | "weekly / monthly / quarterly review" | Reviews, next actions, trimming |
| health-check | "health check", "fix links", "fact check" | Runs the no-AI script, fixes in order; monthly fact check |
| daily-update (optional) | "daily update" | Read only catch-up from meetings, email and CRM, with fixed limits |

Master copies live in `skills/`. Run `python tools/sync_skills.py` to copy them where each tool looks (`.agents/skills`, `.claude/skills`).

## 2. Matt Pocock's skills (github.com/mattpocock/skills, MIT)
Names change between releases; check the repository.

Install:
- Claude Code: `claude plugin install mattpocock-skills@claude-plugins-official`
- Codex: `codex plugin marketplace add mattpocock/skills`, then `codex plugin add mattpocock-skills@mattpocock`
- Gemini CLI or Google Antigravity (check Google's current docs): use the line below
- Others (needs Node.js): `npx skills@latest add mattpocock/skills -a <agent>`

**Best for non-coders** (productivity folder):
| Skill | Does |
|---|---|
| grill-me | Interviews you relentlessly about a plan until decisions are settled. Excellent before any big decision or purchase. |
| grilling | The interview engine other skills use; optional for our setup skill |
| handoff | Compresses a chat so another agent can continue |
| teach | Multi-session teaching in a folder |
| to-questionnaire | Writes questions for the one person who can answer them |
| wait-what | Re-explains a message that did not land |
| writing-for-agents | How to write skills and instruction files well |

The repository also has engineering skills for software projects (code review, test-driven development, specs and tickets).

His core loop for building anything: grill, then spec, then tickets, then implement, then review, then retro. The same shape works for a refurbishment or a portfolio refinance.

## 3. Lauren Tan's pstack (MIT)

Skills and principles for careful, step-by-step AI-assisted engineering. Useful once your second brain includes code or tools you build.

- Official source (Cursor plugin): https://github.com/cursor/plugins/tree/main/pstack
- Claude Code users can add the Cursor plugin marketplace and install it from the official source above.
- An unofficial copy for other tools exists (backnotprop/pstack). It carries changes that are not in the original and has not been reviewed for this kit: read every file before installing it, as section 5 says.

## 4. Andrej Karpathy's LLM wiki method (idea, not a pack)

Source: Karpathy's "llm-wiki" gist, 4 April 2026: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

The idea in brief, in our words:
- **Raw sources:** keep the original material (articles, transcripts, notes) untouched in one place.
- **Wiki pages:** the AI writes and keeps up short topic pages built from those sources, with links between them.
- **Rules file:** one schema or rules file tells the AI how pages are laid out and named (in this kit, AGENTS.md).
- **Index and log:** an index lists every page; a log records what was added or changed and when.
- **Three jobs:** ingest (turn a new source into pages), query (answer from the pages, citing them) and lint (find gaps, clashes and stale facts).

This kit follows the same shape: inbox and sources, notes written by the AI, AGENTS.md, an index in every folder, a log, and the health check as the lint step.

## 5. Other worth knowing
- **skill-creator** (Anthropic, anthropics/skills): builds and tests new skills.
- **Document skills** (Word, Excel, PDF, PowerPoint): built into Claude; check each licence before copying.
- **obsidian-skills** (obsidianmd/obsidian-skills, MIT): official skills for Obsidian users.
- Developer packs, optional: Superpowers (obra), Addy Osmani's pack.
- Never auto-install skills found by discovery tools. Read them first: they can carry hidden instructions or scripts.

## 6. Writing your own skill
1. Do the job by hand about three times. Then: "write a skill from what we just did".
2. One skill, one job. Folder name = skill name (lowercase, hyphens).
3. Frontmatter: `name`, and a `description` saying what it does and the phrases that should trigger it. Keep it short: it is loaded every session.
4. Body under about 100 lines: inputs, numbered steps, where to ask for approval, "never" rules, and what done looks like.
5. Long templates and examples go in separate files beside it; mechanical steps go in a script.
6. Test with phrases that should and should not trigger it.
7. When it fails, fix the skill. Delete lines that change nothing.
8. Rare jobs: set `disable-model-invocation: true` (where supported) so you call it by name and it costs nothing otherwise.
