#!/usr/bin/env python3
"""Atomically add finalized secondary seed directories to the primary cache."""
from pathlib import Path
import argparse,hashlib,json,shutil

p=argparse.ArgumentParser();p.add_argument('--primary',required=True);p.add_argument('--secondary',required=True);args=p.parse_args()
primary=Path(args.primary)/'suite';secondary=Path(args.secondary)/'suite'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if read(primary/'protocol.json')!=read(secondary/'protocol.json'):raise RuntimeError('Worker protocols differ')
merged=[]
for receipt_path in sorted((secondary/'fourier_learned_ca').glob('seed_*/receipt.json')):
    record=read(receipt_path)
    if not record.get('source_sha256'):continue
    source=receipt_path.parent;target=primary/source.relative_to(secondary)
    if sha(source/'checkpoint.pt')!=record['checkpoint_sha256']:raise RuntimeError('Secondary checkpoint is invalid')
    if target.exists():
        if not (target/'receipt.json').exists():raise RuntimeError('Primary has an unfinalized slot; stop and preserve it before merging')
        if any(not (target/f.name).exists() or sha(target/f.name)!=sha(f) for f in source.iterdir() if f.is_file()):
            raise RuntimeError('Conflicting completed seed evidence')
        continue
    target.parent.mkdir(parents=True,exist_ok=True)
    staging=target.with_name('.'+target.name+'.ready')
    if staging.exists():raise RuntimeError('Unresolved staged copy')
    shutil.copytree(source,staging,symlinks=True)
    if any(sha(staging/f.name)!=sha(f) for f in source.iterdir() if f.is_file()):raise RuntimeError('Merge copy verification failed')
    staging.rename(target);merged.append(record['seed'])
print(json.dumps({'merged_learned_seeds':merged}))
