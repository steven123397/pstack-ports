"""Run with python -m unittest discover -s tools/port."""
import unittest
from unittest.mock import patch

import check


class AuditTests(unittest.TestCase):
    def setUp(self):
        # These fixtures describe source-layout regressions before packaging.
        mapper = patch.object(check, "destination", side_effect=lambda p: check.MOVES.get(p, (p, "")))
        mapper.start()
        self.addCleanup(mapper.stop)
        self.source = {
            "skills/a/SKILL.md": b"# A\n[other](../b/SKILL.md)\n",
            "skills/b/SKILL.md": b"# B\n",
        }

    def test_missing_skill_and_inbound_link(self):
        current = self.source.copy()
        del current["skills/b/SKILL.md"]
        _, issues, _ = check.audit(self.source, current)
        self.assertEqual([(p, n, k) for p, n, _, k, _ in issues], [
            ("skills/b/SKILL.md", 1, "missing"),
            ("skills/a/SKILL.md", 2, "broken"),
        ])

    def test_bad_link_and_cursor_dispatch(self):
        current = self.source.copy()
        current["skills/a/SKILL.md"] += b'[bad](gone.md)\nTask({"environment":"cloud"})\n'
        _, issues, _ = check.audit(self.source, current)
        self.assertEqual([(n, k) for _, n, _, k, _ in issues], [(3, "broken"), (4, "dispatch")])

    def test_paths_in_playbook(self):
        self.source.update({
            "skills/a/playbooks/run.md": b"`../references/read.md`\n`scripts/run.sh arg`\n`scripts/lost.sh`",
            "skills/a/references/read.md": b"ok",
            "skills/a/scripts/run.sh": b"ok",
        })
        self.assertEqual(list(check.findings(self.source)), [
            ("skills/a/playbooks/run.md", 3, "runtime", "broken", "scripts/lost.sh")
        ])

    def test_repeated_rule_and_line_endings(self):
        old = {"README.md": b"/loop\n"}
        current = {"README.md": b"/loop\r\n"}
        inventory, issues, inherited = check.audit(old, current)
        self.assertEqual(inventory[0][1], "keep")
        self.assertEqual(len(inherited), 1)
        self.assertFalse(issues)
        current["README.md"] += b"/loop\n"
        self.assertEqual(check.audit(old, current)[1], [
            ("README.md", 2, "guide", "tool", "/loop")
        ])

    def test_move_and_unsupported(self):
        rules = {"a": ("pkg/a", "packaging"), "b": (None, "unsupported host")}
        with patch.dict(check.MOVES, rules):
            inventory, issues, _ = check.audit({"a": b"1", "b": b"2"}, {"pkg/a": b"3"})
        self.assertEqual([row[1] for row in inventory], ["move+rewrite", "unsupported"])
        self.assertFalse(issues)

    def test_heading_anchors_across_files_and_decoded_local_links(self):
        files = {"a.md": "# 标题\n[ok](#%E6%A0%87%E9%A2%98)\n[B](b.md#same-1)\n[X](b.md#missing)".encode(),
                 "b.md": b"# Same\n## Same\n```\n# missing\n```"}
        self.assertEqual(list(check.findings(files)), [
            ("a.md", 4, "runtime", "anchor", "b.md#missing")
        ])

    def test_three_way_report_distinguishes_local_edits(self):
        old = {"a": b"old", "b": b"remove", "c": b"before"}
        new = {"a": b"new", "c": b"after", "d": b"add"}
        local = {**old, "c": b"custom"}
        report = list(check.upstream_changes(old, new, local))
        self.assertEqual([r["change"] for r in report], ["changed", "removed", "changed", "added"])
        self.assertEqual([r["source"] for r in report if r["review"]], ["c"])

    def test_maintenance_notes_still_check_links(self):
        notes = {"docs/codex-platform-notes.md": b"Task()\n[plan](missing.md)"}
        self.assertEqual(list(check.findings(notes)), [
            ("docs/codex-platform-notes.md", 2, "guide", "broken", "missing.md")
        ])


if __name__ == "__main__":
    unittest.main()
