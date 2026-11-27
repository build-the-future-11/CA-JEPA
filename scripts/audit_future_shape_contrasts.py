#!/usr/bin/env python3
"""Compute paired movie-level contrasts from the verified shape-control audit."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--control-summary', type=Path,
                        default=Path('results/future_shape_controls_20261127/summary.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source = args.control_summary.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    audit = json.loads(source.read_text())
    if audit.get('status') != 'passed' or audit.get('maximum_absolute_reproduction_error') != 0:
        raise ValueError('Shape-control audit did not pass exact reproduction')
    rng = np.random.default_rng(20261127)
    comparators = ['numerical', 'static_image', 'mean_image', 'shuffled_image']
    contrasts = {}
    for comparator in comparators:
        differences = np.array([values['image']-values[comparator]
                                for values in audit['per_movie_mae'].values()])
        bootstrap = rng.choice(differences, (20000, len(differences)), replace=True).mean(1)
        sign_flip = (rng.choice([-1, 1], (100000, len(differences)))*differences).mean(1)
        contrasts['image_minus_'+comparator] = {
            'mean_difference': float(differences.mean()),
            'sample_sd': float(differences.std(ddof=1)),
            'descriptive_bootstrap_interval95': np.quantile(bootstrap, [.025, .975]).tolist(),
            'paired_sign_flip_pvalue_one_sided': float(
                (1+np.sum(sign_flip <= differences.mean()))/(1+len(sign_flip))),
            'movies_better': int((differences < 0).sum()),
            'movies_worse': int((differences > 0).sum()),
        }
    result = {
        'status': 'passed', 'source_summary_sha256': sha(source), 'movies': len(audit['per_movie_mae']),
        'contrasts': contrasts, 'claim_supported': False,
        'claim_boundary': (
            'Paired acquisition-movie development contrasts on a reused dataset. P-values are diagnostics, not '
            'independent biological confirmation and are not adjusted across secondary controls.'
        ),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
