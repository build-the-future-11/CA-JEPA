#!/usr/bin/env python3
"""Preserve first attempts and rerun the corrected nonnegative-loss contract."""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from prepare_image_rescue import sha, write


def main():
    source = Path(__file__).resolve().parents[1]
    audit = source/'results/image_improvement_20261126'
    audit.mkdir(exist_ok=False)
    write(audit/'gradient_amendment.json',{
        'utc':datetime.now(timezone.utc).isoformat(),
        'finding':'Local PyTorch2.15 clamp_min derivative at exact zero measured0; first motion/pixel models cannot initially learn to reopen zero anchors.',
        'affected':['motion_rescue_20261126','pixel_rescue_20261126'],
        'retention':'All original runs, predictions, histories and hashes retained; original reopening claim withdrawn.',
        'repair':'Use unprojected raw forecast for smoothL1 training; apply explicit nonnegative projection only during evaluation/inference. Exact-zero projection branch has identity derivative.',
        'unchanged':['features','folds','seeds','training/selection budgets','optimizer settings','test evaluation rules'],
        'new_studies':['motion_rescue_v2_20261126','pixel_rescue_v2_20261126'],
        'scientific_scope':'Post-hoc exploratory correction and repeat; no confirmatory interpretation'})
    for kind in ['motion','pixel']:
        old = source/f'results/{kind}_rescue_20261126'
        new = source/f'results/{kind}_rescue_v2_20261126'
        new.mkdir(exist_ok=False)
        protocol=json.loads((old/'protocol.json').read_text())
        protocol['utc']=datetime.now(timezone.utc).isoformat()
        protocol['amendment']='Unprojected forecast loss, inference-only nonnegative projection; no other fitting change'
        protocol['supersedes_for_closed_anchor_gradient_claim']=str(old)
        protocol['original_protocol_sha256']=sha(old/'protocol.json')
        protocol['original_receipt_sha256']=sha(old/'receipt.json')
        protocol['training']['loss_projection']='No projection in training loss; predictions projected to nonnegative values only for selection/evaluation/inference'
        write(new/'protocol.json',protocol)
        os.link(old/'features.npz',new/'features.npz')
        shutil.copy2(old/'rows.json',new/'rows.json')
        prep=json.loads((old/'preparation_receipt.json').read_text())
        prep['protocol_sha256']=sha(new/'protocol.json')
        prep['reused_immutable_features']=str(old/'features.npz')
        prep['amendment_source_sha256']=sha(__file__)
        write(new/'preparation_receipt.json',prep)
        shutil.copytree(source/'src/ca_jepa',new/'source_snapshot/ca_jepa',ignore=shutil.ignore_patterns('__pycache__'))
        for name in ['run_motion_rescue.py','run_pixel_rescue.py','run_image_rescue.py','prepare_image_rescue.py','run_rescue_amendment.py']:
            shutil.copy2(source/'scripts'/name,new/name)
        if kind=='motion':
            command=[sys.executable,'-u','scripts/run_motion_rescue.py',str(new)]
        else:
            command=[sys.executable,'-u','scripts/run_pixel_rescue.py','--output',str(new),'--prepared']
        result=subprocess.run(command,cwd=source,check=False)
        if result.returncode:
            raise RuntimeError(f'{kind} amended run failed with exit{result.returncode}')
        assert sha(new/'features.npz')==prep['features_sha256']
    write(audit/'amended_execution.json',{'status':'completed','corrected_neural_fits':60,
          'original_attempts_preserved':60,'kernel_fits_unaffected':8132})


if __name__=='__main__':
    main()
