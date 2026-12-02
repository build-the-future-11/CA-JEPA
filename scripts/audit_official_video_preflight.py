#!/usr/bin/env python3
"""Check recovered official sources and the complete retained 36-fit input roster."""
import hashlib
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    from ca_jepa.video_benchmark_adapter import validate_folds
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path,
                        default=ROOT / 'results/portfolio_execution_20261202/OFFICIAL_PREFLIGHT.json')
    args = parser.parse_args()
    old = ROOT / 'results/remaining_work_execution_20261201'
    out = ROOT / 'results/portfolio_execution_20261202'
    source = out / 'official_sources_attempt02'
    recovery = json.loads((source / 'RECOVERY.json').read_text())
    checked, errors = [], []
    for family in recovery['source_recovery']:
        if family['status'] != 'PINNED_SOURCE_RECOVERED':
            errors.append('Incomplete family ' + family['family'])
        tree = json.loads((old / (family['family'] + '_tree.json')).read_text())
        expected_python = {r['path'] for r in tree['tree'] if r['type'] == 'blob'
                           and r['path'].startswith('openstl/') and r['path'].endswith('.py')}
        actual_python = {r['path'] for r in family['files'] if r['path'].startswith('openstl/') and r['path'].endswith('.py')}
        if expected_python != actual_python:
            errors.append('Incomplete Python runtime ' + family['family'])
        for row in family['files']:
            path = source / family['family'] / row['path']
            if sha(path) != row['sha256']:
                errors.append('Changed official source ' + str(path))
            checked.append(str(path))
    preparation = old / 'official_benchmark_preparation'
    plan = json.loads((preparation / 'preparation.json').read_text())
    for name, expected in plan['artifacts'].items():
        if sha(preparation / name) != expected:
            errors.append('Changed prepared artifact ' + name)
    cache = ROOT / 'results/baseline_challenge_cache_20261201'
    cache_receipt = json.loads((cache / 'receipt.json').read_text())
    if sha(cache / 'cases.json') != cache_receipt['artifacts']['cases.json']:
        raise ValueError('Changed case identity manifest')
    cases = json.loads((cache / 'cases.json').read_text())
    folds = json.loads((preparation / 'folds.json').read_text())
    fold_audit = validate_folds(cases, folds)
    cells = [{'family': family, 'fold': fold['fold'], 'seed': seed} for family in ('OpenSTL', 'PredFormer')
             for fold in folds for seed in plan['seeds']]
    if len(cells) != 36 or len({(r['family'], r['fold'], r['seed']) for r in cells}) != 36:
        errors.append('Incomplete 36-cell roster')
    dependencies = {name: importlib.util.find_spec(name) is not None for name in
                    ('torch', 'numpy', 'timm', 'einops', 'pytorch_lightning', 'lightning', 'fvcore', 'hickle')}
    result = {'status': 'INTEGRITY_PASS_EXECUTION_NOT_ADMITTED' if not errors else 'INTEGRITY_FAILED',
              'errors': errors, 'official_source_files_verified': len(checked), 'fold_audit': fold_audit,
              'cells': cells, 'dependencies_present': dependencies,
              'project_free_bytes': shutil.disk_usage(ROOT).free,
              'minimum_simvp_checkpoint_bytes': 2132803584,
              'actual_full_storage_and_memory_budget': 'NOT_MEASURED',
              'official_model_fits': 0, 'architectures_instantiated': False,
              'remaining': ['Isolated compatible dependencies', 'Exact architecture forward/backward qualification',
                            'Measured full artifact, memory and runtime budget', 'Training runner and checkpoint replay qualification',
                            'Complete 36-fit execution with all failures retained'],
              'source_receipt_sha256': sha(source / 'RECOVERY.json'),
              'preparation_sha256': sha(preparation / 'preparation.json'),
              'audit_source_sha256': sha(Path(__file__))}
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'cells'}, indent=2))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
