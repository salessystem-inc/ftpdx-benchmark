#!/usr/bin/env python3
"""Apply only reviewed GUI driver corrections to an exact pinned harness."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('profile', choices=['direct', 'wan30'])
    parser.add_argument('patch_root', type=Path)
    parser.add_argument('evidence', type=Path)
    args = parser.parse_args()
    manifest_path = args.patch_root / 'correction_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    rows = [row for row in manifest['files'] if row['profile'] == args.profile]
    expected = {'gui/windows_measure.py'}
    if args.profile == 'direct':
        expected.add('gui/windows_four_client.py')
    if {row['path'] for row in rows} != expected or len(rows) != len(expected):
        raise RuntimeError('Correction paths do not match the reviewed profile')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    for row in rows:
        target = Path(row['path'])
        source = args.patch_root / args.profile / row['path']
        if row['base_commit'] != head or digest(target) != row['base']['sha256']:
            raise RuntimeError('Base harness identity mismatch: ' + row['path'])
        if digest(source) != row['corrected']['sha256']:
            raise RuntimeError('Reviewed correction identity mismatch: ' + row['path'])
    args.evidence.mkdir(parents=True, exist_ok=True)
    for row in rows:
        target = Path(row['path'])
        shutil.copyfile(args.patch_root / args.profile / row['path'], target)
        if digest(target) != row['corrected']['sha256']:
            raise RuntimeError('Applied correction identity mismatch')
        copy = args.evidence / 'harness-corrected-files' / row['path']
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(target, copy)
    shutil.copyfile(manifest_path, args.evidence / 'harness-corrections.json')
    (args.evidence / 'harness-correction-source.txt').write_text(os.environ['GITHUB_SHA'] + '\n')
    diff = subprocess.check_output(['git', 'diff', '--', *sorted(expected)])
    (args.evidence / 'harness-diff.patch').write_bytes(diff)
    print(json.dumps({'profile': args.profile, 'base_harness': head,
                      'corrected_files': sorted(expected), 'product_source_changed': False}))


if __name__ == '__main__':
    main()
