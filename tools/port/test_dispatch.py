"""Local dispatch tests use disposable repositories, no live agent or remote."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check

SKILLS = check.ROOT / check.PACKAGE / "skills"
ISOLATE = SKILLS / "poteto-mode/scripts/isolate.py"


class Worktrees(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve()
        self.repo = self.parent / "source repo"
        self.repo.mkdir()
        self.git("init", "-q")
        (self.repo / "shared.txt").write_bytes(b"base\n")
        (self.repo / "excluded").write_bytes(b"old")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
        self.sha = self.git("rev-parse", "HEAD")

    def git(self, *args, cwd=None):
        return subprocess.check_output(["git", *args], cwd=cwd or self.repo,
                                       stderr=subprocess.PIPE, text=True).strip()

    def prepare(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-X", "utf8", ISOLATE, "2",
                                 "--parent", self.parent, *args], cwd=self.repo,
                                capture_output=True, text=True, encoding="utf-8")
        if not ok:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["sha"], self.sha)
        paths = list(map(Path, data["workers"]))
        self.assertEqual(len(set(paths)), 2)
        for path in paths:
            self.assertEqual(self.git("rev-parse", "HEAD", cwd=path), self.sha)
            self.assertEqual(self.git("write-tree", cwd=path), data["tree"])
        return paths

    def test_parallel_writers(self):
        paths = self.prepare("--base", self.sha)
        def write(path):
            subprocess.run([sys.executable, "-c",
                            "from pathlib import Path; Path('shared.txt').write_text(Path.cwd().name)"],
                           cwd=path, check=True)
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(write, paths))
        for path in paths:
            self.assertEqual((path / "shared.txt").read_text(), path.name)
        self.assertEqual((self.repo / "shared.txt").read_text(), "base\n")

    def test_scoped_snapshot_keeps_user_index(self):
        target = self.repo / "shared.txt"
        target.write_bytes(b"staged\n")
        self.git("add", "shared.txt")
        target.write_bytes(b"working\n")
        (self.repo / "excluded").unlink()
        (self.repo / "fresh file").write_bytes(b"\x00\x01")
        (self.repo / "unrelated").write_bytes(b"private")
        before = self.git("write-tree")
        paths = self.prepare("--snapshot", "--path", "shared.txt", "--include", "fresh file")
        for path in paths:
            self.assertEqual((path / "shared.txt").read_text(), "working\n")
            self.assertEqual((path / "excluded").read_bytes(), b"old")
            self.assertEqual((path / "fresh file").read_bytes(), b"\x00\x01")
            self.assertFalse((path / "unrelated").exists())
        self.assertEqual(before, self.git("write-tree"))
        self.assertEqual(target.read_text(), "working\n")

    def test_refuse_invalid_inputs(self):
        self.prepare("--base", "missing-ref", ok=False)
        self.prepare("--snapshot", "--include", "shared.txt", ok=False)
        self.prepare("--parent", self.repo, ok=False)
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)

    def test_second_batch_detects_drift(self):
        first = self.prepare("--snapshot")
        (self.repo / "shared.txt").write_bytes(b"new\n")
        original = self.git("write-tree", cwd=first[0])
        self.prepare("--snapshot", "--expect-tree", original, ok=False)
        second = self.prepare("--snapshot")
        self.assertNotEqual(self.git("write-tree", cwd=first[0]),
                            self.git("write-tree", cwd=second[0]))
