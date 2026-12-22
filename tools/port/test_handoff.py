"""Local, offline handoff and optional Benny acceptance cases."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check

PACKAGE = check.ROOT / check.PACKAGE
HANDOFF = PACKAGE / "skills/poteto-mode/scripts/checkpoint.py"
CLAIM = PACKAGE / "automations/benny/claim.py"


class LocalRuns(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "main repo"
        self.other = self.repo.with_name("other")
        self.repo.mkdir()
        for args in [["init", "-b", "main"],
                     ["-c", "user.name=test", "-c", "user.email=test@example.org",
                      "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "base"],
                     ["worktree", "add", "--detach", str(self.other)]]:
            subprocess.run(["git", *args], cwd=self.repo, capture_output=True, check=True)

    def call(self, script, *args, event=None, other=False, ok=True):
        p = subprocess.run([sys.executable, "-X", "utf8", script, *args],
                           cwd=self.other if other else self.repo,
                           input=json.dumps(event), capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout.strip()

    def test_pickup_from_different_worktree_and_process(self):
        fields = ["--goal", "验证", "--blocked", "none", "--verified", "test", "--next", "review"]
        self.call(HANDOFF, "save", "one", *fields, "--thread", "first")
        self.call(HANDOFF, "save", "two", *fields, other=True)
        first = json.loads(self.call(HANDOFF, "show", "one", other=True))
        self.assertEqual((first["branch"], first["thread"], first["goal"]), ("main", "first", "验证"))
        self.assertEqual(Path(first["worktree"]).resolve(), self.repo.resolve())
        latest = json.loads(self.call(HANDOFF, "show"))
        self.assertIsNone(latest["branch"])
        self.assertEqual(latest["task"], "two")
        self.assertEqual(first["sha"], latest["sha"])
        self.assertEqual(len(self.call(HANDOFF, "list").splitlines()), 2)
        self.call(HANDOFF, "show", "../one", ok=False)
        self.call(HANDOFF, "save", "one", "--goal", "partial", ok=False)
        self.assertEqual(json.loads(self.call(HANDOFF, "show")), latest)

    def test_claims_are_per_stage_across_worktrees(self):
        event = dict(source_channel_id="C123", message_ts="1735000000.001")
        def claim(stage, *flags, **kwargs):
            return self.call(CLAIM, stage, "--channel", "C123", *flags, event=event, **kwargs)
        claim("triage", ok=False)
        self.assertEqual(claim("triage", "--dry-run"), "dry-run")
        self.assertFalse((self.repo / ".git/pstack/benny").exists())
        self.assertEqual(claim("triage", "--verified"), "claimed")
        self.assertEqual(claim("triage", "--verified", other=True), "duplicate")
        self.assertEqual(claim("reproduce", "--verified", other=True), "claimed")
        event.update(thread_ts="1.2")
        claim("triage", "--verified", ok=False)
        event.update(thread_ts="", source_channel_id="OTHER")
        claim("triage", "--verified", ok=False)
