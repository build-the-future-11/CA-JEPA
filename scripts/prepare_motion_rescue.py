#!/usr/bin/env python3
"""Causal sliding-window and optical-flow preparation, without heldout fitting."""
import argparse
import json
import shutil
import time
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import skimage
import torch
from skimage.registration import optical_flow_ilk
from torch.nn import functional as F

from ca_jepa.data import Trajectory, make_batch
from ca_jepa.distributions import HurdleLogNormalMixture, ensemble_distribution
from ca_jepa.model import CAJEPA, ImageEncoder, ModelConfig
from ca_jepa.preprocessing import Standardizer
from prepare_image_rescue import ZeroEncoder, sha, temporal_features, write


def flow_descriptor(first, last, dt):
    flow = optical_flow_ilk(first, last, radius=5, num_warp=5, gaussian=True, prefilter=True)
    raw = flow.copy()
    # Remove a robust whole-field translation before summarizing local motion.
    flow -= np.median(flow.reshape(2, -1), axis=1)[:, None, None]
    flow /= max(float(dt), 1.)
    pooled = F.adaptive_avg_pool2d(torch.from_numpy(flow)[None], 4).numpy().ravel()
    speed = np.sqrt((flow**2).sum(0))
    divergence = np.gradient(flow[0], axis=0)+np.gradient(flow[1], axis=1)
    yy, xx = np.indices(speed.shape)
    inward_x = flow[1]*np.sign(speed.shape[1]/2-xx)
    inward_y = flow[0]*np.sign(speed.shape[0]/2-yy)
    summaries = [np.quantile(a, [.1, .25, .5, .75, .9]) for a in [speed, divergence, inward_x, inward_y]]
    return np.r_[pooled, *summaries, np.median(raw.reshape(2, -1), axis=1)/max(float(dt), 1.)].astype(np.float32)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    old = root/'results/evolution_20261126'
    previous = root/'results/image_rescue_20261126'
    data = root/'data/public/processed_index_256'
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    started = time.monotonic()
    protocol = {'utc': datetime.now(timezone.utc).isoformat(), 'status': 'frozen_before_training',
                'stage': 'Post-hoc second development experiment after first spatial kernel results were examined; no confirmatory claim',
                'previous_summary_sha256': sha(previous/'nested/summary.json'),
                'question': 'Can causal sliding-window supervision and explicit local motion improve image residual forecasts?',
                'window_starts': list(range(0, 49, 6)), 'prefix_length': 12,
                'target_offsets': [24, 36], 'normalization': 'Divide each window by its first available prefix area; exclude starts below .05; evaluation start0 only',
                'clock': 'acquisition_index', 'motion': 'iLK radius5 num_warp5 Gaussian/prefilter at96px; subtract spatial-median stage translation; last two adjacent available pairs and their difference',
                'motion_limit': 'Estimated image displacement descriptors, not validated cell tracks or physical migration velocity',
                'motion_reference': 'https://scikit-image.org/docs/stable/api/skimage.registration.html#skimage.registration.optical_flow_ilk',
                'image_features': 'Frozen QPI encoder4x4 maps; latest,first,signed change,global and late slopes; training-only PCA16 plus motion descriptors',
                'models': ['numerical_residual_mlp', 'motion_image_residual_mlp'],
                'architecture': 'Numerical MLP32x32; image model adds image MLP32x32 then fusion32; output .25*tanh residual added to immutable anchor, then nonnegative clipping',
                'training': {'epochs': 400, 'minimum_selection_epoch': 20, 'patience': 60, 'learning_rate': .001,
                             'weight_decay': .001, 'loss': 'Movie-balanced smoothL1 beta.02', 'gradient_clip': 5.,
                             'batches': 'Full training-window batch; each movie total weight equal'},
                'fixed_split': json.loads((old/'splits.json').read_text()),
                'fixed_seeds': [11,23,37,51,71], 'fixed_anchor': 'Retained bounded numerical exact five-seed mixture, applied to normalized causal windows; original start0 predictions verified',
                'selection': 'Original select movies, start0 only; minimum20epochs and patience60. No test-based checkpoint/seed selection; report mean seed error and arithmetic ensemble separately',
                'nested': {'outer_folds': 5, 'partition_seed': 20261126, 'seeds': [11,23,37],
                           'inner_selection': 'One fixed quarter of outer-training movies selected by grouped stratified partition; other movies supply training windows',
                           'anchor': 'All-prefix causal linear extrapolation; no old trained checkpoint used in nested fitting or prediction'},
                'interventions': ['training-mean image features', 'donor shuffled image features', 'first frame repeated and zero optical flow'],
                'limits': ['Repeated windows are not independent movies', 'Historical outcomes already examined',
                           'Point regression has no calibrated predictive intervals', 'No physical clock or biological parent confirmation'],
                'source_manifest_sha256': sha(data/'manifest.json'), 'qpi_encoder_sha256': sha(old/'microscopy_pretraining/encoder.pt'),
                'skimage_version': skimage.__version__, 'prepare_source_sha256': sha(__file__)}
    write(out/'protocol.json', protocol)
    shutil.copy2(__file__, out/Path(__file__).name)
    shutil.copy2(root/'scripts/prepare_image_rescue.py', out/'prepare_image_rescue.py')
    shutil.copytree(root/'src/ca_jepa', out/'source_snapshot/ca_jepa', ignore=shutil.ignore_patterns('__pycache__'))
    encoder = ImageEncoder(ModelConfig(**json.loads((old/'microscopy_pretraining/protocol.json').read_text())['model_config']))
    encoder.load_state_dict(torch.load(old/'microscopy_pretraining/encoder.pt', map_location='cpu', weights_only=True)['encoder_state'])
    encoder.eval().requires_grad_(False)
    body = encoder.body[:-3]
    records = json.loads((data/'manifest.json').read_text())['records']
    rows, windows, nf, lf, qpi, qpi_static, motion, flows_audit = [], [], [], [], [], [], [], []
    for gi, record in enumerate(records):
        path = data/record['file']
        assert sha(path) == record['sha256']
        with np.load(path, allow_pickle=False) as a:
            tr = Trajectory(**{k: record[k] for k in ['experiment_id','specimen_id','field_id','condition','source']}, **{k:a[k] for k in a.files}).validate()
        keep = (tr.times <= 60) & tr.image_mask
        it, images = tr.times[keep], torch.from_numpy(tr.images[keep])
        with torch.no_grad():
            maps = torch.cat([body(x) for x in images.split(4)])
            embedded = F.adaptive_avg_pool2d(maps, 4).flatten(1).numpy()
            small = F.interpolate(images, size=(96,96), mode='bilinear', align_corners=False)[:,0].numpy()
        for start in range(0,49,6):
            ix = (it >= start) & (it <= start+12)
            observed = (tr.times >= start) & (tr.times <= start+12) & tr.target_mask
            nt, y = tr.times[observed]-start, tr.target[observed]
            if ix.sum() < 3 or len(y) < 3 or y[0] < .05 or nt[-1] < 10:
                continue
            future = [np.flatnonzero(np.abs(tr.times-start-t) < 1e-4) for t in [24,36]]
            eligible = [bool(len(m) and tr.target_mask[m[0]]) for m in future]
            if start != 0 and not any(eligible):
                continue
            base = float(y[0])
            y = y/base
            indices = np.flatnonzero(ix)
            v = embedded[ix]
            ts = it[ix]-start
            flow1 = flow_descriptor(small[indices[-3]], small[indices[-2]], ts[-2]-ts[-3])
            flow2 = flow_descriptor(small[indices[-2]], small[indices[-1]], ts[-1]-ts[-2])
            motion.append(np.r_[flow1, flow2, flow2-flow1])
            qpi.append(temporal_features(v, ts))
            qpi_static.append(temporal_features(np.repeat(v[:1], len(v), 0), ts))
            wid = len(windows)
            # The teacher consumes only numerical history/metadata. Tiny zero
            # image placeholders preserve all availability/time fields.
            take = (tr.times >= start) & (tr.times <= start+36)
            arrays = dict(times=(tr.times[take]-start).copy(), images=np.zeros((take.sum(),1,2,2),np.float32),
                          target=(tr.target[take]/base).copy(), target_mask=tr.target_mask[take].copy(),
                          image_mask=tr.image_mask[take].copy(), count=None, count_mask=None)
            windows.append(replace(tr, **arrays))
            slope, intercept = np.polyfit(nt, y, 1)
            late = nt >= nt[-1]-4
            late_slope = np.polyfit(nt[late], y[late], 1)[0] if late.sum() >= 2 else slope
            hist = np.interp(np.arange(13), nt, y)
            for h, future_time in enumerate([24.,36.]):
                forecast = max(0., slope*future_time+intercept)
                nf.append(np.r_[hist,np.diff(hist),tr.metadata,future_time/12.,y[-1],slope*12,late_slope*12,
                                (late_slope-slope)*12,forecast,max(0.,y[-1]+late_slope*(future_time-nt[-1])),len(nt)/13.])
                lf.append(forecast)
                rows.append({'group': tr.experiment_id, 'group_index': gi, 'condition': tr.condition,
                             'window_id': wid, 'window_start': start, 'base_area': base,
                             'target_time': future_time, 'eligible': eligible[h],
                             'target': float(tr.target[future[h][0]]/base) if eligible[h] else None})
            flows_audit.append({'group': tr.experiment_id, 'window_start': start, 'prefix_image_times': ts.tolist(),
                                'motion_pair_times': ts[-3:].tolist(), 'max_abs_descriptor': float(np.max(np.abs(motion[-1])))})
        print(json.dumps({'movie': gi+1, 'windows': len(windows), 'seconds': time.monotonic()-started}), flush=True)
    batch = make_batch(windows, 12., [24.,36.])
    members = []
    for seed in [11,23,37,51,71]:
        run = old/f'matrix_repaired_v2/bounded_numerical/seed_{seed}'
        assert sha(run/'checkpoint.pt') == json.loads((run/'receipt.json').read_text())['checkpoint_sha256']
        cp = torch.load(run/'checkpoint.pt',map_location='cpu',weights_only=True)
        model = CAJEPA(ModelConfig(**cp['model_config']))
        model.load_state_dict(cp['model_state'])
        model.encoder = ZeroEncoder(model.config.latent_dim)
        model.eval()
        with torch.no_grad():
            pred = model(Standardizer(**cp['preprocessing']).transform(batch))
        members.append(HurdleLogNormalMixture(pred['mu'].numpy(),pred['sigma'].numpy(),pred['weights'].numpy(),pred['zero_logit'].sigmoid().numpy()))
    teacher = ensemble_distribution(members).quantile(.5).reshape(-1)
    old_rows = json.loads((previous/'rows.json').read_text())
    with np.load(previous/'features.npz') as f:
        old_teacher = f['teacher_anchor']
    old_lookup = {(r['group'],r['target_time']):p for r,p in zip(old_rows,old_teacher)}
    parity = max(abs(teacher[i]-old_lookup[(r['group'],r['target_time'])]) for i,r in enumerate(rows) if r['window_start'] == 0)
    assert parity < 2e-6, parity
    values = {'numerical': np.array(nf),'linear_anchor':np.array(lf),'teacher_anchor':teacher,
              'target':np.array([r['target'] if r['eligible'] else np.nan for r in rows]),
              'group_index':np.array([r['group_index'] for r in rows]),'window_id':np.array([r['window_id'] for r in rows]),
              'window_start':np.array([r['window_start'] for r in rows]), 'qpi':np.stack(qpi),
              'qpi_static':np.stack(qpi_static),'motion':np.stack(motion)}
    np.savez_compressed(out/'features.npz',**values)
    write(out/'rows.json',rows)
    write(out/'flow_audit.json',flows_audit)
    write(out/'preparation_receipt.json',{'status':'complete','windows':len(windows),
          'eligible_window_outcomes':sum(r['eligible'] for r in rows),'original_teacher_max_error':parity,
          'features_sha256':sha(out/'features.npz'),'rows_sha256':sha(out/'rows.json'),'protocol_sha256':sha(out/'protocol.json'),
          'seconds':time.monotonic()-started,'predictor_clock_check':'Every image and numerical observation is within its own issued prefix; group splitting precedes training-window selection'})
    print(json.dumps({'status':'prepared','windows':len(windows),'seconds':time.monotonic()-started}),flush=True)


if __name__ == '__main__':
    main()
