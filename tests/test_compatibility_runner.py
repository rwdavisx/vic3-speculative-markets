"""Reject plausible mismatched overlays before spending time loading a game."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import compatibility_test as compat
from patch_build import hashes


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

        def make(dirname, mod_id):
            folder = self.root / dirname / "mod"
            (folder / ".metadata").mkdir(parents=True)
            (folder / ".metadata/metadata.json").write_text(json.dumps({"id": mod_id, "version": "1.5"}))
            return folder

        self.base = make("release", "speculative_markets_beta")
        self.peer = make("peer", "2889925770")
        self.patch = make("delta", "speculative_markets_morgenroete")
        self.cmf = make("framework", "com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework")
        self.sidebar = make("sidebar", "speculative_markets_cmf_compat")
        for d in [self.base, self.patch]:
            (d.parent / "tuning.json").write_text("{}")
        record = {"parent_id": "speculative_markets_beta", "parent_version": "1.5",
                  "parent_hashes": hashes(self.base), "patch_hashes": hashes(self.patch),
                  "tuning_sha256": compat.mechanics.digest(self.patch.parent / "tuning.json"),
                  "morgenroete_metadata": {"version": "1.5"}, "upstream_inputs": hashes(self.peer)}
        (self.patch.parent / "manifest.json").write_text(json.dumps(record))
        merge = {"output_files": hashes(self.sidebar), "parents": {
            "speculative_markets": {"files": hashes(self.base)}, "community_mod_framework": {"files": hashes(self.cmf)}}}
        (self.sidebar.parent / "build_manifest.json").write_text(json.dumps(merge))

    def stack(self, case="morgenroete"):
        return compat.verify_stack(self.base, self.patch, self.cmf, self.sidebar, case, self.peer)

    def test_any_changed_parent_or_patch_byte_invalidates_the_stack(self):
        order, proof = self.stack()
        self.assertEqual(order, [self.cmf, self.peer, self.base, self.patch, self.sidebar])
        self.assertEqual(proof["load_order"][2]["id"], "speculative_markets_beta")
        for folder in order:
            path = folder / ".metadata/metadata.json"
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            with self.subTest(folder=folder), self.assertRaises(ValueError):
                self.stack()
            path.write_bytes(original)

    def test_wrong_fixture_or_different_settings_cannot_be_certified(self):
        with self.assertRaisesRegex(ValueError, "do not match"):
            self.stack("bpm_goods")
        (self.base.parent / "tuning.json").write_text('{"experimental": true}')
        with self.assertRaisesRegex(ValueError, "different tuning"):
            self.stack()

    def test_helper_uses_the_loaded_compatibility_script(self):
        helper = self.root / "tests/mechanics/fixture.helpers.json"
        helper.parent.mkdir(parents=True)
        helper.write_text(json.dumps({"isolated": {"path": "script.txt", "start": "OPEN", "end": "CLOSE"}}))
        (self.base / "script.txt").write_text("OPENbetaCLOSE")
        (self.patch / "script.txt").write_text("OPENpatchedCLOSE")
        with patch.object(compat.mechanics, "ROOT", self.root):
            base = compat.mechanics.fixture_helpers(self.base, "fixture")
            real = compat.mechanics.fixture_helpers(self.base, "fixture", overlay=self.patch)
        self.assertIn("patched", "".join(real[1]))
        self.assertNotEqual(base[0], real[0])
