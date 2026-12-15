"""Package a separate beta from a generated Speculative Markets build.

Use --generate for a clean standalone build in build_scratch, or --source to
package an existing non-debug source. Nothing is installed, enabled or uploaded.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from release_guard import check_content

BETA_ROOT = ROOT / "beta"
STABLE_ID = "speculative_markets"
BETA_ID = "speculative_markets_beta"
METADATA = ".metadata/metadata.json"
GUIDANCE = "Enable either Speculative Markets or Speculative Markets - Beta, never both."


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _install_new(staged, path):
    """Expose a complete file in one operation, never replacing a concurrent release."""
    if os.name == "nt":
        staged.rename(path)  # Windows rename fails if the destination already exists.
    else:
        os.link(staged, path)  # Both paths are in the same output directory tree.


def snapshot(folder):
    """Read a complete build without following file or directory redirects."""
    folder = Path(folder)
    if folder.is_symlink() or (hasattr(folder, "is_junction") and folder.is_junction()):
        raise ValueError(f"Redirected build directory: {folder}")
    files = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
            raise ValueError(f"Redirected build path: {path}")
        if path.is_file():
            files[path.relative_to(folder).as_posix()] = path.read_bytes()
    return files


def beta_files(source, revision):
    """Preserve every source byte except the beta's distinct launcher metadata."""
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise ValueError("Beta revision must be a positive integer")
    metadata = json.loads(source[METADATA].decode("utf-8-sig"))
    if metadata.get("id") != STABLE_ID:
        raise ValueError(f"Expected source ID {STABLE_ID!r}, got {metadata.get('id')!r}")
    version = metadata.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Expected a stable major.minor.patch source version, got {version!r}")
    relationships = metadata.get("relationships", [])
    # Launcher metadata permits other types, but Victoria 3 1.15.1's game-side
    # reader rejects them. The real beta launch caught incompatible_with.
    if not isinstance(relationships, list) or any(
            not isinstance(item, dict) or item.get("rel_type") != "dependency"
            for item in relationships):
        raise ValueError("Victoria 3 1.15.1 metadata supports only dependency relationships")
    check_content(source)
    # Copy descriptive game fields, never publishing IDs or distribution tokens.
    beta = {key: metadata[key] for key in
            ("supported_game_version", "tags", "game_custom_data") if key in metadata}
    beta.update({
        "name": "Speculative Markets - Beta", "id": BETA_ID,
        "version": f"{version}-beta.{revision}",
        "short_description": f"Testing branch. {GUIDANCE}",
        "relationships": relationships,
    })
    if any(item.get("id") == BETA_ID for item in beta["relationships"]):
        raise ValueError("Source metadata has a relationship to the beta itself")
    result = dict(source)
    result[METADATA] = (json.dumps(beta, indent=2) + "\n").encode("utf-8")
    return result, beta, version


def destination(source, out):
    source, out = Path(source).resolve(), Path(out).resolve()
    allowed = BETA_ROOT.resolve()
    if not (out == allowed or out.is_relative_to(allowed)):
        raise ValueError(f"Beta output must stay within {allowed}")
    if out == source or out.is_relative_to(source) or source.is_relative_to(out):
        raise ValueError("Beta output must not overlap its source")
    for name in ("mod", "releases", "build_manifest.json"):
        path = out / name
        if path.resolve() != path or path.is_symlink():
            raise ValueError(f"Redirected output path: {path}")
    return source, out


def _previous_output(out):
    """Do not replace an unowned or locally modified mod directory."""
    target = out / "mod"
    if not target.exists():
        return
    manifest = out / "build_manifest.json"
    if not manifest.is_file():
        raise ValueError(f"Existing beta output has no build manifest: {target}")
    previous = json.loads(manifest.read_text(encoding="utf-8"))
    actual = {rel: digest(data) for rel, data in snapshot(target).items()}
    if previous.get("beta_id") != BETA_ID or actual != previous.get("files_sha256"):
        raise ValueError(f"Existing beta output was modified; preserve it before rebuilding: {target}")


def build(source=ROOT / "mod", out=BETA_ROOT, revision=1, *, preset_sha256=None):
    source, out = destination(source, out)
    original = snapshot(source)
    files, metadata, source_version = beta_files(original, revision)
    _previous_output(out)
    out.mkdir(parents=True, exist_ok=True)
    releases = out / "releases"
    releases.mkdir(exist_ok=True)
    archive_name = f"Speculative_Markets_Beta_{metadata['version']}.zip"
    archive_path = releases / archive_name
    manifest_path = releases / archive_name.replace(".zip", ".manifest.json")
    for path in (archive_path, manifest_path):
        if path.resolve() != path or path.is_symlink():
            raise ValueError(f"Redirected archive path: {path}")
    with tempfile.TemporaryDirectory(prefix=".staging-", dir=out) as temporary:
        staging = Path(temporary)
        staged_mod = staging / "mod"
        for rel, data in files.items():
            path = staged_mod / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        staged_archive = staging / archive_name
        with zipfile.ZipFile(staged_archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for rel, data in sorted(files.items()):
                entry = zipfile.ZipInfo(rel, date_time=(1980, 1, 1, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, data)
        with zipfile.ZipFile(staged_archive) as archive:
            if archive.testzip() is not None or {name: archive.read(name) for name in archive.namelist()} != files:
                raise ValueError("Beta ZIP verification failed")
        if archive_path.exists() and archive_path.read_bytes() != staged_archive.read_bytes():
            raise ValueError("This beta version already has different packaged bytes; increase --revision")
        if snapshot(source) != original:
            raise ValueError("Source changed during beta packaging; build again after it is stable")
        manifest = {
            "beta_id": BETA_ID, "beta_version": metadata["version"],
            "source_version": source_version, "source": str(source),
            "built_at_utc": datetime.now(timezone.utc).isoformat(),
            "archive": str(archive_path), "archive_sha256": digest(staged_archive.read_bytes()),
            "source_files_sha256": {rel: digest(data) for rel, data in original.items()},
            "files_sha256": {rel: digest(data) for rel, data in files.items()},
            "changed_source_files": [METADATA], "guidance": GUIDANCE,
        }
        if preset_sha256 is not None:
            if digest((out / "tuning.json").read_bytes()) != preset_sha256:
                raise ValueError("Release tuning changed after generation")
            manifest["tuning_sha256"] = preset_sha256
        # ZIPs are normally ignored by Git. A checkout with only the versioned
        # manifest must still reject replacement bytes, including source changes.
        if manifest_path.exists():
            previous_record = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
            pinned = ("beta_id", "beta_version", "source_version", "archive_sha256",
                      "files_sha256", "source_files_sha256", "changed_source_files", "tuning_sha256")
            if any(previous_record.get(k) != manifest.get(k) for k in pinned):
                raise ValueError("This version already has a different recorded build; increase --revision")
            manifest["built_at_utc"] = previous_record["built_at_utc"]
        rendered = json.dumps(manifest, indent=2) + "\n"
        staged_manifest = staging / manifest_path.name
        staged_manifest.write_text(rendered, encoding="utf-8")
        staged_current = staging / "build_manifest.json"
        staged_current.write_text(rendered, encoding="utf-8")
        # Existing artifacts are immutable, even on an identical rebuild.
        if not archive_path.exists():
            _install_new(staged_archive, archive_path)
        if not manifest_path.exists():
            _install_new(staged_manifest, manifest_path)
        # Previous output was fingerprint-checked above. Move it inside this
        # validated staging directory, with rollback if the new rename fails.
        target = out / "mod"
        previous = staging / "previous"
        if target.exists():
            target.rename(previous)
        try:
            staged_mod.rename(target)
            staged_current.replace(out / "build_manifest.json")
        except OSError:
            if target.exists() and not staged_mod.exists():
                target.rename(staged_mod)
            if previous.exists():
                previous.rename(target)
            raise
    return manifest


def generate_source(out):
    """Use a release's pinned settings in preference to a developer's working copy."""
    scratch = ROOT / "build_scratch/beta"
    _, out = destination(scratch, out)
    _previous_output(out)
    settings = out / "tuning.json"
    pinned = settings.is_file()
    if not pinned:
        settings = Path(os.environ.get("SPEC_TUNING") or ROOT / "tools/tuning.json").resolve()
    original = settings.read_bytes()
    scratch.mkdir(parents=True, exist_ok=True)
    source = Path(tempfile.mkdtemp(dir=scratch, prefix=f"{out.name}_"))
    # Hand the same private copy to generation and checking. Keep the input
    # beside the source, outside the directory that becomes game content.
    frozen = source / "tuning.json"
    frozen.write_bytes(original)
    source = source / "mod"
    environment = dict(os.environ, SPEC_MOD_OUT=str(source), SPEC_TUNING=str(frozen))
    for feature in ("SPEC_MORGENROETE", "SPEC_BPM", "SPEC_TECHRES", "SPEC_CONFIG"):
        environment.pop(feature, None)
    print(f"Standalone source: {source}\nTuning: {settings} ({digest(original)})", flush=True)
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/generate.py")],
                   cwd=ROOT, env=environment, check=True)
    shutil.copyfile(ROOT / "mod/thumbnail.png", source / "thumbnail.png")
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/i18n.py"), "check"],
                   cwd=ROOT, env=environment, check=True)
    if settings.read_bytes() != original or frozen.read_bytes() != original:
        raise ValueError("Tuning settings changed during generation")
    return source, out, environment, digest(original) if pinned else None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--source", type=Path, default=ROOT / "mod", help="Generated non-debug source mod")
    mode.add_argument("--generate", action="store_true", help="Generate a clean base mod, using OUT/tuning.json if present")
    parser.add_argument("--out", type=Path, default=BETA_ROOT, help="Output container inside beta/ (holds mod/ and releases/)")
    parser.add_argument("--revision", type=int, default=1, help="Positive beta iteration appended to the source version")
    args = parser.parse_args(argv)
    try:
        if args.generate:
            source, out, environment, preset = generate_source(args.out)
        else:
            preset = None
            source, out = destination(args.source, args.out)
            environment = dict(os.environ, SPEC_MOD_OUT=str(source))
        # Check the unmodified generated source, whose metadata still has the
        # generator's stable version. Beta metadata is checked separately above.
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/check.py")],
                       cwd=ROOT, env=environment, check=True)
        manifest = build(source, out, args.revision, preset_sha256=preset)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Beta build failed: {error}\n")
    print(f"Built {manifest['beta_version']}: {manifest['archive']}")
    print(f"Verified {len(manifest['files_sha256'])} files; gameplay bytes match {source}")
    print(GUIDANCE)


if __name__ == "__main__":
    main()
