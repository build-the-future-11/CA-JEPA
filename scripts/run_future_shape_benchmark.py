#!/usr/bin/env python3
"""Nested development benchmark for future coarse wound-shape forecasting."""
from __future__ import annotations

import argparse
import hashlib
import io
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import tarfile

import numpy as np
from PIL import Image
from scipy.io import loadmat

from ca_jepa.image_residual import ResidualKernel, group_mae


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def folds(groups, conditions, count, seed):
    rng = np.random.default_rng(seed)
    unique = np.unique(groups)
    output = [[] for _ in range(count)]
    cursor = 0
    for condition in sorted({conditions[int(group)] for group in unique}):
        selected = np.array([group for group in unique if conditions[int(group)] == condition])
        rng.shuffle(selected)
        for group in selected:
            output[cursor % count].append(int(group))
            cursor += 1
    return [np.isin(groups, part) for part in output]


def target_mask(archive_path, group, raw_index, size=256):
    name = f'{group}/ROI/{raw_index:03d}_roi.mat'
    with tarfile.open(archive_path, 'r:gz') as archive:
        try:
            payload = archive.extractfile(name).read()
        except KeyError as error:
            raise ValueError(f'Missing future target ROI {name}') from error
    roi = loadmat(io.BytesIO(payload))['ROI']
    if roi.ndim != 2 or not np.isin(roi, [0, 1]).all():
        raise ValueError(f'Invalid future target ROI {name}')
    gap = Image.fromarray((roi == 0).astype(np.uint8)*255).resize((size, size), Image.Resampling.NEAREST)
    values = (np.asarray(gap) > 127).astype(float)
    return values.reshape(8, size//8, 8, size//8).mean((1, 3)).ravel()


def iou(target, prediction, groups):
    target = target >= .5
    prediction = prediction >= .5
    scores = []
    for group in np.unique(groups):
        selected = groups == group
        intersection = np.logical_and(target[selected], prediction[selected]).sum((1, 2))
        union = np.logical_or(target[selected], prediction[selected]).sum((1, 2))
        scores.append(np.mean(np.divide(intersection, union, out=np.ones_like(intersection, dtype=float), where=union > 0)))
    return float(np.mean(scores))


class ShapeStudy:
    def __init__(self, numerical, image_features, target, groups, conditions, protocol):
        self.numerical = numerical
        self.image_features = image_features
        self.target = target
        self.groups = groups
        self.conditions = conditions
        self.protocol = protocol
        self.count = 0

    def images(self, arm):
        if arm == 'numerical':
            return np.zeros((len(self.groups), 1))
        return self.image_features[arm][self.groups]

    def candidates(self, arm):
        weights = [0.] if arm == 'numerical' else self.protocol['image_weights']
        return [dict(arm=arm, penalty=penalty, image_weight=weight, scale=scale)
                for penalty, weight, scale in itertools.product(
                    self.protocol['penalties'], weights, self.protocol['kernel_scales'])]

    def fit_candidate(self, candidate, train):
        arm = candidate['arm']
        anchor = np.broadcast_to(self.target[train].mean(0), self.target.shape)
        model = ResidualKernel(**{key: candidate[key] for key in ('penalty', 'image_weight', 'scale')}, bound=1.)
        model.fit(self.numerical[train], self.images(arm)[train], self.target[train], anchor[train], self.groups[train])
        self.count += 1
        return model, anchor

    def select(self, train, validation_splits, arms):
        search = []
        for arm in arms:
            for candidate in self.candidates(arm):
                predictions, targets, group_ids = [], [], []
                for fit, valid in validation_splits:
                    model, anchor = self.fit_candidate(candidate, fit)
                    predictions.append(model.predict(self.numerical[valid], self.images(arm)[valid], anchor[valid]))
                    targets.append(self.target[valid])
                    group_ids.append(self.groups[valid])
                score = group_mae(np.concatenate(targets), np.concatenate(predictions), np.concatenate(group_ids))
                search.append({**candidate, 'validation_shape_mae': score})
        choice = min(search, key=lambda row: row['validation_shape_mae'])
        model, anchor = self.fit_candidate(choice, train)
        return model, anchor, choice, search

    def nested(self, output):
        all_rows, fold_records = [], []
        for seed in self.protocol['seeds']:
            for fold, test in enumerate(folds(self.groups, self.conditions, 5, seed)):
                train = ~test
                train_indices = np.flatnonzero(train)
                validation = []
                for inner_valid in folds(self.groups[train], self.conditions, 4, seed+fold+2027):
                    valid = np.zeros(len(train), dtype=bool)
                    valid[train_indices[inner_valid]] = True
                    validation.append((train & ~valid, valid))
                record = {'seed': seed, 'fold': fold,
                          'heldout_groups': sorted(set(self.groups[test].tolist())), 'choices': {}}
                predictions = {}
                for role, arms in [('numerical', ['numerical']), ('image', ['anatomy_shape', 'anatomy_edge'])]:
                    model, anchor, choice, search = self.select(train, validation, arms)
                    predictions[role] = np.clip(model.predict(
                        self.numerical[test], self.images(choice['arm'])[test], anchor[test]), 0, 1)
                    record['choices'][role] = choice
                    write(output/f'{role}_{seed}_{fold}_search.json', search)
                    model.save(output/f'{role}_{seed}_{fold}.npz')
                for local, index in enumerate(np.flatnonzero(test)):
                    all_rows.append({'seed': seed, 'fold': fold, 'group_index': int(self.groups[index]),
                                     'target': self.target[index].tolist(),
                                     'numerical_prediction': predictions['numerical'][local].tolist(),
                                     'image_prediction': predictions['image'][local].tolist()})
                fold_records.append(record)
                print(json.dumps({'completed_outer_folds': len(fold_records), 'model_fits': self.count,
                                  'choices': record['choices']}), flush=True)
        target = np.array([row['target'] for row in all_rows]).reshape(-1, 8, 8)
        numerical = np.array([row['numerical_prediction'] for row in all_rows]).reshape(-1, 8, 8)
        image = np.array([row['image_prediction'] for row in all_rows]).reshape(-1, 8, 8)
        groups = np.array([row['group_index'] for row in all_rows])
        summary = {
            'status': 'complete_development_only', 'outer_folds': 25, 'repeat_seeds': len(self.protocol['seeds']),
            'movies': int(len(np.unique(groups))), 'eligible_forecasts_across_repeats': len(groups),
            'shape_mae': {'numerical': group_mae(target, numerical, groups), 'image': group_mae(target, image, groups)},
            'threshold_iou': {'numerical': iou(target, numerical, groups), 'image': iou(target, image, groups)},
            'image_minus_numerical_shape_mae': group_mae(target, image, groups)-group_mae(target, numerical, groups),
            'claim_supported': False,
            'interpretation': (
                'Repeated movie-held-out development benchmark for a different endpoint: future coarse wound shape. '
                'Movies are not verified independent biological parents; no confirmatory claim follows.'
            ),
        }
        write(output/'folds.json', fold_records)
        write(output/'predictions.json', all_rows)
        write(output/'summary.json', summary)
        return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--anatomy-study', type=Path, default=Path('results/anatomy_rescue_v3_20261127'))
    parser.add_argument('--source', type=Path, default=Path('data/public/source'))
    parser.add_argument('--dataset', type=Path, default=Path('data/public/processed_index_256'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    anatomy = args.anatomy_study.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    preparation = json.loads((anatomy/'preparation_receipt.json').read_text())
    if sha(anatomy/'features.npz') != preparation['features_sha256']:
        raise ValueError('Anatomy feature archive changed')
    rows = json.loads((anatomy/'rows.json').read_text())
    audit = json.loads((args.dataset.resolve()/'acquisition_audit.json').read_text())
    first = {row['movie_id']: int(row['first_frame_index']) for row in audit['movies']}
    group_names = {int(row['group_index']): row['group'] for row in rows}
    conditions = {int(row['group_index']): row['condition'] for row in rows}
    valid_rows = [row for row in rows if row['eligible']]
    targets = []
    for row in valid_rows:
        group = row['group']
        raw_index = first[group]+int(row['target_time'])
        targets.append(target_mask(args.source.resolve()/f'{group}.tar.gz', group, raw_index))
    target = np.stack(targets)
    valid_indices = np.array([index for index, row in enumerate(rows) if row['eligible']])
    with np.load(anatomy/'features.npz', allow_pickle=False) as data:
        numerical = data['numerical'][valid_indices].astype(float)
        groups = data['group_index'][valid_indices].astype(int)
        image_features = {name: data[name].astype(float) for name in ['anatomy_shape', 'anatomy_edge']}
    if not all(group_names[int(group)] == row['group'] for group, row in zip(groups, valid_rows)):
        raise ValueError('Future target rows and anatomy features are misaligned')
    protocol = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'frozen_before_shape_model_fitting',
        'scope': 'Exploratory repeated movie-held-out development benchmark; future shape is a different endpoint',
        'target': 'Published future ROI wound mask averaged into an 8x8 occupancy grid',
        'predictors': ['causal numerical prefix features', 'prefix-only wound geometry and boundary appearance'],
        'arms': ['numerical', 'anatomy_shape', 'anatomy_edge'],
        'penalties': [0.01, 0.1, 1.0, 10.0], 'image_weights': [0.25, 1.0, 4.0],
        'kernel_scales': [0.5, 2.0], 'seeds': [11, 23, 37, 51, 71],
        'selection': 'Four inner movie-group folds inside each of five outer folds; all transforms and target-shape means refit inside folds',
        'primary_metric': 'Pixel occupancy MAE averaged within acquisition movie, then across movies and repeats',
        'secondary_metric': 'Thresholded 8x8 intersection over union',
        'limits': ['Biological parents unresolved', 'Acquisition movies reused for development',
                   'Published prefix ROIs are required inputs', 'No area-forecasting or independent-confirmation claim'],
        'inputs': {'anatomy_features': sha(anatomy/'features.npz'), 'rows': sha(anatomy/'rows.json'),
                   'acquisition_audit': sha(args.dataset.resolve()/'acquisition_audit.json')},
        'source_archives': preparation['source_archive_sha256'],
    }
    write(output/'protocol.json', protocol)
    snapshot = output/'source_snapshot/ca_jepa'
    snapshot.mkdir(parents=True)
    shutil.copy2(root/'src/ca_jepa/image_residual.py', snapshot/'image_residual.py')
    shutil.copy2(__file__, output/Path(__file__).name)
    study = ShapeStudy(numerical, image_features, target, groups, conditions, protocol)
    summary = study.nested(output)
    artifacts = {str(path.relative_to(output)): sha(path) for path in sorted(output.rglob('*')) if path.is_file()}
    write(output/'receipt.json', {'status': 'completed', 'model_fits': study.count,
          'protocol_sha256': sha(output/'protocol.json'), 'artifacts': artifacts,
          'claim_boundary': summary['interpretation']})
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
