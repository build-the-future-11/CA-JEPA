#!/usr/bin/env python3
"""Recompute all manuscript contrasts from forecast rows, without importing fit code."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def mean_error(rows):
    errors = defaultdict(list)
    for r in rows:
        assert r['eligible'] and r['target'] is not None
        assert np.isfinite([r['target'], r['prediction']]).all() and r['prediction'] >= 0
        errors[r['group']].append(abs(r['target']-r['prediction']))
    return {g:float(np.mean(v)) for g,v in sorted(errors.items())}


def contrast(a, b):
    assert a.keys() == b.keys()
    d = np.array([a[g]-b[g] for g in a])
    boot = np.random.default_rng(20261126).choice(d, (20000,len(d))).mean(axis=1)
    return {'delta':float(d.mean()), 'interval95':np.quantile(boot,[.025,.975]).tolist(),
            'harmed':int((d>0).sum()), 'groups':len(d), 'worst':float(d.max()),
            'leave_one_movie_out_range':[float((d.sum()-d).min()/(len(d)-1)),float((d.sum()-d).max()/(len(d)-1))],
            'per_movie':{g:float(v) for g,v in zip(a,d)}}


def summarize(rows):
    methods = sorted({r['method'] for r in rows})
    scores = {m:mean_error([r for r in rows if r['method']==m]) for m in methods}
    result = {'movie_mae':{m:float(np.mean(list(v.values()))) for m,v in scores.items()},
              'movies':len({r['group'] for r in rows}),
              'outcomes':len({(r['group'],r['target_time']) for r in rows}),
              'rows':len(rows), 'per_movie':scores,
              'image_minus_numerical':contrast(scores['image_clean'],scores['numerical_clean'])}
    anchor = 'anchor' if 'anchor' in scores else 'retained_numerical_mixture' if 'retained_numerical_mixture' in scores else 'linear_anchor'
    result['image_minus_anchor'] = contrast(scores['image_clean'], scores[anchor])
    result['numerical_minus_anchor'] = contrast(scores['numerical_clean'],scores[anchor])
    result['strata'] = {}
    for field in ['condition','target_time']:
        result['strata'][field] = {str(k):{'movies':len({r['group'] for r in rows if r[field]==k}),
          'mae':{m:float(np.mean(list(mean_error([r for r in rows if r[field]==k and r['method']==m]).values()))) for m in methods}}
          for k in sorted({r[field] for r in rows})}
    result['seed_or_repeat_mae'] = {}
    for m in methods:
        rs=[r for r in rows if r['method']==m]
        field='repeat_seed' if 'repeat_seed' in rs[0] else 'seed' if 'seed' in rs[0] else None
        if field:
            result['seed_or_repeat_mae'][m]={str(s):float(np.mean(list(mean_error([r for r in rs if r[field]==s]).values()))) for s in sorted({r[field] for r in rs})}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=args.output
    out.mkdir(parents=True,exist_ok=True)
    studies={}
    sources={}
    split=json.loads((root/'results/evolution_20261126/splits.json').read_text())
    for family,dir_name in [('kernel','image_rescue_20261126'),('motion','motion_rescue_v2_20261126'),('pixel','pixel_rescue_v2_20261126')]:
        folder=root/'results'/dir_name
        if family=='kernel':
            paths=[folder/'fixed_split/predictions.json',folder/'nested/predictions.json']
            fixed,nested=[json.loads(p.read_text()) for p in paths]
            tests=[r for r in fixed if r['role']=='test']
            cal=[r for r in fixed if r['role']=='calibration']
            claimed=json.loads((folder/'nested/summary.json').read_text())['movie_mae']
        else:
            paths=[folder/'predictions.json']
            rows=json.loads(paths[0].read_text())
            tests=[r for r in rows if r['partition']=='fixed' and r['group'] in split['test']]
            cal=[r for r in rows if r['partition']=='fixed' and r['group'] in split['calibration']]
            nested=[r for r in rows if r['partition'].startswith('nested/')]
            claimed=json.loads((folder/'summary.json').read_text())['nested']['mean_seed_movie_mae']
            for partition in sorted({r['partition'] for r in rows}):
                p=json.loads((folder/partition/'partition.json').read_text())
                a,b,c=map(set,[p['fit_groups'],p['selection_groups'],p['evaluation_groups']])
                assert not (a&b or a&c or b&c)
            for role in ['image_clean','numerical_clean']:
                clean=[r for r in nested if r['method']==role]
                keys=[(r['group'],r['target_time'],r['seed']) for r in clean]
                assert len(keys)==len(set(keys)), 'Duplicate out-of-fold forecast'
        sources.update({str(p.relative_to(root)):digest(p) for p in paths})
        studies[family]={'historical':summarize(tests),'calibration':summarize(cal),'nested':summarize(nested)}
        assert studies[family]['historical']['movies']==5 and studies[family]['historical']['outcomes']==8
        assert studies[family]['nested']['movies']==28 and studies[family]['nested']['outcomes']==47
        for method,score in claimed.items():
            assert abs(studies[family]['nested']['movie_mae'][method]-score)<1e-12
    path=root/'results/series_sensitivity_20261126/predictions.json'
    if path.exists():
        sources[str(path.relative_to(root))]=digest(path)
        studies['series_sensitivity']=summarize(json.loads(path.read_text()))
        for key in ['image_minus_numerical','image_minus_anchor','numerical_minus_anchor']:
            studies['series_sensitivity'][key].pop('interval95')
        studies['series_sensitivity']['uncertainty_note']='No interval reported: only three unverified series.'
    output={'status':'passed', 'analysis_code_sha256':digest(Path(__file__)), 'sources':sources, 'studies':studies,
            'interpretation':'All errors from saved forecasts; equal movie weighting; descriptive bootstrap holds fits fixed. No independence, multiplicity, tuning or refitting correction.',
            'coverage':'Acquisition IDs only; metadata do not establish independent biological experiments.'}
    (out/'evidence_audit.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    print(json.dumps({name:{k:v['movie_mae'] for k,v in s.items() if k in ['historical','nested']} for name,s in studies.items()},indent=2))


if __name__=='__main__':
    main()
