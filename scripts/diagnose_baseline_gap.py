#!/usr/bin/env python3
"""Read-only diagnostics of retained v1 traces; associations are not causal proofs."""
from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parents[1];result={}
for suite in ('engineering_v1','public_v1','public_full_capacity_v1'):
    rows=[]
    for seed in (11,23,37,51,71):
        run=root/'results'/suite/'ca_jepa'/f'seed_{seed}'
        receipt=json.loads((run/'receipt.json').read_text());history=json.loads((run/'history.json').read_text())
        warmup=receipt['configuration']['warmup_epochs'];before=history[warmup-1];after=history[warmup]
        a=float(np.mean([s['gradient_norm'] for s in before['steps']]))
        b=float(np.mean([s['gradient_norm'] for s in after['steps']]))
        raw=np.array(after['steps'][0]['raw_auxiliaries']);normalized=np.array(after['steps'][0]['normalized_auxiliaries'])
        rows.append({'seed':seed,'selected_epoch':receipt['selected_epoch'],'selected_before_controller':receipt['selected_epoch']<warmup,
                     'warmup_last_gradient_norm':a,'first_adaptive_gradient_norm':b,'gradient_norm_ratio':b/a,
                     'normalization_multiplier':np.divide(normalized,raw,out=np.zeros_like(raw),where=raw>0).tolist(),
                     'first_selection_mae':history[0]['selection_mae'],'final_selection_mae':history[-1]['selection_mae'],
                     'selected_selection_mae':receipt['selection_mae'],'epochs_run':receipt['epochs_run'],
                     'selection_at_budget_end':receipt['selected_epoch']==receipt['configuration']['epochs']-1,
                     'fraction_updates_clipped':float(np.mean([s['gradient_norm']>1 for e in history for s in e['steps']]))})
    baselines=json.loads((root/'results'/suite/'baseline_results.json').read_text())
    ensembles=json.loads((root/'results'/suite/'ensemble_summary.json').read_text())
    result[suite]={'runs':rows,'median_warmup_gradient_jump':float(np.median([r['gradient_norm_ratio'] for r in rows])),
                   'warmup_selected':sum(r['selected_before_controller'] for r in rows),'budget_end_selected':sum(r['selection_at_budget_end'] for r in rows),
                   'ca_mae':ensembles['methods']['ca_jepa']['conditions']['test_clean']['mae'],
                   'constant_rate_mae':baselines['constant_rate']['mae'],'gaussian_process_mae':baselines['gaussian_process']['mae']}
out=root/'results/continuation_20261119/baseline_gap_diagnosis.json'
out.write_text(json.dumps({'scope':'Retained-history diagnostics; new controlled ablations are required for attribution. No hyperparameter was selected from new test outcomes.','studies':result},indent=2)+'\n')
print(json.dumps({k:{q:v[q] for q in ('median_warmup_gradient_jump','warmup_selected','budget_end_selected','ca_mae','constant_rate_mae')} for k,v in result.items()},indent=2))
