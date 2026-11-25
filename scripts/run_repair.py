#!/usr/bin/env python3
"""Run the corrected matrix after the original frozen matrix has resolved."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root=Path(__file__).resolve().parents[1];os.chdir(root)
original=root/'results/continuation_20261119'
directory=original/'repair_v3'
plan=json.loads((directory/'plan.json').read_text())
first=json.loads((original/'plan.json').read_text())
print('WAITING_FOR_ORIGINAL_FROZEN_MATRIX',flush=True)
while not all((root/'results'/s['name']/'summary.json').exists() for s in first['suites']):
    time.sleep(5)
environment={**os.environ,'PYTHONPATH':str(directory/'source_snapshot'),'OMP_NUM_THREADS':'2',
             'MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MPLCONFIGDIR':str(root/'tmp/matplotlib'),
             'XDG_CACHE_HOME':str(root/'tmp/cache')}
digest=hashlib.sha256()
for path in sorted((directory/'source_snapshot/ca_jepa').glob('*.py')):
    digest.update(path.name.encode());digest.update(path.read_bytes())
if digest.hexdigest()!=plan['source_sha256']:raise RuntimeError('Repair source changed')
ledger=[]
for suite in plan['suites']:
    cfg=Path(suite['config']);dataset=Path(suite['dataset']);out=Path('results')/suite['name']
    if hashlib.sha256(cfg.read_bytes()).hexdigest()!=suite['config_sha256'] or hashlib.sha256((dataset/'manifest.json').read_bytes()).hexdigest()!=suite['dataset_manifest_sha256']:
        raise RuntimeError('Frozen repair input changed')
    print('START',suite['name'],flush=True);started=time.time()
    with (directory/(suite['name']+'.log')).open('a') as log:
        result=subprocess.run([sys.executable,'-m','ca_jepa.cli','suite','--config',str(cfg),'--dataset',str(dataset),
                               '--split-manifest',str(original/'splits.json'),'--output',str(out)],
                              env=environment,stdout=log,stderr=subprocess.STDOUT)
    summary=json.loads((out/'summary.json').read_text()) if (out/'summary.json').exists() else None
    ledger.append({**suite,'exit_code':result.returncode,'seconds':time.time()-started,'summary':summary})
    (directory/'execution_ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
    if summary is None:raise RuntimeError('Repair suite has no completion record')
    print('FINISH',suite['name'],'completed',summary['completed_runs'],'failed',len(summary['failed_runs']),flush=True)
print('ALL_REPAIR_SUITES_ATTEMPTED',flush=True)
