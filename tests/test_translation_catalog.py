"""Release catalogs must account for every currently translated sentence."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import i18n


class CatalogChecks(unittest.TestCase):
    def setUp(self):
        self.key = i18n.string_id("Check credit")
        self.messages = {"Check credit": ("SPEC_TEST", [])}

    def check(self, table):
        with patch.object(i18n, "load", return_value=table), patch.object(i18n, "strings", return_value=self.messages):
            with contextlib.redirect_stdout(io.StringIO()):
                return i18n.check(["french"])

    def test_missing_or_blank_must_fail_but_historical_ids_are_allowed(self):
        for bad in ({}, {self.key: " "}, {self.key: ""}, {self.key: None}):
            with self.subTest(table=bad):
                self.assertGreater(self.check(bad), 0)
        self.assertEqual(self.check({self.key: "Vérifier le crédit", "older": "ancien"}), 0)

    def test_empty_english_input_cannot_pass(self):
        self.messages.clear()
        self.assertGreater(self.check({}), 0)

    def test_separate_source_export_preserves_an_existing_translator_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = root / "source"
            catalog.mkdir()
            notes = catalog / "notes.txt"
            notes.write_text("keep me")
            with (patch.object(i18n, "STORE", root), patch.object(i18n, "strings", return_value=self.messages),
                  contextlib.redirect_stdout(io.StringIO())):
                i18n.source(out=root / "new")
                self.assertIn(self.key + "\tSPEC_TEST\tCheck credit", (root / "new/1.txt").read_text(encoding="utf-8"))
                self.messages.clear()
                with self.assertRaises(ValueError):
                    i18n.source(out=root / "new")
                self.assertTrue((root / "new/1.txt").is_file())
                self.assertEqual(notes.read_text(), "keep me")


if __name__ == "__main__":
    unittest.main()
