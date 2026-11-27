#!/usr/bin/env python3
"""Exploratory leave-filename-series-out kernel sensitivity, with nested tuning.

Filename prefixes are a conservative grouping hypothesis, NOT verified biological units.
No legacy learned teacher enters this analysis. Historical studies stay immutable.
"""
import argparse
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from run_image_rescue import Experiment, sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    previous = source/'results/image_rescue_20261126'
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    protocol = json.loads((previous/'protocol.json').read_text())
    protocol.update(scope='Exploratory sensitivity after prior results; no confirmatory claim',
                    grouping='Filename prefix before _L; DKWH7, SN29, SN77; biological identity unverified',
                    design='Three outer leave-series-out folds; two inner leave-series-out folds; same kernel grid',
                    anchor='Causal linear extrapolation only; no learned teacher',
                    limits=['Only three series', 'Series and cell line/treatment are confounded',
                            'Not biological replication or a universal generalization estimate'],
                    created_utc=datetime.now(timezone.utc).isoformat(), runner_sha256=sha(__file__))
    write(root/'protocol.json', protocol)
    for name in ['features.npz', 'rows.json']:
        shutil.copy2(previous/name, root/name)
    write(root/'preparation_receipt.json', {name+'_sha256': sha(root/(name+ext))
          for name, ext in [('features','.npz'), ('rows','.json'), ('protocol','.json')]})
    shutil.copy2(__file__, root/Path(__file__).name)
    shutil.copy2(source/'scripts/run_image_rescue.py', root/'run_image_rescue.py')
    shutil.copytree(source/'src/ca_jepa', root/'source_snapshot/ca_jepa', ignore=shutil.ignore_patterns('__pycache__'))
    study = Experiment(root)
    series = np.array([r['group'].split('_L')[0] for r in study.rows])
    anchor = study.features['linear_anchor']
    all_rows, records = [], []
    started = time.monotonic()
    for heldout in sorted(set(series)):
        folder = root/heldout
        folder.mkdir()
        test = study.valid & (series == heldout)
        train = study.valid & ~test
        inner = [(train & (series != s), train & (series == s)) for s in sorted(set(series[train]))]
        assert len(inner) == 2
        for fit, valid in inner:
            assert not set(series[fit]) & set(series[valid])
            assert not set(series[fit]) & set(series[test])
            assert not set(series[valid]) & set(series[test])
        record = {'heldout_series': heldout, 'train_series': sorted(set(series[train])),
                  'train_movies': len(set(study.groups[train])), 'test_movies': len(set(study.groups[test])), 'choices': {}}
        predictions = {'linear_anchor': anchor[test]}
        for role, arms in [('numerical',['numerical']), ('image',['texture','qpi_global','qpi_spatial'])]:
            model, choice, scores = study.tune(train, inner, anchor, arms)
            model.save(folder/f'{role}.npz')
            write(folder/f'{role}_search.json', scores)
            record['choices'][role] = choice
            predictions.update({role+'_'+name: p for name,p in study.predictions(model,choice,test,anchor).items()})
        for method, values in predictions.items():
            all_rows.extend({**study.rows[i], 'heldout_series': heldout, 'method': method, 'prediction': float(p)}
                            for i,p in zip(np.flatnonzero(test), values))
        records.append(record)
        print(json.dumps(record), flush=True)
    write(root/'predictions.json', all_rows)
    write(root/'folds.json', records)
    methods = sorted({r['method'] for r in all_rows})
    per_movie = {method:{g:float(np.mean([abs(r['prediction']-r['target']) for r in all_rows
                         if r['method']==method and r['group']==g])) for g in sorted({r['group'] for r in all_rows})}
                 for method in methods}
    per_series = {m:{s:float(np.mean([v for g,v in errors.items() if g.split('_L')[0]==s]))
                    for s in sorted(set(series))} for m,errors in per_movie.items()}
    summary = {'movie_mae':{m:float(np.mean(list(e.values()))) for m,e in per_movie.items()},
               'per_movie':per_movie, 'per_series':per_series,
               'equal_series_mae':{m:float(np.mean(list(e.values()))) for m,e in per_series.items()},
               'model_fits':study.count, 'retained_models':6, 'outer_series':3,
               'inference':'Descriptive only; no confidence interval from three unverified series'}
    write(root/'summary.json', summary)
    write(root/'receipt.json', {'status':'completed', 'seconds':time.monotonic()-started,
          'model_fits':study.count, 'artifact_sha256':{str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()}})
    print(json.dumps(summary['movie_mae']), flush=True)


if __name__ == '__main__':
    main()
