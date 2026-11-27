#!/usr/bin/env python3
"""Fit and package final future-shape candidates from inner-validation choices."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np

from ca_jepa.image_residual import ResidualKernel
from run_future_shape_benchmark import target_mask


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def select_candidate(study, role):
    scores = defaultdict(list)
    records = []
    for path in sorted(study.glob(f'{role}_*_search.json')):
        search = json.loads(path.read_text())
        for row in search:
            key = (row['arm'], float(row['penalty']), float(row['image_weight']), float(row['scale']))
            scores[key].append(float(row['validation_shape_mae']))
            records.append({'file': path.name, **row})
    if not scores or any(len(values) != 25 for values in scores.values()):
        raise ValueError(f'Expected every {role} candidate in 25 inner-validation searches')
    summary = [{'arm': key[0], 'penalty': key[1], 'image_weight': key[2], 'scale': key[3],
                'mean_inner_validation_shape_mae': float(np.mean(values)),
                'inner_searches': len(values)} for key, values in scores.items()]
    choice = min(summary, key=lambda row: row['mean_inner_validation_shape_mae'])
    return choice, summary, records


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
    study_receipt = json.loads((study/'receipt.json').read_text())
    control = json.loads((root/'results/future_shape_controls_20261127/summary.json').read_text())
    if study_receipt.get('status') != 'completed' or control.get('status') != 'passed':
        raise ValueError('Shape development or control audit is incomplete')
    image_choice, image_search, image_records = select_candidate(study, 'image')
    numerical_choice, numerical_search, numerical_records = select_candidate(study, 'numerical')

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
        image_features = data[image_choice['arm']][groups].astype(float)
    anchor_vector = target.mean(0)
    anchor = np.broadcast_to(anchor_vector, target.shape)
    numerical_model = ResidualKernel(
        numerical_choice['penalty'], numerical_choice['image_weight'], numerical_choice['scale'], bound=1.)
    numerical_model.fit(numerical, np.zeros((len(groups), 1)), target, anchor, groups)
    image_model = ResidualKernel(
        image_choice['penalty'], image_choice['image_weight'], image_choice['scale'], bound=1.)
    image_model.fit(numerical, image_features, target, anchor, groups)
    numerical_model.save(output/'numerical_model.npz')
    image_model.save(output/'image_model.npz')
    np.save(output/'target_shape_anchor.npy', anchor_vector, allow_pickle=False)
    np.save(output/'development_predictions_numerical.npy',
            np.clip(numerical_model.predict(numerical, np.zeros((len(groups), 1)), anchor), 0, 1), allow_pickle=False)
    np.save(output/'development_predictions_image.npy',
            np.clip(image_model.predict(numerical, image_features, anchor), 0, 1), allow_pickle=False)
    reloaded_numerical = ResidualKernel.load(output/'numerical_model.npz').predict(
        numerical, np.zeros((len(groups), 1)), anchor)
    reloaded_image = ResidualKernel.load(output/'image_model.npz').predict(numerical, image_features, anchor)
    reload_error = max(float(np.max(np.abs(reloaded_numerical-numerical_model.predict(
        numerical, np.zeros((len(groups), 1)), anchor)))),
                       float(np.max(np.abs(reloaded_image-image_model.predict(numerical, image_features, anchor)))))
    write(output/'selection.json', {
        'policy': 'Minimum mean inner-validation shape MAE across all 25 outer-fold searches; outer scores unused',
        'image_choice': image_choice, 'numerical_choice': numerical_choice,
        'image_candidates': image_search, 'numerical_candidates': numerical_search,
        'image_search_records': len(image_records), 'numerical_search_records': len(numerical_records),
    })
    write(output/'MODEL_CARD.json', {
        'status': 'development_candidate_ready_for_external_confirmation',
        'task': 'Predict future 8x8 wound-gap occupancy from causal numerical history and published prefix ROI anatomy',
        'image_feature_arm': image_choice['arm'], 'target_shape': [8, 8],
        'development_movies': int(len(np.unique(groups))), 'development_rows': len(groups),
        'development_evidence': control['metrics'],
        'required_confirmation': {
            'practical_margin': 0.01, 'complete_independent_parents': 67,
            'recruited_independent_parents_at_15_percent_attrition': 79,
        },
        'not_for': ['clinical use', 'scalar-area superiority claim', 'unsegmented image-only deployment',
                    'confirmation without authoritative biological parents and external outcome custody'],
        'limitations': [
            'All fitted rows come from 28 outcome-bearing historical acquisition movies.',
            'Biological parentage is unresolved and repeated folds are not independent replication.',
            'Prefix ROI masks are required; the package does not include an automated segmenter.',
            'Final all-development fit is for future confirmation and has no remaining internal test set.',
        ],
    })
    shutil.copy2(root/'src/ca_jepa/image_residual.py', output/'image_residual.py')
    shutil.copy2(root/'scripts/prepare_anatomy_rescue.py', output/'prepare_anatomy_rescue.py')
    shutil.copy2(__file__, output/Path(__file__).name)
    artifacts = {str(path.relative_to(output)): sha(path) for path in sorted(output.rglob('*')) if path.is_file()}
    write(output/'receipt.json', {
        'status': 'verified_development_candidate_package', 'reload_maximum_absolute_error': reload_error,
        'study_protocol_sha256': sha(study/'protocol.json'),
        'control_summary_sha256': sha(root/'results/future_shape_controls_20261127/summary.json'),
        'artifacts': artifacts,
        'claim_boundary': 'All-development candidate fit for untouched external confirmation; not new efficacy evidence.',
    })
    print(json.dumps({'status': 'verified_development_candidate_package', 'image_choice': image_choice,
                      'numerical_choice': numerical_choice, 'reload_maximum_absolute_error': reload_error,
                      'artifacts': len(artifacts)}, indent=2))


if __name__ == '__main__':
    main()
