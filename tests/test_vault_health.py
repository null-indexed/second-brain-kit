"""Run: python -m unittest discover tests   (standard library only)"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "tools", "vault_health.py")
TEMPLATE = os.path.join(ROOT, "template", "my-second-brain")
SHIPPED = os.path.join(TEMPLATE, "tools", "vault_health.py")


def run(vault, *args):
    r = subprocess.run([sys.executable, "-I", SCRIPT, vault, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


def snapshot(root):
    found = {}
    for d, _, files in os.walk(root):
        for f in files:
            with open(os.path.join(d, f), "rb") as fh:
                found[os.path.relpath(os.path.join(d, f), root)] = fh.read()
    return found


def section(out, title):
    return out.split("## " + title)[1].split("\n## ")[0]


class VaultHealthTests(unittest.TestCase):
    def test_template_is_healthy(self):
        code, out = run(TEMPLATE)
        self.assertEqual(code, 0, out)
        self.assertIn("HEALTHY", out)

    def test_fixture_finds_known_problems(self):
        code, out = run(os.path.join(HERE, "fixture"))
        self.assertEqual(code, 1)
        self.assertIn("[[Missing note]]", out)
        self.assertIn("Lonely.md", out)
        self.assertIn("old.md (", out)  # stale inbox, aged from created:
        self.assertIn("Possible passwords", out)
        self.assertNotIn("Dotted name]]", out)  # names with dots resolve

    def test_report_does_not_count_itself(self):
        tmp = tempfile.mkdtemp()
        try:
            v = os.path.join(tmp, "v")
            shutil.copytree(os.path.join(HERE, "fixture"), v)
            first = run(v, "--out", "99 System/health-report.md")[1]
            second = run(v, "--out", "99 System/health-report.md")[1]
            self.assertEqual(first.split("(")[-1], second.split("(")[-1])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_never_writes_without_out(self):
        tmp = tempfile.mkdtemp()
        try:
            v = os.path.join(tmp, "v")
            shutil.copytree(os.path.join(HERE, "fixture"), v)
            before = snapshot(v)
            run(v)
            self.assertEqual(before, snapshot(v))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


def write(root, rel, text):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(*rel):
    with open(os.path.join(ROOT, *rel), encoding="utf-8") as fh:
        return fh.read()


FM = "---\ntype: resource\ncreated: 2026-01-01\nstatus: active\n---\n"


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_shipped_script_is_the_tested_script(self):
        with open(SCRIPT, "rb") as a, open(SHIPPED, "rb") as b:
            self.assertEqual(a.read(), b.read())

    def test_broken_markdown_links(self):
        write(self.tmp, "Other note.md", FM + "[back](Start.md) is where this came from today.")
        write(self.tmp, "Start.md", FM + "[a](missing-note.md) [b](Other%20note.md#part) [c](<Other note.md>) "
                                    "[d](https://example.com/page.md) are the links here.")
        found = section(run(self.tmp)[1], "Broken links")
        self.assertIn("missing-note.md", found)
        self.assertIn(": 1", found)

    def test_archive_is_checked_for_secrets_and_links_only(self):
        write(self.tmp, "04 Archive/old.md", "password: hunter2abc and [[gone]]")
        out = run(self.tmp)[1]
        self.assertIn("old.md", section(out, "Archive: possible passwords"))
        self.assertIn("[[gone]]", section(out, "Archive: broken links"))
        self.assertIn(": 0", section(out, "Orphans"))
        self.assertIn(": 0", section(out, "Notes without frontmatter"))

    def test_report_under_any_name_is_not_a_note(self):
        write(self.tmp, "note.md", FM + "Only one real note lives in this vault.")
        runs = [run(self.tmp, "--out", name) for name in ("report.md", "report.md", "dated.md")]
        with open(os.path.join(self.tmp, "dated.md"), encoding="utf-8") as fh:
            self.assertIn("Notes: 1 ", fh.read())
        self.assertEqual(len({r[1].split("(")[-1] for r in runs}), 1)

    def test_skill_drift_and_prune_archives_only_synced_copies(self):
        v = os.path.join(self.tmp, "v")
        shutil.copytree(TEMPLATE, v)
        write(v, ".claude/skills/mine/SKILL.md", "---\nname: mine\n---\nInstalled by the user, not by the sync.")
        with open(os.path.join(v, "skills", "setup", "SKILL.md"), "a", encoding="utf-8") as fh:
            fh.write("\nOne more step.\n")
        shutil.move(os.path.join(v, "skills", "daily-update"), os.path.join(self.tmp, "removed"))
        found = section(run(v)[1], "Skill copies out of step")
        self.assertIn("setup: differs", found)
        self.assertIn("daily-update: left over", found)
        self.assertNotIn("mine", found)
        sync = os.path.join(v, "tools", "sync_skills.py")
        subprocess.run([sys.executable, "-I", sync, "--prune"], check=True, capture_output=True)
        self.assertIn(": 0", section(run(v)[1], "Skill copies out of step"))
        for tool in ("agents", "claude"):
            self.assertTrue(os.path.isfile(os.path.join(v, "04 Archive", "Stale skills", tool, "daily-update", "SKILL.md")))
        self.assertTrue(os.path.isfile(os.path.join(v, ".claude", "skills", "mine", "SKILL.md")))

    def test_sync_never_overwrites_a_skill_the_user_installed(self):
        v = os.path.join(self.tmp, "v")
        shutil.copytree(TEMPLATE, v)
        theirs = "---\nname: handover\n---\nA community handover skill the user installed."
        with open(os.path.join(v, ".claude", "skills", ".synced"), encoding="utf-8") as fh:
            listed = [n for n in fh.read().splitlines() if n != "handover"]
        write(v, ".claude/skills/.synced", "".join(n + "\n" for n in listed))
        write(v, ".claude/skills/handover/SKILL.md", theirs)
        sync = os.path.join(v, "tools", "sync_skills.py")
        r = subprocess.run([sys.executable, "-I", sync, "--prune"], capture_output=True, text=True)
        self.assertIn("Skipped .claude/skills/handover", r.stdout)
        with open(os.path.join(v, ".claude", "skills", "handover", "SKILL.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), theirs)
        with open(os.path.join(v, ".claude", "skills", ".synced"), encoding="utf-8") as fh:
            self.assertNotIn("handover", fh.read().split())

    def test_long_index_and_conflict_copy(self):
        write(self.tmp, "99 System/index.md", FM + "a line of the index\n" * 160)
        write(self.tmp, "note (Conflicted copy laptop 202601011200).md", FM + "Two devices changed this note at once.")
        out = run(self.tmp)[1]
        self.assertIn("index.md (", section(out, "Index over"))
        self.assertIn("Conflicted copy laptop", section(out, "Sync conflict"))

    def test_placeholders_count_only_after_setup(self):
        write(self.tmp, "AGENTS.md", "- Name: <first name>")
        write(self.tmp, "goals.md", FM + "Goal for next year: <list>\nNot a blank: <br> here.")
        self.assertIn("not counted until setup", run(self.tmp)[1])
        write(self.tmp, "AGENTS.md", "- Name: Sam")
        self.assertIn("goals.md", section(run(self.tmp)[1], "Unfilled placeholders"))

    def test_table_link_with_escaped_pipe_counts(self):
        write(self.tmp, "_index.md", FM + "| Note | Why |\n|---|---|\n| [[Target\\|the target]] | only link to it |")
        write(self.tmp, "Target.md", FM + "Linked only from a table row in the index.")
        out = run(self.tmp)[1]
        self.assertIn(": 0", section(out, "Orphans"))
        self.assertIn(": 0", section(out, "Broken links"))

    def test_byte_order_mark_keeps_frontmatter(self):
        write(self.tmp, "_index.md", FM + "[[Bom]]")
        write(self.tmp, "Bom.md", "\ufeff" + FM + "Saved by Notepad with a byte order mark.")
        self.assertIn(": 0", section(run(self.tmp)[1], "Notes without frontmatter"))

    def test_accented_names_match_in_either_unicode_form(self):
        write(self.tmp, "_index.md", FM + "[[Caf\u00e9]]")
        write(self.tmp, "Cafe\u0301.md", FM + "A name as macOS may store it, decomposed.")
        out = run(self.tmp)[1]
        self.assertIn(": 0", section(out, "Orphans"))
        self.assertIn(": 0", section(out, "Broken links"))

    def test_unusual_characters_in_names_do_not_crash_a_pipe(self):
        write(self.tmp, "Plan \U0001F680 \u0141\u00f3d\u017a.md", FM + "Nothing links here, so it is listed.")
        r = subprocess.run([sys.executable, "-I", SCRIPT, self.tmp], capture_output=True)  # child sees a pipe
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(b"Orphans", r.stdout)

    def test_out_refuses_to_overwrite_other_files(self):
        write(self.tmp, "note.md", FM + "Only one real note lives in this vault.")
        write(self.tmp, "AGENTS.md", "- Name: Sam")
        outside = os.path.join(tempfile.mkdtemp(), "report.md")
        self.addCleanup(shutil.rmtree, os.path.dirname(outside), True)
        before = snapshot(self.tmp)
        for target in ("AGENTS.md", "note.md", outside, "report.txt"):
            self.assertEqual(run(self.tmp, "--out", target)[0], 2, target)
        self.assertEqual(before, snapshot(self.tmp))
        self.assertFalse(os.path.exists(outside))
        self.assertNotEqual(run(self.tmp, "--out", outside, "--force")[0], 2)
        self.assertTrue(os.path.isfile(outside))

    def test_template_blanks_are_placeholders_and_setup_names_them(self):
        write(self.tmp, "AGENTS.md", "- Name: Sam")
        write(self.tmp, "_index.md", FM + "[[Plan]]")
        write(self.tmp, "Plan.md", "---\ntype: project\ncreated: {{date}}\n---\n# {{title}}\nNotes on the plan.")
        self.assertIn("Plan.md", section(run(self.tmp)[1], "Unfilled placeholders"))
        setup = read("template", "my-second-brain", "skills", "setup", "SKILL.md")
        self.assertIn("{{date}}", setup)
        self.assertIn("{{title}}", setup)

    def test_missing_skill_copy_folders_are_reported(self):
        v = os.path.join(self.tmp, "v")
        shutil.copytree(TEMPLATE, v, ignore=shutil.ignore_patterns(".claude", ".agents"))
        self.assertIn("no .claude/skills or .agents/skills", section(run(v)[1], "Skill copies out of step"))

    def test_skill_drift_sees_every_file_not_only_skill_md(self):
        v = os.path.join(self.tmp, "v")
        shutil.copytree(TEMPLATE, v)
        write(v, ".claude/skills/setup/old-notes.md", "A file removed from skills/setup long ago.")
        write(v, "skills/setup/extra.md", "A new reference file not yet synced.")
        found = section(run(v)[1], "Skill copies out of step")
        self.assertIn("setup/old-notes.md: not in skills/setup", found)
        self.assertIn(".agents/skills/setup: differs", found)

    def test_system_junk_files_are_not_skill_drift(self):
        v = os.path.join(self.tmp, "v")
        shutil.copytree(TEMPLATE, v)
        for junk in (".claude/skills/setup/.DS_Store", "skills/setup/Thumbs.db", ".agents/skills/setup/desktop.ini"):
            write(v, junk, "made by the file browser")
        self.assertIn(": 0", section(run(v)[1], "Skill copies out of step"))

    def test_attachment_links_are_checked(self):
        write(self.tmp, "_index.md", FM + "![chart](images/chart.png) [deed](<Title deed.pdf>) [ok](here.png) [web](https://x.org/a.png)")
        write(self.tmp, "images/here.png", "not really a picture")
        found = section(run(self.tmp)[1], "Broken links")
        self.assertIn("chart.png", found)
        self.assertIn("Title deed.pdf", found)
        self.assertNotIn("here.png", found)
        self.assertNotIn("x.org", found)

    def test_link_to_itself_is_still_an_orphan(self):
        write(self.tmp, "Lonely.md", FM + "See [[Lonely]] for more about this note.")
        self.assertIn("Lonely.md", section(run(self.tmp)[1], "Orphans"))

    def test_link_only_note_is_not_empty(self):
        write(self.tmp, "_index.md", FM + "# Contents\n[[note]]")
        write(self.tmp, "note.md", FM + "A note with enough words to count.")
        self.assertIn(": 0", section(run(self.tmp)[1], "Empty or near-empty"))

    def test_inbox_means_top_level_folder_only(self):
        write(self.tmp, "skills/inbox-processing/SKILL.md", FM + "Sort the notes in the inbox folder.")
        write(self.tmp, "00 Inbox/waiting.md", FM + "A note that has waited a long time.")
        out = run(self.tmp)[1]
        self.assertIn("waiting.md (", out)
        self.assertNotIn("SKILL.md (", out)

    def test_folder_names_above_the_vault_do_not_hide_orphans(self):
        v = os.path.join(self.tmp, "template", "inbox", "vault")
        write(v, "01 Projects/Lonely.md", FM + "Nothing at all links to this note.")
        self.assertIn("Lonely.md", run(v)[1])

    def test_secret_patterns(self):
        bad = ["PIN: 1234", "The password is hunter22", "Sort code 12-34-56\nAccount number 12345678",
               "12-34-56 12345678", "card 4111 1111 1111 1111"]
        fine = ["The secret: consistency", "A password is required to log in.", "Drop a pin on the map.",
                "Reference 1234 5678 9012 3456", "Meeting on 26-12-29 about 12 things."]
        for i, text in enumerate(bad):
            write(self.tmp, f"bad{i}.md", FM + text)
        for i, text in enumerate(fine):
            write(self.tmp, f"fine{i}.md", FM + text)
        section = run(self.tmp)[1].split("## Possible passwords")[1].split("\n## ")[0]
        for i, text in enumerate(bad):
            self.assertIn(f"bad{i}.md", section, text)
        for i, text in enumerate(fine):
            self.assertNotIn(f"fine{i}.md", section, text)

    def test_docs_do_not_over_claim_and_skill_handles_secrets(self):
        self.assertIn("not a guarantee", read("README.md"))
        self.assertIn("Possible secrets", read("template", "my-second-brain", "skills", "health-check", "SKILL.md"))

    def test_vault_built_by_following_the_skills_is_healthy(self):
        v = os.path.join(self.tmp, "v")
        shutil.copytree(TEMPLATE, v)

        def add_links(rel, *names):
            with open(os.path.join(v, *rel.split("/")), "a", encoding="utf-8") as fh:
                fh.write("".join(f"\n- [[{n}]]" for n in names))

        # setup: a project with a note of the same name
        write(v, "01 Projects/Refinance/Refinance.md", FM + "# Refinance\n## Status\nWaiting for the valuer.\n")
        add_links("01 Projects/_index.md", "Refinance")
        # source-intake: topic, summary and unedited full text
        full = "2026-12-29 - Creator - Title - Full text"
        summary = "2026-12-29 - Creator - Title"
        write(v, f"03 Resources/Sources/{full}.md", "---\ntype: source-text\ncreated: 2026-12-29\n---\n" + "word " * 9000)
        write(v, f"03 Resources/Sources/{summary}.md", FM + f"## Summary\nFive useful points here. [[{full}]]\n")
        write(v, "03 Resources/Lending/Lending.md", FM + f"Notes on lending.\n- [[{summary}]]\n")
        add_links("03 Resources/_index.md", "Lending")
        # inbox-processing: a note moved into the project folder
        write(v, "01 Projects/Refinance/2026-12-29 - Valuer call.md", FM + "The valuer will visit next week.")
        add_links("01 Projects/Refinance/Refinance.md", "2026-12-29 - Valuer call")
        add_links("99 System/index.md", "Refinance", "Lending")
        code, out = run(v)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
