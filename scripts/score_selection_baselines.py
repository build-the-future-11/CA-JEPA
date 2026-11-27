#!/usr/bin/env python3
"""Reconstruct numerical selection scores without consulting test predictions."""
import argparse
import json
from pathlib import Path

import torch

from ca_jepa.baselines import constant_rate, persistence, exponential_decay, GaussianProcessBaseline, RidgeResidualBaseline
from ca_jepa.data import load_trajectories, make_batch, select_groups
from ca_jepa.metrics import regression_metrics


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--matrix',type=Path,required=True)
    parser.add_argument('--dataset',type=Path,required=True);args=parser.parse_args();torch.set_num_threads(1)
    protocol=json.loads((args.matrix/'protocol.json').read_text());cfg=protocol['config'];splits=protocol['splits']
    data=load_trajectories(args.dataset)
    fit=make_batch(select_groups(data,splits['fit']+splits['meta']),cfg['cutoff'],cfg['future_times'])
    select=make_batch(select_groups(data,splits['select']),cfg['cutoff'],cfg['future_times'])
    saved=json.loads((args.matrix/'baseline_results.json').read_text())
    length=min(saved['gp_selection_trials'],key=lambda x:x['selection_mae'])['length_scale']
    penalty=min(saved['ridge_selection_trials'],key=lambda x:x['selection_mae'])['penalty']
    outputs={'persistence':persistence(select),'constant_rate':constant_rate(select),'exponential_decay':exponential_decay(select),
             'ridge_residual':RidgeResidualBaseline(penalty).fit(fit).predict(select),
             'gaussian_process':GaussianProcessBaseline(length).fit(fit).predict(select)}
    scores={name:regression_metrics(prediction,select['target'],select['target_mask'],select['group_ids'],select['specimen_ids'],select['field_ids'])['mae'] for name,prediction in outputs.items()}
    result={'selection_mae':scores,'selection_groups':splits['select'],'test_used_for_selection':False}
    (args.matrix/'selection_baselines.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
