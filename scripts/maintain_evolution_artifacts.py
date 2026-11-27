#!/usr/bin/env python3
"""Verify retained study artifacts, keeping monitor writes on the output drive."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import time


SOURCE = Path('/private/tmp/ca_jepa_evolution_20261126/results/evolution_20261126')
TARGET = Path('/Volumes/PRO-BLADE/Stanford-Ben/results/evolution_20261126')
SUITES = {
    'matrix': ['evolved_safe_ca_jepa', 'safe_residual_ca_jepa',
               'residual_numerical', 'cnn_gru', 'convlstm'],
    'matrix_repaired_v2': ['bounded_temporal_ca_jepa', 'bounded_static_ca_jepa', 'bounded_numerical'],
    'transfer_frozen_v2': ['bounded_temporal_ca_jepa'],
    'transfer_finetuned_v2': ['bounded_temporal_ca_jepa'],
}


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            result.update(block)
    return result.hexdigest()


def main():
    state_path = TARGET / 'runtime_artifact_sync.json'
    seen = json.loads(state_path.read_text())['artifact_sha256']
    while True:
        for suite, methods in SUITES.items():
            for method in methods:
                for seed in [11, 23, 37, 51, 71]:
                    relative = Path(suite) / method / f'seed_{seed}'
                    if str(relative) in seen:
                        continue
                    folder = SOURCE / relative
                    receipt_path = folder / 'receipt.json'
                    if not receipt_path.exists():
                        continue
                    try:
                        receipt = json.loads(receipt_path.read_text())
                    except json.JSONDecodeError:
                        continue
                    if receipt.get('status') != 'completed' or not receipt.get('protocol_sha256'):
                        continue
                    if digest(folder / 'checkpoint.pt') != receipt['checkpoint_sha256']:
                        raise RuntimeError('Checkpoint receipt mismatch')
                    records = {}
                    for local in folder.iterdir():
                        if not local.is_file():
                            continue
                        other = TARGET / relative / local.name
                        value = digest(local)
                        if other.exists():
                            if digest(other) != value:
                                raise RuntimeError(f'Existing completed artifact differs: {other}')
                        else:
                            other.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(local, other)
                            if digest(other) != value:
                                raise RuntimeError('Mirror failed integrity')
                        records[local.name] = value
                    checkpoint = folder / 'checkpoint.pt'
                    destination = TARGET / relative / 'checkpoint.pt'
                    if not checkpoint.is_symlink() and checkpoint.resolve() != destination.resolve():
                        checkpoint.unlink()
                        checkpoint.symlink_to(destination)
                    seen[str(relative)] = records
                    print('VERIFIED', relative, 'VALID_COUNT', len(seen), flush=True)
        report = {
            'utc': datetime.now(timezone.utc).isoformat(),
            'status': 'complete' if len(seen) == 50 else 'running',
            'verified_valid_runs': len(seen), 'artifact_sha256': seen,
            'note': 'Completed artifacts verified; direct project outputs verified in place. Status writes are atomic and project-only.',
        }
        temporary = state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(report, indent=2) + '\n')
        temporary.replace(state_path)
        if len(seen) == 50:
            break
        time.sleep(30)


if __name__ == '__main__':
    main()
