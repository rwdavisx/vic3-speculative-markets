"""A private run needs neither an existing developer drive nor changes to a playset."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import game_path
import mechanics_testbed
import sweep


class GamePaths(unittest.TestCase):
    def test_exclusive_march_stop_uses_the_same_non_leap_calendar_as_the_engine(self):
        reached = mechanics_testbed.reached
        self.assertTrue(reached({"date": "February 28, 1836"}, "1836.3.1"))
        self.assertFalse(reached({"date": "February 27, 1836"}, "1836.3.1"))
        self.assertFalse(reached({"date": "February 29, 1836"}, "1836.3.1"))
        self.assertFalse(reached({"date": "February 28, 1836"}, "1836.2.29"))
        self.assertTrue(reached({"date": "December 31, 1935"}, "1936.1.1"))

    def test_native_and_redirected_settings_are_discovered_without_creating_directories(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ", {}, clear=True):
            home = Path(tmp)
            extra = Path("Paradox Interactive/Victoria 3")
            local, cloud = home / "Documents" / extra, home / "OneDrive/Documents" / extra
            self.assertEqual(game_path.documents(home), local)
            self.assertFalse(local.exists())
            for expected in (local, cloud):
                expected.mkdir(parents=True)
                (expected / "pdx_settings.json").write_text("{}")
                self.assertEqual(game_path.documents(home), expected)
            with patch.dict("os.environ", VIC3_USER_DIR=str(home / "other")):
                self.assertEqual(game_path.documents(home), home / "other")

    def test_disposable_run_root_preserves_existing_seed_pool_and_honors_override(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ", {}, clear=True):
            project = Path(tmp) / "checkout"
            existing = project.parent / "_claude_scratch/vic"
            self.assertEqual(game_path.test_work(project), project / "build_scratch/vic")
            existing.mkdir(parents=True)
            self.assertEqual(game_path.test_work(project), existing)
            with patch.dict("os.environ", SPEC_TEST_WORK=str(project / "private")):
                self.assertEqual(game_path.test_work(project), project / "private")

    def test_order_keeps_the_selected_distribution_between_parents_and_patches(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mods = [root / f for f in ["Framework", "Other mod", "Beta", "Compatibility"]]
            for p in mods:
                p.mkdir()
            self.assertEqual(sweep.mod_order(mods[2], mods[:2], mods[3:]), mods)
            with self.assertRaises(ValueError):
                sweep.mod_order(mods[2], mods[:2], [root / "missing"])
            with self.assertRaises(ValueError):
                sweep.mod_order(mods[2], mods[:2], [mods[0]])
            for mod, suffix in zip(mods[1:3], ("", "_beta")):
                (mod / ".metadata").mkdir()
                (mod / ".metadata/metadata.json").write_text('{"id":"speculative_markets' + suffix + '"}')
            with self.assertRaisesRegex(ValueError, "one Speculative Markets channel"):
                sweep.mod_order(mods[2], mods[:2], mods[3:])
