#!/usr/bin/env python3
"""Copy this study's artifacts without overwriting differing immutable evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def immutable(relative):
    if any(name in relative.parts for name in ['frozen_source', 'repaired_source_v2', 'transfer_source',
                                              'pretraining_source', 'source_snapshot']):
        return True
    name = relative.name
    return (name in {'receipt.json', 'checkpoint.pt', 'protocol.json', 'splits.json',
                     'window_equivalence.json', 'run_window_equivalent.py', 'package_selection_policy.json'}
            or name.startswith(('predictions_', 'distribution_', 'configuration'))
            or name.endswith('.yaml'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    source, destination = args.source.resolve(), args.destination.resolve()
    if source == destination or source.name != 'evolution_20261126' or destination.name != source.name:
        raise ValueError('Only distinct roots of this named study are allowed')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    hashes, archived, verified_in_place = {}, [], []
    for path in sorted(source.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        relative = path.relative_to(source)
        target = destination / relative
        # Direct-to-project run artifacts and status aliases already name the
        # destination. Do not attempt copy2 on an alias if a live heartbeat
        # changes between successive hash reads.
        if target.exists() and path.resolve() == target.resolve():
            hashes[str(relative)] = digest(path)
            verified_in_place.append(str(relative))
            continue
        expected = digest(path)
        if target.exists() and digest(target) != expected:
            if immutable(relative):
                raise RuntimeError(f'Immutable evidence differs; no overwrite: {target}')
            old = destination / 'sync_history' / stamp / relative
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, old)
            archived.append(str(old.relative_to(destination)))
        if not target.exists() or digest(target) != expected:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        if digest(target) != expected:
            raise RuntimeError(f'Copy failed verification: {target}')
        hashes[str(relative)] = expected
    receipt = {'status': 'verified', 'source': str(source), 'destination': str(destination),
               'utc': datetime.now(timezone.utc).isoformat(), 'files_verified': len(hashes),
               'script_sha256': digest(Path(__file__)),
               'archived_prior_derived_artifacts': archived, 'sha256': hashes,
               'verified_in_place': verified_in_place,
               'scope': 'Study artifacts only; raw datasets, current project source and unrelated work untouched'}
    (destination / 'artifact_mirror_verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k not in ('sha256', 'archived_prior_derived_artifacts', 'verified_in_place')}, indent=2))


if __name__ == '__main__':
    main()
