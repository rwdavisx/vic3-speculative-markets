"""Only a verified delta on the selected channel and settings may ship."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import patch_build


class PatchBuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "release" / "mod"
        self.feature = self.root / "peer"
        self.out = self.root / "runs" / "mr"
        for f in (self.feature, self.source):
            (f / ".metadata").mkdir(parents=True)
            (f / ".metadata/metadata.json").write_text("{}")
        (self.source / "a.txt").write_text("old")
        (self.source / "thumbnail.png").write_bytes(b"art")
        self.preset = self.source.parent / "tuning.json"
        self.preset.write_bytes(b'{"lever":1}')
        self.calls = []
        for p in (patch.object(patch_build, "ROOT", self.root),
                  patch.object(patch_build.subprocess, "run", side_effect=self.fake_generator)):
            p.start()
            self.addCleanup(p.stop)

    def fake_generator(self, args, *, env, check, **kw):
        self.assertTrue(check)
        dest = Path(env["SPEC_MOD_OUT"])
        self.calls.append((dest.name, Path(args[2]).name, env))
        if Path(args[2]).name == "generate.py":
            dest.mkdir()
            (dest / "a.txt").write_text("extended" if dest.name == "extended" else "old")

    def run_build(self, tuning=None):
        return patch_build.generate_pair(self.source, self.feature, "SPEC_MORGENROETE", self.out, tuning)

    def test_one_preset_and_only_requested_dependency_reach_both_runs(self):
        with patch.dict("os.environ", SPEC_TUNING="wrong-path", SPEC_CONFIG="all", SPEC_BPM="bad",
                        SPEC_TECHRES="bad", SPEC_MORGENROETE="bad", SPEC_MOD_OUT="stable"):
            parent, changes, digest = self.run_build()
        self.assertIn("a.txt", parent)
        self.assertEqual(set(changes), {"a.txt"})
        self.assertEqual(digest, hashlib.sha256(self.preset.read_bytes()).hexdigest())
        self.assertEqual([(f, cmd) for f, cmd, _ in self.calls],
                         [(f, c) for f in ["baseline", "extended"]
                          for c in ["generate.py", "check.py", "i18n.py"]])
        for side, _, env in self.calls:
            self.assertEqual(Path(env["SPEC_TUNING"]).read_bytes(), self.preset.read_bytes())
            self.assertNotIn("SPEC_CONFIG", env)
            self.assertNotIn("SPEC_TECHRES", env)
            self.assertNotIn("SPEC_BPM", env)
            self.assertEqual(env.get("SPEC_MORGENROETE"), str(self.feature) if side == "extended" else None)
        with self.assertRaises(ValueError):
            self.run_build()

    def test_stale_parent_cannot_hide_extra_generated_files(self):
        (self.source / "events").mkdir()
        (self.source / "events/retired.txt").write_text("stale")
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.run_build()

    def test_explicit_preset_is_required_to_match_pinned_release(self):
        other = self.root / "wrong.json"
        other.write_bytes(b'{"lever":2}')
        with self.assertRaisesRegex(ValueError, "tuning"):
            self.run_build(other)
        self.assertFalse(self.calls)

    def test_missing_inputs_fail_before_generation(self):
        with self.assertRaises(FileNotFoundError):
            self.run_build(self.root / "missing.json")
        self.assertFalse(self.calls)
