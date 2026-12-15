"""Private fixture code is forbidden even under ordinary release filenames."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import release_guard


class PrivateContentTests(unittest.TestCase):
    def test_temporary_state_cannot_hide_in_normal_gameplay_or_localization(self):
        for rel, contents in (
            ("common/scripted_effects/finance.txt", b"set_variable = spec_test_start"),
            ("common/on_actions/monthly.txt", b"has_global_variable = spec_health_invalid"),
            ("gui/finance.gui", b"visible = \"[Country.MakeScope.Var('spec_test_c').IsSet]\""),
            ("localization/english/finance_l_english.yml", b' spec_fixture_result: "Result"'),
        ):
            with self.subTest(rel=rel), self.assertRaisesRegex(ValueError, "test/debug"):
                release_guard.check_content({rel: contents})
        release_guard.check_content({"common/on_actions/registry.txt": b"has_variable = spec_healthcare_bonus"})
