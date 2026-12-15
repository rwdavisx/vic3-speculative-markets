"""Validate the save handoff independently of the installed game."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rate_upgrade_test as upgrade


class SaveEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.save = self.root / "checkpoint.v3"
        self.save.write_bytes(b"old release")
        self.log = self.root / "assertions.log"
        self.errors = self.root / "error.log"
        self.errors.write_text("")
        self.info = self.root / "meta.json"
        self.info.write_text(json.dumps(dict(date="March 24, 1836", status="done", error_log_cumulative=True,
                                              save=self.save.stem, loaded_save_sha256=upgrade.mechanics.digest(self.save))))
        self.script = 'debug_log = "HOTFIX PASS shared"\ndebug_log = "HOTFIX PASS stable_old"\ndebug_log = "HOTFIX PASS beta_new"'
        self.lines = "HOTFIX PASS shared\nHOTFIX PASS stable_old\nHOTFIX SUITE COMPLETE\n"

    def read(self, lines, channel="stable"):
        self.log.write_text(lines)
        return upgrade.evaluate(self.root, self.script, channel, "1836.3.25", target=True, checkpoint=self.save)

    def test_only_the_expected_branch_can_pass(self):
        self.assertTrue(self.read(self.lines)["ok"])
        self.assertFalse(self.read(self.lines, "beta")["ok"])
        for extra in ("HOTFIX PASS shared", "HOTFIX FAIL shared", "HOTFIX PASS beta_new", "HOTFIX SUITE COMPLETE"):
            self.assertFalse(self.read(self.lines + extra)["ok"])
        self.assertEqual(self.read(self.lines.replace("PASS shared", "FAIL shared"))["missing"], [])

    def test_valid_markers_cannot_hide_a_different_save_or_lost_log(self):
        self.errors.unlink()
        self.assertFalse(self.read(self.lines)["ok"])
        self.errors.write_text("")
        self.save.write_bytes(b"same name, other bytes")
        result = self.read(self.lines)
        self.assertTrue(result["assertion_gate"])
        self.assertFalse(result["checkpoint_verified"])
        self.assertFalse(result["ok"])
