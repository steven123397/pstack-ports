"""Offline checks for the marketplace, policy ownership and package layout."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import check
import policies


class PackageTests(unittest.TestCase):
    def test_manifests_and_skills(self):
        market = json.loads((check.ROOT / ".agents/plugins/marketplace.json").read_bytes())
        self.assertEqual(market["name"], "pstack-ports")
        entry, = market["plugins"]
        package = check.ROOT / entry["source"]["path"]
        self.assertEqual(package, policies.SKILLS.parent)
        manifest = json.loads((package / "plugin.json").read_bytes())
        compat = json.loads((package / ".codex-plugin/plugin.json").read_bytes())
        self.assertEqual(entry["name"], manifest["name"])
        for key in ("name", "version", "license"):
            self.assertEqual(manifest[key], compat[key])
        self.assertEqual(manifest["extensions"]["com.openai"]["interface"], compat["interface"])
        self.assertEqual(package / compat["skills"], policies.SKILLS)
        self.assertTrue((package / compat["interface"]["logo"]).is_file())
        self.assertEqual(len(list(policies.SKILLS.glob("*/SKILL.md"))), 59)
        self.assertFalse((package / "automations/benny").exists())
        self.assertFalse((policies.SKILLS / "make-bot-ui").exists())
        self.assertEqual(len(list(policies.SKILLS.glob("*/agents/openai.yaml"))), 58)
        self.assertFalse((policies.SKILLS / "setup-pstack/agents/openai.yaml").exists())
        self.assertEqual(policies.sync(policies.SKILLS, check=True), [])

    def test_shipping_files(self):
        package = policies.SKILLS.parent
        paths = subprocess.check_output(["git", "ls-files", "-z", "--", "."], cwd=package)
        files = [Path(name.decode("utf-8")) for name in paths.split(b"\0") if name]
        self.assertIn(Path("plugin.json"), files)
        for path in files:
            self.assertFalse({".git", "node_modules", "__pycache__"}.intersection(path.parts), path)
            self.assertNotEqual(path.suffix, ".log", path)
            if "scripts" in path.parts or path.suffix in {".sh", ".bash", ".ts", ".mjs"}:
                if b"\r\n" in (package / path).read_bytes():
                    self.fail(f"Expected LF in {path}")

    def test_policy_ownership(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            skill = root / "example/SKILL.md"
            skill.parent.mkdir()
            skill.touch()
            config = skill.parent / "agents/openai.yaml"
            self.assertTrue(policies.sync(root, check=True))
            self.assertFalse(config.exists())
            self.assertEqual(policies.sync(root, check=False), [])
            self.assertEqual(policies.sync(root, check=True), [])
            skill.unlink()
            self.assertTrue(policies.sync(root, check=True))
            self.assertTrue(config.exists())
            self.assertEqual(policies.sync(root, check=False), [])
            self.assertFalse(config.exists())
            skill.touch()
            config.write_text("custom")
            self.assertTrue(policies.sync(root, check=False))
            self.assertEqual(config.read_text(), "custom")

    def test_moved_skill_reference(self):
        old = {"skills/a/SKILL.md": b"[B](../b/SKILL.md)", "skills/b/SKILL.md": b"ok"}
        new = {check.PACKAGE + path: data for path, data in old.items()}
        rows, issues, _ = check.audit(old, new)
        self.assertEqual([r[1] for r in rows], ["move+keep", "move+keep"])
        self.assertFalse(issues)
        del new[check.PACKAGE + "skills/b/SKILL.md"]
        self.assertEqual({row[3] for row in check.audit(old, new)[1]}, {"missing", "broken"})
