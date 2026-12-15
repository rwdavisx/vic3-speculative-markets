"""Shared release checks. Test instrumentation only goes into disposable copies."""
import hashlib
import json
from pathlib import Path
import re


_TEST_SCRIPT = re.compile(
    r"\bdebug_log\b|HOTFIX (?:PASS|FAIL|COMPLETE|SUITE)|PROBE tag=|"
    r"\bspec_(?:hotfix|mechanics|probe)(?:_|\b)|\bspec_fast_(?:batch|started)\b|"
    r"\bspec_markets\.90\s*="
)


def check_content(files):
    """Accept a mapping of relative paths to raw bytes, as read by either packager."""
    for rel, data in files.items():
        path = Path(rel)
        name = path.name.lower()
        if (name.startswith(("zz_fast_", "zz_spec_mechanics", "zz_spec_hotfix", "spec_probe_"))
                or name.endswith("-test-manifest.json") or name == "spec_log_values.txt"
                or (path.suffix.lower() in {".txt", ".gui", ".yml"}
                    and _TEST_SCRIPT.search(data.decode("utf-8-sig")))):
            raise ValueError(f"Refusing test/debug content: {rel}")


def hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def verify_manifest(path, metadata, actual, *, beta=False):
    """Check every path, including added and missing files, against the named release."""
    manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    prefix = "beta_" if beta else ""
    for key in ("id", "version"):
        if manifest.get(prefix + key) != metadata[key]:
            raise ValueError(f"{path.name} does not match {key} {metadata[key]}")
    expected = manifest["files_sha256"]
    if expected != actual:
        differences = sorted(k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k))
        raise ValueError(f"{len(differences)} files differ from {path.name}: {differences[:8]}")
    return manifest
