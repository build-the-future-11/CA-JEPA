#!/usr/bin/env python3
"""Freeze and prepare a causal, spatial residual-learning experiment."""
import argparse
import hashlib
import importlib.util
import json
import shutil
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from ca_jepa.data import make_batch
from ca_jepa.distributions import HurdleLogNormalMixture, ensemble_distribution
from ca_jepa.model import CAJEPA, ImageEncoder, ModelConfig
from ca_jepa.preprocessing import Standardizer


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def temporal_features(values, times):
    """Last appearance plus signed early-to-late and least-squares changes."""
    t = np.asarray(times, float)
    centered = t - t.mean()
    slope = centered @ values / max(float(centered @ centered), 1e-8)
    tail = t >= t[-1] - 3
    tc = t[tail] - t[tail].mean()
    late = tc @ values[tail] / max(float(tc @ tc), 1e-8)
    return np.concatenate([values[-1], values[0], values[-1] - values[0],
                           slope * 12, late * 12]).astype(np.float32)


def texture(x):
    mean = F.adaptive_avg_pool2d(x, 8)
    var = (F.adaptive_avg_pool2d(x.square(), 8) - mean.square()).clamp_min(0).sqrt()
    dx = F.pad((x[..., 1:] - x[..., :-1]).abs(), (0, 1, 0, 0))
    dy = F.pad((x[..., 1:, :] - x[..., :-1, :]).abs(), (0, 0, 0, 1))
    edge = F.adaptive_avg_pool2d(dx + dy, 8)
    return torch.cat([mean.flatten(1), var.flatten(1), edge.flatten(1)], 1).numpy()


class ZeroEncoder(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.width = width

    def forward(self, x):
        return x.new_zeros(len(x), self.width)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    old = root / 'results/evolution_20261126'
    data = root / 'data/public/processed_index_256'
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    started = time.monotonic()
    protocol = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'frozen_before_new_model_fitting',
        'scope': 'New exploratory development on previously examined GigaDB acquisitions; no independent confirmation',
        'cutoff': 12, 'future_times': [24, 36], 'clock': 'acquisition_index',
        'motivation': ['Tiny serial gates suppress image and temporal influence',
                       'Spatial global pooling and absolute frame differences discard useful geometry/sign',
                       'Hard numerical hurdle cannot be overridden by images',
                       'NLL-trained model is selected by point MAE; every retained temporal fitting step was gradient-clipped'],
        'mechanisms': ['Direct residual regression on forecast error; no learned multiplicative gate or numerical hurdle',
                       'Frozen external QPI encoder with 4x4 spatial maps and signed causal changes',
                       'Texture/edge spatial maps as a separately retained image candidate',
                       'Matched numerical residual model with identical fitting and tuning procedure'],
        'arms': ['numerical', 'texture', 'qpi_global', 'qpi_spatial'],
        'penalties': [0.01, 0.1, 1.0, 10.0],
        'image_weights': [0.25, 1.0, 4.0], 'kernel_scales': [0.5, 2.0],
        'correction_bound': 0.25,
        'fitting': 'Group-balanced kernel ridge on residuals; all transforms fitted within each training fold; penalty selected by movie-balanced MAE',
        'fixed_split': json.loads((old / 'splits.json').read_text()),
        'fixed_split_selection': 'Train fit+meta (18 movies); choose penalty/kernel/image arm on selection (3 movies); report calibration and historical test only after selection is frozen',
        'fixed_split_anchor': 'Exact five-seed mixture median of the retained bounded numerical model; each original member hash verified',
        'nested_evaluation': 'Five outer folds repeated with seeds11,23,37,51,71; inner four-fold group CV. Select image family and hyperparameters only inside each outer training set. Both horizons stay together.',
        'nested_anchor': 'Causal all-prefix linear least-squares extrapolation, clamped nonnegative; no legacy learned weights in nested CV',
        'nested_comparators': ['linear anchor', 'matched numerical residual kernel', 'selected image residual kernel'],
        'primary_metric': 'Mean absolute error averaged within movie, then across movies; average repeated-fold prediction errors within movie before descriptive bootstrap',
        'interventions': ['Image descriptors replaced with training-fold mean', 'Fixed derangement of image descriptors among evaluation movies', 'Static first-frame descriptors repeated across prefix'],
        'gain_rule': 'Report image-minus-matched-numerical paired errors, harmed movies and descriptive bootstrap; fixed historical test also compared with retained exact numerical mixture. No default promotion based on one favorable metric.',
        'limits': ['No physical-time claim', 'Biological parents unresolved', 'Repeated CV does not add independent units',
                   'New residual heads supply point forecasts, not calibrated predictive intervals',
                   'Frozen QPI feature extraction is one pretraining initialization, not five seed replications'],
        'source_manifest_sha256': sha(data / 'manifest.json'),
        'qpi_encoder_sha256': sha(old / 'microscopy_pretraining/encoder.pt'),
        'prepare_script_sha256': sha(__file__),
    }
    write(out / 'protocol.json', protocol)
    snapshot = out / 'source_snapshot'
    snapshot.mkdir()
    shutil.copytree(root / 'src/ca_jepa', snapshot / 'ca_jepa', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy2(__file__, out / Path(__file__).name)
    spec = importlib.util.spec_from_file_location('window_adapter', root / 'scripts/run_window_equivalent.py')
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    trajectories, data_hash, qualification = adapter.load_verified_window(data, {'cutoff': 12., 'future_times': [24., 36.]})
    write(out / 'data_qualification.json', {'data_sha256': data_hash, 'records': qualification})
    pretrain = torch.load(old / 'microscopy_pretraining/encoder.pt', map_location='cpu', weights_only=True)
    config = json.loads((old / 'microscopy_pretraining/protocol.json').read_text())['model_config']
    encoder = ImageEncoder(ModelConfig(**config))
    encoder.load_state_dict(pretrain['encoder_state'])
    encoder.eval().requires_grad_(False)
    spatial_body = encoder.body[:-3]
    image_features = {name: [] for name in ['texture', 'qpi_global', 'qpi_spatial']}
    static_features = {name: [] for name in image_features}
    numerical, linear, rows = [], [], []
    for i, tr in enumerate(trajectories):
        keep = (tr.times <= 12) & tr.image_mask
        x = torch.from_numpy(tr.images[keep])
        t = tr.times[keep]
        if len(t) < 2:
            raise ValueError('At least two prefix images are required for this image experiment')
        with torch.no_grad():
            maps = torch.cat([spatial_body(part) for part in x.split(4)])
            spatial = F.adaptive_avg_pool2d(maps, 4).flatten(1).numpy()
            global_values = maps.mean((-2, -1)).numpy()
            descriptors = {'texture': texture(x), 'qpi_global': global_values, 'qpi_spatial': spatial}
        for name, values in descriptors.items():
            image_features[name].append(temporal_features(values, t))
            static_features[name].append(temporal_features(np.repeat(values[:1], len(t), 0), t))
        observed = (tr.times <= 12) & tr.target_mask
        nt, y = tr.times[observed].astype(float), tr.target[observed].astype(float)
        slope, intercept = np.polyfit(nt, y, 1)
        late = nt >= nt[-1] - 4
        late_slope = np.polyfit(nt[late], y[late], 1)[0] if late.sum() >= 2 else slope
        history = np.interp(np.arange(13), nt, y)
        for h, future in enumerate([24., 36.]):
            forecast = max(0., slope * future + intercept)
            n = np.r_[history, np.diff(history), tr.metadata, future / 12.,
                      y[-1], slope * 12, late_slope * 12, (late_slope-slope) * 12,
                      forecast, max(0., y[-1]+late_slope*(future-nt[-1])), float(len(nt))/13.]
            numerical.append(n)
            linear.append(forecast)
            match = np.flatnonzero(np.abs(tr.times-future) <= 1e-4)
            eligible = bool(len(match) and tr.target_mask[match[0]])
            rows.append({'group': tr.experiment_id, 'condition': tr.condition, 'group_index': i,
                         'target_time': future, 'eligible': eligible,
                         'target': float(tr.target[match[0]]) if eligible else None})
        print(json.dumps({'feature_movie': i+1, 'total': len(trajectories), 'elapsed_seconds': time.monotonic()-started}), flush=True)
    # The learned numerical anchor is image independent. Replacing only its
    # unused encoder avoids redundant CNN work; retained predictions verify this.
    batch = make_batch(trajectories, 12., [24., 36.])
    members, checks = [], []
    groups = [tr.experiment_id for tr in trajectories]
    for seed in [11, 23, 37, 51, 71]:
        run = old / f'matrix_repaired_v2/bounded_numerical/seed_{seed}'
        receipt = json.loads((run / 'receipt.json').read_text())
        digest = sha(run / 'checkpoint.pt')
        assert digest == receipt['checkpoint_sha256']
        state = torch.load(run / 'checkpoint.pt', map_location='cpu', weights_only=True)
        model = CAJEPA(ModelConfig(**state['model_config']))
        model.load_state_dict(state['model_state'])
        assert model.config.learned_numerical_anchor and model.config.gate_mode == 'numerical'
        model.encoder = ZeroEncoder(model.config.latent_dim)
        model.eval()
        with torch.no_grad():
            output = model(Standardizer(**state['preprocessing']).transform(batch))
        member = HurdleLogNormalMixture(output['mu'].numpy(), output['sigma'].numpy(), output['weights'].numpy(), output['zero_logit'].sigmoid().numpy())
        predicted = member.quantile(.5)
        errors = []
        for role in ['select', 'calibration', 'test']:
            for row in json.loads((run / f'predictions_{role}_clean.json').read_text()):
                errors.append(abs(predicted[groups.index(row['group']), [24., 36.].index(row['target_time'])]-row['prediction']))
        assert max(errors) < 2e-6, max(errors)
        checks.append({'seed': seed, 'checkpoint_sha256': digest, 'max_retained_prediction_error': max(errors)})
        members.append(member)
    teacher = ensemble_distribution(members).quantile(.5).reshape(-1)
    values = {'numerical': np.asarray(numerical), 'linear_anchor': np.asarray(linear), 'teacher_anchor': teacher,
              'target': np.array([r['target'] if r['eligible'] else np.nan for r in rows]),
              'group_index': np.array([r['group_index'] for r in rows]),
              'horizon': np.array([r['target_time'] for r in rows])}
    for name in image_features:
        values[name] = np.stack(image_features[name])
        values[name+'_static'] = np.stack(static_features[name])
    np.savez_compressed(out / 'features.npz', **values)
    write(out / 'rows.json', rows)
    write(out / 'teacher_verification.json', checks)
    steps, diagnostics, closed = [], [], []
    for seed in [11, 23, 37, 51, 71]:
        run = old / f'matrix_repaired_v2/bounded_temporal_ca_jepa/seed_{seed}'
        history_records = json.loads((run / 'history.json').read_text())
        steps.extend(s for epoch in history_records for s in epoch['steps'])
        for role in ['select', 'calibration', 'test']:
            pred = json.loads((run / f'predictions_{role}_clean.json').read_text())
            diagnostics.extend({**r, 'seed': seed, 'role': role} for r in pred if r['eligible'])
            closed.extend({**r, 'seed': seed, 'role': role} for r in pred if r['eligible'] and r['zero_probability'] >= .5 and r['target'] > 0)
    diagnosis = {'fitting_steps': len(steps), 'fraction_gradient_norm_above_clip_one': sum(s['gradient_norm'] > 1 for s in steps)/len(steps),
                 'median_unclipped_gradient_norm': statistics.median(s['gradient_norm'] for s in steps),
                 'median_training_correction_gate': statistics.median(s['mean_correction_gate'] for s in steps),
                 'median_absolute_applied_correction': statistics.median(abs(r['applied_correction']) for r in diagnostics),
                 'maximum_absolute_applied_correction': max(abs(r['applied_correction']) for r in diagnostics),
                 'false_closed_forecasts': closed, 'eligible_forecasts_across_seeds_roles': len(diagnostics),
                 'interpretation': 'Gate suppression and hard closure are observed mechanisms; causal contribution to generalization must be tested by the new models. Small reused data can still limit gains.'}
    write(out / 'diagnosis.json', diagnosis)
    write(out / 'preparation_receipt.json', {'status': 'complete', 'movies': len(trajectories), 'eligible_outcomes': sum(r['eligible'] for r in rows),
          'features_sha256': sha(out / 'features.npz'), 'rows_sha256': sha(out / 'rows.json'), 'protocol_sha256': sha(out / 'protocol.json'),
          'data_sha256': data_hash, 'seconds': time.monotonic()-started,
          'future_images_used_as_predictors': False, 'feature_dimensions': {k: list(v.shape) for k, v in values.items()}})
    print(json.dumps({'status': 'prepared', 'seconds': time.monotonic()-started, 'diagnosis': {k:v for k,v in diagnosis.items() if k != 'false_closed_forecasts'}}), flush=True)


if __name__ == '__main__':
    main()
