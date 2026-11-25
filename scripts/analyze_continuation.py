#!/usr/bin/env python3
"""Recompute exact ensembles and declared contrasts from the retained v2 runs."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from ca_jepa.metrics import paired_cluster_bootstrap, regression_metrics
from ca_jepa.training import summarize_rows, json_write
from summarize_suite import ensemble_rows, conformal_report

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'results/continuation_20261119'
SUITES = ['public_256_legacy_finetune_v2', 'public_256_residual_v2',
          'public_256_original_aux_v2', 'public_64_residual_v2']
CONDITIONS = ['select_clean', 'calibration_clean', 'test_clean', 'test_image_missing',
              'test_image_absent', 'test_numerical_delayed', 'test_blur', 'test_both_absent']
bindings = {}
VERSION = 'v2'


def fmt(value, precision=6):
    return '--' if value is None else f'{value:.{precision}f}'


def bind(path):
    path = Path(path)
    bindings[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    bind(path)
    return json.loads(path.read_text())


def by_horizon(rows):
    return {str(t): summarize_rows([r for r in rows if r['target_time'] == t])
            for t in sorted({r['target_time'] for r in rows})}


def contrast(first, second):
    a, b = first['group_mae'], second['group_mae']
    if set(a) != set(b) or not a:
        return {'status': 'incomplete_or_unmatched_groups'}
    seeds_a, seeds_b = first.get('_ensemble_seeds'), second.get('_ensemble_seeds')
    return {**paired_cluster_bootstrap(a, b),
            'first_ensemble_seeds': seeds_a, 'second_ensemble_seeds': seeds_b,
            'same_completed_seed_set': seeds_a == seeds_b if seeds_a is not None and seeds_b is not None else None,
            'conditional_on_seed_completion': any(s is not None and len(s)<5 for s in (seeds_a,seeds_b)),
            'interpretation': 'Descriptive paired movie bootstrap after test exposure; not independent biological confirmation.',
            'per_movie_difference': {g: a[g] - b[g] for g in sorted(a)}}


def study(name):
    root = ROOT / 'results' / name
    protocol = read(root / 'protocol.json')
    summary = read(root / 'summary.json')
    result = {'completion': summary, 'source_sha256': protocol['source_sha256'],
              'dataset_content_sha256': protocol['dataset_content_sha256'], 'methods': {}}
    for method in protocol['config']['methods']:
        dirs = sorted(p.parent for p in (root / method).glob('seed_*/receipt.json'))
        records, traces = [], []
        for directory in dirs:
            rec = read(directory / 'receipt.json')
            history = read(directory / 'history.json')
            selected = history[:rec['selected_epoch'] + 1]
            steps = [s for e in selected for s in e['steps']]
            meta = [s for s in steps if 'meta_gradient_norm' in s and not s.get('skipped', False)]
            records.append(rec)
            traces.append({'seed': rec['seed'], 'selected_epoch': rec['selected_epoch'],
                           'epochs_run': rec['epochs_run'], 'selected_meta_updates': len(meta),
                           'selected_nonzero_meta_updates': sum(s['meta_gradient_norm'] > 0 for s in meta),
                           'selected_mean_weights': np.mean([s['weights'] for s in steps], axis=0).tolist(),
                           'selected_fraction_updates_clipped': float(np.mean([s['gradient_norm'] > 1 for s in steps])),
                           'selected_median_gradient_norm': float(np.median([s['gradient_norm'] for s in steps])),
                           'selection_mae': rec['selection_mae'], 'test_mae': rec['evaluations']['test_clean']['mae'],
                           'checkpoint_sha256': rec['checkpoint_sha256'],
                           'seconds': rec['training_and_evaluation_seconds']})
        entry = {'ensemble_members': len(dirs), 'seed_runs': traces, 'conditions': {}}
        if not dirs:
            empty = {**summarize_rows([]), 'all_case_complete': False,
                     'status': 'not_evaluated_no_completed_seeds'}
            entry['conditions'] = {c: {**empty, 'by_horizon': {str(float(t)): empty for t in protocol['config']['future_times']}} for c in CONDITIONS}
            entry['conformal'] = {'status': 'no_completed_seed_runs'}
            result['methods'][method] = entry
            continue
        for condition in CONDITIONS:
            for directory in dirs:
                bind(directory / f'predictions_{condition}.json')
                bind(directory / f'distribution_{condition}.npz')
            rows = ensemble_rows(dirs, condition)
            json_write(root / 'ensembles' / f'{method}_{condition}.json', rows)
            entry['conditions'][condition] = {**summarize_rows(rows), 'by_horizon': by_horizon(rows)}
        entry['conformal'] = conformal_report(
            read(root / 'ensembles' / f'{method}_calibration_clean.json'),
            read(root / 'ensembles' / f'{method}_test_clean.json'))
        result['methods'][method] = entry
    result['baselines'] = read(root / 'baseline_results.json')
    for name in ('persistence', 'constant_rate', 'gaussian_process'):
        path = root / f'{name}_predictions.npz'; bind(path)
        with np.load(path, allow_pickle=False) as array:
            times = protocol['config']['future_times']
            result['baselines'][name]['by_horizon'] = {
                str(float(t)): regression_metrics(array['prediction'][:, h:h+1], array['target'][:, h:h+1],
                                                  array['mask'][:, h:h+1], array['groups'].tolist())
                for h, t in enumerate(times)}
    json_write(root / 'continuation_summary.json', result)
    return result


def main():
    global SUITES, VERSION
    parser = argparse.ArgumentParser()
    parser.add_argument('--allow-partial', action='store_true')
    parser.add_argument('--version', choices=('v2','v3'), default='v2')
    args = parser.parse_args()
    VERSION=args.version
    if VERSION=='v3':SUITES=[SUITES[0]]+[s.replace('_v2','_v3') for s in SUITES[1:]]
    completed = [name for name in SUITES if (ROOT / 'results' / name / 'summary.json').exists()]
    if completed != SUITES and not args.allow_partial:
        raise RuntimeError('All declared suites must finish before the final analysis is generated')
    studies = {name: study(name) for name in completed}
    report = {'status': 'complete' if completed == SUITES else 'partial', 'version': VERSION,
              'estimand': 'Mean within-movie absolute error, averaging eligible horizons inside each movie, using the exact equal-seed predictive mixture median.',
              'claim_boundary': 'Exploratory repeated use of five test movies with eight eligible labels. Seeds are not biological replicates.',
              'studies': studies, 'contrasts': {}}
    report['rate_baseline_by_role']=read(DIRECTORY/'rate_by_role.json')
    def endpoint(s, m):
        entry=studies[s]['methods'][m]
        return {**entry['conditions']['test_clean'],'_ensemble_seeds':[r['seed'] for r in entry['seed_runs']]}
    def add(name, a, b):
        report['contrasts'][name] = contrast(a, b)
        report['contrasts'][name]['by_horizon'] = {t: contrast(
            {**a['by_horizon'][t],'_ensemble_seeds':a.get('_ensemble_seeds')},
            {**b['by_horizon'][t],'_ensemble_seeds':b.get('_ensemble_seeds')}) for t in a['by_horizon']}
    a, b, c, d = SUITES
    if a in studies:
        add('legacy256_CA_minus_fixed', endpoint(a, 'ca_jepa'), endpoint(a, 'fixed_jepa'))
        add('legacy256_CA_minus_rate', endpoint(a, 'ca_jepa'), studies[a]['baselines']['constant_rate'])
        reference = read(ROOT / 'results/public_full_capacity_v1/ensemble_summary.json')
        report['retained_full64_reference'] = reference
        add('legacy256_CA_minus_legacy64_CA', endpoint(a, 'ca_jepa'),
            reference['methods']['ca_jepa']['conditions']['test_clean'])
    if b in studies:
        focal = endpoint(b, 'residual_ca_jepa')
        adaptive={r['seed']:r for r in studies[b]['methods']['residual_ca_jepa']['seed_runs']}
        fixed={r['seed']:r for r in studies[b]['methods']['residual_fixed_role_matched']['seed_runs']}
        report['paired_seed_diagnostics']=[{'seed':seed,'adaptive_test_mae':adaptive[seed]['test_mae'],
            'fixed_test_mae':fixed[seed]['test_mae'],'difference':adaptive[seed]['test_mae']-fixed[seed]['test_mae'],
            'adaptive_selected_epoch':adaptive[seed]['selected_epoch'],'fixed_selected_epoch':fixed[seed]['selected_epoch']}
            for seed in sorted(set(adaptive)&set(fixed))]
        for method in ('residual_fixed_role_matched', 'residual_fixed_jepa', 'residual_numerical', 'ca_jepa'):
            add('residual256_CA_minus_' + method, focal, endpoint(b, method))
            add('model256_' + method + '_minus_rate', endpoint(b, method), studies[b]['baselines']['constant_rate'])
        add('residual256_CA_minus_rate', focal, studies[b]['baselines']['constant_rate'])
        if c in studies:
            add('improved_minus_original_training_package', focal, endpoint(c, 'residual_ca_jepa'))
            common=sorted(set(r['seed'] for r in studies[b]['methods']['residual_ca_jepa']['seed_runs']) &
                          set(r['seed'] for r in studies[c]['methods']['residual_ca_jepa']['seed_runs']))
            if common:
                paired=[]
                for suite in (b,c):
                    rows=ensemble_rows([ROOT/'results'/suite/'residual_ca_jepa'/f'seed_{seed}' for seed in common],'test_clean')
                    json_write(DIRECTORY/'matched_package_ensembles'/f'{suite}.json',rows)
                    paired.append({**summarize_rows(rows),'by_horizon':by_horizon(rows),'_ensemble_seeds':common})
                add('training_package_matched_completed_seeds',*paired)
            else:report['contrasts']['training_package_matched_completed_seeds']={'status':'no_common_completed_seeds'}
        if d in studies:
            for method in ('residual_ca_jepa', 'residual_fixed_role_matched'):
                add('resolution256_minus64_' + method, endpoint(b, method), endpoint(d, method))
            add('residual64_CA_minus_fixed_matched', endpoint(d,'residual_ca_jepa'),endpoint(d,'residual_fixed_role_matched'))
    if VERSION=='v3':
        report['retained_original_attempts']={s.replace('_v3','_v2'):read(ROOT/'results'/s.replace('_v3','_v2')/'summary.json') for s in SUITES[1:]}
        prior=read(DIRECTORY/'comparison.json')['studies']['public_256_residual_v2']['methods']['residual_ca_jepa']
        report['original_CA_survivor_ensemble']={
            'ensemble_members':prior['ensemble_members'],
            'mae':prior['conditions']['test_clean']['mae'],
            'interpretation':'Conditional on completion before the disabled-term correction; not the final five-seed result.'}
        replay=[]
        for suite in completed[1:]:
            current=ROOT/'results'/suite;previous=ROOT/'results'/suite.replace('_v3','_v2')
            for path in sorted(current.glob('*/seed_*/receipt.json')):
                old=previous/path.relative_to(current)
                if not old.exists():continue
                fresh=read(path);prior=read(old);same=True;maximum=0.
                for condition in CONDITIONS:
                    new_array=path.parent/f'distribution_{condition}.npz'
                    old_array=old.parent/f'distribution_{condition}.npz'
                    bind(new_array);bind(old_array)
                    with np.load(new_array,allow_pickle=False) as n,np.load(old_array,allow_pickle=False) as p:
                        for key in n.files:
                            same &= np.array_equal(n[key],p[key],equal_nan=True)
                            difference=np.abs(n[key].astype(float)-p[key].astype(float))
                            if difference.size:maximum=max(maximum,float(np.nanmax(difference)))
                replay.append({'suite':suite,'method':fresh['method'],'seed':fresh['seed'],
                               'same_selected_epoch':fresh['selected_epoch']==prior['selected_epoch'],
                               'bitwise_identical_distribution_arrays':bool(same),
                               'maximum_absolute_array_difference':maximum})
        report['completed_seed_replay_checks']=replay
    report['input_sha256'] = bindings
    suffix='' if VERSION=='v2' else '_v3'
    json_write(DIRECTORY / ('comparison'+suffix+'.json'), report)
    lines = ['# Full-resolution continuation: retained results', '', report['claim_boundary'], '',
             'Every neural MAE below uses exact equal-seed mixture medians. Failed seed slots remain in each suite completion record.', '',
             '| Study | Method | Seeds | Group MAE | NLL | 90% coverage | Mean width |',
             '|---|---|---:|---:|---:|---:|---:|']
    for s, item in studies.items():
        for m, entry in item['methods'].items():
            metric = entry['conditions']['test_clean']
            lines.append(f"| {s} | {m} | {entry['ensemble_members']} | {fmt(metric['mae'])} | {fmt(metric['nll'],4)} | {fmt(metric['coverage90'],3)} | {fmt(metric['interval_width'],4)} |")
    lines += ['', 'The constant-rate baseline has group MAE 0.051518 on the unchanged five-movie test set.', '',
              '| Contrast (first minus second) | Difference | Descriptive 95% movie-bootstrap interval |', '|---|---:|---|']
    for name, value in report['contrasts'].items():
        if 'mean_difference' in value:
            lines.append(f"| {name} | {value['mean_difference']:.6f} | [{value['interval'][0]:.6f}, {value['interval'][1]:.6f}] |")
    lines += ['', 'Original-encoder fine-tuning changes resolution and adds updates; it is not an isolated resolution effect. The matched residual 64/256 comparison uses the same learned-stride architecture and schedule. The training-package ablation changes the protected point score, auxiliary budget, normalization, ramp and collapse coefficients together.', '',
              'Residual initialization imports constant-rate extrapolation into both branches. Improvement over an unanchored model is not evidence that image features or adaptive weighting add useful information. The numerical residual and role-matched fixed controls address those claims.', '',
              'Per-horizon outcomes, per-movie paired differences, uncertainty scores, selected controller updates, seed dispersion, configurations and input hashes are retained in comparison.json. Five calibration movies yield an unbounded distribution-free 90% simultaneous group interval.']
    if VERSION=='v3':
        lines += ['', 'The original 40 residual-study attempts remain retained separately. The corrected matrix reruns every slot, including fixed controls, after eliminating evaluation of a disabled outer-loss term. No architecture, coefficient, data or split changed. Failed attempts are not overwritten or relabeled as completed.']
    (DIRECTORY / ('REPORT'+suffix+'.md')).write_text('\n'.join(lines) + '\n')
    if b in studies:
        plot(studies[b])
    print(json.dumps({'status': report['status'], 'completed_suites': len(studies),
                      'contrasts': {k: v.get('mean_difference') for k, v in report['contrasts'].items()}}, indent=2))


def plot(study):
    labels = {'residual_ca_jepa': 'Residual CA-JEPA', 'residual_fixed_role_matched': 'Residual fixed (matched)',
              'residual_fixed_jepa': 'Residual fixed (pooled)', 'residual_numerical': 'Numerical residual',
              'ca_jepa': 'Unanchored CA-JEPA'}
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4), gridspec_kw={'width_ratios': [1.25, 1]})
    methods = list(study['methods'])
    values = [study['baselines']['constant_rate']['mae']] + [study['methods'][m]['conditions']['test_clean']['mae'] if study['methods'][m]['conditions']['test_clean']['mae'] is not None else np.nan for m in methods]
    names = ['Constant rate'] + [labels[m] for m in methods]
    axes[0].barh(names, values, color=['#555555'] + ['#bd5544' if m == 'residual_ca_jepa' else '#326b87' for m in methods])
    axes[0].invert_yaxis(); axes[0].set_xlabel('Group MAE (normalized wound area)'); axes[0].set_title('256-pixel exact seed ensembles')
    groups = sorted(study['baselines']['constant_rate']['group_mae'])
    for method, label in [('residual_ca_jepa', 'Residual CA'), ('residual_fixed_role_matched', 'Fixed matched'),
                          ('residual_numerical', 'Numerical residual')]:
        metric = study['methods'][method]['conditions']['test_clean']['group_mae']
        axes[1].plot(range(len(groups)), [metric.get(g,np.nan) for g in groups], 'o-', label=label)
    axes[1].plot(range(len(groups)), [study['baselines']['constant_rate']['group_mae'][g] for g in groups], 's--', color='#555555', label='Constant rate')
    axes[1].set_xticks(range(len(groups)), groups, rotation=50, ha='right')
    axes[1].set_ylabel('Within-movie MAE'); axes[1].set_title('Five test movie identities'); axes[1].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    suffix='' if VERSION=='v2' else '_v3'
    fig.savefig(DIRECTORY / ('comparison'+suffix+'.pdf')); fig.savefig(DIRECTORY / ('comparison'+suffix+'.png'), dpi=180); plt.close(fig)


if __name__ == '__main__': main()
