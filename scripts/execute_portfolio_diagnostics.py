#!/usr/bin/env python3
"""Bounded read-only registry and exposed-development diagnostics; no training."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import shutil
import statistics
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
VOL = ROOT.parent
OUT = ROOT / 'results/portfolio_execution_20261202'


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(name, value):
    with (OUT / name).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def vm():
    text = subprocess.check_output(['vm_stat'], text=True)
    import re
    page = int(re.search(r'page size of (\d+)', text)[1])
    counts = {k: int(v) for k, v in re.findall(r'^([^:\n]+):\s*(\d+)\.', text, re.M)}
    return {'free_plus_speculative_bytes': page * (counts['Pages free'] + counts['Pages speculative']),
            'pageouts': counts['Pageouts'], 'swapouts': counts['Swapouts'],
            'project_free_bytes': shutil.disk_usage(ROOT).free, 'tmp_free_bytes': shutil.disk_usage('/private/tmp').free}


def normalize_repo(value):
    if not value:
        return None
    value = value.strip().rstrip('/')
    if value.startswith('git@github.com:'):
        value = 'https://github.com/' + value.split(':', 1)[1]
    if value.endswith('.git'):
        value = value[:-4]
    return value.casefold()


def registry_audit():
    paths = {
        'phoenix': VOL / 'PROJECT_PHOENIX/2026-11-15/PROJECT_REGISTRY.json',
        'build': VOL / 'Build/research_followthrough_20261119_continued/PROJECT_PROGRESS.json',
        'research32': VOL / 'Research-2026/management/portfolio.json',
        'personal33': VOL / 'Worldcaster/framework_20261201/portfolio_identity/COLLECTION_33_ROADMAP.json',
        'apps': ROOT / 'docs/portfolio_20261202/app_projects.json',
    }
    loaded = {k: read(v) for k, v in paths.items()}
    rows = []
    for p in loaded['phoenix']['projects']:
        rows.append({'registry': 'phoenix', 'id': p['project_id'], 'name': p['canonical_name'],
                     'paths': p.get('source_locations', []), 'repository': p.get('repository'),
                     'kind': p.get('record_kind'), 'status': p.get('status')})
    for p in loaded['research32']['projects']:
        rows.append({'registry': 'research32', 'id': p['id'], 'name': p['name'],
                     'paths': [str(VOL / 'Research-2026' / p['canonical_path'])],
                     'repository': p.get('canonical_repository'), 'kind': 'registered_project', 'status': p['source_state']})
    for p in loaded['personal33']['projects']:
        rows.append({'registry': 'personal33', 'id': p['project_id'], 'name': p['name'],
                     'paths': [p['project_path']], 'repository': None, 'kind': p['kind'],
                     'status': p['registered_disposition']})
    for p in loaded['apps']['projects']:
        rows.append({'registry': 'app', 'id': p['projectId'], 'name': p['label'],
                     'paths': [p['path']] if p.get('path') else [], 'repository': None,
                     'kind': p['projectKind'], 'status': 'CONTENT_NOT_INSPECTED'})
    physical, repos, names = defaultdict(list), defaultdict(list), defaultdict(list)
    for index, row in enumerate(rows):
        row['record_id'] = f"{row['registry']}:{index:04d}:{row['id']}"
        row['path_observations'] = []
        for value in row['paths']:
            p = Path(value)
            observation = {'path': str(p), 'exists': p.exists(), 'resolved': str(p.resolve()), 'symlink': p.is_symlink()}
            row['path_observations'].append(observation)
            if p.exists():
                physical[observation['resolved']].append(row['record_id'])
        if normalize_repo(row['repository']):
            repos[normalize_repo(row['repository'])].append(row['record_id'])
        names[row['name'].casefold()].append(row['record_id'])
    phoenix_ids = defaultdict(list)
    for r in rows:
        if r['registry'] == 'phoenix':
            phoenix_ids[r['id']].append(r['record_id'])
    routes = []
    for i, r in enumerate(loaded['build']['queue'], 1):
        matches = phoenix_ids.get(r['id'], []) if r['group'] == 'Central registry' else []
        routes.append({'record_id': f'BUILD:{i:04d}', 'source_id': r['id'], 'title': r['title'],
                       'group': r['group'], 'exact_id_candidates': matches,
                       'binding_status': 'EXACT_REGISTRY_ID' if len(matches) == 1 else ('AMBIGUOUS_ID' if matches else 'UNRESOLVED'),
                       'next_action': r.get('current_next_action') or r.get('next_action')})
    result = {
        'status': 'READ_ONLY_BINDING_AUDIT_COMPLETE', 'source_hashes': {str(v): sha(v) for v in paths.values()},
        'record_counts': dict(Counter(r['registry'] for r in rows)), 'rows': rows, 'build_routes': routes,
        'build_binding_counts': dict(Counter(r['binding_status'] for r in routes)),
        'shared_physical_sources': {k: sorted(set(v)) for k, v in physical.items() if len(set(v)) > 1},
        'shared_repository_references': {k: sorted(set(v)) for k, v in repos.items() if len(set(v)) > 1},
        'same_name_groups_not_merged': {k: v for k, v in names.items() if len(v) > 1},
        'missing_source_paths': [{'record_id': r['record_id'], **o} for r in rows for o in r['path_observations'] if not o['exists']],
        'distinct_project_count': None, 'resolved_512_roster': False, 'APEM_resolved': False,
        'limitations': ['Exact paths/IDs bind records, not distinct scientific studies.',
                       'Same names and shared parent Git roots do not prove project equivalence.',
                       'FIM repository authority conflict and priority ordering remain unresolved.',
                       'No closed or protected study was reopened.'],
    }
    write('IDENTITY_BINDINGS.json', result)
    return {k: result[k] for k in ['record_counts', 'build_binding_counts', 'distinct_project_count']}


def area_diagnostic():
    import numpy as np
    cache = ROOT / 'results/baseline_challenge_cache_20261201'
    bridge = ROOT / 'results/raw_image_bridge_v4_20261201'
    inputs = {}
    for folder, names in [(cache, ['cache.npz', 'cases.json']), (bridge, ['frames.json'])]:
        receipt = read(folder / 'receipt.json')
        for name in names:
            actual = sha(folder / name)
            if actual != receipt['artifacts'][name]:
                raise ValueError('Changed input: ' + str(folder / name))
            inputs[str(folder / name)] = actual
    cases = read(cache / 'cases.json')
    frames = read(bridge / 'frames.json')
    lookup = {(r['case'], r['time']): r for r in frames}
    if len(lookup) != 12:
        raise ValueError('Duplicate/missing raw prefix records')
    rows = []
    with np.load(cache / 'cache.npz', allow_pickle=False) as arrays:
        masks, supplied, times = arrays['masks'], arrays['areas'], arrays['times']
        if len(cases) != len(masks) or not np.isfinite(supplied).all():
            raise ValueError('Invalid cache alignment')
        for i, case in enumerate(cases):
            for j in range(2):
                area = float(masks[i, j].mean() * 100)
                row = {'domain': case['domain'], 'case': case['case'], 'group': case['group'],
                       'time': float(times[i, j]), 'supplied_percent': float(supplied[i, j]), 'mask_percent': area,
                       'mask_minus_supplied_pp': area - float(supplied[i, j])}
                if case['domain'] == 'SKOV3':
                    automatic = float(lookup[case['case'], int(times[i, j])]['automatic_area_percent'])
                    row.update(automatic_percent=automatic, automatic_minus_supplied_pp=automatic-float(supplied[i, j]),
                               automatic_minus_mask_pp=automatic-area)
                    if abs(row['automatic_minus_supplied_pp']-(row['automatic_minus_mask_pp']+row['mask_minus_supplied_pp'])) > 1e-10:
                        raise ValueError('Area decomposition mismatch')
                rows.append(row)
    summary = {}
    for domain in sorted({r['domain'] for r in rows}):
        rr = [r for r in rows if r['domain'] == domain]
        values = [r['mask_minus_supplied_pp'] for r in rr]
        summary[domain] = {'prefix_rows': len(rr), 'acquisition_groups': len({r['group'] for r in rr}),
                           'mask_vs_supplied_mae_pp': statistics.mean(map(abs, values)),
                           'mask_vs_supplied_bias_pp': statistics.mean(values),
                           'max_abs_difference_pp': max(map(abs, values))}
        if domain == 'SKOV3':
            for name in ['automatic_minus_mask_pp', 'automatic_minus_supplied_pp']:
                vv = [r[name] for r in rr]
                summary[domain][name] = {'mae': statistics.mean(map(abs, vv)), 'bias': statistics.mean(vv),
                                         'underestimates': sum(v < 0 for v in vv), 'exact': sum(v == 0 for v in vv)}
    write('CA_AREA_DECOMPOSITION.json', {'status': 'EXPOSED_DEVELOPMENT_DIAGNOSTIC_COMPLETE',
        'source_hashes': inputs, 'rows': rows, 'summary': summary,
        'limitations': ['Repeated prefixes may occur across cases; row counts are not independent units.',
                       'This decomposes errors; it does not fit calibration or establish causality.',
                       'No independent cohort or intended deployment acceptance threshold was supplied.'],
        'new_fits': 0, 'protected_confirmation': False, 'model_promoted': False})
    return summary


def forecast_diagnostic():
    base = VOL / 'Worldcaster/framework_20261201'
    paths = {k: base / k / 'RESULTS.json' for k in ['development_01', 'calibration_01']}
    studies = {k: read(v) for k, v in paths.items()}
    by_origin = defaultdict(list)
    for phase, study in studies.items():
        seen = set()
        for seed in study['seed_results']:
            for row in seed['rows']:
                ident = (seed.get('seed'), row['origin'])
                if ident in seen:
                    raise ValueError('Repeated seed-origin score')
                seen.add(ident)
                for arm in ['full_canvas', 'neural_off_canvas']:
                    score = row['scores'][arm]
                    n = score['observed_cells']
                    cov = score['coverage90']
                    if n <= 0 or not 0 <= cov <= 1 or abs(round(n * cov)-n*cov) > 1e-7:
                        raise ValueError('Invalid coverage arithmetic')
                if row['scores']['full_canvas'] != row['scores']['neural_off_canvas']:
                    raise ValueError('Previously reported identical control scores changed')
                score = row['scores']['full_canvas']
                by_origin[row['origin']].append({'phase': phase, 'seed': seed.get('seed'), **score})
    rows = []
    for origin, values in sorted(by_origin.items()):
        row = {'origin': origin}
        for phase in paths:
            rr = [r for r in values if r['phase'] == phase]
            if len(rr) != 3 or len({r['seed'] for r in rr}) != 3:
                raise ValueError('Incomplete paired seed coverage')
            row[phase] = {'coverage90': statistics.mean(r['coverage90'] for r in rr),
                          'scaled_crps': statistics.mean(r['mean_scaled_crps'] for r in rr),
                          'observed_cells_per_seed': rr[0]['observed_cells']}
        row['coverage_gain'] = row['calibration_01']['coverage90'] - row['development_01']['coverage90']
        rows.append(row)
    buckets = {}
    n = len(rows)
    # Chronological thirds, declared before analysis; no threshold search.
    for name, rr in [('early', rows[:(n+2)//3]), ('middle', rows[(n+2)//3:2*n//3]), ('late', rows[2*n//3:])]:
        buckets[name] = {'origins': [r['origin'] for r in rr], 'count': len(rr)}
        for phase in paths:
            buckets[name][phase] = {key: statistics.mean(r[phase][key] for r in rr) for key in ['coverage90', 'scaled_crps']}
    summary = {'origins': len(rows), 'seeds': 3, 'seed_replications_are_not_independent_origins': True,
               'calibrated_origins_meeting_nominal90': sum(r['calibration_01']['coverage90'] >= .9 for r in rows),
               'calibration_improves_coverage_origins': sum(r['coverage_gain'] > 0 for r in rows),
               'calibrated_min_coverage': min(r['calibration_01']['coverage90'] for r in rows),
               'calibrated_max_coverage': max(r['calibration_01']['coverage90'] for r in rows),
               'chronological_thirds': buckets}
    write('WORLDCASTR_COVERAGE_DIAGNOSTIC.json', {'status': 'RETAINED_SCORE_DIAGNOSTIC_COMPLETE',
        'source_hashes': {str(v): sha(v) for v in paths.values()}, 'rows': rows, 'summary': summary,
        'new_fits': 0, 'confirmation': False, 'model_adopted': False,
        'limitations': ['Retained scores were checked, not a new raw-draw replay.',
                       'Temporal comparisons are descriptive and do not identify the cause of deterioration.',
                       'All outcomes were already exposed; no tuning or coverage guarantee is inferred.']})
    return summary


def main():
    OUT.mkdir(exist_ok=False)
    before = vm()
    time.sleep(2)
    after = vm()
    write('REGISTRATION.json', {'created_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': sha(__file__),
        'analyses': ['Exact registered ID and physical-path binding, no fuzzy-name merging',
                     'All 68 cached cases: prefix mask-area versus supplied-area decomposition; 12 SKOV-3 automatic errors',
                     'All 29 WorldCastr origins / 3 seeds: paired coverage arithmetic, chronological thirds, no tuning'],
        'training': False, 'protected_access': False, 'external_mutations': False,
        'resource_observations': [before, after],
        'heavy_neural_admission': 'REFUSED' if min(before['free_plus_speculative_bytes'],after['free_plus_speculative_bytes']) < 512*1024**2 or before['pageouts'] != after['pageouts'] else 'NOT_ATTEMPTED',
        'official_full_matrix_storage_admitted': False, 'minimum_simvp_checkpoints_bytes': 2132803584})
    results = {}
    for name, function in [('identity', registry_audit), ('area', area_diagnostic), ('forecast', forecast_diagnostic)]:
        try:
            results[name] = {'status': 'COMPLETE', 'summary': function()}
        except Exception as exc:
            results[name] = {'status': 'FAILED', 'error': type(exc).__name__ + ': ' + str(exc)}
    results['resource'] = {'peak_rss_bytes_macos': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                           'disk_free_bytes': shutil.disk_usage(ROOT).free}
    results['full_request_complete'] = False
    write('RESULTS.json', results)
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
