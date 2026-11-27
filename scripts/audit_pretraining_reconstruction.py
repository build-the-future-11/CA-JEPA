#!/usr/bin/env python3
"""Post-hoc reconstruction diagnostics; no forecasting or source-test outcomes."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from ca_jepa.model import ImageEncoder,ModelConfig


def main():
    torch.set_num_threads(1)
    root=Path('results/evolution_20261126');pre=root/'microscopy_pretraining'
    spec=importlib.util.spec_from_file_location('frozen_pretraining',root/'pretraining_source/pretrain_microscopy.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    receipt=json.loads(Path('data/external/hf_qpi_20261126/admitted_receipt.json').read_text())
    protocol=json.loads((pre/'protocol.json').read_text());result=json.loads((pre/'receipt.json').read_text())
    if hashlib.sha256((pre/'encoder.pt').read_bytes()).hexdigest()!=result['checkpoint_sha256']:raise ValueError('Checkpoint changed')
    train=[r for r in receipt['rows'] if r['split']=='train'];valid=[r for r in receipt['rows'] if r['split']=='valid']
    mean_thumbnail=torch.stack([F.adaptive_avg_pool2d(torch.from_numpy(module.prepare(r['path'])),(16,16)) for r in train]).mean(0)
    config=ModelConfig(**protocol['model_config']);encoder=ImageEncoder(config);decoder=nn.Linear(config.latent_dim,256)
    checkpoint=torch.load(pre/'encoder.pt',map_location='cpu',weights_only=True)
    encoder.load_state_dict(checkpoint['encoder_state']);decoder.load_state_dict(checkpoint['decoder_state']);encoder.eval();decoder.eval()
    generator=torch.Generator().manual_seed(721);scores={'training_mean_thumbnail':[],'visible_pixel_mean':[],'trained_encoder_decoder':[]}
    with torch.no_grad():
        for start in range(0,len(valid),8):
            x=torch.from_numpy(np.stack([module.prepare(r['path']) for r in valid[start:start+8]]))
            mask=(torch.rand(len(x),1,16,16,generator=generator)>=.4).float();expanded=F.interpolate(mask,size=(256,256),mode='nearest')
            masked=x*expanded;target=F.adaptive_avg_pool2d(x,(16,16))
            predictions={'training_mean_thumbnail':mean_thumbnail.expand_as(target),
                'visible_pixel_mean':(masked.sum((2,3),keepdim=True)/expanded.sum((2,3),keepdim=True)).expand_as(target),
                'trained_encoder_decoder':decoder(encoder(masked)).reshape(-1,1,16,16)}
            for name,prediction in predictions.items():scores[name].extend((prediction-target).square().flatten(1).mean(1).tolist())
    means={k:float(np.mean(v)) for k,v in scores.items()}
    if not np.isclose(means['trained_encoder_decoder'],result['selected_validation_loss'],atol=1e-7):raise ValueError('Pretraining receipt reconstruction mismatch')
    output={'evidence':'post_hoc_representation_diagnostic_only','validation_mse':means,'fields':len(valid),
            'validation_groups':sorted({r['group'] for r in valid}),'scores':scores,
            'checkpoint_sha256':result['checkpoint_sha256'],'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'forecasting_efficacy_claim':False,'test_source_images_used':False}
    (pre/'reconstruction_diagnostics.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    print(json.dumps(means,indent=2))


if __name__=='__main__':main()
