#!/usr/bin/env python3
"""Check final ensemble quantiles independently from the stored seed mixtures."""
from pathlib import Path
import json
import math
import hashlib
import numpy as np
from scipy.special import ndtr, expit

root=Path(__file__).resolve().parents[1]
directory=root/'results/fourier_20261119'
bindings={}
def read(path):
    raw=path.read_bytes()
    bindings[str(path.relative_to(root))]=hashlib.sha256(raw).hexdigest()
    return json.loads(raw)
report=read(directory/'comparison.json')
if report['status']!='complete':raise RuntimeError('Final analysis is required')
checked=0;worst=0.;failures_checked=0
for suite, study in [(report['suite'],report['study'])]:
    for method, entry in study['methods'].items():
        runs=sorted(p.parent for p in (root/'results'/suite/method).glob('seed_*/receipt.json'))
        if not runs:continue
        configs=[read(p/'receipt.json')['model_config'] for p in runs]
        for condition, summary in entry['conditions'].items():
            rows=read(root/'results'/suite/'ensembles'/f'{method}_{condition}.json')
            for p in runs:
                path=p/f'distribution_{condition}.npz'
                bindings[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
            arrays=[dict(np.load(p/f'distribution_{condition}.npz',allow_pickle=False)) for p in runs]
            horizons=arrays[0]['mu'].shape[1]
            group_errors={}
            for index,row in enumerate(rows):
                i,h=divmod(index,horizons)
                failed=any(a['failure'][i] for a in arrays)
                if row['failure']!=failed:raise AssertionError('Ensemble failure union changed')
                if failed:failures_checked+=1;continue
                pzero=np.array([expit(float(a['zero_logit'][i,h])) if c['hurdle'] else 0. for a,c in zip(arrays,configs)])
                for key,q in [('prediction',.5),('low',.05),('high',.95)]:
                    value=row[key]
                    if value==0:
                        if pzero.mean()+1e-10<q:raise AssertionError('Zero quantile is outside the hurdle atom')
                    else:
                        cdf=float(pzero.mean())
                        for a,c,p0 in zip(arrays,configs,pzero):
                            mu=a['mu'][i,h].astype(float);sigma=a['sigma'][i,h].astype(float)
                            weights=a['weights'][i,h].astype(float)
                            # Each seed contributes its unconditional positive mass.
                            cdf+=(1-p0)*float(np.sum(weights*ndtr((math.log(value/c['outcome_scale'])-mu)/sigma)))/len(runs)
                        error=abs(cdf-q);worst=max(worst,error)
                        if error>3e-7:raise AssertionError(f'Quantile CDF mismatch: {suite}/{method}/{condition}: {error}')
                    checked+=1
                if row['eligible']:group_errors.setdefault(row['group'],[]).append(abs(row['target']-row['prediction']))
            if group_errors:
                # The public corpus has one field/specimen per movie.
                value=sum(sum(v)/len(v) for v in group_errors.values())/len(group_errors)
                if abs(value-summary['mae'])>1e-12:raise AssertionError('Independent group MAE differs')
bindings[str(Path(__file__).resolve().relative_to(root))]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result={'status':'passed','quantiles_checked':checked,'explicit_failure_rows_checked':failures_checked,
        'maximum_absolute_CDF_error':worst,'input_sha256':bindings,
        'scope':'Independent unconditional seed-mixture CDF and group-MAE checks on final public ensemble artifacts.'}
(directory/'quantile_verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
