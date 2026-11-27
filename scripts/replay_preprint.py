#!/usr/bin/env python3
"""Replay every selected kernel plus corrected neural checkpoint in the review bundle."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from ca_jepa.image_residual import ResidualKernel


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    subprocess.run([sys.executable,str(source/'scripts/verify_rescue_delivery.py'),'--output',str(out)],check=True)
    checks=[]
    study=source/'results/image_rescue_20261126'
    data=np.load(study/'features.npz',allow_pickle=False)
    rows=json.loads((study/'rows.json').read_text())
    lookup={(r['group'],r['target_time']):i for i,r in enumerate(rows)}

    def replay(path, arm, retained, anchor):
        ix=np.array([lookup[(r['group'],r['target_time'])] for r in retained])
        images=np.zeros((len(ix),1)) if arm=='numerical' else data[arm][data['group_index'][ix]]
        model=ResidualKernel.load(path)
        predicted=model.predict(data['numerical'][ix],images,data[anchor][ix])
        error=float(np.max(np.abs(predicted-np.array([r['prediction'] for r in retained]))))
        assert error<1e-10,(path,error)
        checks.append({'checkpoint':str(path.relative_to(source)),'rows':len(ix),'max_error':error})

    fixed=json.loads((study/'fixed_split/selection_frozen.json').read_text())
    preds=json.loads((study/'fixed_split/predictions.json').read_text())
    for role in ['numerical','image']:
        replay(study/f'fixed_split/{role}.npz',fixed['choices'][role]['arm'],[r for r in preds if r['method']==role+'_clean'],'teacher_anchor')
    nested=json.loads((study/'nested/folds.json').read_text())
    preds=json.loads((study/'nested/predictions.json').read_text())
    for fold in nested:
        for role in ['numerical','image']:
            rs=[r for r in preds if r['method']==role+'_clean' and r['repeat_seed']==fold['seed'] and r['fold']==fold['fold']]
            replay(study/f"nested/{role}_{fold['seed']}_{fold['fold']}.npz",fold['choices'][role]['arm'],rs,'linear_anchor')
    series=source/'results/series_sensitivity_20261126'
    preds=json.loads((series/'predictions.json').read_text())
    for fold in json.loads((series/'folds.json').read_text()):
        for role in ['numerical','image']:
            rs=[r for r in preds if r['method']==role+'_clean' and r['heldout_series']==fold['heldout_series']]
            replay(series/f"{fold['heldout_series']}/{role}.npz",fold['choices'][role]['arm'],rs,'linear_anchor')
    result={'status':'passed','kernel_checkpoints':len(checks),'corrected_neural_checkpoints':60,'kernel_checks':checks}
    (out/'all_checkpoints.json').write_text(json.dumps(result,indent=2)+'\n')
    subprocess.run([sys.executable,str(source/'scripts/audit_preprint_evidence.py'),'--output',str(out)],check=True,stdout=subprocess.DEVNULL)
    print(json.dumps({k:v for k,v in result.items() if k!='kernel_checks'}))


if __name__=='__main__':
    main()
