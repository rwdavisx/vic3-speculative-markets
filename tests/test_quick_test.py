"""Release plumbing tests. The game contracts live in tests/mechanics/."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from beta import build
import quick_test as quick


class EvidenceTests(unittest.TestCase):
    LOG = "HOTFIX PASS bank__balance\nHOTFIX COMPLETE bank\n"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.log = self.folder / "assertions.log"
        self.errors = self.folder / "error.log"
        self.info = self.folder / "meta.json"
        self.log.write_text(self.LOG, encoding="utf-8")
        self.errors.write_text("", encoding="utf-8")
        self.meta()

    def meta(self, status="done", cumulative=True, date="February 9, 1836"):
        self.info.write_text(json.dumps(dict(status=status, date=date, error_log_cumulative=cumulative)))

    def report(self):
        return quick.assess_evidence(self.folder, ["bank"], ["bank__balance"])

    def test_done_and_passing_cannot_hide_a_short_game(self):
        for date in (None, "", "February 8, 1836"):
            self.meta(date=date)
            self.assertTrue(self.report()["assertion_gate"])
            self.assertFalse(self.report()["passed"])

    def test_every_assertion_and_completion_exactly_once(self):
        result = self.report()
        self.assertTrue(result["passed"])
        self.assertEqual(len(result["evidence_sha256"]), 3)
        for extra in ("HOTFIX PASS bank__balance", "HOTFIX PASS unknown", "HOTFIX COMPLETE bank",
                      "HOTFIX COMPLETE extra", "HOTFIX FAIL bank__balance"):
            with self.subTest(extra=extra):
                self.log.write_text(self.LOG + extra)
                result = self.report()
                self.assertFalse(result["passed"])
                self.assertFalse(result["assertion_gate"])
                self.assertEqual(result["assertions_passed"], 1)
        self.log.write_text("HOTFIX PASS bank__balance")
        self.assertFalse(self.report()["passed"])

    def test_failed_assertions_are_distinct_from_missing_or_duplicate(self):
        self.log.write_text(self.LOG.replace("PASS", "FAIL"))
        result = self.report()
        self.assertEqual(result["failed"], ["bank__balance"])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["duplicates"], {})
        self.log.unlink()
        self.assertEqual(self.report()["missing"], ["bank__balance"])
        self.log.write_text(self.LOG + self.LOG)
        self.assertEqual(self.report()["duplicates"], {"bank__balance": 2})

    def test_cumulative_log_and_completed_process_are_required_even_after_all_pass(self):
        self.meta(status="crashed")
        self.assertFalse(self.report()["passed"])
        self.meta(cumulative=False)
        self.assertFalse(self.report()["passed"])
        self.meta()
        self.errors.write_text("[09:00:00][jomini_scriptvalue.cpp:291]: Div/0 near "
                               "common/scripted_effects/zz_fast_helpers.txt:20\n")
        result = self.report()
        self.assertTrue(result["assertion_gate"])
        self.assertFalse(result["error_gate"]["passed"])
        self.assertFalse(result["passed"])
        self.errors.unlink()
        self.assertFalse(self.report()["passed"])
        self.info.unlink()
        self.assertEqual(self.report()["game_status"], "missing")


class SelectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.source = root / "source"
        (self.source / ".metadata").mkdir(parents=True)
        (self.source / build.METADATA).write_text(json.dumps({
            "id": build.STABLE_ID, "version": "1.5.2", "relationships": []}))
        (self.source / "script.txt").write_text("real = {}")
        self.out = root / "beta"
        with patch.object(build, "BETA_ROOT", self.out):
            self.manifest = build.build(self.source, self.out, 3)
        self.beta = self.out / "mod"

    def test_packaged_settings_pin_the_exact_release_preset(self):
        preset = self.out / "tuning.json"
        preset.write_bytes(b'{"setting": 42}')
        digest = build.digest(preset.read_bytes())
        with patch.object(build, "BETA_ROOT", self.out):
            build.build(self.source, self.out, 4, preset_sha256=digest)
            self.assertEqual(quick.beta_identity(self.beta)["tuning_sha256"], digest)
            preset.write_bytes(b'{"setting": 99}')
            with self.assertRaisesRegex(ValueError, "tuning.json"):
                quick.beta_identity(self.beta)
            with self.assertRaisesRegex(ValueError, "tuning changed"):
                build.build(self.source, self.out, 5, preset_sha256=digest)
            with self.assertRaisesRegex(ValueError, "increase --revision"):
                build.build(self.source, self.out, 4, preset_sha256=build.digest(preset.read_bytes()))

    def test_engine_refuses_the_wrong_source_and_wrong_channel(self):
        identity = quick.beta_identity(self.beta, self.source)
        self.assertEqual(identity["recorded_archive_sha256"], self.manifest["archive_sha256"])
        self.assertEqual(identity["source_file_count"], 2)
        with self.assertRaisesRegex(ValueError, "beta build"):
            quick.beta_identity(self.source)
        (self.source / "script.txt").write_text("changed = {}")
        with self.assertRaisesRegex(ValueError, "--source"):
            quick.beta_identity(self.beta, self.source)

    def test_engine_rejects_missing_extra_and_modified_files_and_corrupt_zip(self):
        path = self.beta / "script.txt"
        original = path.read_bytes()
        path.unlink()
        with self.assertRaisesRegex(ValueError, "differ"):
            quick.beta_identity(self.beta)
        path.write_text("something = {}")
        with self.assertRaisesRegex(ValueError, "differ"):
            quick.beta_identity(self.beta)
        path.write_bytes(original)
        extra = self.beta / "unexpected.txt"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "differ"):
            quick.beta_identity(self.beta)
        extra.unlink()
        Path(self.manifest["archive"]).write_bytes(b"truncated")
        with self.assertRaisesRegex(ValueError, "ZIP"):
            quick.beta_identity(self.beta)
