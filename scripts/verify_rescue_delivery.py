#!/usr/bin/env python3
"""Reload all corrected neural checkpoints and verify retained predictions."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

from ca_jepa.motion_residual import MotionResidual, WindowTransform
from ca_jepa.pixel_residual import PixelResidual
from ca_jepa.image_residual import ResidualKernel
from prepare_image_rescue import sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    output=args.output or source/'results/image_improvement_20261126'
    output.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    checked=[]
    artifact_count=0
    for name in ['image_rescue_20261126','motion_rescue_20261126','pixel_rescue_20261126',
                 'motion_rescue_v2_20261126','pixel_rescue_v2_20261126']:
        root=source/'results'/name
        receipt=json.loads((root/'receipt.json').read_text())
        assert receipt['status']=='completed'
        for path,digest in receipt['artifact_sha256'].items():
            assert sha(root/path)==digest,(name,path)
            artifact_count+=1
    for kind in ['motion','pixel']:
        root=source/f'results/{kind}_rescue_v2_20261126'
        with np.load(root/'features.npz') as f:
            data={k:f[k] for k in f.files}
        rows=json.loads((root/'rows.json').read_text())
        predictions=json.loads((root/'predictions.json').read_text())
        lookup={(r['group'],r['target_time']):i for i,r in enumerate(rows) if r['window_start']==0}
        records=json.loads((root/'run_records.json').read_text())
        for record in records:
            folder=root/record['partition']
            partition=json.loads((folder/'partition.json').read_text())
            assert not set(partition['fit_groups']) & (set(partition['selection_groups'])|set(partition['evaluation_groups']))
            assert not set(partition['selection_groups']) & set(partition['evaluation_groups'])
            path=folder/f"{record['role']}_{record['seed']}.pt"
            assert sha(path)==record['checkpoint_sha256']
            cp=torch.load(path,map_location='cpu',weights_only=True)
            retained=[r for r in predictions if r['partition']==record['partition'] and r['seed']==record['seed'] and r['method']==record['role']+'_clean']
            ix=np.array([lookup[(r['group'],r['target_time'])] for r in retained])
            anchor=data['teacher_anchor' if record['partition']=='fixed' else 'linear_anchor'][ix].astype(np.float32)
            if kind=='motion':
                transform=WindowTransform.from_state(cp['transform'])
                n,image=transform.transform(data['numerical'][ix],data['qpi'][data['window_id'][ix]],data['motion'][data['window_id'][ix]])
                model=MotionResidual(cp['numerical_dim'],cp['image_dim'],cp['use_images'])
                model.load_state_dict(cp['state_dict'])
                model.eval()
                with torch.no_grad():
                    observed=model(torch.from_numpy(n),torch.from_numpy(image),torch.from_numpy(anchor)).numpy()
            else:
                n=np.clip((data['numerical'][ix]-cp['n_mean'].numpy())/cp['n_std'].numpy(),-5,5).astype(np.float32)
                model=PixelResidual(cp['numerical_dim'],cp['use_images'])
                model.load_state_dict(cp['state_dict'])
                model.eval()
                with torch.no_grad():
                    observed=model(torch.from_numpy(n),torch.from_numpy(data['pixels'][data['window_id'][ix]]),torch.from_numpy(anchor))[0].numpy()
            expected=np.array([r['prediction'] for r in retained])
            error=float(np.max(np.abs(observed-expected)))
            assert error<2e-6,error
            bound=float(np.max(np.abs(observed-anchor)))
            assert bound<=.250002 and np.isfinite(observed).all() and (observed>=0).all()
            checked.append({'study':kind,'partition':record['partition'],'role':record['role'],'seed':record['seed'],
                            'rows':len(ix),'maximum_prediction_error':error,'maximum_anchor_correction':bound,
                            'checkpoint_sha256':record['checkpoint_sha256']})
    # Retained numerical kernel candidate inference roundtrip.
    root=source/'results/image_rescue_20261126'
    with np.load(root/'features.npz') as f:
        data={k:f[k] for k in f.files}
    rows=json.loads((root/'rows.json').read_text())
    lookup={(r['group'],r['target_time']):i for i,r in enumerate(rows)}
    predictions=json.loads((root/'fixed_split/predictions.json').read_text())
    retained=[r for r in predictions if r['method']=='numerical_clean']
    ix=np.array([lookup[(r['group'],r['target_time'])] for r in retained])
    model=ResidualKernel.load(root/'fixed_split/numerical.npz')
    observed=model.predict(data['numerical'][ix],np.zeros((len(ix),1)),data['teacher_anchor'][ix])
    kernel_error=float(np.max(np.abs(observed-np.array([r['prediction'] for r in retained]))))
    assert kernel_error<1e-10
    write(output/'verification.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':'passed',
          'corrected_neural_checkpoints_reloaded':len(checked),'run_artifacts_hash_verified':artifact_count,
          'kernel_reload_max_error':kernel_error,'checkpoints':checked,
          'claim_boundary':'Inference reproducibility and group separation, not evidence of image efficacy'})
    print(json.dumps({'status':'passed','corrected_neural_checkpoints':len(checked),'artifact_hashes':artifact_count,'kernel_error':kernel_error}))


if __name__=='__main__':
    main()
