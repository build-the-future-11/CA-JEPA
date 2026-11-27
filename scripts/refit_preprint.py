#!/usr/bin/env python3
"""Refit the corrected studies from their bound inputs, keeping originals immutable."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    comparisons=[]
    for family,name in [('kernel','image_rescue_20261126'),('motion','motion_rescue_v2_20261126'),('pixel','pixel_rescue_v2_20261126')]:
        old=source/'results'/name
        new=out/family
        (new/'source_snapshot').mkdir(parents=True)
        shutil.copytree(source/'src/ca_jepa',new/'source_snapshot/ca_jepa',ignore=shutil.ignore_patterns('__pycache__'))
        for f in ['protocol.json','preparation_receipt.json','features.npz','rows.json']:
            shutil.copy2(old/f,new/f)
        script='run_image_rescue.py' if family=='kernel' else 'run_'+family+'_rescue.py'
        arguments=['--output',str(new),'--prepared'] if family=='pixel' else [str(new)]
        with (out/f'{family}.log').open('w') as log:
            subprocess.run([sys.executable,str(source/'scripts'/script),*arguments],check=True,stdout=log,stderr=subprocess.STDOUT)
        for filename in (['fixed_split/predictions.json','nested/predictions.json'] if family=='kernel' else ['predictions.json']):
            a=json.loads((old/filename).read_text()); b=json.loads((new/filename).read_text())
            assert len(a)==len(b)
            assert all({k:v for k,v in x.items() if k!='prediction'}=={k:v for k,v in y.items() if k!='prediction'} for x,y in zip(a,b))
            error=max(abs(x['prediction']-y['prediction']) for x,y in zip(a,b))
            assert error<(1e-10 if family=='kernel' else 2e-6),(family,error)
            comparisons.append({'family':family,'file':filename,'rows':len(a),'max_error':error})
    result={'status':'passed','corrected_neural_refits':60,'kernel_system_refits':8132,'comparisons':comparisons,
            'scope':'Same supplied inputs and seed schedule. Reproduction, not new efficacy evidence.'}
    (out/'parity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
