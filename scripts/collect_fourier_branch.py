#!/usr/bin/env python3
"""Collect the isolated learned-band arm into the canonical frozen matrix."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,shutil

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--worker',required=True);args=p.parse_args()
worker=Path(args.worker).resolve();source=worker/'suite';directory=ROOT/'results/fourier_20261119'
read=lambda path:json.loads(path.read_text());sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
plan=read(directory/'plan.json');target=ROOT/plan['suite'];protocol=read(source/'protocol.json');summary=read(source/'summary.json')
if protocol!=read(target/'protocol.json'):raise RuntimeError('Worker and canonical protocols differ')
seeds=protocol['config']['seeds']
if summary['completed_runs']+len(summary['failed_runs'])!=len(seeds) or summary['planned_runs']!=len(seeds):
    raise RuntimeError('The full learned-band arm must resolve before collection')
if any(p.name!='fourier_learned_ca' for p in source.iterdir() if p.is_dir() and p.name!='source_snapshot'):
    raise RuntimeError('Unexpected method in isolated worker')
files=[]
for seed in seeds:
    run=source/'fourier_learned_ca'/f'seed_{seed}'
    if (run/'receipt.json').exists():
        receipt=read(run/'receipt.json')
        if (receipt['method']!='fourier_learned_ca' or receipt['seed']!=seed or receipt['configuration']!=protocol['config']
            or receipt['source_sha256']!=plan['source_sha256'] or receipt['dataset_content_sha256']!=plan['dataset_content_sha256']
            or receipt['protocol_sha256']!=sha(source/'protocol.json') or receipt['checkpoint_sha256']!=sha(run/'checkpoint.pt')):
            raise RuntimeError('Invalid worker receipt')
    elif not (run/'failure.json').exists():raise RuntimeError('Unresolved seed slot')
    destination=target/'fourier_learned_ca'/f'seed_{seed}';destination.mkdir(parents=True,exist_ok=True)
    for original in sorted(run.iterdir()):
        if not original.is_file():raise RuntimeError('Unexpected nested seed artifact')
        final=destination/original.name;expected=sha(original)
        if final.exists() and sha(final)!=expected:raise RuntimeError('Refusing to replace retained evidence: '+str(final))
        if not final.exists():
            staged=final.with_name(final.name+'.collecting');shutil.copy2(original,staged)
            if sha(staged)!=expected:raise RuntimeError('Branch copy verification failed')
            staged.replace(final)
        files.append({'path':str(final.relative_to(ROOT)),'bytes':final.stat().st_size,'sha256':expected})
for original,name in [(source/'protocol.json','worker_protocol_record.json'),(source/'summary.json','worker_summary_record.json')]:
    final=directory/name
    if final.exists() and sha(final)!=sha(original):raise RuntimeError('Worker evidence record already differs')
    if not final.exists():shutil.copy2(original,final)
record={'status':'passed','collected_utc':datetime.now(timezone.utc).isoformat(),'worker':str(worker),
        'completed_runs':summary['completed_runs'],'failed_runs':len(summary['failed_runs']),
        'source_sha256':plan['source_sha256'],'files':files,
        'scope':'Verified copies of the isolated learned-band branch. Existing canonical seed evidence was not replaced.'}
(directory/'branch_collection.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='files'},indent=2))
