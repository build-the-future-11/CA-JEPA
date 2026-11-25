#!/usr/bin/env python3
"""Compare independently issued checkpoint forecasts with retained test forecasts."""
from pathlib import Path
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
directory = ROOT / 'results/continuation_20261119'
issued = directory / 'inference_v3_predictions.json'
metadata = directory / 'inference_v3_predictions_metadata.json'
reference = ROOT / 'results/public_256_residual_v3/residual_ca_jepa/seed_11/predictions_test_clean.json'
receipt = reference.parent / 'receipt.json'
load = lambda path: json.loads(path.read_text())
key = lambda row: tuple(row[k] for k in ('group', 'specimen', 'field', 'cutoff', 'target_time'))
original = {key(row): row for row in load(reference)}
new = load(issued)
meta, training = load(metadata), load(receipt)
assert meta['source_sha256'] == training['source_sha256']
assert meta['checkpoint_sha256'] == training['checkpoint_sha256']
assert len(new) == len(meta['groups']) * len(meta['forecast_times'])
assert len({key(row) for row in new}) == len(new)
maximum = 0.0
checks = 0
for row in new:
    retained = original[key(row)]
    assert row.keys() == retained.keys()
    for name, value in row.items():
        expected = retained[name]
        if isinstance(value, (bool, str)) or value is None:
            assert value == expected, (key(row), name)
        else:
            assert math.isfinite(value) and math.isfinite(expected), (key(row), name)
            error = abs(value - expected)
            maximum = max(maximum, error)
            assert error <= 1e-6, (key(row), name, error)
        checks += 1
paths = [issued, metadata, reference, receipt, Path(meta['checkpoint'])]
result = {
    'status': 'passed', 'rows_checked': len(new), 'fields_checked': checks,
    'maximum_absolute_difference': maximum, 'absolute_tolerance': 1e-6,
    'source_sha256': meta['source_sha256'], 'checkpoint_sha256': meta['checkpoint_sha256'],
    'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
    'scope': 'Two held-out movies, four issued horizon rows, independent per-movie inference versus retained batched forecasts. This is software verification, not new scientific evidence.',
}
output = directory / 'inference_verification_v3.json'
output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
