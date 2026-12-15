"""Build a version-pinned delta against a separately generated SM parent.

The patch contains only our generated code; Morgenroete remains a dependency.
Never edit the installed parent or copy the third-party bridge's implementation.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from game_path import WORKSHOP  # noqa: E402

from patch_build import ROOT, delta, hashes, verify_parent, generate_pair  # noqa: E402, F401


def build(parent, mr, out, version='0.1.0-test', tuning=None):
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:-test)?', version):
        raise ValueError('Invalid patch version')
    parent, mr, out = (p.resolve() for p in (parent, mr, out))
    original, changes, settings_hash = generate_pair(parent, mr, 'SPEC_MORGENROETE', out, tuning)
    patch = out / 'mod'
    for name in changes:
        dest = patch / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out / 'extended' / name, dest)
    # Morgenroete supplies uranium/printing types but omits the workshop type.
    # Define only the missing type, using the engine's building-specific modifier.
    types = '\n'.join(p.read_text(encoding='utf-8-sig') for p in (mr / 'common/modifier_type_definitions').glob('*.txt'))
    key = 'building_instrument_workshops_throughput_add'
    if not re.search(rf'^\s*{key}\s*=\s*\{{', types, re.M):
        target = patch / 'common/modifier_type_definitions/spec_mr_modifier_types.txt'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f'{key} = {{\n\tdecimals = 1\n\tcolor = good\n\tpercent = yes\n\tgame_data = {{ ai_value = 0 }}\n}}\n', encoding='utf-8-sig')
        for language in ('english', 'braz_por', 'french', 'german', 'japanese', 'korean', 'polish', 'russian', 'simp_chinese', 'spanish', 'turkish'):
            target = patch / f'localization/{language}/spec_mr_l_{language}.yml'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f'l_{language}:\n {key}: "$building_instrument_workshops$ ($concept_throughput$)"\n'
                              f' {key}_desc: "$building_throughput_add_desc$"\n', encoding='utf-8-sig')
    meta = json.loads((parent / '.metadata/metadata.json').read_text(encoding='utf-8-sig'))
    metadata = {'name': 'Speculative Markets - Morgenroete Compatibility' + (' (Test)' if version.endswith('-test') else ''),
                'id': 'speculative_markets_morgenroete', 'version': version,
                'supported_game_version': '1.15.*', 'short_description': 'Requires the matching Speculative Markets build and Morgenroete.',
                'tags': ['Utilities'], 'relationships': [{'rel_type': 'dependency', 'id': '2889925770',
                'display_name': 'Morgenroete - Dawn of Flavor', 'resource_type': 'mod', 'version': '*'}],
                'game_custom_data': {'multiplayer_synchronized': True}}
    (patch / '.metadata').mkdir(parents=True)
    (patch / '.metadata/metadata.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
    manifest = {'status': 'UNVERIFIED CANDIDATE - NOT PUBLISHED', 'parent_version': meta['version'],
                'parent_id': meta['id'], 'parent': str(parent), 'morgenroete': str(mr),
                'morgenroete_metadata': json.loads((mr / '.metadata/metadata.json').read_text(encoding='utf-8-sig')),
                'parent_hashes': original, 'patch_hashes': hashes(patch), 'tuning_sha256': settings_hash,
                'generator_hashes': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in sorted((ROOT / 'tools').rglob('*.py'))},
                'upstream_inputs': hashes(mr, ('common/goods/', 'common/buildings/', 'common/building_groups/', 'common/company_types/', 'common/modifier_type_definitions/')),
                'scope': ['elgar_instruments', 'good_uranium', 'manzoni_prints'],
                'excluded': {'air_travel': 'Local service; outside the tradable-goods bridge scope.',
                             'elgar_music': 'Non-tradable service; outside the tradable-goods bridge scope.'}}
    if hashes(parent) != original:
        raise ValueError('Parent changed during build')
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print(f'Candidate: {patch}; {len(changes)} changed generated files. Parent: {meta["version"]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path, default=ROOT / 'beta/mod')
    parser.add_argument('--morgenroete', type=Path, default=WORKSHOP / '2889925770')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--version', default='0.1.0-test')
    parser.add_argument('--tuning', type=Path, help="Settings used to generate the parent")
    args = parser.parse_args()
    build(args.parent, args.morgenroete, args.out, args.version, args.tuning)
