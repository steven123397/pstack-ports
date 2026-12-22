"""Offline P3 contracts. Run from the Codex worktree via unittest discovery."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import unittest

import check

SKILLS = check.ROOT / check.PACKAGE / "skills"
MODE = SKILLS / "poteto-mode"


def read(path):
    return path.read_text(encoding="utf-8")


class WorkflowTests(unittest.TestCase):
    def test_index_and_leaf_contents(self):
        section = read(MODE / "SKILL.md").split("## Principles\n")[1].split("## Autonomy")[0]
        titles = re.findall(r"^- \*\*(.+?)\*\*", section, re.M)
        self.assertEqual(len(titles), 24)
        names = set()
        for title in titles:
            slug = title.lower().replace(",", "").rstrip(".").replace(" ", "-")
            names.add("principle-" + slug.replace("sequence-work-into-verifiable-units",
                                                  "sequence-verifiable-units"))
        self.assertEqual(names, {p.name for p in SKILLS.glob("principle-*")})
        baseline = check.baseline()
        for name in names:
            path = f"skills/{name}/SKILL.md"
            expected = baseline[path].decode()
            if name == "principle-separate-before-serializing-shared-state":
                expected = expected.replace("两个工人往", "两个 worker 往")
            self.assertEqual(read(SKILLS / name / "SKILL.md").splitlines(),
                             [line for line in expected.splitlines()
                              if line != "disable-model-invocation: true"], name)

    def test_local_routes_and_first_read(self):
        main = read(MODE / "SKILL.md")
        self.assertLess(main.index("## Playbooks"), main.index("## Principles"))

        instruction = "Read <path>/worker.md before anything else."
        self.assertIn(instruction, main)
        self.assertIn(instruction, read(MODE / "worker.md"))
        self.assertIn("worker.md", read(SKILLS.parent / "agents/poteto-agent.toml"))
        for route in ("bug-fix", "feature", "investigation", "refactoring", "prototype", "perf-issue"):
            self.assertIn(route.replace("-", " ").capitalize(), main)
            body = read(MODE / "playbooks" / f"{route}.md")
            self.assertNotRegex(body, r"cursor-team-kit|claude-|control `skill`|/loop|\.cursor/")
        self.assertIn("两种", read(SKILLS / "architect/SKILL.md"))
        self.assertIn("先红后绿", read(MODE / "playbooks/bug-fix.md"))
        self.assertIn("Smallest safe decomposition", read(MODE / "playbooks/feature.md"))

    def test_audit_paths_and_unknown_activity(self):
        git = shutil.which("git")
        bash = shutil.which("bash")
        if os.name == "nt" and git:
            sibling = Path(git).resolve().parents[1] / "bin/bash.exe"
            bash = str(sibling) if sibling.exists() else None
        if not bash or not git:
            self.skipTest("requires Git and Bash")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "test repository"
            wt = Path(tmp) / "work tree [1]"
            root.mkdir()
            def run(*cmd, **env):
                return subprocess.check_output(cmd, cwd=root, text=True, encoding="utf-8",
                                               env={**os.environ, **env}).strip()
            run(git, "init", "-q")
            run(git, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "fixture")
            run(git, "worktree", "add", "--detach", "-q", str(wt))
            audit = MODE / "scripts/worktree-audit.sh"
            def row(index=""):
                output = run(bash, audit.as_posix(), "-b", "HEAD",
                             PSTACK_CHAT_INDEX=index, PSTACK_AUDIT_OFFLINE="1")
                self.assertEqual(len(output.splitlines()), 3)
                return output.splitlines()[-1].split("\t")
            self.assertEqual(row()[-2:], ["review", wt.as_posix()])
            index = root / "project sessions.tsv"
            index.write_text(f"{int(time.time())}\t{wt.as_posix()}\n", encoding="utf-8")
            self.assertEqual(row(index.as_posix())[-2], "verify-recent-chat")
            (wt / "notes").write_text("keep")
            self.assertEqual(row()[-2], "hold-wip")
            self.assertEqual((wt / "notes").read_text(), "keep")
