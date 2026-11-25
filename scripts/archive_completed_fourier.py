#!/usr/bin/env python3
"""Offload only finalized cache checkpoints, retaining verified immutable copies."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,shutil

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--cache',required=True);args=p.parse_args()
cache=Path(args.cache).resolve();d=ROOT/'results/fourier_20261119'
plan=json.loads((d/'plan.json').read_text());destination=ROOT/plan['suite']
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
if json.loads((cache/'suite/protocol.json').read_text())!=json.loads((destination/'protocol.json').read_text()):
    raise RuntimeError('Protocol differs')
records=[]
for rp in sorted((cache/'suite').glob('*/seed_*/receipt.json')):
    checkpoint=rp.parent/'checkpoint.pt'
    if checkpoint.is_symlink():continue
    try:receipt=json.loads(rp.read_text())
    except json.JSONDecodeError:continue  # The CLI may still be finalizing this file.
    if receipt.get('source_sha256')!=plan['source_sha256']:continue
    if sha(checkpoint)!=receipt['checkpoint_sha256']:raise RuntimeError('Checkpoint hash mismatch')
    target=destination/rp.parent.relative_to(cache/'suite');target.mkdir(parents=True,exist_ok=True)
    for source in sorted(rp.parent.iterdir()):
        if not source.is_file():raise RuntimeError('Unexpected nested run artifact')
        final=target/source.name;expected=sha(source)
        if final.exists() and sha(final)!=expected:raise RuntimeError('Refusing to replace retained run bytes: '+str(final))
        if not final.exists():
            staging=final.with_name(final.name+'.archiving');shutil.copy2(source,staging)
            if sha(staging)!=expected:raise RuntimeError('Checkpoint copy verification failed')
            staging.replace(final)
    # The only removed bytes are our temporary duplicate of a verified finalized
    # checkpoint. A symlink keeps cache verification and final collection valid.
    size=checkpoint.stat().st_size
    checkpoint.unlink();checkpoint.symlink_to(target/'checkpoint.pt')
    records.append({'method':receipt['method'],'seed':receipt['seed'],'checkpoint_sha256':receipt['checkpoint_sha256'],'bytes_freed':size})
if records:
    path=d/'incremental_archive.json';old=json.loads(path.read_text()) if path.exists() else []
    old.append({'utc':datetime.now(timezone.utc).isoformat(),'records':records})
    path.write_text(json.dumps(old,indent=2)+'\n')
print(json.dumps({'runs_archived':len(records),'bytes_freed':sum(r['bytes_freed'] for r in records),'free_local_bytes':shutil.disk_usage(cache).free}))
