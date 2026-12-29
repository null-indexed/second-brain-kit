#!/usr/bin/env python3
"""Second Brain health check. No AI, no network, no installs (Python 3.8+ standard library).

Reads a markdown vault and writes a short report, so your AI reads 1 small file
instead of the whole vault. It never changes or deletes anything.

Usage:
    python vault_health.py PATH_TO_VAULT            # report to screen
    python vault_health.py PATH_TO_VAULT --out "99 System/health-report.md"
    python vault_health.py PATH_TO_VAULT --inbox-days 14 --always-read-words 600

Exit code: 0 = healthy, 1 = something to fix, 2 = could not run.
"""
import argparse
import datetime as dt
import os
import re
import sys
from collections import defaultdict

SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules", "Delete", "04 Archive"}
NO_INBOUND_NEEDED = {"index", "_index", "readme", "agents", "claude", "gemini", "home", "start here", "skill", "log"}
MULTI_OK = {"_index", "skill", "readme"}  # expected in many folders
CODE_RE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
LINK_RE = re.compile(r"\[\[([^\]|#^\\]+)(?:[#^][^\]|]*)?(?:\|[^\]]*)?\]\]")
MDLINK_RE = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")
FM_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
SKIP_FILES = {"health-report.md"}
SECRET_RE = re.compile(
    r"(-----BEGIN [A-Z ]*PRIVATE KEY-----|\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}"
    r"|\bxox[abp]-[A-Za-z0-9-]{10,}|(?i:\b(password|passcode|api[_ ]?key)\s*[:=]\s*\S{6,})"
    r"|(?i:\bsecret\s*[:=]\s*(?=\S*\d)\S{6,})"  # needs a digit: "The secret: consistency" is prose
    r"|(?i:\b(password|passcode)\s+is\s+(?=\S*\d)\S{6,})"
    r"|(?i:\bpin\s*(?:[:=]|\bis\b)\s*\d{4,8}\b)"
    r"|(?i:\bsort[ -]?code\D{0,10}\d{2}[- ]?\d{2}[- ]?\d{2}\b[\s\S]{0,60}?\b\d{8}\b)"
    r"|\b\d{2}-\d{2}-\d{2}\b[ ,/]{1,4}\d{8}\b)")
CARD_RE = re.compile(r"\b(?:\d[ -]?){15,16}\b")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")  # the report itself must not be checked
ALWAYS_READ = ("agents.md", "claude.md", "gemini.md")


def norm(name):
    base = os.path.basename(name.strip().replace("\\", "/")).lower()
    return base[:-3] if base.endswith(".md") else base  # names may contain dots, e.g. "09.45"


def is_card(text):
    """Luhn check, so that most long reference numbers are not flagged."""
    for m in CARD_RE.finditer(text):
        digits = [int(c) for c in m.group(0) if c.isdigit()][::-1]
        total = sum(digits[0::2]) + sum(sum(divmod(2 * d, 10)) for d in digits[1::2])
        if total and total % 10 == 0:
            return True
    return False


def in_inbox(rel):
    """True only for notes under a top-level folder whose name contains "inbox"."""
    parts = rel.replace("\\", "/").lower().split("/")
    return len(parts) > 1 and "inbox" in parts[0]


def is_template(rel):
    return "templates" in rel.replace("\\", "/").lower().split("/")[:-1]


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
        for f in files:
            if f.lower().endswith(".md") and f.lower() not in SKIP_FILES:
                yield os.path.join(d, f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vault")
    ap.add_argument("--out", help="write the report here (relative to the vault or absolute)")
    ap.add_argument("--inbox-days", type=int, default=14)
    ap.add_argument("--always-read-words", type=int, default=600,
                    help="warn when AGENTS.md / CLAUDE.md / GEMINI.md is longer than this")
    ap.add_argument("--big-words", type=int, default=8000, help="flag single notes longer than this")
    ap.add_argument("--limit", type=int, default=25, help="max items listed per check")
    a = ap.parse_args()

    root = os.path.abspath(a.vault)
    if not os.path.isdir(root):
        print(f"Not a folder: {root}", file=sys.stderr)
        return 2

    notes = list(walk(root))
    by_name = defaultdict(list)
    for p in notes:
        by_name[norm(p)].append(p)
    all_files = set()
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for f in files:
            all_files.add(f.lower())
            all_files.add(norm(f))

    inbound = defaultdict(int)
    broken, no_fm, empty, big, always = [], [], [], [], []
    now = dt.datetime.now().timestamp()
    stale_inbox, secrets = [], []
    words_total = 0

    for p in notes:
        rel = os.path.relpath(p, root)
        try:
            text = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        body = CODE_RE.sub("", FM_RE.sub("", text, count=1))
        w = len(body.split())
        words_total += w
        if not FM_RE.match(text) and os.path.basename(p).lower() not in ALWAYS_READ:
            no_fm.append(rel)
        if w < 5 and os.path.basename(p).lower() not in ALWAYS_READ:
            empty.append(rel)
        fm = FM_RE.match(text)
        full_text = p.lower().endswith("- full text.md") or bool(fm and re.search(r"type:\s*source-text", fm.group(1)))
        if w > a.big_words and not full_text:  # full texts stay unedited
            big.append(f"{rel} ({w:,} words)")
        if os.path.basename(p).lower() in ALWAYS_READ and w > a.always_read_words:
            always.append(f"{rel} ({w:,} words, about {int(w * 1.35):,} tokens loaded every session)")
        if SECRET_RE.search(text) or is_card(text):
            secrets.append(rel)
        if in_inbox(rel) and not os.path.basename(p).startswith("_"):
            # age from created: or the dated file name (copying and syncing can reset file dates)
            m = re.search(r"created:\s*" + DATE_RE.pattern, fm.group(1)) if fm else None
            m = m or DATE_RE.match(os.path.basename(p))
            try:
                born = dt.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).timestamp() if m else os.path.getmtime(p)
            except ValueError:
                born = os.path.getmtime(p)
            age = (now - born) / 86400
            if age > a.inbox_days:
                stale_inbox.append(f"{rel} ({int(age)} days)")
        seen = set()
        for m in LINK_RE.finditer(body):
            t = norm(m.group(1))
            if t in seen:
                continue
            seen.add(t)
            if t in by_name:
                inbound[t] += 1
            elif t not in all_files:
                broken.append(f"{rel} -> [[{m.group(1).strip()}]]")
        for m in MDLINK_RE.finditer(body):
            t = norm(m.group(1))
            if t in by_name:
                inbound[t] += 1

    firsts = {n: os.path.relpath(by_name[n][0], root) for n in by_name}
    orphans = sorted(rel for n, rel in firsts.items()
                     if inbound[n] == 0 and n not in NO_INBOUND_NEEDED
                     and not in_inbox(rel) and not is_template(rel))
    dupes = sorted(f"{n}: " + ", ".join(os.path.relpath(x, root) for x in ps)
                   for n, ps in by_name.items() if len(ps) > 1 and n not in MULTI_OK)

    checks = [
        ("Broken links (link points to a note that does not exist)", broken),
        ("Orphans (no other note links here; link it from an index or archive it)", orphans),
        ("Duplicate note names (links may go to the wrong one)", dupes),
        (f"Inbox items older than {a.inbox_days} days (process or archive)", stale_inbox),
        ("Possible passwords, keys or card numbers (check and remove; see AGENTS.md)", secrets),
        ("Notes without frontmatter (add type and created)", no_fm),
        ("Empty or near-empty notes", empty),
        (f"Very long notes (over {a.big_words:,} words; split or summarise)", big),
        (f"Always-read files over {a.always_read_words:,} words (these cost tokens every session)", always),
    ]
    problems = sum(len(x) for _, x in checks)
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    out = [f"# Second Brain health report {stamp}", "",
           f"- Notes: {len(notes):,}  Words: {words_total:,}  Issues: {problems:,}",
           f"- Status: {'HEALTHY' if problems == 0 else 'NEEDS ATTENTION'}", ""]
    for title, items in checks:
        out.append(f"## {title}: {len(items)}")
        for x in sorted(items)[: a.limit]:
            out.append(f"- {x}")
        if len(items) > a.limit:
            out.append(f"- ...and {len(items) - a.limit} more (raise --limit to see them)")
        out.append("")
    report = "\n".join(out)

    if a.out:
        dest = a.out if os.path.isabs(a.out) else os.path.join(root, a.out)
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(report)
        print(f"Report written: {dest} ({problems} issues)")
    else:
        print(report)
    return 0 if problems == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
