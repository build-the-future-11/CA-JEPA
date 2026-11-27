#!/usr/bin/env python3
"""Rebuild matched development evidence from retained predictions and receipts."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from summarize_suite import ensemble_rows, conformal_report
from ca_jepa.training import summarize_rows


def mean_group(rows, key):
    fields = {}
    for row in rows:
        if not row['eligible']:continue
        if row['failure']:return None
        identity = (row['group'], row['specimen'], row['field'])
        fields.setdefault(identity, []).append(key(row))
    specimens = {}
    for (g,s,_), values in fields.items():specimens.setdefault((g,s), []).append(float(np.mean(values)))
    groups = {}
    for (g,_), values in specimens.items():groups.setdefault(g, []).append(float(np.mean(values)))
    return {g: float(np.mean(values)) for g,values in groups.items()}


def contrast(left, right):
    if left is None or right is None or set(left) != set(right):return {'status': 'incomplete_pairs'}
    differences = np.array([left[g]-right[g] for g in sorted(left)])
    rng = np.random.default_rng(20261126)
    bootstrap = rng.choice(differences, (10000,len(differences)), replace=True).mean(1)
    return {'status': 'descriptive_development_only', 'units': len(differences),
            'mean_difference': float(differences.mean()), 'interval95': np.quantile(bootstrap,[.025,.975]).tolist(),
            'units_harmed': int((differences>0).sum()), 'worst_unit_regret': float(differences.max()),
            'group_differences': dict(zip(sorted(left),differences.tolist()))}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('matrix',type=Path)
    parser.add_argument('--methods',nargs='+');parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    protocol_bytes=(args.matrix/'protocol.json').read_bytes()
    protocol=json.loads(protocol_bytes);config=protocol['config']
    methods=args.methods or config['methods']
    if not set(methods)<=set(config['methods']) or len(set(methods))!=len(methods):raise ValueError('Invalid analysis method subset')
    protocol_hash=hashlib.sha256(protocol_bytes).hexdigest()
    source_hash=hashlib.sha256()
    for path in sorted((args.matrix/'source_snapshot/ca_jepa').glob('*.py')):
        source_hash.update(path.name.encode());source_hash.update(path.read_bytes())
    if source_hash.hexdigest()!=protocol['source_sha256']:raise ValueError('Frozen source mismatch')
    summary={'claim_boundary': 'Reused development movies; not independent biological confirmation.',
             'analysis_methods':methods,'full_protocol_methods':config['methods'],
             'methods':{}, 'expected_runs':len(methods)*len(config['seeds']), 'completed_runs':0,'failures':[]}
    for method in methods:
        seeds=[];directories=[]
        for seed in config['seeds']:
            directory=args.matrix/method/f'seed_{seed}'
            if (directory/'failure.json').exists():summary['failures'].append(json.loads((directory/'failure.json').read_text()))
            if not (directory/'receipt.json').exists():continue
            receipt=json.loads((directory/'receipt.json').read_text())
            if receipt.get('status')!='completed' or receipt.get('method')!=method or receipt.get('seed')!=seed:
                raise ValueError('Receipt identity/status mismatch')
            for key,expected in [('source_sha256',protocol['source_sha256']),
                                 ('dataset_content_sha256',protocol['dataset_content_sha256']),
                                 ('protocol_sha256',protocol_hash)]:
                if receipt.get(key)!=expected:raise ValueError(f'Receipt {key} mismatch')
            if receipt['checkpoint_sha256'] != hashlib.sha256((directory/'checkpoint.pt').read_bytes()).hexdigest():
                raise ValueError(f'Checkpoint mismatch: {directory}')
            if receipt['configuration'] != config:raise ValueError('Configuration mismatch')
            if receipt.get('runtime_projection'):
                binding=receipt['runtime_projection']
                adapter=args.matrix.parent/'run_window_equivalent.py'
                qualification=args.matrix/'window_equivalence.json'
                if (binding['script_sha256']!=hashlib.sha256(adapter.read_bytes()).hexdigest()
                    or binding['qualification_sha256']!=hashlib.sha256(qualification.read_bytes()).hexdigest()
                    or binding['raw_dataset_content_sha256']!=protocol['dataset_content_sha256']):
                    raise ValueError('Window-equivalent runtime provenance mismatch')
                proof=json.loads(qualification.read_text())
                if proof['status']!='bitwise_equal_all_trajectory_batches' or proof['source_sha256']!=protocol['source_sha256']:
                    raise ValueError('Runtime window qualification failed or used a different source')
            conditions={}
            for condition in receipt['predictions']:
                rows=json.loads((directory/receipt['predictions'][condition]).read_text())
                grouped=mean_group(rows,lambda r:abs(r['prediction']-r['target']))
                horizon={}
                for time in sorted({r['target_time'] for r in rows}):
                    values=mean_group([r for r in rows if r['target_time']==time],lambda r:abs(r['prediction']-r['target']))
                    horizon[str(time)]=None if values is None else float(np.mean(list(values.values())))
                conditions[condition]={'group_mae':grouped,'per_horizon_mae':horizon,
                    'failures':sum(r['eligible'] and r['failure'] for r in rows),
                    'eligible':sum(r['eligible'] for r in rows),
                    'coverage90':mean_group(rows,lambda r:float(r['low']<=r['target']<=r['high']))}
                expected_metric=receipt['evaluations'][condition]
                actual_mae=None if grouped is None else float(np.mean(list(grouped.values())))
                if actual_mae is not None and not np.isclose(actual_mae,expected_metric['all_case_mae'],atol=1e-10,rtol=1e-8):
                    raise ValueError(f'Retained predictions disagree with receipt: {directory}/{condition}')
                if conditions[condition]['eligible']!=expected_metric['eligible_labels'] or conditions[condition]['failures']!=expected_metric['failed_labels']:
                    raise ValueError('Prediction eligible/failure counts disagree with receipt')
            seeds.append({'seed':seed,'selection_mae':receipt['selection_mae'],'conditions':conditions,
                          'epochs_run':receipt['epochs_run'],'seconds':receipt['training_and_evaluation_seconds']})
            directories.append(directory)
        if not seeds:continue
        complete=len(seeds)==len(config['seeds']);summary['completed_runs']+=len(seeds)
        averaged={}
        for condition in seeds[0]['conditions']:
            arrays=[s['conditions'][condition]['group_mae'] for s in seeds]
            averaged[condition]=None if not complete or any(a is None for a in arrays) else {g:float(np.mean([a[g] for a in arrays])) for g in arrays[0]}
        summary['methods'][method]={'complete':complete,'seeds':seeds,'mean_selection_mae':float(np.mean([s['selection_mae'] for s in seeds])),
                                   'mean_seed_group_mae':averaged}
        if complete:
            ensembles={}
            for condition in seeds[0]['conditions']:
                rows=ensemble_rows(directories,condition)
                destination=args.matrix/'ensembles'/f'{method}_{condition}.json'
                destination.parent.mkdir(exist_ok=True)
                destination.write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n')
                ensembles[condition]=summarize_rows(rows)
            summary['methods'][method]['exact_mixture_ensemble']=ensembles
            summary['methods'][method]['conformal']=conformal_report(
                json.loads((args.matrix/'ensembles'/f'{method}_calibration_clean.json').read_text()),
                json.loads((args.matrix/'ensembles'/f'{method}_test_clean.json').read_text()))
    # Select comparator using selection outcomes, never the displayed test score.
    candidates={m:v['mean_selection_mae'] for m,v in summary['methods'].items() if m in ('bounded_numerical','residual_numerical') and v['complete']}
    baseline_path=args.matrix/'selection_baselines.json'
    if baseline_path.exists():candidates.update(json.loads(baseline_path.read_text())['selection_mae'])
    if candidates:
        chosen=min(candidates,key=candidates.get);summary['selection_chosen_comparator']=chosen
        if chosen in summary['methods']:reference=summary['methods'][chosen]['mean_seed_group_mae']['test_clean']
        else:
            data=np.load(args.matrix/f'{chosen}_predictions.npz')
            reference={str(g):float(np.mean(np.abs(data['prediction'][data['groups']==g]-data['target'][data['groups']==g])[data['mask'][data['groups']==g]])) for g in np.unique(data['groups'])}
        summary['contrasts']={}
        for method, values in summary['methods'].items():
            clean=values['mean_seed_group_mae']['test_clean']
            summary['contrasts'][method]={'vs_selected_numerical':contrast(clean,reference)}
            for condition in ('test_image_absent','test_image_shuffled','test_temporal_static'):
                if condition in values['mean_seed_group_mae']:
                    summary['contrasts'][method][condition+'_minus_clean']=contrast(values['mean_seed_group_mae'][condition],clean)
    summary['status']='complete' if summary['completed_runs']==summary['expected_runs'] and not summary['failures'] else 'incomplete'
    (args.output or args.matrix/'evidence_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('methods','contrasts')},indent=2))


if __name__=='__main__':main()
