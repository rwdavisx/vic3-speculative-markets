"""Pin a rule review to a commit without checking out or executing other code."""
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def _is_input(name):
    # The verification records are outputs, not contract definitions.
    path = Path(name)
    return path.suffix in {".txt", ".py", ".json"} and not path.name.startswith("verification_")


def _git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, capture_output=True)
    if result.returncode:
        raise ValueError("Cannot check the test revision. " + result.stderr.decode(errors="replace").strip())
    return result.stdout.decode("utf-8")


def pin(ref, root=ROOT):
    """Compare committed inputs with the actual files that Python and the game will read."""
    commit = _git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()
    tracked = _git(root, "ls-tree", "-r", "-z", "--name-only", commit, "--", "tests")
    expected = {p for p in tracked.split("\0") if _is_input(p)}
    if not expected:
        raise ValueError("The reference has no test inputs")
    actual = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((root / "tests").rglob("*")) if p.is_file() and _is_input(p)}
    diff = _git(root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--name-only",
                "-z", commit, "--", "tests")
    changes = (set(actual) ^ expected) | {p for p in diff.split("\0") if _is_input(p)}
    if changes:
        raise ValueError(f"Test inputs differ from {commit[:12]}: {', '.join(sorted(changes)[:10])}")
    return {"contracts_commit": commit, "contracts_count": len(actual),
            "contracts_sha256": hashlib.sha256(json.dumps(actual, sort_keys=True).encode()).hexdigest()}


def recheck(record, root=ROOT):
    if pin(record["contracts_commit"], root) != record:
        raise ValueError("Test inputs changed during the run")
