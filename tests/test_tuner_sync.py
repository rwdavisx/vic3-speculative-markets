"""Exercise development deployment only in temporary directories."""
import json
from pathlib import Path
from subprocess import CompletedProcess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/tuner"))
import server
import sync_live
import release_guard


class TunerSync(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stage = self.root / "stage"
        self.live = self.root / "live"
        self.settings = self.root / "numbers.json"
        self.settings.write_bytes(b"{}")
        for name, data in {".metadata/metadata.json": '{"id":"speculative_markets"}',
                           "common/market.txt": "old", "gui/panel.gui": "old"}.items():
            path = self.stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data)

    def sync(self, **kwargs):
        return sync_live.sync(self.stage, self.live, **kwargs)

    def test_rejects_unowned_or_overlapping_outputs_before_writing(self):
        with self.assertRaises(ValueError):
            sync_live.destinations(self.stage, self.stage / "copy")
        for path in (ROOT / "mod", ROOT, ROOT / "mod" / "debug", release_guard.GAME):
            with self.assertRaises(ValueError):
                release_guard.output_directory(path)
        self.assertEqual(release_guard.output_directory(ROOT / "mod", allow_stable=True), (ROOT / "mod").resolve())
        (self.live / "gui").mkdir(parents=True)
        file = self.live / "gui/panel.gui"
        file.write_text("someone else's mod")
        with self.assertRaisesRegex(ValueError, "no Speculative"):
            self.sync()
        (self.live / ".metadata").mkdir()
        (self.live / ".metadata/metadata.json").write_text('{"id":"speculative_markets_beta"}')
        with self.assertRaisesRegex(ValueError, "different mod"):
            self.sync()
        self.assertEqual(file.read_text(), "someone else's mod")

    def test_held_scripts_obsolete_files_and_user_additions(self):
        self.assertEqual(self.sync(), (3, 0))
        self.assertEqual(self.sync(), (0, 0))
        extra = self.live / "common/local.txt"
        extra.write_text("local")
        (self.stage / "gui/panel.gui").write_text("new")
        (self.stage / "common/market.txt").write_text("new")
        self.assertEqual(self.sync(ui_only=True), (1, 1))
        self.assertEqual((self.live / "common/market.txt").read_text(), "old")
        self.assertEqual((self.live / "gui/panel.gui").read_text(), "new")
        self.assertEqual(self.sync(), (1, 0))
        (self.stage / "common/market.txt").unlink()
        self.assertEqual(self.sync(), (1, 0))
        self.assertFalse((self.live / "common/market.txt").exists())
        self.assertEqual(extra.read_text(), "local")

    def test_local_changes_and_late_io_failures_preserve_the_previous_build(self):
        self.sync()
        script = self.live / "common/market.txt"
        script.write_text("user edit")
        with self.assertRaisesRegex(ValueError, "Local edits"):
            self.sync()
        (self.stage / "common/market.txt").write_text("new")
        script.write_text("old")
        before = release_guard.hashes(self.root)
        replace = sync_live.replace

        def fail_last(path, data):
            if path == self.settings:
                raise OSError("file is busy")
            replace(path, data)

        with patch.object(sync_live, "replace", side_effect=fail_last), self.assertRaises(OSError):
            self.sync(settings=(self.settings, b"{}", b'{"new":1}'))
        self.assertEqual(release_guard.hashes(self.root), before)

    def test_apply_waits_for_all_checks_and_does_not_edit_the_release(self):
        current = {"CREDIT_FROM": 50}
        new = {"CREDIT_FROM": 51}
        good = CompletedProcess([], 0, json.dumps(new), "")
        bad = CompletedProcess([], 1, "", "simulation failed")
        with (patch.object(server, "CURRENT", current),
              patch.object(server, "STAGE", self.stage), patch.object(server, "LIVE", self.live),
              patch.object(server.tuning, "PATH", self.settings), patch.object(sync_live.observe, "running", return_value=False),
              patch.object(server.subprocess, "run") as call):
            call.side_effect = [good, good, bad]
            ok, msg = server.apply(new)
            self.assertFalse(ok)
            self.assertIn("simulation failed", msg)
            self.assertEqual(self.settings.read_bytes(), b"{}")
            self.assertFalse(self.live.exists())
            self.assertEqual(server.CURRENT, current)
            call.side_effect = [good] * 4
            ok, msg = server.apply(new)
            self.assertTrue(ok, msg)
            self.assertEqual(json.loads(self.settings.read_bytes()), new)
            self.assertEqual(server.CURRENT, new)
            self.assertEqual((self.live / "common/market.txt").read_text(), "old")
            with patch.object(server.tuning, "PATH", ROOT / "beta/release_152b3/tuning.json"):
                self.assertFalse(server.apply(current)[0])
            self.assertEqual(call.call_count, 7)
