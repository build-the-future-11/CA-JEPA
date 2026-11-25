#!/usr/bin/env python3
"""Inspect selected encoders on observed prefixes, without refitting a model."""
from pathlib import Path
import hashlib
import json
import numpy as np
import torch
from ca_jepa.cli import source_digest
from ca_jepa.model import CAJEPA, ModelConfig

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/fourier_20261119'
bindings={}
def bind(p):
    bindings[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    bind(p);return json.loads(p.read_text())


def main():
    torch.set_num_threads(1)
    plan=read(OUT/'plan.json')
    if source_digest()!=plan['source_sha256']:raise RuntimeError('Run with the frozen Fourier source')
    completion=read(ROOT/plan['suite']/'summary.json')
    if completion['completed_runs']+len(completion['failed_runs'])!=plan['planned_runs']:
        raise RuntimeError('Resolve all declared attempts before diagnostics')
    protocol=read(ROOT/plan['suite']/'protocol.json')
    manifest=read(ROOT/plan['dataset']/'manifest.json')
    images={}
    for record in manifest['records']:
        if record['experiment_id'] not in protocol['splits']['test']:continue
        p=ROOT/plan['dataset']/record['file'];bind(p)
        if bindings[str(p.relative_to(ROOT))]!=record['sha256']:raise RuntimeError('Dataset file changed')
        with np.load(p,allow_pickle=False) as a:
            observed=(a['times']<=protocol['config']['cutoff'])&a['image_mask']
            images[record['experiment_id']]=torch.from_numpy(a['images'][observed].copy())
    records=[]
    for method in ('composition_control_ca','fourier_fixed_ca','fourier_learned_ca'):
        for p in sorted((ROOT/plan['suite']/method).glob('seed_*/receipt.json')):
            receipt=read(p);checkpoint=p.parent/'checkpoint.pt';bind(checkpoint)
            if bindings[str(checkpoint.relative_to(ROOT))]!=receipt['checkpoint_sha256']:raise RuntimeError('Checkpoint changed')
            saved=torch.load(checkpoint,map_location='cpu',weights_only=True)
            model=CAJEPA(ModelConfig(**saved['model_config']));model.load_state_dict(saved['model_state']);model.eval()
            rows=[];all_gains=[];all_attention=[];max_reconstruction=0.
            numerator=denominator=0.
            raw_latent_energy=feature_energy=latent_change_energy=0.
            band_square_sum=None;pixel_values=0
            with torch.no_grad():
                for group,x in images.items():
                    gs=[];ats=[]
                    for part in x.split(8):
                        out=model.encoder.composer(part)
                        max_reconstruction=max(max_reconstruction,float((out['reconstruction']-part).abs().max()))
                        numerator+=float((out['composed_channels']-part).square().sum())
                        denominator+=float(part.square().sum())
                        gs.append(out['gains']);ats.append(out['channel_band_weights'])
                        raw_latent=model.encoder.backbone(part)
                        composed_latent=model.encoder.backbone(out['composed_channels'])
                        feature_latent=model.encoder.feature_projection(out['embedding'])
                        raw_latent_energy+=float(raw_latent.square().sum())
                        feature_energy+=float(feature_latent.square().sum())
                        latent_change_energy+=float((composed_latent+feature_latent-raw_latent).square().sum())
                        energy=out['bands'].square().sum((0,2,3,4)).detach().numpy()
                        band_square_sum=energy if band_square_sum is None else band_square_sum+energy
                        pixel_values+=part.numel()
                    g,a=torch.cat(gs),torch.cat(ats)
                    rows.append({'movie':group,'observed_frames':len(x),'mean_gains':g.mean(0).flatten().tolist(),
                                 'mean_attention':a.mean(0).flatten().tolist()})
                    all_gains.append(g);all_attention.append(a)
            gains=torch.cat(all_gains);attention=torch.cat(all_attention)
            records.append({'method':method,'seed':receipt['seed'],'selected_epoch':receipt['selected_epoch'],
                'cutoffs_cycles_per_pixel':model.encoder.composer.bands.cutoffs().detach().tolist(),
                'target_cutoffs_cycles_per_pixel':model.target_encoder.composer.bands.cutoffs().detach().tolist(),
                'mean_gains':gains.mean(0).flatten().tolist(),'gain_min':float(gains.min()),'gain_max':float(gains.max()),
                'mean_attention':attention.mean(0).flatten().tolist(),
                'feature_projection_frobenius_norm':float(model.encoder.feature_projection.weight.detach().norm()),
                'relative_composition_l2_change':float(np.sqrt(numerator/max(denominator,1e-12))),
                'relative_feature_projection_l2':float(np.sqrt(feature_energy/max(raw_latent_energy,1e-12))),
                'relative_wrapper_latent_l2_change':float(np.sqrt(latent_change_energy/max(raw_latent_energy,1e-12))),
                'band_rms':np.sqrt(band_square_sum/pixel_values).tolist(),
                'maximum_absolute_reconstruction_error':max_reconstruction,'by_movie':rows})
    bind(Path(__file__).resolve())
    result={'status':'complete','source_sha256':source_digest(),'records':records,'input_sha256':bindings,
        'scope':'Selected checkpoints, clean observed test prefixes only, no optimization. Gains and attention describe this implementation and are not evidence for biological layers or feature causality. Aggregate gains weight observed frames; by-movie values are retained. Additional latent and band-energy diagnostics are descriptive post hoc checks, not new prespecified efficacy endpoints. Latent differences compare the full selected wrapper with its raw backbone at the same selected weights. Overlapping band energies are not additive.'}
    (OUT/'encoder_diagnostics.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='input_sha256'},indent=2))


if __name__=='__main__':main()
