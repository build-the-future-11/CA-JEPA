#!/usr/bin/env python3
"""Reconcile amended experiments without counting invalidated runs as evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

from score_evolution_matrix import contrast, mean_group


LEGACY=['evolved_safe_ca_jepa','safe_residual_ca_jepa','residual_numerical','cnn_gru','convlstm']
SUITES={'matrix':LEGACY,'matrix_repaired_v2':['bounded_temporal_ca_jepa','bounded_static_ca_jepa','bounded_numerical'],
        'transfer_frozen_v2':['bounded_temporal_ca_jepa'],'transfer_finetuned_v2':['bounded_temporal_ca_jepa']}


def read(path):return json.loads(Path(path).read_text())


def zero_reference_diagnostic(root):
    result={'analysis_class':'posthoc_development_sanity_check','prediction':0.0,
            'role_in_selection':'Excluded from the frozen primary package selection policy; reported irrespective of score',
            'reason':'Quantify error from always predicting a closed wound on already-reused development outcomes','roles':{}}
    for role in ['select','calibration','test']:
        path=root/'matrix/residual_numerical/seed_11'/f'predictions_{role}_clean.json'
        if not path.exists():return None
        rows=read(path)
        if any(row['failure'] for row in rows if row['eligible']):raise ValueError('Reference rows must retain every eligible outcome')
        groups=mean_group(rows,lambda row:abs(row['target']))
        horizons={str(t):float(np.mean(list(mean_group([x for x in rows if x['target_time']==t],lambda x:abs(x['target'])).values()))) for t in sorted({x['target_time'] for x in rows})}
        result['roles'][role]={'movie_mae':float(np.mean(list(groups.values()))),'group_mae':groups,
            'per_horizon_mae':horizons,'eligible_outcomes':sum(x['eligible'] for x in rows),
            'source_predictions':str(path.relative_to(root)),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    (root/'posthoc_zero_diagnostic.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def write_report(root, summary):
    lines=['# Reconciled CA-JEPA development results','',
        f"Status: **{summary['status']}**. {summary['completed_valid_runs']}/50 valid planned seed runs completed.",
        'Invalidated anchor runs remain preserved and are excluded from the counts and comparisons below.','',
        '| Arm | Completed seeds | Mean seed movie MAE ± seed SD | Exact-mixture MAE | Selection MAE |',
        '|---|---:|---:|---:|---:|']
    for key,value in summary['models'].items():
        complete=value['complete'];groups=value['mean_seed_group_mae']['test_clean']
        seed_errors=[float(np.mean(list(seed['conditions']['test_clean']['group_mae'].values())))
                     for seed in value['seeds'] if seed['conditions']['test_clean']['group_mae'] is not None]
        mae=(f'{np.mean(list(groups.values())):.6f} ± {np.std(seed_errors,ddof=1):.6f}'
             if groups and len(seed_errors)>1 else 'pending/failure')
        mixture=value.get('exact_mixture_ensemble',{}).get('test_clean',{}).get('all_case_mae')
        mixture_text=f'{mixture:.6f}' if mixture is not None else 'pending/failure'
        select=f"{value['mean_selection_mae']:.6f}" if complete else 'pending'
        lines.append(f"| {key} | {len(value['seeds'])}/5 | {mae} | {mixture_text} | {select} |")
    lines+=['',f"Selection-chosen numerical comparator: `{summary['selected_numerical_comparator']}`.",
        f"Selection-chosen bounded image initialization: `{summary['selected_image_candidate']}`.",
        ('All selection candidates are complete. Test scores did not select these arms.' if summary['status']=='complete_development_only'
         else 'Selections remain provisional while any candidate is incomplete. Test scores do not select these arms.'),'',
        'The primary estimand averages movie MAE across seeds. Exact predictive-mixture ensemble results, per-horizon metrics, '
        'seed dispersion, coverage, intervention effects and every failed eligible prediction are retained in `campaign_summary.json`. '
        'These estimands must not be conflated. Seed SD describes variation among fitted seeds; '
        'it is not a standard error or an increase in the number of biological units.','',
        'All results reuse historical GigaDB development outcomes: five acquisition movies, eight eligible outcomes, '
        'and unresolved preparation/plate/well hierarchy. Forecast coordinates 24 and 36 from cutoff 12 are acquisition indices, not verified hours. '
        'Bootstrap intervals are descriptive, exclude model-refitting uncertainty, and are not multiplicity-adjusted confirmation. '
        'Five calibration movies produce an unbounded 90% simultaneous group-conformal interval.']
    candidate=summary['selected_image_candidate']
    if candidate:
        result=summary['comparisons'][candidate]['against_selection_chosen_numerical']
        lines+=['',f"Selected image minus numerical mean MAE difference: {result.get('mean_difference')}; "
            f"descriptive 95% interval {result.get('interval95')}; movies harmed {result.get('units_harmed')}/5."]
        selected=summary['models'][candidate]
        lines+=['', '## Selected image model: all retained test conditions', '',
                '| Condition | Mean seed movie MAE | Failed / eligible predictions across fits |',
                '|---|---:|---:|']
        for condition,groups in selected['mean_seed_group_mae'].items():
            if not condition.startswith('test_'):
                continue
            score=f'{np.mean(list(groups.values())):.6f}' if groups else 'not defined: incomplete/failed'
            failed=sum(seed['conditions'][condition]['failures'] for seed in selected['seeds'])
            eligible=sum(seed['conditions'][condition]['eligible'] for seed in selected['seeds'])
            lines.append(f'| {condition} | {score} | {failed}/{eligible} |')
        lines+=['', 'Prediction counts above include repeated outcomes across fitted seeds, not additional biological units. '
                'All-input absence is a deliberate failure condition. Image removal and donor shuffling preserve the observed numerical history; '
                'repeated first frames also change appearance history and do not isolate motion alone.']
        lines+=['', '## Selected models: exact-mixture uncertainty diagnostics', '',
                '| Role | NLL | Empirical 90% marginal coverage | Mean interval width | Failed eligible predictions |',
                '|---|---:|---:|---:|---:|']
        for role,key in [('Image',candidate),('Numerical',summary['selected_numerical_comparator'])]:
            metrics=summary['models'].get(key,{}).get('exact_mixture_ensemble',{}).get('test_clean')
            if metrics is None:
                continue
            fields=['pending/failure' if metrics[name] is None else f'{metrics[name]:.6f}'
                    for name in ['nll','coverage90','interval_width']]
            lines.append(f"| {role} | {' | '.join(fields)} | {metrics['failed_labels']} |")
        lines+=['', 'These are the model distributions on reused development movies. Their marginal coverage is distinct '
                'from group-conformal simultaneous coverage; the 90% group-conformal radius is unbounded with five calibration movies.']
    optimization_path=root/'optimization_audit.json'
    bound_path=root/'trained_bound_audit.json'
    if optimization_path.exists() and bound_path.exists():
        optimization,bounds=read(optimization_path),read(bound_path)
        if optimization.get('audited_runs')==50 and bounds.get('audited_checkpoints')==25:
            lines+=['', '## Executed optimization and checkpoint checks', '',
                    f"Optimization histories checked: 50; fitting updates: {optimization['total_fit_updates']}; "
                    f"runs reaching the epoch cap: {optimization['reached_epoch_cap']}; "
                    f"selected checkpoints within five epochs of their stopping point: {optimization['selected_near_end']}. "
                    'The declared finite budget does not establish optimization convergence.', '',
                    'All 25 corrected checkpoints passed finite-output, reported-median bound, image-independent-anchor '
                    'and missing-image fallback checks. Ten transfer encoder states were compared with the retained pretraining state; '
                    'frozen states must remain bitwise unchanged. These are numerical/engineering contracts, not evidence of forecasting benefit.']
    if summary.get('posthoc_zero_diagnostic'):
        roles=summary['posthoc_zero_diagnostic']['roles']
        lines+=['',f"Post-hoc constant-zero diagnostic: test movie MAE {roles['test']['movie_mae']:.6f}; "
                f"selection movie MAE {roles['select']['movie_mae']:.6f}. This closed-wound constant is reported "
                'to expose endpoint scale and was excluded from the frozen primary model-selection policy.']
    lines+=['','Independent confirmation: **NOT EVALUATED**. Controlled-data inquiry was sent; access/DTA and biological mapping remain pending. '
        'WHAD parent metadata and Dryad porcine data/endpoint admission remain unresolved. '
        'No cross-laboratory, animal-held-out, molecular, clinical or prospective efficacy claim follows from this campaign.','',
        'See `docs/EVOLUTION_EXECUTION_20261126.md`, `anchor_invalidation_and_amendment.json`, '
        '`package_selection_policy.json`, and all immutable source/receipt directories for scope and provenance.']
    (root/'RESULTS.md').write_text('\n'.join(lines)+'\n')


def export_package(root, summary):
    destination=root/'model_package'
    destination.mkdir(exist_ok=False)
    for role,key in [('image',summary['selected_image_candidate']),('numerical',summary['selected_numerical_comparator'])]:
        if key.startswith('baseline/'):
            folder=destination/role;folder.mkdir()
            for name in ['protocol.json','baseline_results.json','selection_baselines.json']:
                shutil.copy2(root/'matrix'/name,folder/name)
            (folder/'algorithm.json').write_text(json.dumps({'algorithm':key,'requires_fit_reconstruction':True,
                'source':'matrix/source_snapshot','training_dataset':'data/public/processed_index_256'},indent=2)+'\n')
            continue
        suite,method=key.split('/')
        folder=destination/role
        shutil.copytree(root/suite/'source_snapshot',folder/'source_snapshot')
        shutil.copytree(root/suite/method,folder/method)
        shutil.copy2(root/suite/'protocol.json',folder/'protocol.json')
        if (root/suite/'window_equivalence.json').exists():
            shutil.copy2(root/suite/'window_equivalence.json',folder/'window_equivalence.json')
    shutil.copy2('scripts/predict.py',destination/'predict.py')
    if (root/'run_window_equivalent.py').exists():
        shutil.copy2(root/'run_window_equivalent.py',destination/'run_window_equivalent.py')
        shutil.copy2(root/'window_runtime_amendment.json',destination/'window_runtime_amendment.json')
    for name in ['environment.json','requirements-tested.txt','requirements-host-closure.txt','dependency_closure.json','package_selection_policy.json',
                 'anchor_invalidation_and_amendment.json','campaign_summary.json','trained_bound_audit.json','optimization_audit.json','posthoc_zero_diagnostic.json','RESULTS.md']:
        shutil.copy2(root/name,destination/name)
    shutil.copy2('docs/EVOLUTION_SCOPE_20261126.md',destination/'STUDY_SCOPE.md')
    shutil.copy2('docs/EVOLUTION_MODEL_FLOW_20261126.md',destination/'MODEL_FLOW.md')
    attribution='''# Data attribution

The forecasting corpus is GigaDB 100118, *Live time-lapse dataset of in vitro
wound healing experiments*, by A. Zaritsky, S. Natan, D. Kaplan,
E. Ben-Jacob and I. Tsarfaty (2015): https://doi.org/10.5524/100118.
Its associated article is https://doi.org/10.1186/s13742-015-0049-6. Preserve
original source-image attribution, including the Cell Image Library CC BY 3.0
notice where applicable. Per-file rights and acquisition-clock caveats are
retained in the project's docs/DATA.md. This package does not relicense raw data.

Microscopy pretraining uses only the QPI adherent-cell subset from Tomas Vicar,
Jiri Chmelik, Roman Jakubicek, Larisa Chmelikova, Jaromir Gumulec, Jan Balvan,
Ivo Provaznik and Radim Kolar: *Annotated quantitative phase microscopy cell
dataset of various adherent cell lines for segmentation purposes*,
https://doi.org/10.5281/zenodo.5153251, CC BY 4.0.
The selected mirror is einarolafsson/live-cell-segmentation-dataset at revision
ed89d1d0e2761e3fe650593fd4a87a937cfeb981, source qpi_phase_adherent.
Only 448 source training fields and 48 validation fields were used; no source
test images or forecasting outcomes entered reconstruction pretraining.
The mixed-source mirror was not adopted wholesale.

No WHAD, controlled-cohort or porcine forecasting data were used to train these
checkpoints. HUVEC images were used in the overlap audit, not to fit these
forecasting weights. All supplied model results remain development evidence.
'''
    (destination/'DATA_ATTRIBUTION.md').write_text(attribution)
    image_suite,image_method=summary['selected_image_candidate'].split('/')
    numerical_method=summary['selected_numerical_comparator'].split('/')[1]
    numerical_example=('The selected numerical comparator is a classical algorithm; see numerical/algorithm.json.'
        if summary['selected_numerical_comparator'].startswith('baseline/') else f'''
```sh
PYTHONPATH={destination}/numerical/source_snapshot .venv/bin/python {destination}/predict.py --checkpoint {destination}/numerical/{numerical_method}/seed_11/checkpoint.pt --dataset data/public/processed_index_256 --groups SN29_L5 --cutoff 12 --future-times 24 36 --clock-unit acquisition_index --output results/my_new_numerical_forecast.json
```
''')
    card=f'''# CA-JEPA research model bundle

Status: completed development training; **no independent biological confirmation**.

Selected image candidate: `{summary['selected_image_candidate']}`.
Selected numerical comparator: `{summary['selected_numerical_comparator']}`.
Selection uses mean selection-group MAE over all five seeds, never test ranking.
All five checkpoints and their original receipts are retained for each neural arm.

The frozen package policy recommends the numerical comparator for default
inference until admitted external validation supports image utility. The image
candidate is supplied separately for research; selection within the image family
does not establish that images are beneficial.

`RESULTS.md` reports every arm, seed dispersion, exact-mixture scores and image
interventions. `STUDY_SCOPE.md` records executed, blocked and deferred work;
`MODEL_FLOW.md` describes the corrected architecture and evidence flow.

Inputs are 256px grayscale images, normalized gap-area history, masks and declared
metadata. The model forecasts acquisition indices 24 and 36 from prefix index 12.
These are not verified hours. The training corpus has 31 repeatedly studied movies;
the historical evaluation has five movies and eight eligible outcomes. Biological
parent relationships, cross-laboratory transfer and clinical performance are unestablished.
The source paper describes replicated experiments; preparation/day/plate/well
relationships are not separately resolved in this forecasting manifest.

Each bounded image member limits its reported median correction to 0.125 area
units relative to its own image-independent learned numerical anchor. No bound
relative to the mean anchor is asserted for the five-seed mixture ensemble.
The anchor weights are jointly optimized during training; image-absence returns
that fitted member's anchor. The separately fitted numerical arm provides the
empirical comparator. That architectural
bound is not a no-harm performance guarantee. Five calibration groups yield an
unbounded distribution-free 90% group interval. The package is for research.

This bundle supports inference from retained weights. Retraining the complete
study also requires the separately retained raw-data provenance, pretraining
checkpoint, all-arm run artifacts and analysis scripts in the project. No raw
microscopy data or complete runtime environment is redistributed in this bundle.

Example default numerical inference for the predeclared seed 11:
{numerical_example}

Example research-image inference for the predeclared seed 11 (using the original
verified dataset; this is not a recommendation to replace the numerical default):

```sh
PYTHONPATH={destination}/image/source_snapshot .venv/bin/python {destination}/predict.py --checkpoint {destination}/image/{image_method}/seed_11/checkpoint.pt --dataset data/public/processed_index_256 --groups SN29_L5 --cutoff 12 --future-times 24 36 --clock-unit acquisition_index --output results/my_new_issued_forecast.json
```

Use a new immutable output path. The script verifies checkpoint and source hashes.
This example is a single member. Exact five-seed mixture results are retained in
the campaign's `ensembles` artifacts; averaging seed medians is not that mixture.
Do not substitute a physical-time external cohort without a new admitted protocol.
'''
    (destination/'MODEL_CARD.md').write_text(card)
    hashes={str(p.relative_to(destination)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(destination.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
    (destination/'SHA256SUMS.json').write_text(json.dumps(hashes,indent=2)+'\n')
    return destination


def main():
    parser=argparse.ArgumentParser();parser.add_argument('root',type=Path);parser.add_argument('--finalize',action='store_true')
    args=parser.parse_args();root=args.root
    summary={'status':'incomplete','expected_valid_runs':50,'completed_valid_runs':0,'studies':{},'models':{},
             'claim_boundary':'Historical development only; confirmation and external biological validation not evaluated.',
             'invalidated_runs':read(root/'anchor_invalidation_and_amendment.json')['invalidated_runs']}
    for suite,methods in SUITES.items():
        path=root/suite
        if not (path/'protocol.json').exists():summary['studies'][suite]={'status':'not_started'};continue
        output=path/('legacy_evidence_summary.json' if suite=='matrix' else 'evidence_summary.json')
        subprocess.run([sys.executable,'scripts/score_evolution_matrix.py',str(path),'--methods',*methods,'--output',str(output)],check=True,capture_output=True,text=True)
        data=read(output)
        summary['studies'][suite]={k:data[k] for k in ['status','expected_runs','completed_runs','failures']}
        summary['completed_valid_runs']+=data['completed_runs']
        for method,value in data['methods'].items():summary['models'][suite+'/'+method]=value
    complete=summary['completed_valid_runs']==50 and all(x['status']=='complete' for x in summary['studies'].values())
    numeric={'baseline/'+k:v for k,v in read(root/'matrix/selection_baselines.json')['selection_mae'].items()}
    for key in ['matrix/residual_numerical','matrix_repaired_v2/bounded_numerical']:
        if key in summary['models'] and summary['models'][key]['complete']:numeric[key]=summary['models'][key]['mean_selection_mae']
    selected=min(numeric,key=numeric.get);summary['selected_numerical_comparator']=selected
    if selected.startswith('baseline/'):
        data=np.load(root/'matrix'/f"{selected.split('/')[1]}_predictions.npz")
        reference={str(g):float(np.mean(np.abs(data['prediction'][data['groups']==g]-data['target'][data['groups']==g])[data['mask'][data['groups']==g]])) for g in np.unique(data['groups'])}
    else:reference=summary['models'][selected]['mean_seed_group_mae']['test_clean']
    candidates=read(root/'package_selection_policy.json')['image_candidates']
    eligible={x['suite']+'/'+x['method']:summary['models'][x['suite']+'/'+x['method']]['mean_selection_mae'] for x in candidates
              if x['suite']+'/'+x['method'] in summary['models'] and summary['models'][x['suite']+'/'+x['method']]['complete']}
    summary['selected_image_candidate']=min(eligible,key=eligible.get) if eligible else None
    summary['comparisons']={}
    for key,value in summary['models'].items():
        clean=value['mean_seed_group_mae']['test_clean']
        entry={'against_selection_chosen_numerical':contrast(clean,reference)}
        for condition in ['test_image_absent','test_image_shuffled','test_temporal_static']:
            entry[condition+'_minus_clean']=contrast(value['mean_seed_group_mae'].get(condition),clean)
        summary['comparisons'][key]=entry
    a=summary['models'].get('matrix_repaired_v2/bounded_temporal_ca_jepa',{}).get('mean_seed_group_mae',{}).get('test_clean')
    b=summary['models'].get('matrix_repaired_v2/bounded_static_ca_jepa',{}).get('mean_seed_group_mae',{}).get('test_clean')
    summary['temporal_minus_static']=contrast(a,b)
    summary['posthoc_zero_diagnostic']=zero_reference_diagnostic(root)
    summary['status']='complete_development_only' if complete else 'incomplete'
    (root/'campaign_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    write_report(root,summary)
    if args.finalize:
        if not complete:raise RuntimeError('Refusing final package: declared valid experiments are incomplete or failed')
        audit=read(root/'trained_bound_audit.json')
        if audit.get('auditor_script_sha256')!=hashlib.sha256(Path('scripts/audit_trained_bounds.py').read_bytes()).hexdigest():
            raise RuntimeError('Refusing final package: trained contract auditor changed')
        if not audit['all_expected_available'] or audit['audited_checkpoints']!=25:
            raise RuntimeError('Refusing final package: all repaired trained checkpoints need a contract audit')
        for record in audit['records']:
            path=root/record['run']/'checkpoint.pt'
            if record['checkpoint_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or record['status']!='passed':
                raise RuntimeError('Trained contract audit is stale or failed')
        optimization=read(root/'optimization_audit.json')
        if optimization['status']!='passed_complete' or optimization['audited_runs']!=50:
            raise RuntimeError('Refusing final package: complete optimization-history audit required')
        for record in optimization['records']:
            folder=root/record['run']
            if record['history_sha256']!=hashlib.sha256((folder/'history.json').read_bytes()).hexdigest():
                raise RuntimeError('Optimization-history audit is stale')
            if record['checkpoint_sha256']!=hashlib.sha256((folder/'checkpoint.pt').read_bytes()).hexdigest():
                raise RuntimeError('Optimization audit checkpoint is stale')
        print(export_package(root,summary))
    print(json.dumps({k:v for k,v in summary.items() if k not in ['models','comparisons','invalidated_runs']},indent=2))


if __name__=='__main__':main()
