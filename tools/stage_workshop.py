"""Verify one immutable archive and optionally stage it locally. Never upload here."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import tempfile
import zipfile

import release_guard
from steam_upload import CHANNELS, ROOT, STAGING, inspect_files, inspect_stage


def sha(data):
    return hashlib.sha256(data).hexdigest()


def payload(channel, archive):
    """Validate the complete input before applying a Workshop-only thumbnail."""
    archive = archive.resolve()
    manifest_path = archive.with_suffix('.manifest.json')
    if archive.with_suffix('.rejected.json').exists():
        raise ValueError("Refusing a rejected release")
    release = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    archive_hash = sha(archive.read_bytes())
    if archive_hash != release['archive_sha256']:
        raise ValueError('Archive hash differs from immutable release manifest')
    files, names = {}, set()
    with zipfile.ZipFile(archive) as zipped:
        for entry in zipped.infolist():
            name = entry.filename
            if entry.is_dir():
                continue
            if (name.casefold() in names or '\\' in name or ':' in name
                    or any(part in ('', '.', '..') or part.endswith(('.', ' ')) for part in name.split('/'))):
                raise ValueError(f"Ambiguous archive entry: {name}")
            names.add(name.casefold())
            files[name] = zipped.read(entry)
    metadata = json.loads(files['.metadata/metadata.json'].decode('utf-8-sig'))
    if metadata['id'] != CHANNELS[channel][0]:
        raise ValueError('Wrong distribution for this Workshop channel')
    pattern = r'\d+\.\d+\.\d+' + (r'-beta\.[1-9]\d*' if channel == 'beta' else '')
    if not re.fullmatch(pattern, metadata['version']):
        raise ValueError('Version does not match the selected distribution')
    release_guard.verify_manifest(manifest_path, metadata, {n: sha(b) for n, b in files.items()},
                                  beta=channel == 'beta')
    release_guard.check_content(files)
    deltas = {}
    if channel != 'stable':
        preview = ROOT / (f'workshop/new_items/{channel}_preview.png' if channel in ('beta', 'cmf')
                          else f'compatibility/{channel}/preview.png')
        data = preview.read_bytes()
        deltas['thumbnail.png'] = {'old_sha256': sha(files['thumbnail.png']) if 'thumbnail.png' in files else None,
                                   'new_sha256': sha(data), 'preview_source': str(preview)}
        files['thumbnail.png'] = data
    item = {
        'source_archive': str(archive), 'source_manifest': str(manifest_path),
        'source_archive_sha256': archive_hash, 'version': metadata['version'], 'id': metadata['id'],
        'files_sha256': {n: sha(data) for n, data in files.items()}, 'deltas': deltas,
        'staged_at_utc': datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')}
    return files, item


def stage(channel, archive, *, check=False):
    files, item = payload(channel, archive)
    if not check:
        if STAGING.resolve() != STAGING:
            raise ValueError('Staging target escaped workspace')
        STAGING.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='spec_preview_', dir=None if check else STAGING) as scratch:
        root = Path(scratch).resolve()
        incoming = root / channel
        for name, data in files.items():
            target = incoming / name
            if not target.resolve().is_relative_to(incoming):
                raise ValueError('Archive entry escaped staging')
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(data)
        plan = inspect_files(channel, incoming, item)
        if check:
            plan.pop('folder')
            return {**plan, 'check_only': True, 'deltas': item['deltas']}

        folder, history = STAGING / channel, STAGING / 'history'
        manifest = STAGING / 'manifest.json'
        for path in (folder, history, manifest):
            if path.resolve() != path or path.is_symlink():
                raise ValueError(f'Redirected staging path: {path}')
        original = manifest.read_bytes() if manifest.exists() else None
        previous = json.loads(original) if original is not None else {'items': {}}
        if folder.exists():
            # Only a previous verified stage belongs to this tool.
            if any(folder.iterdir()):
                if channel not in previous['items']:
                    raise ValueError('Preserve the unregistered staging folder before replacing it')
                inspect_stage(channel)
        if original is not None:
            history.mkdir(exist_ok=True)
            with (history / (item['staged_at_utc'] + '.json')).open('xb') as stream:
                stream.write(original)
        previous['items'][channel] = item
        new_manifest = root / 'manifest.json'
        new_manifest.write_text(json.dumps(previous, indent=2) + '\n', encoding='utf-8')
        if (manifest.read_bytes() if manifest.exists() else None) != original:
            raise ValueError('Staging manifest changed during preparation')
        backup = root / 'previous'
        if folder.exists():
            folder.rename(backup)
        try:
            incoming.rename(folder)
            new_manifest.replace(manifest)
        except OSError:
            if folder.exists() and not incoming.exists():
                folder.rename(incoming)
            if backup.exists():
                backup.rename(folder)
            raise
        return inspect_stage(channel)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('channel', choices=CHANNELS)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--check', action='store_true', help='Verify a temporary copy without changing Workshop staging')
    args = parser.parse_args()
    try:
        plan = stage(args.channel, args.archive, check=args.check)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Staging failed: {error}\n")
    print(json.dumps({k: v for k, v in plan.items() if k != 'files_sha256'}, indent=2))


if __name__ == '__main__':
    main()
