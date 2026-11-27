#!/usr/bin/env python3
"""Prepare prefix-only wound-shape and boundary-appearance residual features."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import tarfile

import numpy as np
from PIL import Image
from scipy.io import loadmat
from scipy.ndimage import binary_dilation, binary_erosion

from ca_jepa.data import load_trajectories


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def temporal_features(values, times):
    times = np.asarray(times, float)
    centered = times-times.mean()
    slope = centered@values/max(float(centered@centered), 1e-8)
    tail = times >= times[-1]-3
    tail_times = times[tail]-times[tail].mean()
    late = tail_times@values[tail]/max(float(tail_times@tail_times), 1e-8)
    return np.concatenate([values[-1], values[0], values[-1]-values[0], slope*12, late*12]).astype(np.float32)


def pooled(values, size=8):
    height, width = values.shape
    if height % size or width % size:
        raise ValueError('Expected mask/image dimensions divisible by pooling size')
    return values.reshape(size, height//size, size, width//size).mean((1, 3)).ravel()


def descriptors(gap, image):
    gap = gap.astype(bool)
    if gap.all() or not gap.any():
        raise ValueError('Prefix ROI must contain wound and cellular regions')
    eroded = binary_erosion(gap, iterations=2)
    dilated = binary_dilation(gap, iterations=2)
    boundary = dilated ^ eroded
    cellular_boundary = boundary & ~gap
    wound_boundary = boundary & gap
    y, x = np.nonzero(gap)
    dy, dx = np.gradient(image.astype(float))
    gradient = np.hypot(dx, dy)
    shape_scalars = np.array([
        gap.mean(), boundary.mean(), x.mean()/gap.shape[1], y.mean()/gap.shape[0],
        x.std()/gap.shape[1], y.std()/gap.shape[0],
        (x.max()-x.min()+1)/gap.shape[1], (y.max()-y.min()+1)/gap.shape[0],
    ])
    shape = np.r_[pooled(gap.astype(float)), shape_scalars]
    regions = [gap, ~gap, boundary, cellular_boundary, wound_boundary]
    region_stats = []
    for region in regions:
        if region.any():
            region_stats.extend([image[region].mean(), image[region].std(), gradient[region].mean()])
        else:
            region_stats.extend([0., 0., 0.])
    edge = np.r_[shape, pooled(image*gap), pooled(image*(~gap)), region_stats]
    if not np.isfinite(shape).all() or not np.isfinite(edge).all():
        raise ValueError('Nonfinite anatomical descriptor')
    return shape, edge


def roi_prefix(archive_path, group, frame_indices, image_shape):
    wanted = {int(index): f'{group}/ROI/{int(index):03d}_roi.mat' for index in frame_indices}
    masks = {}
    with tarfile.open(archive_path, 'r:gz') as archive:
        members = {member.name: member for member in archive.getmembers() if member.isfile()}
        for index, name in wanted.items():
            if name not in members:
                raise ValueError(f'Missing prefix ROI {name}')
            payload = archive.extractfile(members[name]).read()
            roi = loadmat(io.BytesIO(payload))['ROI']
            if roi.ndim != 2 or not np.isin(roi, [0, 1]).all():
                raise ValueError(f'Invalid binary prefix ROI {name}')
            gap = Image.fromarray((roi == 0).astype(np.uint8)*255).resize(
                (image_shape[1], image_shape[0]), Image.Resampling.NEAREST)
            masks[index] = np.asarray(gap) > 127
    return masks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-study', type=Path, default=Path('results/image_rescue_20261126'))
    parser.add_argument('--source', type=Path, default=Path('data/public/source'))
    parser.add_argument('--dataset', type=Path, default=Path('data/public/processed_index_256'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    base = args.base_study.resolve()
    source = args.source.resolve()
    dataset = args.dataset.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    receipt = json.loads((base/'preparation_receipt.json').read_text())
    if sha(base/'features.npz') != receipt['features_sha256'] or sha(base/'rows.json') != receipt['rows_sha256']:
        raise ValueError('Base image-residual feature binding changed')
    trajectories = {trajectory.experiment_id: trajectory for trajectory in load_trajectories(dataset)}
    acquisition = json.loads((dataset/'acquisition_audit.json').read_text())
    first_indices = {row['movie_id']: int(row['first_frame_index']) for row in acquisition['movies']}
    rows = json.loads((base/'rows.json').read_text())
    groups = {int(row['group_index']): row['group'] for row in rows}
    anatomy_shape, anatomy_edge = [], []
    static_shape, static_edge = [], []
    source_hashes = {}
    for group_index in sorted(groups):
        group = groups[group_index]
        trajectory = trajectories[group]
        observed = (trajectory.times <= 12) & trajectory.image_mask & trajectory.target_mask
        times = trajectory.times[observed]
        indices = times.astype(int)+first_indices[group]
        if len(indices) < 2 or not np.array_equal(times.astype(int).astype(float), times):
            raise ValueError(f'At least two integer-clock prefix image/ROI pairs required for {group}')
        archive = source/f'{group}.tar.gz'
        source_hashes[str(archive.relative_to(root))] = sha(archive)
        masks = roi_prefix(archive, group, indices, trajectory.images.shape[-2:])
        shapes, edges = [], []
        for index, image in zip(indices, trajectory.images[observed, 0]):
            shape, edge = descriptors(masks[int(index)], image)
            shapes.append(shape)
            edges.append(edge)
        shapes, edges = np.stack(shapes), np.stack(edges)
        anatomy_shape.append(temporal_features(shapes, times))
        anatomy_edge.append(temporal_features(edges, times))
        static_shape.append(temporal_features(np.repeat(shapes[:1], len(shapes), axis=0), times))
        static_edge.append(temporal_features(np.repeat(edges[:1], len(edges), axis=0), times))
        print(json.dumps({'prepared_group': group, 'group_index': group_index, 'prefix_pairs': len(indices)}), flush=True)

    protocol = json.loads((base/'protocol.json').read_text())
    protocol.update({
        'status': 'frozen_before_anatomy_model_fitting',
        'scope': 'Exploratory development on reused GigaDB acquisitions; no independent confirmation',
        'arms': ['numerical', 'anatomy_shape', 'anatomy_edge'],
        'mechanisms': [
            'Prefix-only published wound ROI geometry at the same times used by observed numerical history',
            'Coarse wound shape, boundary extent, centroid/spread and boundary-region raw-image intensity/gradient summaries',
            'Matched numerical residual kernel with identical nested tuning and correction bound',
        ],
        'interventions': ['Training-fold mean anatomical descriptor', 'Donor-movie descriptor shuffling',
                          'First-prefix-frame anatomy repeated across time'],
        'anatomy_availability': (
            'Uses published prefix ROI masks already needed to observe numerical wound-area history; '
            'does not assume future masks or automated segmentation.'
        ),
        'limits': [
            'Movie IDs remain development units with unresolved biological parentage.',
            'Manual/published prefix ROIs may not be available in an image-only deployment.',
            'Wound-area history and ROI geometry are related measurements; gains would not isolate raw-image information.',
            'No physical-time, external-laboratory or confirmation claim.',
        ],
        'base_protocol_sha256': sha(base/'protocol.json'),
        'raw_archive_sha256': source_hashes,
        'prepare_script_sha256': sha(__file__),
    })
    write(output/'protocol.json', protocol)
    shutil.copy2(base/'rows.json', output/'rows.json')
    with np.load(base/'features.npz', allow_pickle=False) as original:
        values = {key: original[key] for key in original.files
                  if key in {'numerical', 'linear_anchor', 'teacher_anchor', 'target', 'group_index', 'horizon'}}
    values.update({
        'anatomy_shape': np.stack(anatomy_shape),
        'anatomy_shape_static': np.stack(static_shape),
        'anatomy_edge': np.stack(anatomy_edge),
        'anatomy_edge_static': np.stack(static_edge),
    })
    np.savez_compressed(output/'features.npz', **values)
    snapshot = output/'source_snapshot/ca_jepa'
    snapshot.mkdir(parents=True)
    shutil.copy2(root/'src/ca_jepa/image_residual.py', snapshot/'image_residual.py')
    shutil.copy2(__file__, output/Path(__file__).name)
    write(output/'preparation_receipt.json', {
        'status': 'complete', 'groups': len(groups), 'future_masks_used': False,
        'features_sha256': sha(output/'features.npz'), 'rows_sha256': sha(output/'rows.json'),
        'protocol_sha256': sha(output/'protocol.json'), 'source_archive_sha256': source_hashes,
        'feature_dimensions': {key: list(value.shape) for key, value in values.items()},
        'claim_boundary': 'Prefix-ROI anatomy development features; not independent confirmation or raw-image-only inference.',
    })


if __name__ == '__main__':
    main()
