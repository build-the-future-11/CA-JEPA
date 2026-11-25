#!/usr/bin/env python3
"""Reproduce the retained seed-23 failure using the identical queried tensors."""
from pathlib import Path
import argparse
import json
import tempfile
import traceback
import numpy as np
import torch
import yaml
from ca_jepa.data import Trajectory
import ca_jepa.meta as meta
import ca_jepa.training as training
from ca_jepa.training import train_run

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--source-label',default='frozen_v2');parser.add_argument('--max-meta-updates',type=int,default=0);args=parser.parse_args()
out=root/'results/continuation_20261119'/('meta_diagnostic_'+args.source_label)
out.mkdir(exist_ok=False)
cfg=yaml.safe_load((root/'configs/public_256_residual_v2.yaml').read_text())
splits=json.loads((root/'results/continuation_20261119/splits.json').read_text())
dataset=root/'data/public/processed_index_256'
manifest=json.loads((dataset/'manifest.json').read_text());data=[]
for record in manifest['records']:
    with np.load(dataset/record['file'],allow_pickle=False) as a:
        # All query tensors are unchanged; unqueried suffix frames are not loaded
        # into the training process. This reduces diagnostic memory only.
        keep=(a['times']<=cfg['cutoff'])|np.isin(a['times'],cfg['future_times'])
        arrays={k:a[k][keep] for k in ('times','images','target','target_mask','image_mask')}
        arrays['metadata']=a['metadata']
        data.append(Trajectory(**{k:record[k] for k in ('experiment_id','specimen_id','field_id','condition','source')},**arrays).validate())
original=meta.protected_score
calls=[]
def scalar(value):
    value=float(value)
    return value if np.isfinite(value) else str(value)
def inspect(model,batch,output,config):
    score=original(model,batch,output,config)
    row={'call':len(calls)+1,'score':scalar(score.detach()),'groups':batch['group_ids']}
    for name in ('mu','sigma','weights','zero_logit'):
        value=output[name].detach()
        row[name]={'min':scalar(value.min()),'max':scalar(value.max()),'finite':bool(torch.isfinite(value).all())}
    calls.append(row)
    if not torch.isfinite(score):
        torch.save({'output':{k:v.detach() for k,v in output.items() if torch.is_tensor(v)},
                    'batch':{k:v for k,v in batch.items() if k in ('target','target_mask','group_ids','specimen_ids','field_ids')},
                    'loss_config':config.__dict__,'model_config':model.config.__dict__},out/'nonfinite_score.pt')
    return score
meta.protected_score=inspect
class DiagnosticFinished(Exception):pass
original_step=training.meta_step
meta_updates=[]
def step(*a,**k):
    result=original_step(*a,**k);meta_updates.append(result)
    if args.max_meta_updates and len(meta_updates)>=args.max_meta_updates:raise DiagnosticFinished()
    return result
training.meta_step=step
status='completed';error=None
try:
    with torch.autograd.detect_anomaly(check_nan=True):
        train_run(data,splits,cfg,'residual_ca_jepa',23,Path(tempfile.mkdtemp(prefix='ca_jepa_meta_diagnostic_'))/'run')
except DiagnosticFinished:
    status='passed_previously_failing_update'
except Exception as e:
    status='reproduced_exception';error={'type':type(e).__name__,'message':str(e)};traceback.print_exc()
(out/'diagnostic.json').write_text(json.dumps({'status':status,'error':error,'outer_calls':calls,'successful_meta_updates':meta_updates,
    'scope':'Diagnostic reproduction, not a new scientific seed result. Same queried source tensors; unqueried suffix frames omitted.'},indent=2)+'\n')
print(status,flush=True)
