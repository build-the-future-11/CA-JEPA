#!/usr/bin/env python3
"""Sequential resource-bounded execution of the frozen continuation matrix."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root)
directory=root/'results/continuation_20261119';plan=json.loads((directory/'plan.json').read_text())
environment={**os.environ,'PYTHONPATH':str(directory/'source_snapshot'),'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MPLCONFIGDIR':str(root/'tmp/matplotlib'),'XDG_CACHE_HOME':str(root/'tmp/cache')}
ledger=[]
previous=json.loads((directory/'execution_ledger.json').read_text()) if (directory/'execution_ledger.json').exists() else []
for suite in plan['suites']:
    cfg=Path(suite['config']);dataset=Path(suite['dataset']);out=Path('results')/suite['name']
    if hashlib.sha256(cfg.read_bytes()).hexdigest()!=suite['config_sha256'] or hashlib.sha256((dataset/'manifest.json').read_bytes()).hexdigest()!=suite['dataset_manifest_sha256']:raise RuntimeError('Frozen input changed')
    if (out/'summary.json').exists():
        summary=json.loads((out/'summary.json').read_text())
        prior=next((x for x in previous if x['name']==suite['name']),None)
        if prior is None or prior['summary']!=summary:raise RuntimeError('Completed suite has no matching retained execution ledger')
        ledger.append(prior);print('RETAIN_COMPLETED',suite['name'],flush=True);continue
    print('START',suite['name'],flush=True);started=time.time()
    suite_environment=dict(environment)
    if (out/'source_snapshot').exists():suite_environment['PYTHONPATH']=str((out/'source_snapshot').resolve())
    with (directory/(suite['name']+'.log')).open('a') as log:
        result=subprocess.run([sys.executable,'-m','ca_jepa.cli','suite','--config',str(cfg),'--dataset',str(dataset),'--split-manifest',str(directory/'splits.json'),'--output',str(out)],env=suite_environment,stdout=log,stderr=subprocess.STDOUT)
    summary=json.loads((out/'summary.json').read_text()) if (out/'summary.json').exists() else None
    item={**suite,'exit_code':result.returncode,'seconds':time.time()-started,'summary':summary};ledger.append(item)
    (directory/'execution_ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
    if summary is None:raise RuntimeError('Suite did not produce a completion record; preserve partial evidence')
    print('FINISH',suite['name'],'completed',summary['completed_runs'],'failed',len(summary['failed_runs']),flush=True)
print('ALL_DECLARED_SUITES_ATTEMPTED',flush=True)
