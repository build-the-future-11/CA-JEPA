#!/usr/bin/env python3
"""Separate batch and CPU-thread roundoff without changing the trained model."""
from pathlib import Path
import hashlib
import argparse
import json
import torch
from ca_jepa.cli import source_digest
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.data import load_trajectories, make_batch, select_groups
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import evaluate, seed_all

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/fourier_20261119'
run=ROOT/'results/public_256_fourier_v1/fourier_learned_ca/seed_11'
parser=argparse.ArgumentParser();parser.add_argument('--threads',type=int,choices=(1,2),required=True);args=parser.parse_args()
seed_all(11,args.threads)
receipt=json.loads((run/'receipt.json').read_text())
assert source_digest()==receipt['source_sha256']
checkpoint=run/'checkpoint.pt'
assert hashlib.sha256(checkpoint.read_bytes()).hexdigest()==receipt['checkpoint_sha256']
saved=torch.load(checkpoint,map_location='cpu',weights_only=True)
assert saved['seed']==11
assert torch.get_num_threads()==args.threads
model=CAJEPA(ModelConfig(**saved['model_config']))
model.load_state_dict(saved['model_state']);model.eval()
dataset=ROOT/'data/public/processed_index_256'
trajectories=load_trajectories(dataset,verify=True)
scaler=Standardizer(**saved['preprocessing'])
groups=receipt['splits']['test']
key=lambda row:tuple(row[k] for k in ('group','specimen','field','cutoff','target_time'))
reference={key(row):row for row in json.loads((run/'predictions_test_clean.json').read_text())}
records=[]
for threads in (args.threads,):
    for style in ('joint','individual'):
        rows=[]
        for members in ([groups] if style=='joint' else [[g] for g in groups]):
            batch=scaler.transform(make_batch(select_groups(trajectories,members),12,[24,36]))
            rows.extend(evaluate(model,batch)[0])
        errors={};exact=True
        for row in rows:
            original=reference[key(row)]
            for name,value in row.items():
                if isinstance(value,(int,float)) and not isinstance(value,bool):
                    error=abs(value-original[name]);errors[name]=max(errors.get(name,0.),error)
                    exact &= error==0
                else:assert value==original[name]
        records.append({'cpu_threads':threads,'batch_style':style,'rows':len(rows),
                        'all_numeric_fields_exact':bool(exact),'maximum_absolute_difference_by_field':errors})
paths=[Path(__file__).resolve(),checkpoint,run/'receipt.json',run/'predictions_test_clean.json',
       OUT/'inference_predictions.json',OUT/'inference_predictions_metadata.json',
       OUT/'inference_verification_initial_failure.log',OUT/'inference_verifier_initial.py',dataset/'manifest.json']
result={'status':'complete','source_sha256':source_digest(),'records':records,
        'input_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'scope':'Post hoc arithmetic diagnostic in a fresh process with its declared CPU thread count set before tensor work. It follows the initial all-field absolute-tolerance failure. No training or forecast corrections.'}
(OUT/f'inference_roundoff_threads_{args.threads}.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='input_sha256'},indent=2))
