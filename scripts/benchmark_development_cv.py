#!/usr/bin/env python3
"""Nested acquisition-held-out curve/ridge controls on reused GigaDB data.

GigaDB's existing processed index uses acquisition steps, not verified hours.
This script preserves that clock and never pools it with external physical time.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from ca_jepa.cli import trajectory_digest
from ca_jepa.data import load_trajectories, make_batch
from ca_jepa.external_benchmark import ForecastCase, curve_predictions, nested_ridge_predictions, _unit_errors


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--dataset',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    trajectories=load_trajectories(args.dataset)
    batch=make_batch(trajectories,12.,[24.,36.])
    cases=[]
    for i,tr in enumerate(trajectories):
        for h,target_time in enumerate((24.,36.)):
            if not batch['target_mask'][i,h]:continue
            valid=batch['numerical_mask'][i]
            cases.append(ForecastCase('giga_acquisition_clock',tr.condition,tr.experiment_id,tr.field_id,
                tuple(batch['times'][i,valid].tolist()),tuple((batch['numerical'][i,valid,0]*100).tolist()),
                target_time,float(batch['target'][i,h])*100))
    frozen={'evidence':'exploratory_development','clock':'acquisition steps; not hours',
            'dataset_sha256':trajectory_digest(trajectories),'cases':len(cases),'acquisition_units':len(trajectories),
            'methods':['persistence','linear','linear_nonincreasing','exponential_nonincreasing','ridge_residual'],
            'ridge_penalties':[.01,.1,1.,10.,100.], 'selection':'nested leave-acquisition-out; both horizons remain with their movie'}
    (args.output/'protocol.json').write_text(json.dumps(frozen,indent=2)+'\n')
    predictions={name:np.array([curve_predictions(c)[name] for c in cases]) for name in frozen['methods'][:-1]}
    predictions['ridge_residual'],penalties=nested_ridge_predictions(cases)
    summary={}
    rows=[]
    for name,predicted in predictions.items():
        groups={g:value/100 for g,value in _unit_errors(cases,predicted).items()}
        summary[name]={'acquisition_balanced_mae':float(np.mean(list(groups.values()))),'group_mae':groups,
                       'per_horizon_mae':{str(t):float(np.mean([abs(p-c.target)/100 for c,p in zip(cases,predicted) if c.target_time==t])) for t in (24.,36.)}}
        rows.extend({'method':name,'group':c.analysis_unit,'target_time':c.target_time,'prediction':float(p)/100,
                     'target':c.target/100} for c,p in zip(cases,predicted))
    (args.output/'predictions.json').write_text(json.dumps(rows,indent=2)+'\n')
    (args.output/'summary.json').write_text(json.dumps({'status':'complete','methods':summary,'selected_penalties':penalties,
        'limitation':'Acquisition-level development CV; biological parent independence unverified.'},indent=2)+'\n')
    print(json.dumps({name:values['acquisition_balanced_mae'] for name,values in summary.items()},indent=2))


if __name__=='__main__':main()
