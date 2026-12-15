"""Exercise test revision pinning in a disposable repository."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import contract_guard


@unittest.skipUnless(shutil.which("git"), "Contract pins need Git")
class PinTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Example", "-c", "user.email=example@example.invalid",
             "-c", "commit.gpgSign=false", "-c", "core.autocrlf=false", *args],
            cwd=self.root, text=True).strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.cases = self.root / "tests/mechanics"
        self.cases.mkdir(parents=True)
        self.fixture = self.cases / "sample.txt"
        self.fixture.write_bytes(b"expect 4\n")
        (self.root / "tests/test_sample.py").write_bytes(b"assert 2 + 2 == 4\n")
        self.git("add", "tests")
        self.git("commit", "-qm", "Reviewed rules")
        self.record = contract_guard.pin("HEAD", self.root)

    def test_output_records_and_implementation_edits_do_not_change_the_pin(self):
        self.assertEqual(self.record["contracts_count"], 2)
        (self.cases / "verification_sample.json").write_text("{}")
        (self.root / "impl.py").write_text("pass")
        contract_guard.recheck(self.record, self.root)

    def test_deleted_untracked_staged_and_committed_edits_block_the_same_pin(self):
        self.fixture.rename(self.cases / "new.txt")
        with self.assertRaisesRegex(ValueError, "new.txt.*sample.txt"):
            contract_guard.recheck(self.record, self.root)
        (self.cases / "new.txt").rename(self.fixture)
        extra = self.cases / "sample.helpers.json"
        extra.write_text("{}")
        with self.assertRaisesRegex(ValueError, "sample.helpers.json"):
            contract_guard.recheck(self.record, self.root)
        extra.unlink()
        self.fixture.write_bytes(b"expect 3\n")
        for cmd in ((), ("add", "tests"), ("commit", "-qm", "Changed rules")):
            if cmd:
                self.git(*cmd)
            with self.assertRaisesRegex(ValueError, "sample.txt"):
                contract_guard.recheck(self.record, self.root)
        self.assertNotEqual(contract_guard.pin("HEAD", self.root), self.record)

    def test_unknown_revision_is_never_a_pass(self):
        with self.assertRaisesRegex(ValueError, "test revision"):
            contract_guard.pin("--not-a-revision", self.root)
