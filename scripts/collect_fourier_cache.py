#!/usr/bin/env python3
"""Restore a completed local-cache suite without replacing retained seed evidence."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import shutil

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--cache',required=True)
args=parser.parse_args()
cache=Path(args.cache).resolve()
directory=ROOT/'results/fourier_20261119'
plan=json.loads((directory/'plan.json').read_text())
source=cache/'suite';destination=ROOT/plan['suite']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
protocol=read(source/'protocol.json')
if protocol!=read(destination/'protocol.json'):
    raise RuntimeError('Cache protocol differs from the retained suite')
summary=read(source/'summary.json')
if summary['completed_runs']+len(summary['failed_runs'])!=plan['planned_runs']:
    raise RuntimeError('Every declared slot must resolve before final collection')
if protocol['source_sha256']!=plan['source_sha256']:
    raise RuntimeError('Cache source differs from the frozen plan')
for p in source.glob('*/seed_*/receipt.json'):
    receipt=read(p)
    if receipt.get('source_sha256')!=plan['source_sha256'] or sha(p.parent/'checkpoint.pt')!=receipt['checkpoint_sha256']:
        raise RuntimeError('Invalid completed checkpoint receipt: '+str(p))
    if receipt.get('protocol_sha256')!=sha(source/'protocol.json'):
        raise RuntimeError('Receipt protocol binding changed: '+str(p))

files=[]
for p in sorted(source.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    relative=p.relative_to(source);target=destination/relative
    expected=sha(p)
    if target.exists() and sha(target)!=expected:
        if str(relative) not in ('progress.json','summary.json'):
            raise RuntimeError('Refusing to replace retained evidence: '+str(relative))
        preserved=directory/'before_cache_collection'/relative
        preserved.parent.mkdir(parents=True,exist_ok=True)
        if preserved.exists() and sha(preserved)!=sha(target):raise RuntimeError('Conflicting retained coordinator snapshot')
        if not preserved.exists():shutil.copy2(target,preserved)
    if not target.exists() or sha(target)!=expected:
        target.parent.mkdir(parents=True,exist_ok=True)
        staging=target.with_name(target.name+'.collecting')
        shutil.copy2(p,staging)
        if sha(staging)!=expected:raise RuntimeError('Copy verification failed')
        staging.replace(target)
    files.append({'path':str(target.relative_to(ROOT)),'bytes':target.stat().st_size,'sha256':expected})
log=directory/'training_resumed.log'
if log.exists() and sha(log)!=sha(cache/'training_resumed.log'):
    raise RuntimeError('Refusing to replace a different resumed log')
if not log.exists():shutil.copy2(cache/'training_resumed.log',log)
record={'status':'passed','collected_at_utc':datetime.now(timezone.utc).isoformat(),'cache':str(cache),
        'completed_runs':summary['completed_runs'],'failed_runs':len(summary['failed_runs']),
        'source_sha256':plan['source_sha256'],'files':files,'log_sha256':sha(log),
        'scope':'Verified copy from temporary local storage. Existing completed seed evidence was not replaced.'}
(directory/'cache_collection.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='files'},indent=2))
