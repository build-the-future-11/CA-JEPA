#!/usr/bin/env python3
"""Masked microscopy reconstruction with acquisition-separated validation.

Representation experiment only. No forecasting outcomes or future images from
the forecasting cohorts enter this script. The decoder predicts a fixed 16x16
thumbnail; this is a declared small masked autoencoder, not a foundation model.
"""
import argparse
import dataclasses
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from PIL import Image
import tifffile
import torch
from torch import nn
from torch.nn import functional as F

from ca_jepa.model import ImageEncoder, ModelConfig
from ca_jepa.training import seed_all


def prepare(path):
    values=tifffile.imread(path).astype(np.float32)
    if values.ndim!=2 or not np.isfinite(values).all():raise ValueError('Expected finite grayscale microscopy field')
    low,high=np.percentile(values,[1,99]);values=np.clip((values-low)/max(high-low,1e-6),0,1)
    return np.array(Image.fromarray(values).resize((256,256),Image.Resampling.BILINEAR),dtype=np.float32)[None]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    receipt=json.loads(args.receipt.read_text())
    if receipt['status']!='download_verified' or receipt['test_images_downloaded']!=0:raise ValueError('Data admission failed')
    train=[r for r in receipt['rows'] if r['split']=='train'];valid=[r for r in receipt['rows'] if r['split']=='valid']
    if not train or not valid or {r['group'] for r in train}&{r['group'] for r in valid}:raise ValueError('Acquisition partition invalid')
    arrays={}
    for role,rows in [('train',train),('valid',valid)]:
        for row in rows:
            if hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()!=row['sha256']:raise ValueError('Image hash mismatch')
        arrays[role]=torch.from_numpy(np.stack([prepare(r['path']) for r in rows]))
    seed_all(20261126,2)
    config=ModelConfig(metadata_dim=3,context_dim=1,stem_stride=4,encoder_chunk_size=8)
    encoder=ImageEncoder(config);decoder=nn.Linear(config.latent_dim,16*16)
    optimizer=torch.optim.AdamW([*encoder.parameters(),*decoder.parameters()],lr=2e-4,weight_decay=1e-4)
    data_hash=hashlib.sha256(args.receipt.read_bytes()).hexdigest()
    protocol={'status':'frozen_representation_development','epochs':20,'batch_size':8,'seed':20261126,
              'train_fields':len(train),'validation_fields':len(valid),'data_sha256':data_hash,
              'training_groups':sorted({r['group'] for r in train}),'validation_groups':sorted({r['group'] for r in valid}),
              'model_config':dataclasses.asdict(config),'mask_fraction':.4,'forecasting_labels_used':False,
              'objective':'MSE reconstruction of 16x16 thumbnail from independently masked 256px image',
              'limitation':'Representation loss is not forecasting efficacy or segmentation accuracy.'}
    (args.output/'protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
    history=[];best=float('inf');started=time.monotonic()
    for epoch in range(20):
        encoder.train();decoder.train();losses=[]
        permutation=torch.randperm(len(train))
        for indices in permutation.split(8):
            x=arrays['train'][indices]
            mask=(torch.rand(len(x),1,16,16)>=.4).float()
            masked=x*F.interpolate(mask,size=(256,256),mode='nearest')
            predicted=decoder(encoder(masked)).reshape(-1,1,16,16)
            target=F.adaptive_avg_pool2d(x,(16,16))
            loss=F.mse_loss(predicted,target)
            if not torch.isfinite(loss):raise FloatingPointError('Nonfinite pretraining objective')
            optimizer.zero_grad();loss.backward();nn.utils.clip_grad_norm_([*encoder.parameters(),*decoder.parameters()],1.,error_if_nonfinite=True);optimizer.step()
            losses.append(float(loss.detach()))
        encoder.eval();decoder.eval();validation=[]
        generator=torch.Generator().manual_seed(721)
        with torch.no_grad():
            for x in arrays['valid'].split(8):
                mask=(torch.rand(len(x),1,16,16,generator=generator)>=.4).float()
                pred=decoder(encoder(x*F.interpolate(mask,size=(256,256),mode='nearest'))).reshape(-1,1,16,16)
                validation.extend((pred-F.adaptive_avg_pool2d(x,(16,16))).square().flatten(1).mean(1).tolist())
        score=float(np.mean(validation));row={'epoch':epoch,'train_loss':float(np.mean(losses)),'validation_loss':score}
        history.append(row);print(json.dumps(row),flush=True)
        (args.output/'history.json').write_text(json.dumps(history,indent=2)+'\n')
        if score<best:
            best=score
            torch.save({'encoder_state':encoder.state_dict(),'decoder_state':decoder.state_dict(),'data_sha256':data_hash,'selected_epoch':epoch},args.output/'encoder.pt')
    result={'status':'completed','epochs':20,'selected_validation_loss':best,'seconds':time.monotonic()-started,
            'checkpoint_sha256':hashlib.sha256((args.output/'encoder.pt').read_bytes()).hexdigest(),
            'evidence':'self_supervised_representation_development_only'}
    (args.output/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
