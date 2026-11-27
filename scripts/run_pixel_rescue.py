#!/usr/bin/env python3
"""End-to-end spatial residual experiment; completed predecessors stay immutable."""
import argparse
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from ca_jepa.image_residual import group_mae
from ca_jepa.pixel_residual import PixelResidual
from prepare_image_rescue import sha, write
from run_motion_rescue import Experiment as WindowExperiment


def prepare(root, previous, source):
    root.mkdir(parents=True,exist_ok=False)
    protocol = json.loads((previous/'protocol.json').read_text())
    protocol.update(utc=datetime.now(timezone.utc).isoformat(),stage='Third post-hoc development stage after both completed predecessor results; no independent confirmation',
                    previous_summary_sha256=sha(previous/'summary.json'),
                    question='Does task-trained spatial encoding with causal observed-area supervision outperform frozen image representations?',
                    image_features='128px stack: first,latest,previous and signed latest-minus-previous prefix images; CNN retains4x4 spatial map',
                    models=['numerical_residual_mlp','task_trained_pixel_residual'],
                    architecture='Numerical32x32; image CNN widths8,16,32,32, spatial4x4 projection32, fusion32; .25*tanh correction; image-only observed-area auxiliary',
                    training={'epochs':150,'minimum_selection_epoch':10,'patience':40,'learning_rate':.0005,'weight_decay':.001,
                              'steps_per_epoch':4,'batch_size':4,'sampling':'Uniform movie then uniform eligible window/horizon; matched random schedule between models',
                              'loss':'SmoothL1 beta.02 forecast error + .1*SmoothL1 beta.05 image-only observed-prefix area error',
                              'gradient_clip':5.,'augmentation':'Horizontal/vertical reflection of entire four-channel prefix stack; numerical arm has same fitting samples'},
                    nested={'outer_folds':5,'partition_seed':20261126,'seeds':[11],
                            'inner_selection':'Same fixed quarter split as predecessor; evaluation movies excluded from all training windows',
                            'anchor':'Causal linear extrapolation; no retained learned teacher in nested evaluation'},
                    interventions=['zeroed images','whole-movie donor-image shuffling','first-frame repeated'],
                    expected_neural_fits=20)
    write(root/'protocol.json',protocol)
    shutil.copy2(previous/'rows.json',root/'rows.json')
    with np.load(previous/'features.npz') as f:
        data={k:f[k] for k in f.files}
    rows=json.loads((root/'rows.json').read_text())
    manifest=json.loads((source/'data/public/processed_index_256/manifest.json').read_text())['records']
    pixel=np.zeros((len(data['qpi']),4,128,128),np.float32)
    audit=[]
    for gi,record in enumerate(manifest):
        path=source/'data/public/processed_index_256'/record['file']
        assert sha(path)==record['sha256']
        with np.load(path) as arrays:
            times,mask,images=arrays['times'],arrays['image_mask'],arrays['images']
            windows={r['window_id']:r['window_start'] for r in rows if r['group_index']==gi}
            for wid,start in windows.items():
                ids=np.flatnonzero((times>=start)&(times<=start+12)&mask)
                indices=[ids[0],ids[-1],ids[-2]]
                small=F.interpolate(torch.from_numpy(images[indices]),size=(128,128),mode='bilinear',align_corners=False)[:,0]
                pixel[wid]=torch.cat([small,(small[1]-small[2])[None]],0).numpy()
                audit.append({'window_id':wid,'source_file':record['file'],'source_sha256':record['sha256'],
                              'used_frame_times':times[indices].tolist(),'issue_cutoff':start+12})
    data['pixels']=pixel
    np.savez_compressed(root/'features.npz',**data)
    write(root/'pixel_audit.json',audit)
    write(root/'preparation_receipt.json',{'status':'complete','windows':len(pixel),
          'features_sha256':sha(root/'features.npz'),'rows_sha256':sha(root/'rows.json'),'protocol_sha256':sha(root/'protocol.json'),
          'previous_feature_sha256':sha(previous/'features.npz')})
    shutil.copytree(source/'src/ca_jepa',root/'source_snapshot/ca_jepa',ignore=shutil.ignore_patterns('__pycache__'))
    for name in ['run_pixel_rescue.py','run_motion_rescue.py','run_image_rescue.py','prepare_image_rescue.py']:
        shutil.copy2(source/'scripts'/name,root/name)


class PixelExperiment(WindowExperiment):
    def fit_pair(self,label,train,select,evaluation,anchor,seeds):
        seeds=seeds if label=='fixed' else [11]
        assert not set(self.g[train]) & (set(self.g[select])|set(self.g[evaluation]))
        folder=self.root/label
        folder.mkdir(parents=True,exist_ok=False)
        n=self.data['numerical'].copy()
        center,std=n[train].mean(0),np.maximum(n[train].std(0),1e-6)
        n=np.clip((n-center)/std,-5,5).astype(np.float32)
        nt,at=torch.from_numpy(n),torch.from_numpy(anchor.astype(np.float32))
        pixels=torch.from_numpy(self.data['pixels'])
        target=torch.from_numpy(np.nan_to_num(self.y).astype(np.float32))
        area=torch.from_numpy(self.data['numerical'][:,12].astype(np.float32))
        train_groups=np.unique(self.g[train])
        by_group={g:np.flatnonzero(train&(self.g==g)) for g in train_groups}
        si,ei=np.flatnonzero(select),np.flatnonzero(evaluation)
        eval_groups=np.unique(self.g[evaluation])
        donor=dict(zip(eval_groups,np.roll(eval_groups,1)))
        window_for_group={self.g[j]:self.w[j] for j in np.flatnonzero(self.original)}
        shuffled=torch.from_numpy(np.array([window_for_group[donor[g]] for g in self.g[evaluation]]))
        clean=pixels[self.w[ei]]
        static=clean[:,0:1].repeat(1,4,1,1)
        static[:,3]=0
        write(folder/'partition.json',{'fit_groups':train_groups.tolist(),'selection_groups':np.unique(self.g[select]).tolist(),
              'evaluation_groups':eval_groups.tolist(),'fit_windows':len(np.unique(self.w[train])),
              'fit_outcomes':int(train.sum()),'fit_movies':len(train_groups)})
        for role in ['numerical','image']:
            for seed in seeds:
                torch.manual_seed(seed)
                rng=np.random.default_rng(seed)
                augment=np.random.default_rng(seed+90001)
                model=PixelResidual(n.shape[1],role=='image')
                optimizer=torch.optim.AdamW(model.parameters(),lr=.0005,weight_decay=.001)
                best,best_epoch,state=float('inf'),-1,None
                history=[]
                started=time.monotonic()
                for epoch in range(150):
                    model.train()
                    losses=[]
                    aux=[]
                    grads=[]
                    for _ in range(4):
                        gs=rng.choice(train_groups,4,replace=True)
                        ix=np.array([rng.choice(by_group[g]) for g in gs])
                        batch=pixels[self.w[ix]].clone()
                        if augment.random()<.5:
                            batch=batch.flip(-1)
                        if augment.random()<.5:
                            batch=batch.flip(-2)
                        optimizer.zero_grad(set_to_none=True)
                        pred,observed=model(nt[ix],batch,at[ix],project=False)
                        loss=F.smooth_l1_loss(pred,target[ix],beta=.02)
                        auxiliary=loss.new_tensor(0.)
                        if observed is not None:
                            auxiliary=F.smooth_l1_loss(observed,area[ix],beta=.05)
                        objective=loss+.1*auxiliary
                        if not torch.isfinite(objective):
                            raise FloatingPointError('Nonfinite objective')
                        objective.backward()
                        grad=torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True)
                        optimizer.step()
                        losses.append(float(loss.detach()))
                        aux.append(float(auxiliary.detach()))
                        grads.append(float(grad))
                    model.eval()
                    with torch.no_grad():
                        sp=model(nt[si],pixels[self.w[si]],at[si])[0].numpy()
                    score=group_mae(self.y[select],sp,self.g[select])
                    history.append({'epoch':epoch,'forecast_loss':float(np.mean(losses)),
                                    'area_loss':float(np.mean(aux)),'selection_mae':score,'max_gradient_norm':max(grads)})
                    if epoch>=10 and score<best:
                        best,best_epoch=score,epoch
                        state={k:v.detach().clone() for k,v in model.state_dict().items()}
                    if state is not None and epoch-best_epoch>=40:
                        break
                model.load_state_dict(state)
                checkpoint=folder/f'{role}_{seed}.pt'
                torch.save({'state_dict':state,'numerical_dim':n.shape[1],'use_images':role=='image',
                            'n_mean':torch.from_numpy(center),'n_std':torch.from_numpy(std),
                            'seed':seed,'best_epoch':best_epoch},checkpoint)
                write(folder/f'{role}_{seed}_history.json',history)
                with torch.no_grad():
                    outputs={'clean':model(nt[ei],clean,at[ei])[0].numpy()}
                    if role=='image':
                        outputs['image_mean']=model(nt[ei],torch.zeros_like(clean),at[ei])[0].numpy()
                        outputs['image_shuffled']=model(nt[ei],pixels[shuffled],at[ei])[0].numpy()
                        outputs['first_frame_repeated']=model(nt[ei],static,at[ei])[0].numpy()
                for condition,values in outputs.items():
                    self.predictions.extend({**self.rows[j],'partition':label,'seed':seed,'method':role+'_'+condition,
                                             'prediction':float(p)} for j,p in zip(ei,values))
                record={'partition':label,'role':role,'seed':seed,'epochs':len(history),'selected_epoch':best_epoch,
                        'selection_mae':best,'seconds':time.monotonic()-started,'checkpoint_sha256':sha(checkpoint),
                        'evaluation_mae':group_mae(self.y[evaluation],outputs['clean'],self.g[evaluation])}
                self.history.append(record)
                write(self.root/'progress.json',{'completed_neural_fits':len(self.history),'required_neural_fits':20,'latest':record})
                print(json.dumps(record),flush=True)
        for j in ei:
            self.predictions.append({**self.rows[j],'partition':label,'seed':0,'method':'anchor','prediction':float(anchor[j])})


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--prepared',action='store_true')
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    root=args.output.resolve()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    started=time.monotonic()
    if not args.prepared:
        prepare(root,source/'results/motion_rescue_20261126',source)
    else:
        assert (root/'preparation_receipt.json').exists() and not (root/'fit_started.json').exists()
    write(root/'fit_started.json',{'utc':datetime.now(timezone.utc).isoformat(),'runner_sha256':sha(__file__),
          'model_sha256':sha(source/'src/ca_jepa/pixel_residual.py'),'protocol_sha256':sha(root/'protocol.json')})
    study=PixelExperiment(root)
    study.run()
    write(root/'receipt.json',{'status':'completed','neural_fits':len(study.history),
          'epochs':sum(r['epochs'] for r in study.history),'seconds':time.monotonic()-started,
          'artifact_sha256':{str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file() and p.suffix in ['.pt','.json','.npz','.py']},
          'limitation':'Post-hoc development; no independent confirmation. Frozen previous stages retained.'})


if __name__=='__main__':
    main()
