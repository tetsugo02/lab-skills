"""skill の形式，共有ファイル，例を確かめる．標準ライブラリだけで動く．"""
import filecmp
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
REPORT = ROOT / "skills/research-progress-report"
MINUTES = ROOT / "skills/lab-minutes"
SHARED = ["references/style.md", "references/config.md", "scripts/check_style.py"]


def run(*args):
    return subprocess.run([sys.executable, "-B", *map(str, args)], capture_output=True, text=True)


class Repo(unittest.TestCase):
    def test_frontmatter(self):
        self.assertEqual(len(SKILLS), 2)
        for skill in SKILLS:
            head = re.match(r"---\n(.*?)\n---\n", (skill / "SKILL.md").read_text(encoding="utf-8"), re.S).group(1)
            fields = dict(line.split(": ", 1) for line in head.splitlines())
            self.assertEqual(fields["name"], skill.name)
            self.assertLessEqual(len(fields["description"]), 1024)
            self.assertLessEqual(len(fields["compatibility"]), 500)
            for value in fields.values():  # 引用符なしの YAML で壊れる書き方がないか
                self.assertNotRegex(value, r": | #")

    def test_shared_files_are_identical(self):
        for name in SHARED:
            self.assertTrue(filecmp.cmp(REPORT / name, MINUTES / name, shallow=False), name)

    def test_referenced_files_exist(self):
        for skill in SKILLS:
            for md in skill.rglob("*.md"):
                for ref in re.findall(r"`((?:references|assets|scripts)/[\w.-]+)", md.read_text(encoding="utf-8")):
                    self.assertTrue((skill / ref).exists(), f"{md}: {ref}")

    def test_examples_pass_the_checks(self):
        r = run(REPORT / "scripts/check_report.py", ROOT / "examples/progress-report/report.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = run(MINUTES / "scripts/check_style.py", ROOT / "examples/minutes/minutes.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_template_is_rejected_until_filled(self):
        self.assertEqual(run(REPORT / "scripts/check_report.py", REPORT / "assets/template.md").returncode, 1)

    def test_no_private_ids(self):
        for f in ROOT.rglob("*"):
            if f.is_file() and ".git" not in f.parts and f.suffix in {".md", ".py", ".yaml", ".txt"}:
                text = f.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"collection://[0-9a-f]{8}|notion\.(?:so|com)/p/|[\w.]+@(?:gmail|keio)\.", str(f))


if __name__ == "__main__":
    unittest.main()
