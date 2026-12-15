"""A release pin or parallel sweep has no editorial side effects."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import handwritten


class EditorialSourceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.text = Path(directory.name) / "english.yml"
        self.base = self.text.with_suffix(".json")
        self.enterContext(patch.multiple(handwritten, FILE=self.text, BASE=self.base))
        self.original = 'l_english:\n K: "15 years"\n M:0 "Draft"\n'
        self.variant = 'l_english:\n K: "20 years"\n M:0 "New draft"\n F: "New"\n'

    def test_override_follows_generated_numbers_and_keeps_copyedits(self):
        handwritten.apply(self.original)
        self.text.write_text(self.original.replace("Draft", "Reviewed"), encoding="utf-8")
        before = self.text.read_bytes(), self.base.read_bytes()
        self.assertEqual(handwritten.apply(self.variant, record=False),
                         self.variant.replace("New draft", "Reviewed"))
        self.assertEqual(before, (self.text.read_bytes(), self.base.read_bytes()))

    def test_override_never_bootstraps_sources(self):
        self.assertEqual(handwritten.apply(self.variant, record=False), self.variant)
        self.assertFalse(self.text.exists())
        self.assertFalse(self.base.exists())

    def test_normal_build_keeps_editorial_workflow_and_notes_only_once(self):
        handwritten.apply(self.original)
        for _ in range(2):
            rendered = handwritten.apply(self.variant, log=lambda line: None)
            self.assertIn(' K: "15 years"', rendered)
            self.assertIn(' F: "New"', rendered)
            self.assertEqual(self.text.read_text(encoding="utf-8").count(handwritten.NOTE), 2)
