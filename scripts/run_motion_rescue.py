#!/usr/bin/env python3
"""Run direct-loss numerical/image models on group-separated causal windows."""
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
from ca_jepa.motion_residual import MotionResidual, WindowTransform
from prepare_image_rescue import sha, write
from run_image_rescue import contrast, folds


class Experiment:
    def __init__(self, root):
        self.root = root
        self.protocol = json.loads((root/'protocol.json').read_text())
        prep = json.loads((root/'preparation_receipt.json').read_text())
        for name in ['features.npz','rows.json','protocol.json']:
            assert sha(root/name) == prep[name.split('.')[0]+'_sha256']
        self.rows = json.loads((root/'rows.json').read_text())
        with np.load(root/'features.npz') as f:
            self.data = {k:f[k] for k in f.files}
        self.g = self.data['group_index']
        self.w = self.data['window_id']
        self.y = self.data['target']
        self.valid = np.isfinite(self.y)
        self.original = self.valid & (self.data['window_start'] == 0)
        self.conditions = {r['group_index']:r['condition'] for r in self.rows}
        self.history = []
        self.predictions = []

    def features(self, indices, static=False):
        return (self.data['numerical'][indices], self.data['qpi_static' if static else 'qpi'][self.w[indices]],
                np.zeros_like(self.data['motion'][self.w[indices]]) if static else self.data['motion'][self.w[indices]])

    def fit_pair(self, label, train, select, evaluation, anchor, seeds):
        assert not set(self.g[train]) & set(self.g[select])
        assert not set(self.g[train]) & set(self.g[evaluation])
        transform = WindowTransform().fit(*self.features(train))
        n, image = transform.transform(*self.features(np.ones(len(self.rows),bool)))
        nt, it, at = map(torch.from_numpy,[n,image,anchor.astype(np.float32)])
        target = torch.from_numpy(np.nan_to_num(self.y).astype(np.float32))
        fit_idx, select_idx, test_idx = [torch.from_numpy(np.flatnonzero(m)) for m in [train,select,evaluation]]
        weights = np.array([1/np.count_nonzero(self.g[train] == g) for g in self.g[train]],np.float32)
        weights /= weights.sum()
        weights = torch.from_numpy(weights)
        eval_group = self.g[evaluation]
        # One row per available horizon; shuffle whole movie descriptors together.
        unique_groups = np.unique(eval_group)
        donor = dict(zip(unique_groups,np.roll(unique_groups,1)))
        window_for_group = {self.g[j]:self.w[j] for j in np.flatnonzero(self.original)}
        donor_windows = [window_for_group[donor[g]] for g in eval_group]
        _, shuffled = transform.transform(self.data['numerical'][evaluation],self.data['qpi'][donor_windows],self.data['motion'][donor_windows])
        _, static = transform.transform(*self.features(evaluation,static=True))
        states = {}
        folder = self.root/label
        folder.mkdir(parents=True,exist_ok=False)
        write(folder/'partition.json',{'fit_groups':np.unique(self.g[train]).tolist(),'selection_groups':np.unique(self.g[select]).tolist(),
              'evaluation_groups':unique_groups.tolist(),'fit_windows':len(np.unique(self.w[train])),
              'fit_outcomes':int(train.sum()),'fit_movies':len(np.unique(self.g[train])),
              'selection_original_windows_only':True,'evaluation_original_windows_only':True})
        for role in ['numerical','image']:
            for seed in seeds:
                torch.manual_seed(seed)
                model = MotionResidual(n.shape[1],image.shape[1],role == 'image')
                optimizer = torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.001)
                best, best_epoch, state, history = float('inf'), -1, None, []
                start = time.monotonic()
                for epoch in range(400):
                    model.train()
                    optimizer.zero_grad(set_to_none=True)
                    predicted = model(nt[fit_idx],it[fit_idx],at[fit_idx],project=False)
                    loss = (F.smooth_l1_loss(predicted,target[fit_idx],beta=.02,reduction='none')*weights).sum()
                    if not torch.isfinite(loss):
                        raise FloatingPointError('Nonfinite loss')
                    loss.backward()
                    grad = torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True)
                    optimizer.step()
                    model.eval()
                    with torch.no_grad():
                        sp = model(nt[select_idx],it[select_idx],at[select_idx]).numpy()
                    score = group_mae(self.y[select],sp,self.g[select])
                    history.append({'epoch':epoch,'fit_loss':float(loss.detach()),'selection_mae':score,'gradient_norm':float(grad)})
                    if epoch >= 20 and score < best:
                        best,best_epoch = score,epoch
                        state = {k:v.detach().clone() for k,v in model.state_dict().items()}
                    if state is not None and epoch-best_epoch >= 60:
                        break
                model.load_state_dict(state)
                checkpoint = folder/f'{role}_{seed}.pt'
                torch.save({'state_dict':state,'transform':transform.state(),'numerical_dim':n.shape[1],
                            'image_dim':image.shape[1],'use_images':role == 'image','seed':seed,'best_epoch':best_epoch},checkpoint)
                write(folder/f'{role}_{seed}_history.json',history)
                with torch.no_grad():
                    outputs = {'clean':model(nt[test_idx],it[test_idx],at[test_idx]).numpy()}
                    if role == 'image':
                        outputs['image_mean'] = model(nt[test_idx],torch.zeros_like(it[test_idx]),at[test_idx]).numpy()
                        outputs['image_shuffled'] = model(nt[test_idx],torch.from_numpy(shuffled),at[test_idx]).numpy()
                        outputs['first_frame_repeated'] = model(nt[test_idx],torch.from_numpy(static),at[test_idx]).numpy()
                for condition, values in outputs.items():
                    self.predictions.extend({**self.rows[j],'partition':label,'seed':seed,'method':role+'_'+condition,
                                             'prediction':float(p)} for j,p in zip(np.flatnonzero(evaluation),values))
                record = {'partition':label,'role':role,'seed':seed,'epochs':len(history),'selected_epoch':best_epoch,
                          'selection_mae':best,'seconds':time.monotonic()-start,'checkpoint_sha256':sha(checkpoint),
                          'evaluation_mae':group_mae(self.y[evaluation],outputs['clean'],eval_group)}
                self.history.append(record)
                states[(role,seed)] = checkpoint
                write(self.root/'progress.json',{'completed_neural_fits':len(self.history),'required_neural_fits':40,'latest':record})
                print(json.dumps(record),flush=True)
        # Frozen per-seed best states already saved. The final export uses every
        # declared seed; no held-out score chooses a seed.
        for j in np.flatnonzero(evaluation):
            self.predictions.append({**self.rows[j],'partition':label,'seed':0,'method':'anchor','prediction':float(anchor[j])})

    def run(self):
        split = self.protocol['fixed_split']
        def group_mask(names):
            return np.array([r['group'] in names for r in self.rows])
        fit = self.valid & group_mask(split['fit']+split['meta'])
        select = self.original & group_mask(split['select'])
        evaluation = self.original & group_mask(split['test']+split['calibration'])
        self.fit_pair('fixed',fit,select,evaluation,self.data['teacher_anchor'],[11,23,37,51,71])
        eligible_idx = np.flatnonzero(self.original)
        outer = folds(self.g[self.original],self.conditions,5,20261126)
        for fold, reltest in enumerate(outer):
            test = np.zeros(len(self.rows),bool)
            test[eligible_idx[reltest]] = True
            outer_training_groups = np.setdiff1d(np.unique(self.g[self.original]),np.unique(self.g[test]))
            inner_candidates = self.original & np.isin(self.g,outer_training_groups)
            inner = folds(self.g[inner_candidates],self.conditions,4,20261126+fold)
            selected_groups = np.unique(self.g[np.flatnonzero(inner_candidates)[inner[0]]])
            fit_groups = np.setdiff1d(outer_training_groups,selected_groups)
            train = self.valid & np.isin(self.g,fit_groups)
            select = self.original & np.isin(self.g,selected_groups)
            self.fit_pair(f'nested/fold_{fold}',train,select,test,self.data['linear_anchor'],[11,23,37])
        write(self.root/'predictions.json',self.predictions)
        write(self.root/'run_records.json',self.history)
        summaries = {}
        for role, predicate in [('historical_test',lambda r:r['partition']=='fixed' and r['group'] in split['test']),
                                ('calibration',lambda r:r['partition']=='fixed' and r['group'] in split['calibration']),
                                ('nested',lambda r:r['partition'].startswith('nested/'))]:
            rows = [r for r in self.predictions if predicate(r)]
            methods = sorted({r['method'] for r in rows})
            names = sorted({r['group'] for r in rows})
            errors = {m:{g:float(np.mean([abs(r['prediction']-r['target']) for r in rows if r['method']==m and r['group']==g])) for g in names} for m in methods}
            ensemble = {}
            for m in methods:
                values=[]
                for g in names:
                    ge=[]
                    times=sorted({r['target_time'] for r in rows if r['group']==g})
                    for t in times:
                        selected=[r for r in rows if r['method']==m and r['group']==g and r['target_time']==t]
                        ge.append(abs(np.mean([r['prediction'] for r in selected])-selected[0]['target']))
                    values.append(np.mean(ge))
                ensemble[m]=float(np.mean(values))
            image=np.array([errors['image_clean'][g] for g in names])
            numerical=np.array([errors['numerical_clean'][g] for g in names])
            anchor=np.array([errors['anchor'][g] for g in names])
            summaries[role]={'mean_seed_movie_mae':{m:float(np.mean(list(v.values()))) for m,v in errors.items()},
                'arithmetic_point_ensemble_mae':ensemble,'per_movie_seed_mean_errors':errors,
                'image_minus_numerical':contrast(np.zeros(len(names)),image,numerical,np.array(names)),
                'image_minus_anchor':contrast(np.zeros(len(names)),image,anchor,np.array(names))}
        write(self.root/'summary.json',summaries)
        print(json.dumps({'status':'completed','summary':{k:v['mean_seed_movie_mae'] for k,v in summaries.items()}}),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    args=parser.parse_args()
    root=args.root.resolve()
    assert not (root/'fit_started.json').exists()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    source=Path(__file__).resolve().parents[1]
    for name in ['run_motion_rescue.py','run_image_rescue.py']:
        shutil.copy2(source/'scripts'/name,root/name)
    shutil.copy2(source/'src/ca_jepa/motion_residual.py',root/'source_snapshot/ca_jepa/motion_residual.py')
    write(root/'fit_started.json',{'utc':datetime.now(timezone.utc).isoformat(),'runner_sha256':sha(__file__),
          'model_sha256':sha(source/'src/ca_jepa/motion_residual.py'),'protocol_sha256':sha(root/'protocol.json')})
    started=time.monotonic()
    experiment=Experiment(root)
    experiment.run()
    write(root/'receipt.json',{'status':'completed','neural_fits':len(experiment.history),
          'total_epochs':sum(r['epochs'] for r in experiment.history),'seconds':time.monotonic()-started,
          'artifact_sha256':{str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file() and p.suffix in ['.pt','.json','.py','.npz']},
          'scope':'Exploratory development on historical movies; no independent biological validation'})


if __name__=='__main__':
    main()
