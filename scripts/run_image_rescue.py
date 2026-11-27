#!/usr/bin/env python3
"""Execute frozen fixed-split and repeated nested image-residual comparisons."""
import argparse
import hashlib
import itertools
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ca_jepa.image_residual import ResidualKernel, group_mae


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n')


def folds(groups, conditions, n, seed):
    rng = np.random.default_rng(seed)
    unique = np.unique(groups)
    out = [[] for _ in range(n)]
    cursor = 0
    for condition in sorted({conditions[g] for g in unique}):
        selected = np.array([g for g in unique if conditions[g] == condition])
        rng.shuffle(selected)
        for g in selected:
            out[cursor % n].append(int(g))
            cursor += 1
    return [np.isin(groups, part) for part in out]


def contrast(target, first, second, groups, repetitions=20000):
    deltas = {str(g): float(np.abs(first[groups == g]-target[groups == g]).mean()
                            - np.abs(second[groups == g]-target[groups == g]).mean())
              for g in np.unique(groups)}
    values = np.array(list(deltas.values()))
    boot = np.random.default_rng(20261126).choice(values, (repetitions, len(values))).mean(1)
    return {'mean_difference': float(values.mean()), 'descriptive_interval95': np.quantile(boot, [.025, .975]).tolist(),
            'movies_harmed': int((values > 0).sum()), 'movies': len(values),
            'worst_movie_regret': float(values.max()), 'movie_differences': deltas}


class Experiment:
    def __init__(self, root):
        self.root = root
        self.protocol = json.loads((root/'protocol.json').read_text())
        prep = json.loads((root/'preparation_receipt.json').read_text())
        assert sha(root/'features.npz') == prep['features_sha256']
        assert sha(root/'rows.json') == prep['rows_sha256']
        assert sha(root/'protocol.json') == prep['protocol_sha256']
        self.rows = json.loads((root/'rows.json').read_text())
        with np.load(root/'features.npz') as f:
            self.features = {k: f[k] for k in f.files}
        self.groups = self.features['group_index']
        self.target = self.features['target']
        self.valid = np.isfinite(self.target)
        self.xn = self.features['numerical']
        self.conditions = {r['group_index']: r['condition'] for r in self.rows}
        self.group_names = {r['group_index']: r['group'] for r in self.rows}
        self.count = 0
        self.grid = {}
        self.image_arms = [arm for arm in self.protocol['arms'] if arm != 'numerical']
        if not self.image_arms:
            raise ValueError('At least one declared image arm is required')
        for arm in self.protocol['arms']:
            weights = [0.] if arm == 'numerical' else self.protocol['image_weights']
            self.grid[arm] = [dict(arm=arm, penalty=p, image_weight=w, scale=s)
                              for p, w, s in itertools.product(self.protocol['penalties'], weights, self.protocol['kernel_scales'])]

    def images(self, arm):
        if arm == 'numerical':
            return np.zeros((len(self.groups), 1))
        return self.features[arm][self.groups].astype(float)

    def tune(self, train, validation_splits, anchor, arms):
        # Each split supplies disjoint row masks in global coordinates. Mean and
        # scale are refitted inside every inner fold, including image transforms.
        scores = []
        for arm in arms:
            xi = self.images(arm)
            cache = {}
            for fold, (fit, valid) in enumerate(validation_splits):
                assert not set(self.groups[fit]) & set(self.groups[valid])
                for scale in self.protocol['kernel_scales']:
                    base = ResidualKernel(image_weight=0. if arm == 'numerical' else 1., scale=scale)
                    base.prepare(self.xn[fit], xi[fit])
                    cache[(fold, scale)] = (base.parts(self.xn[fit], xi[fit]), base.parts(self.xn[valid], xi[valid]))
            for candidate in self.grid[arm]:
                predictions, targets, group_ids = [], [], []
                for fold, (fit, valid) in enumerate(validation_splits):
                    model = ResidualKernel(**{k: v for k, v in candidate.items() if k != 'arm'})
                    fit_parts, valid_parts = cache[(fold, candidate['scale'])]
                    model.fit_parts(*fit_parts, self.target[fit], anchor[fit], self.groups[fit])
                    predictions.extend(model.predict_parts(*valid_parts, anchor[valid]))
                    targets.extend(self.target[valid])
                    group_ids.extend(self.groups[valid])
                    self.count += 1
                score = group_mae(np.array(targets), np.array(predictions), np.array(group_ids))
                scores.append({**candidate, 'validation_mae': score})
        # Stable declared enumeration breaks exact ties, never held-out scores.
        best = min(scores, key=lambda r: r['validation_mae'])
        arm = best['arm']
        model = ResidualKernel(**{k: best[k] for k in ['penalty', 'image_weight', 'scale']})
        xi = self.images(arm)
        model.fit(self.xn[train], xi[train], self.target[train], anchor[train], self.groups[train])
        self.count += 1
        return model, best, scores

    def predictions(self, model, choice, test, anchor):
        arm = choice['arm']
        xi = self.images(arm)
        clean = model.predict(self.xn[test], xi[test], anchor[test])
        out = {'clean': clean}
        if arm != 'numerical':
            out['image_mean'] = model.predict(self.xn[test], np.broadcast_to(model.i_mean, xi[test].shape), anchor[test])
            unique = np.unique(self.groups[test])
            donor = dict(zip(unique, np.roll(unique, 1)))
            shuffled = self.features[arm][[donor[g] for g in self.groups[test]]].astype(float)
            out['image_shuffled'] = model.predict(self.xn[test], shuffled, anchor[test])
            out['first_frame_repeated'] = model.predict(self.xn[test], self.features[arm+'_static'][self.groups[test]], anchor[test])
        return out

    def fixed(self):
        folder = self.root/'fixed_split'
        folder.mkdir()
        splits = self.protocol['fixed_split']
        def mask(names):
            return np.array([r['group'] in names for r in self.rows]) & self.valid
        train = mask(splits['fit']+splits['meta'])
        select = mask(splits['select'])
        anchor = self.features['teacher_anchor']
        models = {}
        choices = {}
        for role, arms in [('numerical', ['numerical']), ('image', self.image_arms)]:
            model, best, scores = self.tune(train, [(train, select)], anchor, arms)
            model.save(folder/f'{role}.npz')
            models[role] = model
            choices[role] = best
            write(folder/f'{role}_selection_search.json', scores)
        write(folder/'selection_frozen.json', {'utc': datetime.now(timezone.utc).isoformat(), 'choices': choices,
              'test_used_for_selection': False, 'train_movies': sorted(set(self.groups[train].tolist())),
              'selection_movies': sorted(set(self.groups[select].tolist())),
              'checkpoint_sha256': {r: sha(folder/f'{r}.npz') for r in models}})
        result = {'choices': choices, 'roles': {}}
        all_rows = []
        for split in ['select', 'calibration', 'test']:
            test = mask(splits[split])
            preds = {'retained_numerical_mixture': anchor[test]}
            for role, model in models.items():
                for condition, values in self.predictions(model, choices[role], test, anchor).items():
                    preds[role+'_'+condition] = values
            metrics = {name: group_mae(self.target[test], val, self.groups[test]) for name, val in preds.items()}
            result['roles'][split] = {'movie_mae': metrics,
                'image_minus_retained_numerical': contrast(self.target[test], preds['image_clean'], anchor[test], self.groups[test]),
                'image_minus_matched_numerical': contrast(self.target[test], preds['image_clean'], preds['numerical_clean'], self.groups[test])}
            for name, values in preds.items():
                all_rows.extend({**self.rows[j], 'role': split, 'method': name, 'prediction': float(p)} for j, p in zip(np.flatnonzero(test), values))
        write(folder/'predictions.json', all_rows)
        write(folder/'summary.json', result)
        print(json.dumps({'phase': 'fixed_complete', 'choices': choices, 'test': result['roles']['test']['movie_mae']}), flush=True)

    def nested(self):
        folder = self.root/'nested'
        folder.mkdir()
        anchor = self.features['linear_anchor']
        all_rows = []
        fold_records = []
        for seed in [11, 23, 37, 51, 71]:
            outer_folds = folds(self.groups[self.valid], self.conditions, 5, seed)
            indices = np.flatnonzero(self.valid)
            for f, relative_test in enumerate(outer_folds):
                test = np.zeros(len(self.rows), bool)
                test[indices[relative_test]] = True
                train = self.valid & ~test
                inner = folds(self.groups[train], self.conditions, 4, seed+f+2026)
                train_indices = np.flatnonzero(train)
                validation_splits = []
                for v in inner:
                    iv = np.zeros(len(self.rows), bool)
                    iv[train_indices[v]] = True
                    validation_splits.append((train & ~iv, iv))
                record = {'seed': seed, 'fold': f, 'heldout_groups': sorted(set(self.groups[test].tolist())), 'choices': {}}
                preds = {'linear_anchor': anchor[test]}
                for role, arms in [('numerical', ['numerical']), ('image', self.image_arms)]:
                    model, best, scores = self.tune(train, validation_splits, anchor, arms)
                    model.save(folder/f'{role}_{seed}_{f}.npz')
                    write(folder/f'{role}_{seed}_{f}_search.json', scores)
                    record['choices'][role] = best
                    for condition, values in self.predictions(model, best, test, anchor).items():
                        preds[role+'_'+condition] = values
                for name, values in preds.items():
                    all_rows.extend({**self.rows[j], 'repeat_seed': seed, 'fold': f, 'method': name, 'prediction': float(p)} for j, p in zip(np.flatnonzero(test), values))
                fold_records.append(record)
                write(folder/'progress.json', {'completed_outer_folds': len(fold_records), 'required_outer_folds': 25, 'model_fits': self.count})
                print(json.dumps({'phase': 'nested', 'outer_folds': len(fold_records), 'model_fits': self.count, 'choices': record['choices']}), flush=True)
        methods = sorted({r['method'] for r in all_rows})
        movie_errors = {name: {group: float(np.mean([abs(r['prediction']-r['target']) for r in all_rows if r['method'] == name and r['group'] == group]))
                               for group in sorted({r['group'] for r in all_rows})} for name in methods}
        names = sorted(movie_errors['image_clean'])
        numerical = np.array([movie_errors['numerical_clean'][g] for g in names])
        image = np.array([movie_errors['image_clean'][g] for g in names])
        result = {'status': 'complete', 'outer_folds': 25, 'repeats': 5, 'movies': len(names),
                  'movie_mae': {name: float(np.mean(list(values.values()))) for name, values in movie_errors.items()},
                  'per_movie_mae': movie_errors,
                  'image_minus_matched_numerical': contrast(np.zeros(len(names)), image, numerical, np.array(names)),
                  'interpretation': 'Repeated nested acquisition CV on reused development data. Bootstrap averages errors within movies first; no new biological units or refitting uncertainty.'}
        write(folder/'folds.json', fold_records)
        write(folder/'predictions.json', all_rows)
        write(folder/'summary.json', result)
        print(json.dumps({'phase': 'nested_complete', 'result': result['movie_mae']}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    started = time.monotonic()
    root = args.root.resolve()
    assert not (root/'fit_started.json').exists(), 'Immutable fit output already exists'
    code_root = Path(__file__).resolve().parents[1]
    shutil.copy2(__file__, root/Path(__file__).name)
    shutil.copy2(code_root/'src/ca_jepa/image_residual.py', root/'source_snapshot/ca_jepa/image_residual.py')
    write(root/'fit_started.json', {'utc': datetime.now(timezone.utc).isoformat(), 'runner_sha256': sha(__file__),
          'model_source_sha256': sha(code_root/'src/ca_jepa/image_residual.py'), 'protocol_sha256': sha(root/'protocol.json')})
    study = Experiment(root)
    study.fixed()
    study.nested()
    write(root/'receipt.json', {'status': 'completed', 'model_fits': study.count,
          'selected_models_retained': 52, 'seconds': time.monotonic()-started,
          'protocol_sha256': sha(root/'protocol.json'), 'features_sha256': sha(root/'features.npz'),
          'scientific_scope': 'Exploratory development; fixed historical split plus repeated nested acquisition CV',
          'artifact_sha256': {str(p.relative_to(root)): sha(p) for p in sorted(root.rglob('*')) if p.is_file() and p.suffix in ['.json', '.npz', '.py']}})
    print(json.dumps({'status': 'completed', 'model_fits': study.count, 'seconds': time.monotonic()-started}), flush=True)


if __name__ == '__main__':
    main()
