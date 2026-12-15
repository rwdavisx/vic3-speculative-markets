"""Generate an isolated comparison of a Speculative Markets release and one add-on."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ("SPEC_MORGENROETE", "SPEC_TECHRES", "SPEC_BPM")


def hashes(folder, prefixes=None):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()
            and (prefixes is None or p.relative_to(folder).as_posix().startswith(prefixes))}


def delta(base, extended):
    missing = set(base) - set(extended)
    if missing:
        raise ValueError(f"Patch cannot remove parent files: {sorted(missing)}")
    return {name: sha for name, sha in extended.items() if base.get(name) != sha}


def verify_parent(base, parent):
    # A separately packaged parent adds its own thumbnail and channel metadata.
    mismatches = sorted(name for name in base.keys() | parent.keys()
                        if not name.startswith(".metadata/") and name != "thumbnail.png"
                        and base.get(name) != parent.get(name))
    if mismatches:
        raise ValueError(f"Generator does not match chosen parent; rebuild/rebase first: {mismatches[:12]}")


def generate_pair(parent, dependency, feature, out, tuning=None):
    """Run and check the base and extended generators with one frozen tuning file."""
    parent, dependency, out = (p.resolve() for p in (parent, dependency, out))
    if feature not in FEATURES or not (dependency / ".metadata/metadata.json").is_file():
        raise ValueError(f"Invalid compatibility dependency: {feature} {dependency}")
    if not (parent / ".metadata/metadata.json").is_file():
        raise ValueError(f"Missing Speculative Markets metadata: {parent}")
    if out.exists() or not out.is_relative_to(ROOT / "runs") or out == ROOT / "runs":
        raise ValueError("Use a new output folder beneath runs/. Previous candidates are immutable.")
    pinned = parent.parent / "tuning.json"
    settings = Path(tuning) if tuning else pinned if pinned.is_file() else ROOT / "tools/tuning.json"
    data = settings.read_bytes()
    if pinned.is_file() and pinned.read_bytes() != data:
        raise ValueError("Explicit tuning differs from the selected parent's pinned tuning")
    if not isinstance(json.loads(data), dict):
        raise ValueError("Expected a JSON object in the tuning file")
    original = hashes(parent)
    out.mkdir(parents=True)
    frozen = out / "tuning.json"
    frozen.write_bytes(data)
    clean = {k: v for k, v in os.environ.items() if k not in (*FEATURES, "SPEC_CONFIG")}
    for name in ("baseline", "extended"):
        env = dict(clean, SPEC_MOD_OUT=str(out / name), SPEC_TUNING=str(frozen))
        if name == "extended":
            env[feature] = str(dependency)
        for cmd, args in (("generate", ()), ("check", ()), ("i18n", ("check",))):
            with (out / f"{name}_{cmd}.txt").open("w", encoding="utf-8") as log:
                subprocess.run([sys.executable, "-B", str(ROOT / f"tools/{cmd}.py"), *args], cwd=ROOT, env=env,
                               check=True, stdout=log)
        if frozen.read_bytes() != data or settings.read_bytes() != data:
            raise ValueError("The tuning file changed during generation")
        if name == "baseline":
            base = hashes(out / name)
            verify_parent(base, original)
    if hashes(parent) != original:
        raise ValueError("Parent changed during build")
    changes = {n: h for n, h in delta(base, hashes(out / "extended")).items() if not n.startswith(".metadata/")}
    return original, changes, hashlib.sha256(data).hexdigest()
