"""Regression for the 1.15.1 boom-toast access violation and cross-good leakage."""
from collections import Counter
import os
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cycle
import exposure
import generate
import i18n
import notify

DETAIL = re.compile(r"^(?P<indent>[ \t]+)if = \{\n[ \t]+limit = \{ has_game_rule = spec_goods_news_detailed \}\n"
                    r"(?P<body>.*?)^(?P=indent)\}", re.M | re.S)
CRASH = re.compile(r"name = spec_ui_crash_(\w+) value = ([123]) ")
POST = re.compile(r"post_notification = (spec_boom_end_\w+|spec_feverish)\b")
SUFFIXES = ("bank_over", "bank", "over", "plain")


class NotificationScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if "SPEC_MOD_OUT" in os.environ:
            out = Path(os.environ["SPEC_MOD_OUT"])
            cls.month = (out / "common/on_actions/spec_on_actions.txt").read_text(encoding="utf-8-sig")
            loc = (out / "localization/english/spec_markets_l_english.yml").read_text(encoding="utf-8-sig")
        else:
            cls.month = generate.monthly(False)
            loc = exposure.loc() + cycle.loc() + notify.loc(generate.PANIC)
        cls.loc = dict(m.groups() for line in loc.splitlines() if (m := i18n.ENTRY.match(line)))

    def test_notification_text_uses_matching_captured_values(self):
        details = "\n".join(v for k, v in self.loc.items() if k.startswith("SPEC_NOTE_"))
        self.assertNotIn("SCOPE.sGoods('spec_note_good').GetKey", details)
        for field in ("bank", "over", "ppl"):
            self.assertIn(f"SCOPE.GetValue('spec_note_{field}')", details)
        for key in ("SPEC_NOTE_BANKS_ON", "SPEC_NOTE_OVER_ON"):
            self.assertNotRegex(details, rf"SelectLocalization\([^\n]*'{key}'")
        for severity in (1, 2, 3):
            for suffix in SUFFIXES:
                desc = self.loc[f"notification_spec_boom_end_{severity}_{suffix}_desc"]
                self.assertEqual("$SPEC_NOTE_BANKS_ON$" in desc, "bank" in suffix)
                self.assertEqual("$SPEC_NOTE_OVER_ON$" in desc, "over" in suffix)

    def check_capture(self, body, good, severity):
        self.assertEqual(re.findall(r"g:(\w+) = \{ save_scope_as = spec_note_good \}", body), [good])
        self.assertEqual(body.count("save_scope_as = spec_note_good"), 1)
        if severity is None:
            self.assertEqual(body, f"g:{good} = {{ save_scope_as = spec_note_good }} post_notification = spec_feverish")
            return
        prefix, routing = body.split("if = { limit = { scope:spec_note_bank", 1)
        self.assertEqual(prefix.count("save_scope_value_as"), 6)
        for field, default in (("bank", 1), ("over", 1), ("ppl", 0)):
            variable = f"spec_note_{field}"
            self.assertIn(f"save_scope_value_as = {{ name = {variable} value = {default} }} "
                          f"if = {{ limit = {{ has_variable = {variable}_{good} }} "
                          f"save_scope_value_as = {{ name = {variable} value = var:{variable}_{good} }} }}", prefix)
        note = f"post_notification = spec_boom_end_{severity}_"
        self.assertEqual(routing, f" > 1.04 scope:spec_note_over > 1.04 }} {note}bank_over }} "
                         f"else_if = {{ limit = {{ scope:spec_note_bank > 1.04 }} {note}bank }} "
                         f"else_if = {{ limit = {{ scope:spec_note_over > 1.04 }} {note}over }} "
                         f"else = {{ {note}plain }}")

    def test_every_detailed_goods_notification_captures_its_own_context(self):
        counts = Counter()
        last = 0
        for block in DETAIL.finditer(self.month):
            preceding = self.month[last:block.start()]
            last = block.end()
            body = " ".join(block["body"].split())
            crash = CRASH.search(preceding)
            weighted = re.findall(r"spec_weight_(\w+) >=", preceding)
            good = weighted[-1]
            severity = None
            if crash:
                self.assertEqual(crash[1], good)
                severity = int(crash[2])
            with self.subTest(good=good, severity=severity):
                self.check_capture(body, good, severity)
            counts[good, severity] += 1
        expected = Counter((good, severity) for good in generate.GOODS for severity in (1, 2, 3, None))
        self.assertEqual(counts, expected)
        self.assertEqual(len(POST.findall(self.month)), 13 * len(generate.GOODS))

    def test_rejects_wrong_good_stale_values_and_misrouted_variants(self):
        block = next(b for b in DETAIL.finditer(self.month) if "spec_boom_end_" in b["body"])
        good, severity = CRASH.search(self.month, 0, block.start()).groups()
        body = " ".join(block["body"].split())
        changes = ((f"g:{good}", "g:wrong_good"),
                   (f"var:spec_note_ppl_{good}", "var:spec_note_ppl_wrong_good"),
                   ("name = spec_note_over value = 1 }", "name = spec_note_over value = 0 }"),
                   (f"spec_boom_end_{severity}_bank_over", f"spec_boom_end_{severity}_over"))
        for before, after in changes:
            with self.subTest(mutation=before), self.assertRaises(AssertionError):
                self.check_capture(body.replace(before, after), good, int(severity))


if __name__ == "__main__":
    unittest.main()
