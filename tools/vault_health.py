#!/usr/bin/env python3
"""Second Brain health check. No AI, no network, no installs (Python 3.8+ standard library).

Reads a markdown vault and writes a short report, so your AI reads 1 small file
instead of the whole vault. It never changes or deletes notes: the only file it
writes is the report you name with --out, and it refuses to overwrite anything else.

Usage:
    python vault_health.py PATH_TO_VAULT            # report to screen
    python vault_health.py PATH_TO_VAULT --out "99 System/health-report.md"
    python vault_health.py PATH_TO_VAULT --inbox-days 14 --always-read-words 600
    python vault_health.py PATH_TO_VAULT --skip-dir "Old exports"   # leave a folder out

Exit code: 0 = healthy, 1 = something to fix, 2 = could not run.
"""
import argparse
import datetime as dt
import os
import re
import sys
import unicodedata
from collections import defaultdict
from urllib.parse import unquote

SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules"}  # add your own with --skip-dir
NO_INBOUND_NEEDED = {"index", "_index", "readme", "agents", "claude", "gemini", "home", "start here", "skill", "log"}
MULTI_OK = {"_index", "skill", "readme"}  # expected in many folders
CODE_RE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
LINK_RE = re.compile(r"\[\[([^\]|#^\\]+)\\?(?:[#^][^\]|]*)?(?:\\?\|[^\]]*)?\]\]")  # [[a\|b]] is a link in a table
MDLINK_RE = re.compile(r"\]\((<[^>\n]+\.md(?:#[^>\n]*)?>|[^)#\s]+\.md(?:#[^)]*)?)(?:\s+\"[^\"\n]*\")?\)")
FILELINK_RE = re.compile(r"\]\((<[^>\n]+>|[^)\s]+)(?:\s+\"[^\"\n]*\")?\)")  # any markdown link or image
FM_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
SKIP_FILES = {"health-report.md"}
REPORT_TITLE = "# Second Brain health report"  # a report saved under any name is never read as a note
CONFLICT_RE = re.compile(r"conflicted copy|sync-conflict", re.I)  # Dropbox, Obsidian, Syncthing
# The kit's own blanks, so that ordinary <angle brackets> in notes are left alone.
PLACEHOLDER_RE = re.compile(
    r"<(?:first name|e\.g\.[^<>\n]*|list|paste a short one|services or products|ranges, or \"ask me\"|one or two lines"
    r"|typical customer|in their words|channels|goal and how we measure it|up to three moves)>"
    r"|YYYY-MM-DD|\{\{[A-Za-z_ :-]+\}\}")
SKILL_COPIES = (".agents/skills", ".claude/skills")
SYNC_LIST = ".synced"  # written by sync_skills.py; skills you installed yourself are not in it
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


def nfc(text):
    """One Unicode form, so that an accented name typed in a link matches the same name read from macOS."""
    return unicodedata.normalize("NFC", text)


def norm(name):
    base = os.path.basename(nfc(name).strip().replace("\\", "/")).lower()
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


def is_archived(rel):
    """True only for notes under a top-level folder whose name contains "archive"."""
    parts = rel.replace("\\", "/").lower().split("/")
    return len(parts) > 1 and "archive" in parts[0]


def read_text(path):
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as fh:  # -sig: Notepad adds a byte order mark
            return fh.read()
    except OSError:
        return None


def tree_files(top):
    """Relative paths of every file under top, with forward slashes."""
    found = set()
    for d, dirs, files in os.walk(top):
        dirs[:] = [x for x in dirs if not x.startswith(".") and x != "__pycache__"]
        for f in files:
            if f.startswith(".") or f.lower() in ("thumbs.db", "desktop.ini"):
                continue  # Finder and Explorer add these by themselves
            found.add(os.path.relpath(os.path.join(d, f), top).replace(os.sep, "/"))
    return found


def skill_drift(root):
    """Skill copies that differ from skills/, are missing, or are left over from a removed skill."""
    master = os.path.join(root, "skills")
    found = []
    if not os.path.isdir(master):
        return found
    names = [n for n in os.listdir(master) if os.path.isfile(os.path.join(master, n, "SKILL.md"))]
    if names and not any(os.path.isdir(os.path.join(root, *c.split("/"))) for c in SKILL_COPIES):
        found.append("no .claude/skills or .agents/skills folder: your AI cannot see the skills "
                     "(hidden folders were not copied?)")
    for copy in SKILL_COPIES:
        dest = os.path.join(root, *copy.split("/"))
        if not os.path.isdir(dest):
            continue
        for n in names:
            here, there = os.path.join(master, n), os.path.join(dest, n)
            if not os.path.isfile(os.path.join(there, "SKILL.md")):
                found.append(f"{copy}/{n}: missing")
                continue
            mine, theirs = tree_files(here), tree_files(there)
            if any(read_text(os.path.join(here, f)) != read_text(os.path.join(there, f)) for f in mine):
                found.append(f"{copy}/{n}: differs from skills/{n}")
            for f in sorted(theirs - mine):
                found.append(f"{copy}/{n}/{f}: not in skills/{n} (move it to 04 Archive/)")
        for n in (read_text(os.path.join(dest, SYNC_LIST)) or "").splitlines():
            if n and n not in names and os.path.isfile(os.path.join(dest, n, "SKILL.md")):
                found.append(f"{copy}/{n}: left over, no longer in skills/")
    return found


def relp(path, root):
    """Vault-relative path with forward slashes on every system."""
    return os.path.relpath(path, root).replace(os.sep, "/")


def walk(root, skip):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in skip and not x.startswith(".")]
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
    ap.add_argument("--index-lines", type=int, default=150,
                    help="flag 99 System/index.md when it is longer than this")
    ap.add_argument("--big-words", type=int, default=8000, help="flag single notes longer than this")
    ap.add_argument("--limit", type=int, default=25, help="max items listed per check")
    ap.add_argument("--skip-dir", action="append", default=[], help="folder name to leave out (repeatable)")
    ap.add_argument("--force", action="store_true", help="allow --out outside the vault")
    a = ap.parse_args()

    root = os.path.abspath(a.vault)
    if not os.path.isdir(root):
        print(f"Not a folder: {root}", file=sys.stderr)
        return 2

    dest = None
    if a.out:
        dest = os.path.abspath(a.out if os.path.isabs(a.out) else os.path.join(root, a.out))
        problem = out_problem(dest, root, a.force)
        if problem:
            print(f"Not writing the report: {problem}", file=sys.stderr)
            return 2
    skip = SKIP_DIRS | set(a.skip_dir)
    notes, archived = [], []
    for p in walk(root, skip):
        if dest and os.path.normcase(p) == os.path.normcase(dest):
            continue
        if (read_text(p) or "").startswith(REPORT_TITLE):
            continue
        (archived if is_archived(relp(p, root)) else notes).append(p)
    by_name = defaultdict(list)
    for p in notes:
        by_name[norm(p)].append(p)
    all_files = set()
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for f in files:
            all_files.add(nfc(f).lower())
            all_files.add(norm(f))

    inbound = defaultdict(int)
    broken, no_fm, empty, big, always = [], [], [], [], []
    now = dt.datetime.now().timestamp()
    stale_inbox, secrets = [], []
    archived_broken, archived_secrets, conflicts, blanks, long_index = [], [], [], [], []
    words_total = 0
    agents = read_text(os.path.join(root, "AGENTS.md"))
    set_up = agents is not None and "<first name>" not in agents

    def check_links(rel, body, count):
        """Return the broken links in one note; count inbound links when asked."""
        missing, seen = [], {norm(rel)}  # a note linking to itself is not a link in
        links = [(m.group(1), f"[[{m.group(1).strip()}]]") for m in LINK_RE.finditer(body)]
        for m in MDLINK_RE.finditer(body):
            target = m.group(1).strip("<>")
            if "://" not in target and not target.lower().startswith("mailto:"):
                links.append((unquote(target.split("#")[0]), f"markdown link to {m.group(1)}"))
        for target, shown in links:
            t = norm(target)
            if t in seen:
                continue
            seen.add(t)
            if t in by_name:
                if count:
                    inbound[t] += 1
            elif t not in all_files:
                missing.append(f"{rel} -> {shown}")
        for m in FILELINK_RE.finditer(body):
            target = unquote(m.group(1).strip("<>").split("#")[0].split("?")[0])
            ext = os.path.splitext(target)[1].lower()
            if not ext or ext == ".md" or ":" in target or target.startswith("#"):
                continue  # web links, mailto: and notes are handled above
            if nfc(os.path.basename(target.replace("\\", "/"))).lower() not in all_files:
                missing.append(f"{rel} -> attachment {m.group(1)}")
        return missing

    for p in archived:
        rel = relp(p, root)
        text = read_text(p)
        if text is None:
            continue
        if SECRET_RE.search(text) or is_card(text):
            archived_secrets.append(rel)
        archived_broken += check_links(rel, CODE_RE.sub("", FM_RE.sub("", text, count=1)), False)

    for p in notes:
        rel = relp(p, root)
        text = read_text(p)
        if text is None:
            continue
        body = CODE_RE.sub("", FM_RE.sub("", text, count=1))
        w = len(body.split())
        words_total += w
        if not FM_RE.match(text) and os.path.basename(p).lower() not in ALWAYS_READ:
            no_fm.append(rel)
        linked = LINK_RE.search(body) or MDLINK_RE.search(body)
        if w < 5 and not linked and os.path.basename(p).lower() not in ALWAYS_READ:
            empty.append(rel)
        fm = FM_RE.match(text)
        full_text = p.lower().endswith("- full text.md") or bool(fm and re.search(r"type:\s*source-text", fm.group(1)))
        if w > a.big_words and not full_text:  # full texts stay unedited
            big.append(f"{rel} ({w:,} words)")
        raw = len(text.split())  # code spans cost tokens too, so always-read files count every word
        if os.path.basename(p).lower() in ALWAYS_READ and raw > a.always_read_words:
            always.append(f"{rel} ({raw:,} words, about {int(raw * 1.35):,} tokens loaded every session)")
        if SECRET_RE.search(text) or is_card(text):
            secrets.append(rel)
        if CONFLICT_RE.search(os.path.basename(p)):
            conflicts.append(rel)
        parts = rel.replace("\\", "/").lower().split("/")
        if not (is_template(rel) or full_text or parts[0] == "skills") and PLACEHOLDER_RE.search(CODE_RE.sub("", text)):
            blanks.append(rel)
        lines = len(text.splitlines())
        if parts == ["99 system", "index.md"] and lines > a.index_lines:
            long_index.append(f"{rel} ({lines} lines)")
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
        broken += check_links(rel, body, True)

    firsts = {n: relp(by_name[n][0], root) for n in by_name}
    orphans = sorted(rel for n, rel in firsts.items()
                     if inbound[n] == 0 and n not in NO_INBOUND_NEEDED
                     and not in_inbox(rel) and not is_template(rel))
    dupes = sorted(f"{n}: " + ", ".join(relp(x, root) for x in ps)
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
        (f"Index over {a.index_lines} lines (list main notes only; see the Health Maintenance SOP)", long_index),
        ("Sync conflict copies (compare, merge, then archive the copy)", conflicts),
        ("Skill copies out of step with skills/ (run tools/sync_skills.py; add --prune for left overs)", skill_drift(root)),
        ("Archive: broken links", archived_broken),
        ("Archive: possible passwords, keys or card numbers (check and remove)", archived_secrets),
    ]
    blanks_title = "Unfilled placeholders (fill them in or remove them)"
    if set_up:
        checks.append((blanks_title, blanks))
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
    if not set_up and blanks:  # a fresh kit is not a fault
        out += [f"Note, not counted until setup is done: {len(blanks)} notes still have placeholders.", ""]
    report = "\n".join(out)

    if dest:
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        with open(dest, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(report)
        print(f"Report written: {dest} ({problems} issues)")
    else:
        print(report)
    return 0 if problems == 0 else 1


def out_problem(dest, root, force):
    """Why --out must not write to dest, or None. Only a new file or an old report may be replaced."""
    if os.path.islink(dest):
        return f"{dest} is a link"
    inside = os.path.normcase(os.path.realpath(dest)).startswith(os.path.normcase(os.path.realpath(root)) + os.sep)
    if not inside and not force:
        return f"{dest} is outside the vault (add --force if you mean it)"
    if not dest.lower().endswith(".md"):
        return f"{dest} is not a .md file"
    if os.path.exists(dest) and not (read_text(dest) or "").startswith(REPORT_TITLE):
        return f"{dest} already exists and is not a health report"
    return None


def run():
    for stream in (sys.stdout, sys.stderr):  # Windows pipes use an old code page; never crash on a name
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    try:
        return main()
    except Exception as exc:  # exit 1 means "issues found", so a crash must not look like it
        print(f"Could not run: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(run())
