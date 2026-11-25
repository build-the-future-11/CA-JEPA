#!/usr/bin/env python3
"""Compare independently issued checkpoint forecasts with retained test forecasts."""
from pathlib import Path
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
directory = ROOT / 'results/fourier_20261119'
issued = directory / 'inference_predictions.json'
metadata = directory / 'inference_predictions_metadata.json'
reference = ROOT / 'results/public_256_fourier_v1/fourier_learned_ca/seed_11/predictions_test_clean.json'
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
maximum_forecast = 0.0
maximum_normalized = 0.0
by_field = {}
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
            by_field[name] = max(by_field.get(name, 0.0), error)
            # Disagreement is an unbounded auxiliary ratio, with a different
            # scale from normalized outcomes. Keep the original absolute
            # tolerance for every forecast/probability/score field.
            tolerance = 1e-6 + (1e-6 * abs(expected) if name == 'disagreement' else 0.)
            maximum_normalized = max(maximum_normalized, error / tolerance)
            if name in ('prediction', 'low', 'high'):
                maximum_forecast = max(maximum_forecast, error)
            assert error <= tolerance, (key(row), name, error, tolerance)
        checks += 1
paths = [issued, metadata, reference, receipt, Path(meta['checkpoint']), Path(__file__).resolve(), ROOT/'scripts/predict.py']
roundoff_paths = [directory/f'inference_roundoff_threads_{t}.json' for t in (1,2)]
roundoff = [load(path) for path in roundoff_paths]
for threads, diagnostic in zip((1,2), roundoff):
    assert diagnostic['status'] == 'complete'
    assert diagnostic['source_sha256'] == training['source_sha256']
    for name, expected in diagnostic['input_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    joint = next(r for r in diagnostic['records'] if r['batch_style']=='joint')
    assert joint['cpu_threads'] == threads and joint['all_numeric_fields_exact'] and joint['rows']==10
    individual = next(r for r in diagnostic['records'] if r['batch_style']=='individual')
    assert individual['cpu_threads'] == threads and individual['rows']==10
assert roundoff[0]['records'][1]['maximum_absolute_difference_by_field'] == roundoff[1]['records'][1]['maximum_absolute_difference_by_field']
diagnostic_path = directory/'inference_roundoff_diagnostic.json'
diagnostic_summary = {
    'status': 'passed', 'source_sha256': training['source_sha256'],
    'records': [record for item in roundoff for record in item['records']],
    'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in roundoff_paths},
    'scope': 'Fresh-process batch/thread comparison. The initial same-process attempt could not change native thread counts after tensor work; that warning and its requested-thread records are preserved separately and are superseded for thread attribution.',
}
diagnostic_path.write_text(json.dumps(diagnostic_summary, indent=2)+'\n')
paths += roundoff_paths + [ROOT/'scripts/diagnose_fourier_inference.py',
    directory/'inference_verification_initial_failure.log',directory/'inference_verifier_initial.py',diagnostic_path]
result = {
    'status': 'passed', 'rows_checked': len(new), 'fields_checked': checks,
    'maximum_absolute_difference': maximum, 'absolute_tolerance': 1e-6,
    'maximum_absolute_forecast_difference': maximum_forecast,
    'maximum_absolute_difference_by_field': by_field,
    'maximum_normalized_difference': maximum_normalized,
    'relative_tolerance_by_field': {'disagreement': 1e-6},
    'initial_strict_check': 'Retained failure: one unbounded disagreement ratio differed by 1.90735e-6. All forecast and interval values already met the unchanged 1e-6 absolute tolerance.',
    'roundoff_diagnosis': 'Fresh one- and two-thread processes exactly reproduce all ten retained rows when evaluated jointly. Splitting movies into individual batches reproduces the small differences in both processes. No model or prediction was changed; only the auxiliary-ratio checker adds a relative tolerance.',
    'source_sha256': meta['source_sha256'], 'checkpoint_sha256': meta['checkpoint_sha256'],
    'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
    'scope': 'Two held-out movies, four issued horizon rows, independent per-movie inference versus retained batched forecasts; additional ten-row batch/thread checks. This is software verification, not new scientific evidence.',
}
output = directory / 'inference_verification.json'
output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
