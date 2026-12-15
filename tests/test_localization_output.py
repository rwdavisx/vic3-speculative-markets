"""Release checks must inspect generated translations, even with a valid source dictionary."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import i18n


class LocalizationOutput(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for lang in ("english", "french"):
            folder = self.root / "localization" / lang / "replace"
            folder.mkdir(parents=True)
            self.file = folder / f"market_l_{lang}.yml"
            self.file.write_text(f'l_{lang}:\n LABEL: "@spec_bank! [Country.Name] $RATE$ @money!"\n', encoding="utf-8-sig")

    def problems(self):
        return i18n.output_problems(self.root, ["french"])

    def test_reordering_is_valid_but_lost_or_changed_references_are_not(self):
        text = 'l_french:\n LABEL: "Le taux $RATE$ @money! [Country.Name]"\n'
        self.file.write_text(text, encoding="utf-8-sig")
        self.assertEqual(self.problems(), [])
        for bad in (text.replace("Name", "Tag"), text.replace("$RATE$", ""), text.replace("@money!", ""),
                    text.replace("french", "english"), text + ' LABEL: "doublon"\n', text.replace("LABEL", "OTHER")):
            self.file.write_text(bad, encoding="utf-8-sig")
            self.assertTrue(self.problems())
        self.file.write_text(text, encoding="utf-8")
        self.assertTrue(self.problems())
        self.file.unlink()
        self.assertTrue(self.problems())
