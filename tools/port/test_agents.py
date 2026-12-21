"""Exercise the packaged setup CLI without touching the developer's Codex home."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

import check


class AgentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "示例 project"
        package = check.ROOT / check.PACKAGE
        shutil.copytree(package / "agents", self.root / "agents")
        self.script = self.root / "skills/setup-pstack/scripts/manage_agents.py"
        self.script.parent.mkdir(parents=True)
        shutil.copy(package / self.script.relative_to(self.root), self.script)
        self.home = self.root / "user"
        self.folder = self.root / ".codex/agents"
        self.worker = self.folder / "poteto-agent.toml"
        self.reviewer = self.folder / "comment-sicko.toml"

    def cli(self, action, *extra, user=False, code=0):
        scope = ["--user"] if user else ["--project", str(self.root)]
        result = subprocess.run(
            [sys.executable, "-X", "utf8", self.script, action, *scope, *extra],
            env=dict(os.environ, CODEX_HOME=str(self.home)), capture_output=True,
            text=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def test_scope_and_repeat(self):
        self.assertEqual(self.cli("status").count("missing"), 2)
        self.assertFalse(self.folder.exists())
        self.cli("install")
        self.assertEqual(self.cli("install").count("unchanged"), 2)
        for path, marker in [(self.worker, "Principles"), (self.reviewer, "MUST KILL")]:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["name"], path.stem)
            self.assertIn(marker, data["developer_instructions"])
            self.assertNotIn("model", data)
            self.assertNotIn("model_reasoning_effort", data)
        self.cli("install", user=True)
        self.cli("remove")
        self.assertFalse(self.worker.exists() or self.reviewer.exists())
        self.assertEqual(self.cli("status", user=True).count("managed"), 2)
        self.cli("remove", user=True)
        self.cli("remove", user=True)

    def test_preserve_unowned_and_modified(self):
        self.folder.mkdir(parents=True)
        self.worker.write_bytes(b'name = "local"')
        self.cli("install", code=1)
        custom = self.reviewer.read_bytes() + b"# personal edit"
        self.reviewer.write_bytes(custom)
        for action in ["install", "remove"]:
            self.cli(action, code=1)
            self.assertEqual(self.worker.read_bytes(), b'name = "local"')
            self.assertEqual(self.reviewer.read_bytes(), custom)

    def test_duplicate_role_in_other_file(self):
        self.folder.mkdir(parents=True)
        (self.folder / "custom.toml").write_bytes(b'name = "poteto-agent"')
        self.assertIn("duplicate", self.cli("install", code=1))
        self.assertFalse(self.worker.exists())

    def test_upgrade_revalidates_overrides(self):
        role = ["--role", "poteto-agent"]
        override = [*role, "--model", "example", "--effort", "high"]
        evidence = ["--available", "example:high"]
        self.cli("install", *override, "--available", "example:low", code=2)
        self.assertFalse(self.worker.exists())
        self.cli("install", *override, *evidence)
        old = self.worker.read_bytes()
        template = self.root / "agents" / self.worker.name
        template.write_bytes(template.read_bytes() + b"# new version\n")
        self.cli("install", code=2)
        self.assertEqual(old, self.worker.read_bytes())
        self.cli("install", *evidence)
        updated = self.worker.read_text(encoding="utf-8")
        self.assertIn("# new version", updated)
        self.assertEqual(tomllib.loads(updated)["model_reasoning_effort"], "high")
        self.cli("install", *role, "--model", "inherit")
        self.assertNotIn("model", tomllib.loads(self.worker.read_text(encoding="utf-8")))
