"""The audit index preserves failed cases even when a later case passes."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import mechanics_audit as audit


class AuditTests(unittest.TestCase):
    def test_a_readable_event_requires_its_real_namespace_and_entry_point(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(audit.mechanics, "ROOT", Path(tmp)):
            fixture = Path(tmp) / "tests/mechanics/proof.txt"
            fixture.parent.mkdir(parents=True)
            script = ('# example\nnamespace = spec_mechanics_proof\n'
                      'spec_mechanics_proof.1 = { debug_log = "HOTFIX PASS one"\n'
                      'debug_log = "HOTFIX FAIL one" debug_log = "HOTFIX SUITE COMPLETE" }\n')
            fixture.write_text(script, encoding="utf-8-sig")
            self.assertEqual(audit.mechanics.fixture_contract("proof")[2], ["one"])
            for bad in ("\u00ef\u00bb\u00bf" + script, script.replace(".1 =", ".2 ="),
                        script.replace("namespace = spec_mechanics_proof", "namespace = different")):
                fixture.write_text(bad, encoding="utf-8-sig")
                with self.assertRaisesRegex(ValueError, "namespace or first event"):
                    audit.mechanics.fixture_contract("proof")

    def test_incomplete_or_failed_runs_never_claim_a_clean_selection(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(audit.quick, "ROOT", Path(tmp)):
            root = Path(tmp)
            schedule = {"calendar": {"slow": "1836.4.1"}, "manual": {}, "compatibility": []}
            identity = {"source_tree_sha256": "tested"}
            path = root / "report.json"
            path.write_text("{}")
            first = {"passed": False, "assertions_expected": 1, "assertions_passed": 1,
                     "assertion_gate": True, "date": "February 9, 1836",
                     "error_gate": {"passed": False, "cumulative": True, "blocking_error_count": 1}}
            second = {"ok": True, "passed": ["price"], "failed": [], "assertion_gate": True,
                      "expected_per_assertion": 1, "occurrences": {"price": 1},
                      "error_gate": True, "blocking_error_count": 0, "cumulative": True,
                      "segments": [{"date": "March 31, 1836"}]}
            with (patch.object(audit.quick, "execute_batch", return_value=(path, first)),
                  patch.object(audit.mechanics, "execute_case", return_value=(path, second)),
                  patch.object(audit.mechanics, "fixture_contract", return_value=(None, None, ["price"])),
                  patch.object(audit.quick, "beta_identity", return_value=identity)):
                self.assertEqual(audit.run(root, ["fast", "slow"], schedule, identity, None), 1)
                summary = json.loads(next(root.glob("runs/*/index.json")).read_text())
                self.assertTrue(summary["finished"])
                self.assertFalse(summary["passed_selected"])
                self.assertEqual(summary["failed"], ["fast"])
                self.assertEqual(summary["results"][0]["blocking_errors"], 1)
                with patch.object(audit.quick, "beta_identity", return_value={"source_tree_sha256": "changed"}):
                    with self.assertRaisesRegex(ValueError, "changed"):
                        audit.run(root, ["slow"], schedule, identity, None)
                reports = [json.loads(p.read_text()) for p in root.glob("runs/*/index.json")]
                self.assertEqual(sum(r["finished"] for r in reports), 1)
                self.assertFalse(any(r["passed_selected"] for r in reports))
