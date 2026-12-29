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


def run(vault, *args):
    r = subprocess.run([sys.executable, "-I", SCRIPT, vault, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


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
        self.assertNotIn("Alpha\\", out)  # escaped table pipes resolve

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
            before = sorted(os.listdir(v))
            run(v)
            self.assertEqual(before, sorted(os.listdir(v)))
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
