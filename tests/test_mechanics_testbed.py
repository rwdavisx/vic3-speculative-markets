"""Evidence gates matter: a broken test harness must never certify a release."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import mechanics_testbed as testbed


class MechanicsHarnessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "beta"
        for folder in (".metadata", "events", "common/on_actions", "common/script_values", "common/scripted_effects"):
            (self.source / folder).mkdir(parents=True)
        (self.source / ".metadata/metadata.json").write_text(json.dumps({"id": "speculative_markets_beta", "version": "test"}))
        self.original = self.source / "common/on_actions/production.txt"
        self.original.write_text("# begin\nset_variable = flag\n# end", encoding="utf-8-sig")
        fixture = self.root / "tests/mechanics"
        fixture.mkdir(parents=True)
        self.fixture = fixture / "sample.txt"
        self.fixture.write_text('namespace = spec_mechanics_sample\nspec_mechanics_sample.1 = {\n'
                                'debug_log = "HOTFIX PASS a"\ndebug_log = "HOTFIX FAIL a"\n'
                                'debug_log = "HOTFIX SUITE COMPLETE"\n}\n')
        (fixture / "sample.helpers.json").write_text(json.dumps({"helper": {"path": "common/on_actions/production.txt", "start": "# begin", "end": "# end"}}))
        self.out = self.root / "runs/test"
        self.patcher = patch.object(testbed, "ROOT", self.root)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def prepare(self):
        with contextlib.redirect_stdout(io.StringIO()):
            testbed.prepare(self.source, self.out, "sample")

    def test_inventory_requires_exactly_one_execution_mode_per_case(self):
        calendar = self.fixture.with_name("calendar.json")
        calendar.write_text(json.dumps({"calendar": {"sample": "1836.2.15"}, "manual": {}, "compatibility": []}))
        self.assertIn("sample", testbed.inventory([])["calendar"])
        with self.assertRaisesRegex(ValueError, "sample"):
            testbed.inventory(["sample"])
        self.fixture.with_name("added.txt").write_text("new")
        with self.assertRaisesRegex(ValueError, "added"):
            testbed.inventory([])
        self.fixture.unlink()
        with self.assertRaisesRegex(ValueError, "sample"):
            testbed.inventory(["added"])

    def test_preserves_production_bytes_and_encodes_helpers(self):
        before = self.original.read_bytes()
        self.prepare()
        self.assertEqual(before, self.original.read_bytes())
        self.assertEqual(before, (self.out / "common/on_actions/production.txt").read_bytes())
        helper = (self.out / "common/scripted_effects/zz_spec_mechanics_helpers.txt").read_bytes()
        self.assertTrue(helper.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(helper.count(b"\xef\xbb\xbf"), 1)
        self.assertIn(b"set_variable = flag", helper)

    def test_refuses_stable_and_reused_evidence_directories(self):
        self.prepare()
        with self.assertRaises(ValueError):
            self.prepare()
        (self.source / ".metadata/metadata.json").write_text(json.dumps({"id": "speculative_markets", "version": "test"}))
        with self.assertRaisesRegex(ValueError, "beta distribution"):
            testbed.prepare(self.source, self.root / "runs/new", "sample")

    def test_cannot_overwrite_a_packaged_script_with_a_probe(self):
        with patch.object(testbed.probe, "files", return_value={"common/on_actions/production.txt": "test"}):
            with self.assertRaisesRegex(ValueError, "overwrite production"):
                self.prepare()

    def sample_run(self, name, text, date="April 1, 1837", save=None):
        folder = self.root / name / "test_01"
        folder.mkdir(parents=True)
        (folder / "meta.json").write_text(json.dumps(dict(date=date, status="done", save=save,
                                                          error_log_cumulative=True)))
        (folder / "assertions.log").write_text(text)
        (folder / "error.log").write_text("")
        return folder

    def use_suite(self, name):
        self.prepare()
        path = self.out / "mechanics-test-manifest.json"
        manifest = json.loads(path.read_text())
        path.write_text(json.dumps({**manifest, "suite": name}))

    def test_each_campaign_reading_is_required_exactly_twenty_one_times(self):
        self.use_suite("campaign_repeated")
        for n in (0, 1, 20, 21, 22):
            run = self.sample_run(str(n), "HOTFIX PASS a\n" * n + "HOTFIX SUITE COMPLETE\n")
            result = testbed.assess_run(self.out, [(run, "1837.4.1")])
            self.assertEqual(result["ok"], n == 21)

    def test_reload_requires_both_complete_processes_and_the_right_checkpoint(self):
        self.use_suite("sample_reload")
        earlier = self.sample_run("before", "HOTFIX PASS a\n", date="January 9, 1837")
        later = self.sample_run("after", "HOTFIX SUITE COMPLETE\n", save="checkpoint")
        segments = [(earlier, "1837.1.10"), (later, "1837.4.1")]
        checkpoint = self.root / "checkpoint.v3"
        self.assertFalse(testbed.assess_run(self.out, segments, checkpoint)["ok"])
        checkpoint.write_bytes(b"preserved save")
        meta = later / "meta.json"
        info = json.loads(meta.read_text())
        self.assertFalse(testbed.assess_run(self.out, segments, checkpoint)["ok"])
        meta.write_text(json.dumps({**info, "loaded_save_sha256": testbed.digest(checkpoint)}))
        self.assertTrue(testbed.assess_run(self.out, segments, checkpoint)["ok"])
        checkpoint.write_bytes(b"bad replacement")
        self.assertFalse(testbed.assess_run(self.out, segments, checkpoint)["ok"])
        checkpoint.write_bytes(b"preserved save")
        self.assertFalse(testbed.assess_run(self.out, segments[:1], checkpoint)["ok"])
        self.assertFalse(testbed.assess_run(self.out, [*segments[:1], (later, "1837.4.3")], checkpoint)["ok"])
        wrong = self.root / "other.v3"
        wrong.write_bytes(checkpoint.read_bytes())
        self.assertFalse(testbed.assess_run(self.out, segments, wrong)["ok"])
        (earlier / "error.log").unlink()
        result = testbed.assess_run(self.out, segments, checkpoint)
        self.assertTrue(result["assertion_gate"])
        self.assertFalse(result["error_gate"])
        self.assertFalse(result["ok"])

    def test_optional_engine_hooks_are_copied_and_fingerprinted(self):
        hooks = self.fixture.with_suffix(".on_actions.txt")
        hooks.write_text("on_lost_war = { on_actions = { test_hook } }\n")
        before = self.original.read_bytes()
        self.prepare()
        copied = self.out / "common/on_actions/zz_spec_mechanics_hooks.txt"
        self.assertEqual(copied.read_text(encoding="utf-8-sig"), hooks.read_text())
        manifest = json.loads((self.out / "mechanics-test-manifest.json").read_text())
        self.assertEqual(manifest["hooks_sha256"], testbed.digest(hooks))
        self.assertEqual(before, (self.out / "common/on_actions/production.txt").read_bytes())

    def test_refuses_malformed_assertion_even_alongside_valid_ones(self):
        with self.fixture.open("a") as target:
            target.write('\ndebug_log = "HOTFIX PASS_silently_missing"')
        with self.assertRaisesRegex(ValueError, "Malformed"):
            self.prepare()

    def test_fixture_modifiers_stay_in_test_output(self):
        modifiers = self.fixture.with_suffix(".static_modifiers.txt")
        modifiers.write_text("test_pressure = { political_movement_radicalism_add = 3 }\n")
        self.prepare()
        copied = self.out / "common/static_modifiers/zz_spec_mechanics_modifiers.txt"
        self.assertEqual(copied.read_text(encoding="utf-8-sig"), modifiers.read_text())
        self.assertFalse((self.source / "common/static_modifiers").exists())
        manifest = json.loads((self.out / "mechanics-test-manifest.json").read_text())
        self.assertEqual(manifest["test_modifiers_sha256"], testbed.digest(modifiers))

    def test_report_fails_missing_failed_and_error_records(self):
        self.prepare()
        assertions = self.root / "assertions.log"
        errors = self.root / "error.log"
        errors.write_text("")
        cases = [('HOTFIX SUITE COMPLETE', 1),
                 ('HOTFIX PASS a', 1),
                 ('HOTFIX PASS a\nHOTFIX PASS a\nHOTFIX SUITE COMPLETE', 1),
                 ('HOTFIX PASS a\nHOTFIX SUITE COMPLETE\nHOTFIX SUITE COMPLETE', 1),
                 ('HOTFIX PASS a\nHOTFIX PASS unknown\nHOTFIX SUITE COMPLETE', 1),
                 ('HOTFIX PASS a\nHOTFIX FAIL a\nHOTFIX SUITE COMPLETE', 1),
                 ('HOTFIX PASS a\nHOTFIX SUITE COMPLETE', 0)]
        for text, expected in cases:
            assertions.write_text(text)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(testbed.report(self.out, [assertions], [errors]), expected)
        errors.write_text("[00:00:00][lexer.cpp:285]: File 'common/scripted_effects/zz_spec_mechanics_helpers.txt' should be in utf8-bom encoding")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(testbed.report(self.out, [assertions], [errors]), 1)

    def test_duplicate_mod_journal_is_a_blocking_error(self):
        error = self.root / "duplicate.log"
        error.write_text("[00:00:00][journal_entry_manager.cpp:372]: Great Britain already has a journal entry of type je_spec_markets")
        self.assertEqual(testbed.hotfix_testbed.check_error_logs([error])["blocking_error_count"], 1)

    def test_mechanics_event_errors_block_even_without_mod_symbol(self):
        error = self.root / "fixture.log"
        error.write_text("[00:00:00][jomini_effect.cpp:142]: Script system error!\n"
                         "  Error: create_building effect [ Invalid building ]\n"
                         "  Script location: events/zz_spec_mechanics_tests.txt:4\n"
                         "[00:00:01][jomini_effect.cpp:142]: PostValidate of effect 'create_building' "
                         "returned false at events/zz_spec_mechanics_tests.txt:4")
        self.assertEqual(testbed.hotfix_testbed.check_error_logs([error])["blocking_error_count"], 2)


    def test_native_invalid_journal_widget_lookup_blocks_the_error_gate(self):
        error = self.root / "error.log"
        error.write_text("[08:53:23][informationpanelmanager.cpp:683]: Trying to get invalid panel type 'journal_entry_panel'\n")
        gate = testbed.hotfix_testbed.check_error_logs([error])
        self.assertEqual(gate["blocking_error_count"], 1)

    def test_fast_events_helpers_and_dispatcher_errors_are_never_vanilla(self):
        log = self.root / "error.log"
        log.write_text(
            "[09:22:18][jomini_script_system.cpp:247]: Script system error!\n"
            "  Error: Invalid left side during comparison 'var'\n"
            "  Script location: events/zz_fast_all_goods_endings.txt:506\n"
            "[09:22:19][jomini_effect.cpp:142]: PostValidate failed at "
            "common\\scripted_effects\\zz_fast_helpers.txt:220\n"
            "[09:22:20][lexer.cpp:285]: File 'common/on_actions/zz_fast_start.txt' should be in utf8-bom encoding\n"
            "[09:22:21][jomini_script_system.cpp:247]: Script system error!\n"
            "  Script location: common/scripted_effects/00_scripted_effects.txt:17\nevents/royal_wedding.txt:178\n")
        gate = testbed.hotfix_testbed.check_error_logs([log])
        self.assertEqual(gate["blocking_error_count"], 3)
        self.assertEqual(gate["error_categories"], {"test_harness_script_errors": 3, "basegame_script_errors": 1})

    def test_rejected_game_metadata_is_a_blocking_error(self):
        error = self.root / "metadata.log"
        error.write_text("[09:22:20][lexer.cpp:285]: Unknown key at .metadata/metadata.json:4")
        self.assertEqual(testbed.hotfix_testbed.check_error_logs([error])["blocking_error_count"], 1)


if __name__ == "__main__":
    unittest.main()
