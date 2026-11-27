#!/usr/bin/env python3
"""Audit, package, plot and smoke-test the complete 2026-11-26 development study."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--dataset', type=Path, required=True)
    args = parser.parse_args()
    root, dataset = args.root.resolve(), args.dataset.resolve()
    env = dict(os.environ, MPLCONFIGDIR='/private/tmp/ca_jepa_mplcache', PYTHONPATH=str(Path('src').resolve()))
    commands = []

    def run(script, *arguments, source=None):
        command = [sys.executable, str(script), *map(str, arguments)]
        command_env = dict(env)
        if source is not None:
            command_env['PYTHONPATH'] = str(source)
        subprocess.run(command, env=command_env, check=True)
        commands.append({'command': command, 'source': command_env['PYTHONPATH'], 'return_code': 0})

    run('scripts/reconcile_evolution_campaign.py', root)
    summary = json.loads((root / 'campaign_summary.json').read_text())
    if summary['status'] != 'complete_development_only' or summary['completed_valid_runs'] != 50:
        raise RuntimeError('Finalization requires 50/50 verified valid runs')
    analysis_source = root / 'finalization_source'
    analysis_source.mkdir(exist_ok=False)
    analysis_files = [Path('scripts') / name for name in [
        'finalize_evolution_campaign.py', 'reconcile_evolution_campaign.py',
        'score_evolution_matrix.py', 'summarize_suite.py', 'plot_evolution_campaign.py',
        'audit_evolution_optimization.py', 'audit_trained_bounds.py', 'predict.py',
        'mirror_evolution_artifacts.py']]
    analysis_files += sorted(Path('src/ca_jepa').glob('*.py'))
    analysis_hashes = {}
    for path in analysis_files:
        target = analysis_source / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        analysis_hashes[str(path)] = digest(target)
    (analysis_source / 'SHA256SUMS.json').write_text(json.dumps(analysis_hashes, indent=2) + '\n')
    run('scripts/audit_evolution_optimization.py', root)
    run('scripts/audit_trained_bounds.py', root, '--dataset', dataset, source=root / 'repaired_source_v2')
    run('scripts/reconcile_evolution_campaign.py', root, '--finalize')
    run('scripts/plot_evolution_campaign.py', root)
    package = root / 'model_package'
    smoke = root / 'inference_smoke'
    smoke.mkdir(exist_ok=False)
    comparisons = []
    for role, selected in [('image', summary['selected_image_candidate']),
                           ('numerical', summary['selected_numerical_comparator'])]:
        suite, method = selected.split('/')
        if suite == 'baseline':
            raise RuntimeError('This study smoke runner requires a fitted neural numerical comparator')
        output = smoke / f'{role}_seed11.json'
        checkpoint = package / role / method / 'seed_11' / 'checkpoint.pt'
        run(package / 'predict.py', '--checkpoint', checkpoint, '--dataset', dataset,
            '--groups', 'SN29_L5', '--cutoff', 12, '--future-times', 24, 36,
            '--clock-unit', 'acquisition_index', '--output', output,
            source=package / role / 'source_snapshot')
        expected = json.loads((root / suite / method / 'seed_11' / 'predictions_test_clean.json').read_text())
        expected = [row for row in expected if row['group'] == 'SN29_L5']
        actual = json.loads(output.read_text())
        def identity(row):
            return (row['group'], row['specimen'], row['field'], row['target_time'])
        reference = {identity(row): row for row in expected}
        if len(actual) != len(reference) or {identity(row) for row in actual} != set(reference):
            raise AssertionError('Exported inference cases differ from retained cases')
        maximum_error = 0.0
        for row in actual:
            old = reference[identity(row)]
            for key in ['eligible', 'failure']:
                if row[key] != old[key]:
                    raise AssertionError(f'Exported inference changed {key}')
            for key in ['prediction', 'low', 'high']:
                if row[key] is None or old[key] is None:
                    if row[key] != old[key]:
                        raise AssertionError('Missing forecast value differs')
                else:
                    error = abs(row[key] - old[key])
                    maximum_error = max(maximum_error, error)
                    if error > 1e-6 + 1e-5 * abs(old[key]):
                        raise AssertionError(f'Exported inference changed {key}: {error}')
        comparisons.append({'role': role, 'selected': selected, 'rows': len(actual),
                            'maximum_absolute_difference': maximum_error,
                            'checkpoint_sha256': digest(checkpoint), 'status': 'passed'})
    hashes = json.loads((package / 'SHA256SUMS.json').read_text())
    for name, expected in hashes.items():
        if digest(package / name) != expected:
            raise RuntimeError(f'Package artifact differs: {name}')
    observed = {str(path.relative_to(package)) for path in package.rglob('*')
                if path.is_file() and '__pycache__' not in path.parts and path.name != 'SHA256SUMS.json'}
    if observed != set(hashes):
        raise RuntimeError('Package file inventory differs')
    archive_path = root / 'CA_JEPA_Development_Model_20261126.zip'
    if archive_path.exists():
        raise FileExistsError('The verified model archive is immutable')
    members = sorted([*hashes, 'SHA256SUMS.json'])
    with zipfile.ZipFile(archive_path, mode='x', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for name in members:
            archive.write(package / name, 'model_package/' + name)
    with zipfile.ZipFile(archive_path) as archive:
        if set(archive.namelist()) != {'model_package/' + name for name in members}:
            raise RuntimeError('Archive inventory differs from the verified package')
        for name in members:
            expected = hashes[name] if name in hashes else digest(package / name)
            h = hashlib.sha256()
            with archive.open('model_package/' + name) as stream:
                while block := stream.read(1024 * 1024):
                    h.update(block)
            if h.hexdigest() != expected:
                raise RuntimeError(f'Archived artifact differs: {name}')
    for path, expected in analysis_hashes.items():
        if digest(path) != expected or digest(analysis_source / path) != expected:
            raise RuntimeError(f'Analysis implementation changed during finalization: {path}')
    receipt = {'status': 'completed_development_package_verified', 'valid_runs': 50,
               'package_files_verified': len(hashes), 'package_manifest_sha256': digest(package / 'SHA256SUMS.json'),
               'archive': {'path': str(archive_path), 'bytes': archive_path.stat().st_size,
                           'sha256': digest(archive_path), 'members_verified': len(members)},
               'analysis_source_manifest_sha256': digest(analysis_source / 'SHA256SUMS.json'),
               'inference_smoke': comparisons, 'commands': commands,
               'claim_boundary': 'Historical development only. External and controlled biological confirmation remain unevaluated.'}
    (root / 'final_verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
