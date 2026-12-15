"""Changing one raw input invalidates previously green audit evidence."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verify_audit as verifier


class AuditReviewTests(unittest.TestCase):
    def test_partial_duplicate_and_wrong_scope_cannot_claim_a_full_pass(self):
        row = dict(passed=True, assertions_ok=True, errors_ok=True, cumulative=True,
                   blocking_errors=0, assertions_expected=2, assertions_passed=2)
        index = dict(requested=["one", "two"], passed_selected=True, finished=True, failed=[],
                     results=[dict(row, suite=name, report=name) for name in ["one", "two"]])
        verifier.check_index(index, ["one", "two"])
        for change in ({"report": "one"}, {"suite": "one"}, {"cumulative": False},
                       {"assertions_passed": 1}, {"assertions_ok": False}, {"blocking_errors": 1}):
            changed = copy.deepcopy(index)
            changed["results"][1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                verifier.check_index(changed, ["one", "two"])
        with self.assertRaises(ValueError):
            verifier.check_index(index, ["one", "two", "three"])
        with self.assertRaises(ValueError):
            verifier.check_index(dict(index, finished=False), ["one", "two"])

    def test_recheck_immediate_from_log_and_exact_copy(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(verifier.quick, "ROOT", Path(tmp)):
            reports = Path(tmp) / "runs"
            name = "quick_20261201_000000_000001"
            folder = reports / name
            mod = folder / "mod"
            mod.mkdir(parents=True)
            (mod / "source").write_bytes(b"original")
            evidence = reports / f"sweep_{name}/test_01"
            evidence.mkdir(parents=True)
            (evidence / "assertions.log").write_text("HOTFIX PASS sample__one\nHOTFIX COMPLETE sample\n")
            (evidence / "meta.json").write_text(json.dumps(dict(status="done", date="February 9, 1836",
                                                                error_log_cumulative=True)))
            error = evidence / "error.log"
            error.write_text("")
            metadata = dict(source_tree_sha256="tree", source_version="test", recorded_archive_sha256="archive")
            pinned = dict(contracts_commit="original")
            raw = verifier.quick.assess_evidence(evidence, ["sample"], ["sample__one"])
            report = folder / "report.json"
            report.write_text(json.dumps({**metadata, **pinned, **raw}))

            def stage(engine, target, cases, *, expected_tree):
                target.mkdir()
                (target / "source").write_bytes(b"original")
                return ["sample__one"]

            args = (report, Path(tmp), ["sample"], None, pinned, metadata)
            with patch.object(verifier.quick, "prepare_batch", side_effect=stage):
                self.assertTrue(verifier.verify_case(*args)["passed"])
                error.write_text("an unreported change to the log")
                with self.assertRaisesRegex(ValueError, "no longer matches"):
                    verifier.verify_case(*args)
                error.write_text("")
                (mod / "source").write_bytes(b"different")
                with self.assertRaisesRegex(ValueError, "Changed game files"):
                    verifier.verify_case(*args)


if __name__ == "__main__":
    unittest.main()
