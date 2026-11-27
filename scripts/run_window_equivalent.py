#!/usr/bin/env python3
"""Run a frozen suite with verified, tensor-identical temporal window projection.

All raw files and the original complete trajectory-content digest are verified.
Only records unused by the declared make_batch window are discarded in memory.
The frozen ca_jepa implementation, configuration and raw dataset stay unchanged.
"""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
import torch
import yaml

from ca_jepa.cli import source_digest
from ca_jepa.data import Trajectory, make_batch, assert_disjoint_groups
from ca_jepa.training import train_run, json_write


IDENTITY = ('experiment_id', 'specimen_id', 'field_id', 'condition', 'source')
ARRAYS = ('times', 'images', 'target', 'target_mask', 'image_mask', 'metadata', 'count', 'count_mask')


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def add_array(h, value):
    array = np.ascontiguousarray(value)
    h.update(str(array.dtype).encode())
    h.update(str(array.shape).encode())
    h.update(memoryview(array).cast('B'))


def batch_digest(batch):
    h = hashlib.sha256()
    for key in sorted(batch):
        h.update(key.encode())
        value = batch[key]
        if torch.is_tensor(value):
            add_array(h, value.cpu().numpy())
        else:
            h.update(json.dumps(value, sort_keys=True).encode())
    return h.hexdigest()


def load_verified_window(directory, config):
    directory = Path(directory).resolve()
    manifest = json.loads((directory / 'manifest.json').read_text())
    raw_digest = hashlib.sha256()
    records, projected = [], {}
    indexed = list(enumerate(manifest['records']))
    ordered = sorted(indexed, key=lambda item: tuple(item[1][k] for k in IDENTITY[:3]))
    for original_index, record in ordered:
        path = (directory / record['file']).resolve()
        if not path.is_relative_to(directory) or file_hash(path) != record['sha256']:
            raise ValueError('Raw trajectory path or checksum mismatch')
        with np.load(path, allow_pickle=False) as archive:
            raw = Trajectory(**{k: record[k] for k in IDENTITY},
                             **{k: archive[k] for k in archive.files}).validate()
        for key in IDENTITY:
            raw_digest.update(key.encode())
            raw_digest.update(str(getattr(raw, key)).encode())
        for key in ARRAYS:
            raw_digest.update(key.encode())
            value = getattr(raw, key)
            if value is not None:
                add_array(raw_digest, value)
        cutoff, future = config['cutoff'], config['future_times']
        keep = raw.times <= cutoff
        for time in future:
            keep |= np.abs(raw.times - time) <= 1e-4
        indices = np.flatnonzero(keep)
        fields = {key: getattr(raw, key)[indices].copy() for key in ARRAYS
                  if key != 'metadata' and getattr(raw, key) is not None}
        small = replace(raw, **fields).validate()
        before = make_batch([raw], cutoff, future)
        after = make_batch([small], cutoff, future)
        if set(before) != set(after):
            raise AssertionError('Window projection changed batch keys')
        for key in before:
            equal = torch.equal(before[key], after[key]) if torch.is_tensor(before[key]) else before[key] == after[key]
            if not equal:
                raise AssertionError(f'Window projection changed {record["file"]}/{key}')
        raw_batch_hash, projected_batch_hash = batch_digest(before), batch_digest(after)
        if raw_batch_hash != projected_batch_hash:
            raise AssertionError('Window batch byte digest differs')
        records.append({'file': record['file'], 'raw_file_sha256': record['sha256'],
                        'raw_frames': len(raw.times), 'retained_frames': len(small.times),
                        'raw_image_bytes': raw.images.nbytes, 'retained_image_bytes': small.images.nbytes,
                        'batch_sha256': raw_batch_hash, 'status': 'bitwise_equal'})
        projected[original_index] = small
        del raw, before, after
    return [projected[i] for i in range(len(indexed))], raw_digest.hexdigest(), records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--methods', nargs='+', required=True)
    parser.add_argument('--seeds', nargs='+', type=int)
    parser.add_argument('--qualify-only', action='store_true')
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text())
    protocol_path = args.output / 'protocol.json'
    protocol = json.loads(protocol_path.read_text())
    if protocol['config'] != config or protocol['source_sha256'] != source_digest():
        raise ValueError('Frozen source/configuration mismatch')
    if not set(args.methods) <= set(config['methods']) or len(set(args.methods)) != len(args.methods):
        raise ValueError('Invalid method subset')
    seeds = args.seeds or config['seeds']
    if not set(seeds) <= set(config['seeds']) or len(set(seeds)) != len(seeds):
        raise ValueError('Invalid seed subset')
    torch.set_num_threads(1)
    trajectories, digest, records = load_verified_window(args.dataset, config)
    if digest != protocol['dataset_content_sha256']:
        raise ValueError('Complete original trajectory digest mismatch')
    splits = protocol['splits']
    assert_disjoint_groups(splits)
    if {tr.experiment_id for tr in trajectories} != set().union(*map(set, splits.values())):
        raise ValueError('Group partition mismatch')
    qualification = {'status': 'bitwise_equal_all_trajectory_batches', 'source_sha256': source_digest(),
                     'script_sha256': file_hash(__file__), 'raw_dataset_content_sha256': digest,
                     'cutoff': config['cutoff'], 'future_times': config['future_times'],
                     'raw_image_bytes': sum(x['raw_image_bytes'] for x in records),
                     'retained_image_bytes': sum(x['retained_image_bytes'] for x in records), 'records': records,
                     'proof_scope': 'Each complete predictor/target batch, including future images, masks, counts, times and hierarchy, is byte-identical. Prefix lengths/order are unchanged, so batch stacking/padding and subsequent deterministic transformations are unchanged. Raw data and frozen training code are untouched.'}
    qual_path = args.output / 'window_equivalence.json'
    if qual_path.exists() and json.loads(qual_path.read_text()) != qualification:
        raise RuntimeError('Existing runtime qualification differs; preserve it and inspect')
    if not qual_path.exists():
        json_write(qual_path, qualification)
    binding = {'script_sha256': qualification['script_sha256'], 'qualification_sha256': file_hash(qual_path),
               'raw_dataset_content_sha256': digest, 'status': qualification['status']}
    print(json.dumps({k: v for k, v in qualification.items() if k not in ('records', 'proof_scope')}, indent=2), flush=True)
    if args.qualify_only:
        return
    failures = []
    for method in args.methods:
        for seed in seeds:
            folder = args.output / method / f'seed_{seed}'
            receipt_path = folder / 'receipt.json'
            if receipt_path.exists():
                receipt = json.loads(receipt_path.read_text())
                if receipt.get('status') != 'completed' or receipt['checkpoint_sha256'] != file_hash(folder / 'checkpoint.pt'):
                    raise ValueError('Existing completed artifact differs')
                continue
            if (folder / 'failure.json').exists():
                failures.append(str(folder))
                continue
            print(f'START {method} seed={seed}', flush=True)
            try:
                result = train_run(trajectories, splits, config, method, seed, folder)
                result.update(source_sha256=source_digest(), dataset_content_sha256=digest,
                              protocol_sha256=file_hash(protocol_path), runtime_projection=binding)
                json_write(receipt_path, result)
                print(f'DONE {method} seed={seed} seconds={result["training_and_evaluation_seconds"]:.1f}', flush=True)
            except Exception as error:
                traceback.print_exc()
                json_write(folder / 'failure.json', {'method': method, 'seed': seed,
                           'type': type(error).__name__, 'error': str(error), 'runtime_projection': binding})
                failures.append(str(folder))
    if failures:
        raise RuntimeError(f'Failed runs retained: {failures}')


if __name__ == '__main__':
    main()
