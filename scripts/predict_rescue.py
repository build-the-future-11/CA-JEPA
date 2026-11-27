#!/usr/bin/env python3
"""Replay saved candidate forecasts from a verified causal feature cache.

Outcome arrays/fields are excluded from prediction inputs. New cohorts need source admission
and the matching causal feature/anchor preparation before using this interface.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from ca_jepa.image_residual import ResidualKernel
from ca_jepa.motion_residual import MotionResidual, WindowTransform
from ca_jepa.pixel_residual import PixelResidual
from prepare_image_rescue import sha, write


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study',type=Path,required=True)
    parser.add_argument('--family',choices=['kernel','motion','pixel'],required=True)
    parser.add_argument('--role',choices=['numerical','image'],default='numerical')
    parser.add_argument('--groups',nargs='+',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    torch.set_num_threads(1)
    root=args.study.resolve()
    prep=json.loads((root/'preparation_receipt.json').read_text())
    assert sha(root/'features.npz')==prep['features_sha256']
    assert sha(root/'rows.json')==prep['rows_sha256']
    rows=json.loads((root/'rows.json').read_text())
    ix=np.array([i for i,r in enumerate(rows) if r['group'] in args.groups and r.get('window_start',0)==0])
    if set(args.groups)!={rows[i]['group'] for i in ix}:
        raise ValueError('Requested group has no prepared causal original window')
    states=[]
    with np.load(root/'features.npz',allow_pickle=False) as features:
        numerical=features['numerical'][ix]
        anchor=features['teacher_anchor'][ix]
        if args.family=='kernel':
            selection=json.loads((root/'fixed_split/selection_frozen.json').read_text())
            path=root/f'fixed_split/{args.role}.npz'
            assert sha(path)==selection['checkpoint_sha256'][args.role]
            model=ResidualKernel.load(path)
            arm=selection['choices'][args.role]['arm']
            image=np.zeros((len(ix),1)) if arm=='numerical' else features[arm][features['group_index'][ix]]
            predictions=[model.predict(numerical,image,anchor)]
            states.append({'checkpoint':str(path),'sha256':sha(path)})
        else:
            records=json.loads((root/'run_records.json').read_text())
            records=[r for r in records if r['partition']=='fixed' and r['role']==args.role]
            assert sorted(r['seed'] for r in records)==[11,23,37,51,71]
            predictions=[]
            window=features['window_id'][ix]
            for record in sorted(records,key=lambda r:r['seed']):
                path=root/f"fixed/{args.role}_{record['seed']}.pt"
                assert sha(path)==record['checkpoint_sha256']
                state=torch.load(path,map_location='cpu',weights_only=True)
                if args.family=='motion':
                    transform=WindowTransform.from_state(state['transform'])
                    n,image=transform.transform(numerical,features['qpi'][window],features['motion'][window])
                    model=MotionResidual(state['numerical_dim'],state['image_dim'],state['use_images'])
                    model.load_state_dict(state['state_dict'])
                    model.eval()
                    with torch.no_grad():
                        prediction=model(torch.from_numpy(n),torch.from_numpy(image),torch.from_numpy(anchor.astype(np.float32))).numpy()
                else:
                    n=np.clip((numerical-state['n_mean'].numpy())/state['n_std'].numpy(),-5,5).astype(np.float32)
                    model=PixelResidual(state['numerical_dim'],state['use_images'])
                    model.load_state_dict(state['state_dict'])
                    model.eval()
                    with torch.no_grad():
                        prediction=model(torch.from_numpy(n),torch.from_numpy(features['pixels'][window]),torch.from_numpy(anchor.astype(np.float32)))[0].numpy()
                predictions.append(prediction)
                states.append({'seed':record['seed'],'checkpoint':str(path),'sha256':record['checkpoint_sha256']})
    mean=np.mean(predictions,axis=0)
    output={'status':'completed_cached_causal_inference','family':args.family,'role':args.role,
            'features_sha256':prep['features_sha256'],'checkpoint_bindings':states,
            'aggregation':'Arithmetic mean of point predictions; not a predictive mixture or confidence interval',
            'predictions':[{'group':rows[i]['group'],'cutoff':12.,'target_time':rows[i]['target_time'],
                            'clock_unit':'acquisition_index','prediction':float(p),
                            'member_predictions':[float(values[k]) for values in predictions]}
                           for k,(i,p) in enumerate(zip(ix,mean))],
            'limitations':'Research candidate replay. Outcome fields are ignored by inference; new data require matching feature/anchor preparation and source admission.'}
    write(args.output,output)
    print(json.dumps({'status':output['status'],'forecasts':len(ix),'output':str(args.output)}))


if __name__=='__main__':
    main()
