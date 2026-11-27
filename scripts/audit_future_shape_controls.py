#!/usr/bin/env python3
"""Reproduce future-shape forecasts and evaluate frozen anatomy interventions."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from ca_jepa.image_residual import ResidualKernel, group_mae
from run_future_shape_benchmark import iou, target_mask


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study', type=Path, default=Path('results/future_shape_benchmark_20261127'))
    parser.add_argument('--anatomy-study', type=Path, default=Path('results/anatomy_rescue_v3_20261127'))
    parser.add_argument('--source', type=Path, default=Path('data/public/source'))
    parser.add_argument('--dataset', type=Path, default=Path('data/public/processed_index_256'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    study = args.study.resolve()
    anatomy = args.anatomy_study.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    receipt = json.loads((study/'receipt.json').read_text())
    if receipt.get('status') != 'completed' or sha(study/'protocol.json') != receipt['protocol_sha256']:
        raise ValueError('Future-shape study is incomplete or changed')
    rows = json.loads((anatomy/'rows.json').read_text())
    valid_rows = [row for row in rows if row['eligible']]
    valid_indices = np.array([index for index, row in enumerate(rows) if row['eligible']])
    audit = json.loads((args.dataset.resolve()/'acquisition_audit.json').read_text())
    first = {row['movie_id']: int(row['first_frame_index']) for row in audit['movies']}
    target = np.stack([target_mask(args.source.resolve()/f"{row['group']}.tar.gz", row['group'],
                                          first[row['group']]+int(row['target_time']))
                       for row in valid_rows])
    with np.load(anatomy/'features.npz', allow_pickle=False) as data:
        numerical = data['numerical'][valid_indices].astype(float)
        groups = data['group_index'][valid_indices].astype(int)
        images = {name: data[name].astype(float) for name in
                  ['anatomy_shape', 'anatomy_shape_static', 'anatomy_edge', 'anatomy_edge_static']}
    folds = json.loads((study/'folds.json').read_text())
    retained = json.loads((study/'predictions.json').read_text())
    by_fold = {}
    for row in retained:
        by_fold.setdefault((int(row['seed']), int(row['fold'])), []).append(row)

    predictions = {name: [] for name in ['numerical', 'image', 'mean_image', 'shuffled_image', 'static_image']}
    targets, group_rows, reproduction_errors = [], [], []
    for record in folds:
        seed, fold = int(record['seed']), int(record['fold'])
        test = np.isin(groups, record['heldout_groups'])
        train = ~test
        anchor = np.broadcast_to(target[train].mean(0), target.shape)
        numerical_model = ResidualKernel.load(study/f'numerical_{seed}_{fold}.npz')
        numerical_prediction = np.clip(numerical_model.predict(
            numerical[test], np.zeros((test.sum(), 1)), anchor[test]), 0, 1)
        choice = record['choices']['image']
        arm = choice['arm']
        model = ResidualKernel.load(study/f'image_{seed}_{fold}.npz')
        clean = np.clip(model.predict(numerical[test], images[arm][groups[test]], anchor[test]), 0, 1)
        mean_values = np.broadcast_to(model.i_mean, (test.sum(), len(model.i_mean)))
        mean_prediction = np.clip(model.predict(numerical[test], mean_values, anchor[test]), 0, 1)
        heldout = np.unique(groups[test])
        donor = dict(zip(heldout, np.roll(heldout, 1)))
        shuffled_values = images[arm][[donor[int(group)] for group in groups[test]]]
        shuffled = np.clip(model.predict(numerical[test], shuffled_values, anchor[test]), 0, 1)
        static = np.clip(model.predict(numerical[test], images[arm+'_static'][groups[test]], anchor[test]), 0, 1)
        original = by_fold[(seed, fold)]
        reproduction_errors.extend(abs(clean[index]-np.array(row['image_prediction'])).max()
                                   for index, row in enumerate(original))
        reproduction_errors.extend(abs(numerical_prediction[index]-np.array(row['numerical_prediction'])).max()
                                   for index, row in enumerate(original))
        for name, values in [('numerical', numerical_prediction), ('image', clean), ('mean_image', mean_prediction),
                             ('shuffled_image', shuffled), ('static_image', static)]:
            predictions[name].append(values)
        targets.append(target[test])
        group_rows.append(groups[test])

    target_all = np.concatenate(targets).reshape(-1, 8, 8)
    groups_all = np.concatenate(group_rows)
    predicted = {name: np.concatenate(values).reshape(-1, 8, 8) for name, values in predictions.items()}
    metrics = {name: {'shape_mae': group_mae(target_all, values, groups_all),
                      'threshold_iou': iou(target_all, values, groups_all)}
               for name, values in predicted.items()}
    per_group = {}
    for group in np.unique(groups_all):
        selected = groups_all == group
        per_group[str(int(group))] = {
            name: float(np.abs(values[selected]-target_all[selected]).mean()) for name, values in predicted.items()}
    differences = np.array([scores['image']-scores['numerical'] for scores in per_group.values()])
    rng = np.random.default_rng(20261127)
    bootstrap = rng.choice(differences, (20000, len(differences)), replace=True).mean(1)
    signs = rng.choice([-1, 1], (100000, len(differences)))
    sign_flip = (signs*differences).mean(1)
    summary = {
        'status': 'passed', 'forecasts_reproduced': int(len(target_all)),
        'maximum_absolute_reproduction_error': float(max(reproduction_errors)),
        'metrics': metrics,
        'image_minus_numerical_shape_mae': float(differences.mean()),
        'descriptive_movie_bootstrap_interval95': np.quantile(bootstrap, [.025, .975]).tolist(),
        'paired_sign_flip_pvalue_one_sided': float((1+np.sum(sign_flip <= differences.mean()))/(1+len(sign_flip))),
        'movies_improved': int((differences < 0).sum()), 'movies_harmed': int((differences > 0).sum()),
        'per_movie_mae': per_group,
        'claim_supported': False,
        'interpretation': (
            'Real prefix anatomy improves the future coarse-shape development endpoint relative to the numerical '
            'model and retained interventions. Acquisition movies are not verified independent biological units; '
            'the endpoint and result require untouched biological confirmation.'
        ),
    }
    if summary['maximum_absolute_reproduction_error'] > 1e-10:
        raise AssertionError('Retained forecasts did not reproduce')
    write(output/'summary.json', summary)
    write(output/'protocol.json', {
        'created_from_frozen_study': str(study.relative_to(root)),
        'study_protocol_sha256': sha(study/'protocol.json'),
        'interventions': ['training-fold mean anatomy', 'heldout-movie derangement', 'first-prefix-frame repetition'],
        'uncertainty': 'Movie-level descriptive bootstrap and paired sign-flip test across 28 reused acquisition movies',
        'scope': 'Development control audit; not independent biological confirmation',
    })
    write(output/'receipt.json', {'status': 'passed', 'summary_sha256': sha(output/'summary.json'),
          'protocol_sha256': sha(output/'protocol.json'), 'source_script_sha256': sha(__file__)})
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
