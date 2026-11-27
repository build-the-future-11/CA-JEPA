"""Recompute existing development predictions with stdlib and no worker writes."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import statistics

ROOT = Path('/Volumes/PRO-BLADE/Stanford-Ben/results/evolution_20261126')
OUT = Path(__file__).resolve().parent / 'ca_reconciliation'
SEEDS = [11, 23, 37, 51, 71]
SUITES = {
    'matrix': ['evolved_safe_ca_jepa', 'safe_residual_ca_jepa', 'residual_numerical', 'cnn_gru', 'convlstm'],
    'matrix_repaired_v2': ['bounded_temporal_ca_jepa', 'bounded_static_ca_jepa', 'bounded_numerical'],
    'transfer_frozen_v2': ['bounded_temporal_ca_jepa'],
    'transfer_finetuned_v2': ['bounded_temporal_ca_jepa'],
}


def grouped_mae(rows):
    keys = [(r['group'], r['specimen'], r['field'], r['cutoff'], r['target_time']) for r in rows]
    if len(keys) != len(set(keys)):
        raise ValueError('Duplicated prediction identity')
    eligible = [r for r in rows if r['eligible']]
    if not eligible or any(r['failure'] for r in eligible):
        return None
    fields = defaultdict(list)
    for row in eligible:
        if not all(math.isfinite(row[k]) for k in ['target', 'prediction']):
            raise ValueError('Nonfinite eligible prediction')
        fields[(row['group'], row['specimen'], row['field'])].append(abs(row['prediction'] - row['target']))
    specimens = defaultdict(list)
    for (group, specimen, _), errors in fields.items():
        specimens[(group, specimen)].append(statistics.mean(errors))
    groups = defaultdict(list)
    for (group, _), errors in specimens.items():
        groups[group].append(statistics.mean(errors))
    return {g: statistics.mean(values) for g, values in groups.items()}


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-10)


def run():
    OUT.mkdir(exist_ok=False)
    bindings = {}

    def read(path):
        data = path.read_bytes()
        if len(data) > 2 * 1024 * 1024:
            raise ValueError('Unexpectedly large text artifact')
        name = str(path.relative_to(ROOT))
        digest = hashlib.sha256(data).hexdigest()
        if name in bindings and bindings[name]['sha256'] != digest:
            raise ValueError('Concurrent change to retained input')
        bindings[name] = {'sha256': digest, 'bytes': len(data)}
        target = OUT / 'inputs' / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as handle:
                handle.write(data)
        return json.loads(data)

    def checkpoint_hash(path):
        before = path.stat()
        digest = hashlib.sha256()
        with path.open('rb') as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(block)
        after = path.stat()
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError('Checkpoint changed during hash')
        bindings[str(path.relative_to(ROOT))] = {'sha256': digest.hexdigest(), 'bytes': after.st_size,
                                                'copied': False, 'deserialized': False}
        return digest.hexdigest()

    amendment = read(ROOT / 'anchor_invalidation_and_amendment.json')
    excluded = {r['run'] for r in amendment['invalidated_runs']}
    models, slots, errors = {}, [], []
    for suite, methods in SUITES.items():
        folder = ROOT / suite
        protocol = read(folder / 'protocol.json') if (folder / 'protocol.json').exists() else None
        if protocol:
            assert protocol['config']['seeds'] == SEEDS
            source_hash = hashlib.sha256()
            for path in sorted((folder / 'source_snapshot/ca_jepa').glob('*.py')):
                source_hash.update(path.name.encode())
                data = path.read_bytes()
                source_hash.update(data)
                bindings[str(path.relative_to(ROOT))] = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
            assert source_hash.hexdigest() == protocol['source_sha256'], suite
        for method in methods:
            valid = []
            for seed in SEEDS:
                rel = f'{suite}/{method}/seed_{seed}'
                assert rel not in excluded
                directory = ROOT / rel
                slot = {'run': rel, 'status': 'NO_COMPLETION_RECEIPT'}
                if (directory / 'failure.json').exists():
                    slot['retained_failure'] = read(directory / 'failure.json')
                if (directory / 'receipt.json').exists():
                    try:
                        receipt = read(directory / 'receipt.json')
                        assert protocol is not None
                        assert receipt['status'] == 'completed' and receipt['method'] == method and receipt['seed'] == seed
                        assert receipt['configuration'] == protocol['config']
                        assert receipt['splits'] == protocol['splits']
                        for key in ['source_sha256', 'dataset_content_sha256']:
                            assert receipt[key] == protocol[key], key
                        assert receipt['protocol_sha256'] == bindings[f'{suite}/protocol.json']['sha256']
                        assert checkpoint_hash(directory / 'checkpoint.pt') == receipt['checkpoint_sha256']
                        conditions = {}
                        for condition, filename in receipt['predictions'].items():
                            path = directory / filename
                            assert path.resolve().is_relative_to(directory.resolve())
                            rows = read(path)
                            metric = receipt['evaluations'][condition]
                            eligible = [r for r in rows if r['eligible']]
                            assert len(eligible) == metric['eligible_labels']
                            assert sum(bool(r['failure']) for r in eligible) == metric['failed_labels']
                            groups = grouped_mae(rows)
                            if groups is not None:
                                assert close(statistics.mean(groups.values()), metric['all_case_mae'])
                                assert set(groups) == set(metric['group_mae'])
                                assert all(close(v, metric['group_mae'][g]) for g, v in groups.items())
                            conditions[condition] = groups
                        assert conditions['select_clean'] is not None and conditions['test_clean'] is not None
                        assert set(conditions['test_clean']) == set(protocol['splits']['test'])
                        assert close(statistics.mean(conditions['select_clean'].values()), receipt['selection_mae'])
                        item = {'seed': seed, 'selection_mae': receipt['selection_mae'], 'conditions': conditions}
                        valid.append(item)
                        slot['status'] = 'VERIFIED_COMPLETED_DEVELOPMENT_RECEIPT'
                    except (AssertionError, KeyError, ValueError, OSError) as error:
                        slot['status'] = 'INVALID_OR_UNSTABLE'
                        slot['error'] = str(error)
                        errors.append(slot)
                slots.append(slot)
            key = f'{suite}/{method}'
            complete = len(valid) == len(SEEDS)
            models[key] = {'complete': complete, 'verified_seeds': [x['seed'] for x in valid],
                           'mean_selection_mae': statistics.mean(x['selection_mae'] for x in valid) if complete else None,
                           'mean_seed_group_mae': {}}
            if complete:
                for condition in valid[0]['conditions']:
                    arrays = [x['conditions'][condition] for x in valid]
                    if any(x is None for x in arrays):
                        models[key]['mean_seed_group_mae'][condition] = None
                    else:
                        assert all(set(x) == set(arrays[0]) for x in arrays)
                        models[key]['mean_seed_group_mae'][condition] = {
                            g: statistics.mean(x[g] for x in arrays) for g in arrays[0]}
            print(key, len(valid), '/5', flush=True)

    baselines = read(ROOT / 'matrix/baseline_results.json')
    selection = read(ROOT / 'matrix/selection_baselines.json')
    assert selection['test_used_for_selection'] is False
    candidates = {'baseline/' + k: v for k, v in selection['selection_mae'].items()}
    for key in ['matrix/residual_numerical', 'matrix_repaired_v2/bounded_numerical']:
        if models[key]['complete']:
            candidates[key] = models[key]['mean_selection_mae']
    chosen = min(candidates, key=candidates.get)
    reference = (baselines[chosen.split('/')[1]]['group_mae'] if chosen.startswith('baseline/')
                 else models[chosen]['mean_seed_group_mae']['test_clean'])
    contrasts = {}
    for key, model in models.items():
        clean = model['mean_seed_group_mae'].get('test_clean')
        if clean is None:
            continue
        assert set(clean) == set(reference)
        differences = {g: clean[g] - reference[g] for g in clean}
        contrasts[key] = {'mean_seed_movie_mae': statistics.mean(clean.values()),
                          'difference_vs_provisional_selection_comparator': statistics.mean(differences.values()),
                          'movies_harmed': sum(v > 0 for v in differences.values()), 'group_differences': differences,
                          'image_interventions': {}}
        for condition in ['test_image_absent', 'test_image_shuffled', 'test_temporal_static']:
            changed = model['mean_seed_group_mae'].get(condition)
            if changed is not None:
                assert set(changed) == set(clean)
                contrasts[key]['image_interventions'][condition] = statistics.mean(changed[g] - clean[g] for g in clean)
    # Check small inputs once more; a progressing worker must not produce a mixed snapshot.
    for name, binding in bindings.items():
        if not name.endswith('checkpoint.pt'):
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == binding['sha256'], name
    result = {'utc': datetime.now(timezone.utc).isoformat(), 'status': 'READ_ONLY_DEVELOPMENT_SNAPSHOT',
              'expected_valid_runs': 50, 'verified_completed_runs': sum(len(m['verified_seeds']) for m in models.values()),
              'slots': slots, 'models': models, 'invalidated_runs_excluded': sorted(excluded), 'errors': errors,
              'provisional_selection_comparator': chosen, 'selection_final': False, 'contrasts': contrasts,
              'bindings': bindings, 'checkpoint_deserialization': False, 'new_training': False,
              'limits': ['Partial matrix; no final candidate selection', 'Existing public development outcomes only',
                         'Five repeatedly inspected movies are not independent biological confirmation',
                         'Raw image bytes were not rehashed; dataset identity checked against existing protocol and receipt',
                         'Baseline group scores retained rather than independently reconstructed from NPZ',
                         'Member seed means are not the predictive mixture ensemble',
                         'No bootstrap interval, p-value, or biological efficacy claim']}
    with (OUT / 'RECONCILIATION.json').open('x') as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write('\n')
    print('VERIFIED', result['verified_completed_runs'], '/50; errors', len(errors), flush=True)


if __name__ == '__main__':
    run()
