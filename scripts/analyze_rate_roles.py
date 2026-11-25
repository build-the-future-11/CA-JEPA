#!/usr/bin/env python3
"""Measure rate-baseline difficulty across the unchanged development roles."""
from pathlib import Path
import hashlib
import json
import numpy as np
from ca_jepa.data import Trajectory, make_batch, select_groups
from ca_jepa.baselines import constant_rate
from ca_jepa.metrics import regression_metrics
from ca_jepa.cli import source_digest

root=Path(__file__).resolve().parents[1]
dataset=root/'data/public/processed_index'
manifest=json.loads((dataset/'manifest.json').read_text());data=[]
for record in manifest['records']:
    with np.load(dataset/record['file'],allow_pickle=False) as arrays:
        values={k:arrays[k] for k in ('times','target','target_mask','image_mask','metadata')}
        # The numerical baseline never reads images. Retain real image masks
        # so the causal feature builder is otherwise identical.
        values['images']=np.zeros((len(values['times']),1,1,1),dtype=np.float32)
        data.append(Trajectory(**{k:record[k] for k in ('experiment_id','specimen_id','field_id','condition','source')},**values))
splits=json.loads((root/'results/continuation_20261119/splits.json').read_text())
report={}
for role in ('fit','meta','select','calibration','test'):
    batch=make_batch(select_groups(data,splits[role]),12.,[24.,36.])
    prediction=constant_rate(batch)
    report[role]=regression_metrics(prediction,batch['target'],batch['target_mask'],
                                    batch['group_ids'],batch['specimen_ids'],batch['field_ids'])
    if role=='test':
        with np.load(root/'results/public_256_residual_v2/constant_rate_predictions.npz',allow_pickle=False) as old:
            if not np.array_equal(prediction.numpy(),old['prediction']):raise RuntimeError('Baseline reproduction changed')
record={'scope':'Numerical-only baseline across fixed roles; placeholder image tensors are not read by constant_rate. Test predictions verified bitwise equal to the retained 256-pixel baseline. No model or selection policy changed.',
        'source_sha256':source_digest(),
        'manifest_sha256':hashlib.sha256((dataset/'manifest.json').read_bytes()).hexdigest(),'roles':report}
(root/'results/continuation_20261119/rate_by_role.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
print({role:round(v['mae'],6) for role,v in report.items()})
