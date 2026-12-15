"""Local Workshop staging only. No Steam API or account is needed."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import release_guard
import stage_workshop as stage
import steam_upload


class StageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.staging = self.root / "local"
        for module, key, value in ((stage, "ROOT", self.root), (stage, "STAGING", self.staging),
                                   (steam_upload, "STAGING", self.staging)):
            guard = patch.object(module, key, value)
            guard.start()
            self.addCleanup(guard.stop)
        self.preview = self.root / "workshop/new_items/beta_preview.png"
        self.preview.parent.mkdir(parents=True)
        self.preview.write_bytes(b"a different thumbnail for Workshop")
        self.archive = self.root / "candidate.zip"

    def package(self, version="1.5.2-beta.3", extra=None):
        meta = {"id": stage.CHANNELS["beta"][0], "version": version, "relationships": []}
        files = {".metadata/metadata.json": json.dumps(meta).encode(), "common/test.txt": b"example = {}",
                 "thumbnail.png": b"archive thumbnail", **(extra or {})}
        with zipfile.ZipFile(self.archive, "w") as payload:
            for name, data in files.items():
                payload.writestr(name, data)
        manifest = self.archive.with_suffix(".manifest.json")
        manifest.write_text(json.dumps({"beta_id": meta["id"], "beta_version": version,
                                        "archive_sha256": stage.sha(self.archive.read_bytes()),
                                        "files_sha256": {k: stage.sha(v) for k, v in files.items()}}))
        return manifest

    def test_check_uses_workshop_preview_without_touching_staging(self):
        self.package()
        before = release_guard.hashes(self.root)
        plan = stage.stage("beta", self.archive, check=True)
        self.assertEqual(set(plan["deltas"]), {"thumbnail.png"})
        self.assertTrue(plan["check_only"])
        self.assertEqual(plan["files_sha256"]["thumbnail.png"], stage.sha(self.preview.read_bytes()))
        self.assertEqual(release_guard.hashes(self.root), before)
        self.assertFalse(self.staging.exists())

    def test_rejected_versions_wrong_identity_and_changed_manifest_are_refused(self):
        manifest = self.package()
        with self.assertRaisesRegex(ValueError, "Wrong distribution"):
            stage.stage("stable", self.archive)
        item = json.loads(manifest.read_bytes())
        item["files_sha256"]["common/test.txt"] = "wrong"
        manifest.write_text(json.dumps(item))
        with self.assertRaisesRegex(ValueError, "differ"):
            stage.stage("beta", self.archive)
        self.package("1.5.2")
        with self.assertRaisesRegex(ValueError, "Version"):
            stage.stage("beta", self.archive)
        self.package()
        self.archive.with_suffix(".rejected.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "rejected"):
            stage.stage("beta", self.archive)
        self.assertFalse(self.staging.exists())

    def test_only_a_matching_previous_stage_can_be_replaced(self):
        self.package(extra={"events/old.txt": b"previous"})
        stage.stage("beta", self.archive)
        self.package("1.5.2-beta.4")
        stage.stage("beta", self.archive)
        self.assertFalse((self.staging / "beta/events/old.txt").exists())
        self.assertEqual(len(list((self.staging / "history").glob("*.json"))), 1)
        (self.staging / "beta/local_edit.txt").write_bytes(b"keep")
        before = release_guard.hashes(self.staging)
        with self.assertRaisesRegex(ValueError, "no longer match"):
            stage.stage("beta", self.archive)
        self.assertEqual(release_guard.hashes(self.staging), before)

    def test_corrupt_candidate_leaves_previous_stage_untouched(self):
        self.package()
        stage.stage("beta", self.archive)
        before = release_guard.hashes(self.staging)
        for extra in ({"events/probe.txt": b'debug_log = "HOTFIX PASS x"'},
                      {"../escape.txt": b"../"}, {"COMMON/TEST.txt": b"case alias"}):
            self.package(extra=extra)
            with self.assertRaises(ValueError):
                stage.stage("beta", self.archive)
            self.assertEqual(release_guard.hashes(self.staging), before)
        self.preview.write_bytes(b"invalid")
        self.package()
        with self.assertRaisesRegex(ValueError, "Preview"):
            stage.stage("beta", self.archive)
        self.assertEqual(release_guard.hashes(self.staging), before)


if __name__ == "__main__":
    unittest.main()
