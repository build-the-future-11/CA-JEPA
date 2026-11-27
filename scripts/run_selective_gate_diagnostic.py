#!/usr/bin/env python3
"""Cross-fit a selective image gate on retained out-of-fold development forecasts."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil

import numpy as np

from ca_jepa.image_residual import cross_fitted_selective_gate, group_mae


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def prediction_table(rows, seed):
    selected = [row for row in rows if row['repeat_seed'] == seed]
    table = {}
    for row in selected:
        key = (int(row['group_index']), float(row['target_time']))
        table.setdefault(key, {})[row['method']] = float(row['prediction'])
    return table


def permute_targets(target, groups, horizons, conditions, rng):
    result = np.empty_like(target)
    signatures = {int(group): (conditions[int(group)], tuple(sorted(horizons[groups == group].tolist())))
                  for group in np.unique(groups)}
    for signature in sorted(set(signatures.values())):
        members = np.array([group for group in np.unique(groups) if signatures[int(group)] == signature])
        donors = rng.permutation(members)
        for recipient, donor in zip(members, donors):
            destination = np.flatnonzero(groups == recipient)
            source = np.flatnonzero(groups == donor)
            if len(destination) != len(source):
                raise ValueError('Condition-matched group blocks have incompatible row counts')
            result[destination] = target[source]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study', type=Path, default=Path('results/image_rescue_20261126'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--permutations', type=int, default=200)
    args = parser.parse_args()
    study = args.study.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).resolve().parents[1]
    if args.permutations < 20:
        raise ValueError('At least 20 randomized-label controls are required')

    input_paths = [study/'nested/predictions.json', study/'nested/summary.json',
                   study/'features.npz', study/'rows.json', study/'receipt.json']
    retained = json.loads((study/'receipt.json').read_text())
    for path in input_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    if retained.get('status') != 'completed':
        raise ValueError('Retained image-residual study is incomplete')

    rows = json.loads((study/'rows.json').read_text())
    predictions = json.loads((study/'nested/predictions.json').read_text())
    with np.load(study/'features.npz', allow_pickle=False) as data:
        features = data['numerical'].astype(float)
        target = data['target'].astype(float)
        groups = data['group_index'].astype(int)
    valid = np.isfinite(target)
    features, target, groups = features[valid], target[valid], groups[valid]
    valid_rows = [row for row, keep in zip(rows, valid) if keep]
    horizons = np.array([float(row['target_time']) for row in valid_rows])
    keys = [(int(row['group_index']), float(row['target_time'])) for row in valid_rows]
    if len(keys) != len(set(keys)) or len(keys) != len(features):
        raise ValueError('Feature and forecast row identities are not one-to-one')
    conditions = {int(row['group_index']): row['condition'] for row in rows}

    protocol = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'frozen_before_gate_evaluation',
        'scope': 'Retrospective development diagnostic on previously generated out-of-fold forecasts; not confirmation',
        'gate_features': 'Causal numerical prefix features only; no outcomes or test identities at inference',
        'gate_target': 'Absolute-error reduction of selected image kernel versus matched numerical kernel',
        'cross_fitting': 'Leave one acquisition movie out for every gate prediction, separately within each repeat seed',
        'penalties': [0.1, 1.0, 10.0, 100.0],
        'margins': [0.0, 0.0025, 0.005, 0.01],
        'controls': ['training-mean image replacement', 'donor-image shuffling', 'static first-frame descriptors',
                     'condition-matched group-block outcome randomization'],
        'randomization_repetitions': args.permutations,
        'selection_rule': 'Minimum leave-group-out movie-balanced MAE; then lower image use, penalty and margin for exact ties',
        'limitations': [
            'Acquisition movies are not verified independent biological preparations.',
            'Base forecasts are out of fold for each scored movie, but training folds overlap across scored movies.',
            'Repeated folds do not create new units and results cannot promote a confirmation default.',
        ],
        'inputs': {str(path.relative_to(source)): sha(path) for path in input_paths},
    }
    write(output/'protocol.json', protocol)
    shutil.copy2(__file__, output/Path(__file__).name)
    snapshot = output/'source_snapshot/ca_jepa'
    snapshot.mkdir(parents=True)
    shutil.copy2(source/'src/ca_jepa/image_residual.py', snapshot/'image_residual.py')

    seeds = sorted({int(row['repeat_seed']) for row in predictions})
    seed_results = []
    all_rows = []
    randomized_differences = []
    for seed in seeds:
        table = prediction_table(predictions, seed)
        required = {'numerical_clean', 'image_clean', 'image_image_mean',
                    'image_image_shuffled', 'image_first_frame_repeated'}
        if set(table) != set(keys) or any(not required <= set(table[key]) for key in keys):
            raise ValueError(f'Incomplete retained forecast table for seed {seed}')
        numerical = np.array([table[key]['numerical_clean'] for key in keys])
        image = np.array([table[key]['image_clean'] for key in keys])
        controls = {
            'mean_image': np.array([table[key]['image_image_mean'] for key in keys]),
            'shuffled_image': np.array([table[key]['image_image_shuffled'] for key in keys]),
            'static_image': np.array([table[key]['image_first_frame_repeated'] for key in keys]),
        }
        _, choice, search, selective, predicted_benefit = cross_fitted_selective_gate(
            features, target, image, numerical, groups,
            penalties=protocol['penalties'], margins=protocol['margins'])
        selected = predicted_benefit >= choice['margin']
        metrics = {
            'numerical': group_mae(target, numerical, groups),
            'image': group_mae(target, image, groups),
            'selective': group_mae(target, selective, groups),
        }
        for name, values in controls.items():
            metrics['selective_'+name] = group_mae(target, np.where(selected, values, numerical), groups)
        observed = metrics['selective']-metrics['numerical']
        rng = np.random.default_rng(20261127+seed)
        null = []
        for _ in range(args.permutations):
            randomized = permute_targets(target, groups, horizons, conditions, rng)
            _, _, _, randomized_selective, _ = cross_fitted_selective_gate(
                features, randomized, image, numerical, groups,
                penalties=protocol['penalties'], margins=protocol['margins'])
            null.append(group_mae(randomized, randomized_selective, groups)
                        - group_mae(randomized, numerical, groups))
        randomized_differences.extend(null)
        pvalue = (1+sum(value <= observed for value in null))/(1+len(null))
        record = {'seed': seed, 'choice': choice, 'metrics': metrics,
                  'selective_minus_numerical': observed,
                  'image_selection_fraction': float(selected.mean()),
                  'image_selected_movies': int(sum(selected[groups == group].any() for group in np.unique(groups))),
                  'randomization_pvalue_one_sided': pvalue,
                  'gate_search': search}
        seed_results.append(record)
        for index, key in enumerate(keys):
            all_rows.append({**valid_rows[index], 'repeat_seed': seed,
                             'numerical_prediction': float(numerical[index]),
                             'image_prediction': float(image[index]),
                             'predicted_image_benefit': float(predicted_benefit[index]),
                             'image_selected': bool(selected[index]),
                             'selective_prediction': float(selective[index])})

    metric_names = list(seed_results[0]['metrics'])
    aggregate = {name: float(np.mean([row['metrics'][name] for row in seed_results])) for name in metric_names}
    differences = np.array([row['selective_minus_numerical'] for row in seed_results])
    aggregate_null = np.array(randomized_differences)
    summary = {
        'status': 'complete_development_diagnostic',
        'repeat_seeds': seeds,
        'acquisition_movies': int(len(np.unique(groups))),
        'eligible_rows': int(len(target)),
        'mean_seed_movie_mae': aggregate,
        'mean_selective_minus_numerical': float(differences.mean()),
        'seeds_improved': int((differences < 0).sum()),
        'mean_image_selection_fraction': float(np.mean([row['image_selection_fraction'] for row in seed_results])),
        'randomization_pvalue_pooled_one_sided': float((1+np.sum(aggregate_null <= differences.mean()))/(1+len(aggregate_null))),
        'claim_supported': False,
        'interpretation': (
            'Exploratory cross-fitted gating diagnostic only. A positive development difference cannot establish '
            'image utility without a powered untouched cohort; a nonpositive result is retained.'
        ),
        'seed_results': seed_results,
    }
    write(output/'predictions.json', all_rows)
    write(output/'summary.json', summary)
    artifacts = {str(path.relative_to(output)): sha(path) for path in sorted(output.rglob('*')) if path.is_file()}
    write(output/'receipt.json', {'status': 'completed', 'protocol_sha256': sha(output/'protocol.json'),
          'input_sha256': protocol['inputs'], 'artifacts': artifacts,
          'claim_boundary': 'Development-only gate diagnostic; no independent biological confirmation.'})
    print(json.dumps({key: summary[key] for key in ['status', 'mean_seed_movie_mae',
                     'mean_selective_minus_numerical', 'seeds_improved',
                     'mean_image_selection_fraction', 'randomization_pvalue_pooled_one_sided']}, indent=2))


if __name__ == '__main__':
    main()
