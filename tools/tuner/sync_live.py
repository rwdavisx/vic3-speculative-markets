"""Synchronize a verified development build. Keep unknown files and user edits intact."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import observe
import release_guard


def destinations(stage, live):
    stage, live = (release_guard.output_directory(p) for p in (stage, live))
    if stage.is_relative_to(live) or live.is_relative_to(stage):
        raise ValueError("Live and staging directories must be separate")
    return stage, live


def replace(path, data):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as stream:
        temp = Path(stream.name)
        stream.write(data)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def sync(stage, live, *, ui_only=False, settings=None):
    """Apply a file delta after validation. A sidecar remembers only files previously installed here."""
    stage, live = destinations(stage, live)
    meta = ".metadata/metadata.json"
    if not (stage / meta).is_file() or not (stage / "common").is_dir():
        raise ValueError("Expected a generated development build")
    if ui_only and not (live / meta).exists():
        raise ValueError("The first sync needs a complete build. Close Victoria 3 and retry.")
    index = live.with_name(f".{live.name}.spec-files.json")
    tracked = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
    desired = {p.relative_to(stage).as_posix(): p.read_bytes() for p in stage.rglob("*") if p.is_file()
               and p.relative_to(stage).parts[0] in (*release_guard.CONTENT, ".metadata", "thumbnail.png")}
    release_guard.check_content(desired)
    writes, held = {}, []
    for name in sorted(set(desired) | set(tracked)):
        rel = Path(name)
        if (rel.is_absolute() or ".." in rel.parts or not rel.parts
                or rel.parts[0] not in (*release_guard.CONTENT, ".metadata", "thumbnail.png")):
            raise ValueError(f"Invalid managed file: {name}")
        dest = live / rel
        if not dest.resolve().is_relative_to(live):
            raise ValueError(f"File outside development build: {name}")
        old = dest.read_bytes() if dest.exists() else None
        new = desired.get(name)
        if ui_only and rel.parts[0] not in ("gui", "localization"):
            if new != old:
                held.append(name)
            continue
        if old != new:
            if old is not None and name in tracked and hashlib.sha256(old).hexdigest() != tracked[name]:
                raise ValueError(f"Local edits in {dest}. Preserve them before syncing.")
            writes[dest] = (old, new)
        if new is None:
            tracked.pop(name, None)
        else:
            tracked[name] = hashlib.sha256(new).hexdigest()
    # The settings file and managed-file list are committed last. Roll back a partial copy.
    writes[index] = (index.read_bytes() if index.exists() else None, (json.dumps(tracked, indent=2) + "\n").encode())
    if settings:
        path, original, proposed = settings
        if (path.read_bytes() if path.exists() else None) != original:
            raise ValueError("Tuning changed while the checks ran. Review the newer settings.")
        writes[path] = (original, proposed)
    changed = []
    try:
        for path, (old, new) in writes.items():
            if old != new:
                replace(path, new)
                changed.append(path)
    except OSError:
        for path in reversed(changed):
            replace(path, writes[path][0])
        raise
    return len(writes) - 1 - bool(settings), len(held)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("live", type=Path)
    parser.add_argument("--ui-only", action="store_true", help="Only update GUI and localization")
    args = parser.parse_args()
    changed, held = sync(args.stage, args.live, ui_only=args.ui_only or observe.running())
    print(f"Updated {changed} files. Deferred {held} until Victoria 3 closes.")
