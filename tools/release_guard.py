"""Shared release checks. Test instrumentation only goes into disposable copies."""
import hashlib
import json
from pathlib import Path
import re

from game_path import GAME


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ("common", "events", "gui", "gfx", "localization")


def output_directory(folder, *, allow_stable=False):
    """Check ownership before the generator writes icons or removes stale outputs."""
    root = folder.resolve()
    stable = (ROOT / "mod").resolve()
    if root == stable:
        if not allow_stable:
            raise ValueError("Use a separate development directory outside mod/")
    elif (root.is_relative_to(stable) or stable.is_relative_to(root)
          or root.is_relative_to(GAME.resolve()) or GAME.resolve().is_relative_to(root)):
        raise ValueError(f"Output overlaps the game or stable release: {root}")
    meta = root / ".metadata/metadata.json"
    if meta.exists():
        if json.loads(meta.read_text(encoding="utf-8-sig")).get("id") != "speculative_markets":
            raise ValueError(f"Output belongs to a different mod or distribution: {root}")
    elif any(any((root / name).rglob("*")) for name in CONTENT):
        raise ValueError(f"Existing game content has no Speculative Markets metadata. Choose a fresh folder: {root}")
    # A linked subtree can redirect both writes and stale-file cleanup outside the build.
    for name in (*CONTENT, ".metadata"):
        path = root / name
        if path.is_symlink() or path.is_junction() or any(p.is_symlink() or p.is_junction() for p in path.rglob("*")):
            raise ValueError(f"Linked output path under {path}")
    return root


_TEST_SCRIPT = re.compile(
    r"\bdebug_log\b|HOTFIX (?:PASS|FAIL|COMPLETE|SUITE)|PROBE tag=|"
    r"\bspec_(?:hotfix|mechanics|probe|test|fixture|health)(?:_|\b)|\bspec_fast_(?:batch|started)\b|"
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
