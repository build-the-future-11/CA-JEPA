#!/usr/bin/env python3
"""Audit realized optimization and selection budgets from retained epoch logs."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from reconcile_evolution_campaign import SUITES


def finite_numbers(value):
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, dict):
        return all(finite_numbers(x) for x in value.values())
    if isinstance(value, list):
        return all(finite_numbers(x) for x in value)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    records = []
    for suite, methods in SUITES.items():
        for method in methods:
            for path in sorted((args.root / suite / method).glob('seed_*/receipt.json')):
                receipt = json.loads(path.read_text())
                history_path = path.with_name('history.json')
                history = json.loads(history_path.read_text())
                config = receipt['configuration']
                assert finite_numbers(history), f'Nonfinite optimization log: {path}'
                assert len(history) == receipt['epochs_run'] <= config['epochs']
                assert [x['epoch'] for x in history] == list(range(len(history)))
                assert all(len(x['steps']) == config['steps_per_epoch'] for x in history)
                selected = min(history[config['selection_start_epoch']:], key=lambda x: x['selection_mae'])
                assert selected['epoch'] == receipt['selected_epoch']
                assert selected['selection_mae'] == receipt['selection_mae']
                steps = [step for epoch in history for step in epoch['steps']]
                records.append({
                    'run': str(path.parent.relative_to(args.root)),
                    'history_sha256': hashlib.sha256(history_path.read_bytes()).hexdigest(),
                    'checkpoint_sha256': receipt['checkpoint_sha256'],
                    'epochs': len(history), 'fit_updates': len(steps),
                    'selected_epoch': selected['epoch'],
                    'reached_epoch_cap': len(history) == config['epochs'],
                    'selected_within_last_five_epochs': selected['epoch'] >= len(history) - 5,
                    'logged_meta_steps': sum('meta_gradient_norm' in x for x in steps),
                    'skipped_meta_steps': sum(bool(x.get('skipped', False)) for x in steps),
                    'maximum_logged_gradient_norm': max(x['gradient_norm'] for x in steps),
                    'training_and_evaluation_seconds': receipt['training_and_evaluation_seconds'],
                    'status': 'passed',
                })
    result = {
        'status': 'passed_complete' if len(records) == 50 else 'passed_available',
        'audited_runs': len(records), 'expected_runs': 50,
        'total_fit_updates': sum(x['fit_updates'] for x in records),
        'total_completed_run_seconds': sum(x['training_and_evaluation_seconds'] for x in records),
        'reached_epoch_cap': sum(x['reached_epoch_cap'] for x in records),
        'selected_near_end': sum(x['selected_within_last_five_epochs'] for x in records),
        'skipped_meta_steps': sum(x['skipped_meta_steps'] for x in records),
        'records': records,
        'limits': 'Run seconds overlap across concurrent workers and exclude interrupted attempts; '
                  'they are not elapsed campaign time, CPU-core time or energy. '
                  'A bounded update budget does not prove optimization convergence.',
    }
    (args.root / 'optimization_audit.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}, indent=2))


if __name__ == '__main__':
    main()
